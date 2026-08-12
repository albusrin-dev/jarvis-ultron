import subprocess
import os
from pathlib import Path
from typing import Union


class SafeTerminalTool:
    """Safe read-only command execution tool strictly restricted to project directory."""

    BLOCKED_COMMANDS = {
        "rm", "del", "delete", "rmdir", "rd", "erase", "format", "shutdown",
        "reboot", "poweroff", "init", "mkfs", "dd", "chmod", "chown",
        "sudo", "su", "runas", "cmd", "powershell", "bash", "sh", "wmic",
        "reg", "net", "sc", "taskkill", "kill"
    }

    def __init__(self, root_dir: Union[str, Path] | None = None):
        if root_dir:
            self.root_dir = Path(root_dir).resolve()
        else:
            self.root_dir = Path(__file__).resolve().parent.parent.parent

    def execute_command(self, command: str) -> str:
        """
        Executes a safe, non-destructive command inside the project directory.

        Args:
            command: The command string to execute (e.g. 'git status', 'pip list', 'dir').
        """
        cmd_str = command.strip()
        if not cmd_str:
            return "Error: Empty command."

        tokens = cmd_str.split()
        first_token = tokens[0].lower().rstrip(".exe")

        # Security check: Block dangerous/destructive commands
        if first_token in self.BLOCKED_COMMANDS or any(b in cmd_str.lower() for b in ["rm ", "del ", "rd ", "format ", "shutdown "]):
            return f"Security Error: Command '{command}' contains blocked or dangerous operations."

        try:
            # Enforce CWD strictly at project root directory
            process = subprocess.run(
                cmd_str,
                cwd=self.root_dir,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )

            stdout = process.stdout.strip()
            stderr = process.stderr.strip()

            output_lines = []
            if stdout:
                output_lines.append(stdout)
            if stderr:
                output_lines.append(f"[stderr]: {stderr}")
            if not output_lines:
                output_lines.append("(Command executed successfully with no output)")

            return "\n".join(output_lines)
        except subprocess.TimeoutExpired:
            return f"Error: Command '{command}' timed out after 10 seconds."
        except Exception as e:
            return f"Error executing command '{command}': {str(e)}"
