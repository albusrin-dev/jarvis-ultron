import sys
from pathlib import Path

# Ensure the root directory of the project is in python path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.core.config import Config
from app.core.brain import AIBrain
from app.core.executor import TaskExecutor
from app.memory.manager import MemoryManager
from app.tools.registry import ToolRegistry
from app.tools.filesystem import SafeFilesystemTool
from app.tools.terminal import SafeTerminalTool
from app.voice.engine import VoiceEngine


class JarvisCLI:
    """Terminal Interface for JARVIS Assistant."""

    def __init__(self):
        self.config = Config()
        self.memory = MemoryManager()
        self.tools = ToolRegistry()
        self.voice = VoiceEngine(enabled=False)

        # Register safe filesystem tools
        self.fs_tool = SafeFilesystemTool()
        self.tools.register(
            "list_files",
            "Lists files and directories inside the safe project workspace.",
            self.fs_tool.list_files
        )
        self.tools.register(
            "read_file",
            "Reads text content of a file inside the safe project workspace.",
            self.fs_tool.read_file
        )

        # Register safe terminal tool
        self.term_tool = SafeTerminalTool()
        self.tools.register(
            "execute_command",
            "Executes safe, non-destructive terminal commands (e.g. git status, pip list, dir) inside project workspace.",
            self.term_tool.execute_command
        )

        # Initialize brain
        self.brain = AIBrain(self.config, self.tools)

        # 🔥 Initialize executor
        self.executor = TaskExecutor(
            tools={"terminal": self.term_tool},
            brain=self.brain
        )

    def print_banner(self):
        print("=" * 60)
        print(f"  {self.config.assistant_name.upper()} - AI Personal Assistant")
        print(f"  Mode: [{self.config.provider.upper()}] | Model: [{self.config.model}]")
        print("=" * 60)
        print(f"Welcome back, {self.config.user_name}. Type your command or message.")
        print("Special commands: /help, /status, /clear, /exit")
        print("-" * 60)

    def show_help(self):
        print("\nAvailable Commands:")
        print("  /help   - Display this help message")
        print("  /status - Show current configuration and system status")
        print("  /clear  - Clear current conversation memory context")
        print("  /exit   - Exit JARVIS\n")

    def show_status(self):
        print("\n--- System Status ---")
        print(f"  Assistant Name : {self.config.assistant_name}")
        print(f"  User           : {self.config.user_name}")
        print(f"  AI Provider    : {self.config.provider}")
        print(f"  AI Model       : {self.config.model}")
        print(f"  API Key Set    : {'Yes' if self.config.api_key else 'No (using local mode)'}")
        print(f"  Memory History : {len(self.memory.get_history())} messages in context")
        print(f"  Registered Tools: {len(self.tools.list_tools())}")
        print("---------------------\n")

    def run(self):
        self.print_banner()

        while True:
            try:
                user_input = input(f"\n{self.config.user_name} > ").strip()

                if not user_input:
                    continue

                # Handle slash commands
                if user_input.startswith("/"):
                    cmd = user_input.lower()
                    if cmd in ("/exit", "/quit"):
                        print(f"\nGood day, {self.config.user_name}. Shutdown sequence complete.")
                        break
                    elif cmd == "/help":
                        self.show_help()
                        continue
                    elif cmd == "/status":
                        self.show_status()
                        continue
                    elif cmd == "/clear":
                        self.memory.clear_history()
                        print("\n[JARVIS]: Conversation memory context cleared.")
                        continue
                    else:
                        print(f"\n[JARVIS]: Unknown command '{user_input}'. Type /help for available commands.")
                        continue

                # Get memory history
                history = self.memory.get_history()

                # 🔥 STEP 1: Try executor (multi-step tasks)
                result = self.executor.handle(user_input)
                if result:
                    self.memory.add_user_message(user_input)
                    self.memory.add_assistant_message(result)
                    print(f"\n{self.config.assistant_name} > {result}")
                    continue

                # 🔥 STEP 2: Normal AI response
                response = self.brain.generate_response(user_input, history)

                # Store in memory
                self.memory.add_user_message(user_input)
                self.memory.add_assistant_message(response)

                print(f"\n{self.config.assistant_name} > {response}")

            except (KeyboardInterrupt, EOFError):
                print(f"\n\nShutting down {self.config.assistant_name}. Goodbye, {self.config.user_name}.")
                break


def main():
    cli = JarvisCLI()
    cli.run()


if __name__ == "__main__":
    main()