import os
from pathlib import Path
from typing import Union

class SafeFilesystemTool:
    """Safe read-only filesystem tool strictly restricted to the project root directory."""

    def __init__(self, root_dir: Union[str, Path] | None = None):
        if root_dir:
            self.root_dir = Path(root_dir).resolve()
        else:
            self.root_dir = Path(__file__).resolve().parent.parent.parent

    def _resolve_safe_path(self, relative_path: str = ".") -> Path:
        """
        Resolves a target path and ensures it stays strictly within the root directory.
        Raises PermissionError if path traversal outside project root is attempted.
        """
        clean_rel = relative_path.strip().lstrip("/\\")
        target = (self.root_dir / clean_rel).resolve()
        try:
            target.relative_to(self.root_dir)
        except ValueError:
            raise PermissionError(f"Access denied: Path '{relative_path}' is outside the project workspace.")
        return target

    def list_files(self, directory: str = ".") -> str:
        """
        Lists files and subdirectories within a safe project path.

        Args:
            directory: Relative directory path inside project (defaults to root '.')
        """
        try:
            target_dir = self._resolve_safe_path(directory)
            if not target_dir.exists():
                return f"Error: Directory '{directory}' does not exist."
            if not target_dir.is_dir():
                return f"Error: Path '{directory}' is not a directory."

            items = []
            for entry in sorted(target_dir.iterdir()):
                rel_path = entry.relative_to(self.root_dir).as_posix()
                if entry.is_dir():
                    items.append(f"[DIR]  {rel_path}/")
                else:
                    items.append(f"[FILE] {rel_path} ({entry.stat().st_size} bytes)")

            if not items:
                return f"Directory '{directory}' is empty."
            return "\n".join(items)
        except PermissionError as pe:
            return f"Security Error: {str(pe)}"
        except Exception as e:
            return f"Error listing directory '{directory}': {str(e)}"

    def read_file(self, file_path: str, max_bytes: int = 10000) -> str:
        """
        Reads and returns text content of a file within the safe project root.

        Args:
            file_path: Relative path to the file inside project workspace.
            max_bytes: Maximum number of bytes to read (default 10000).
        """
        try:
            target_file = self._resolve_safe_path(file_path)
            if not target_file.exists():
                return f"Error: File '{file_path}' does not exist."
            if not target_file.is_file():
                return f"Error: Path '{file_path}' is not a regular file."

            with open(target_file, "r", encoding="utf-8", errors="replace") as f:
                content = f.read(max_bytes)
                if target_file.stat().st_size > max_bytes:
                    content += f"\n... [Truncated: File exceeds limit of {max_bytes} bytes]"
                return content
        except PermissionError as pe:
            return f"Security Error: {str(pe)}"
        except Exception as e:
            return f"Error reading file '{file_path}': {str(e)}"
