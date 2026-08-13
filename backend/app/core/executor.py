class TaskExecutor:
    def __init__(self, tools, brain):
        self.tools = tools
        self.brain = brain

    def handle(self, user_input):
        text = user_input.lower()

        # SIMPLE PATTERN: repo status summary
        if "repo" in text or "git" in text:
            return self._handle_git_summary()

        return None  # not a task

    def _handle_git_summary(self):
        # Step 1: run git status
        output = self.tools["terminal"].execute_command("git status")

        # Step 2: summarize via LLM
        prompt = f"Summarize this git status:\n{output}"

        summary = self.brain.generate_response(prompt, [])

        return summary