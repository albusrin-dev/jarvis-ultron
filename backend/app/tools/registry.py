from typing import Callable, Dict, Any, List, Optional

class ToolRegistry:
    """Registry for managing executable tools available to JARVIS."""

    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}

    def register(self, name: str, description: str, func: Callable) -> None:
        """Register a new tool capability."""
        self._tools[name] = {
            "name": name,
            "description": description,
            "func": func
        }

    def get_tool(self, name: str) -> Optional[Callable]:
        """Retrieve a tool function by name."""
        tool = self._tools.get(name)
        return tool["func"] if tool else None

    def get_functions(self) -> List[Callable]:
        """Return list of registered tool callable functions for AI tool binding."""
        return [v["func"] for v in self._tools.values()]

    def list_tools(self) -> List[Dict[str, str]]:
        """Return a list of registered tools and their descriptions."""
        return [
            {"name": k, "description": v["description"]}
            for k, v in self._tools.items()
        ]

    def execute(self, name: str, **kwargs) -> Any:
        """Execute a registered tool by name with arguments."""
        func = self.get_tool(name)
        if not func:
            raise ValueError(f"Tool '{name}' is not registered.")
        return func(**kwargs)
