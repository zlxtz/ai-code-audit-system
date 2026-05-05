from pathlib import Path
from .models import SourceFile

SUPPORTED_EXTENSIONS = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".jsx": "javascript", ".tsx": "typescript",
    ".java": "java", ".go": "go", ".php": "php", ".rb": "ruby", ".cs": "csharp",
    ".yml": "yaml", ".yaml": "yaml", ".json": "json", ".env": "env", ".properties": "properties", ".xml": "xml",
}
IGNORED_DIRS = {".git", ".idea", ".vscode", "node_modules", "dist", "build", "target", "__pycache__", ".venv", "venv"}

def detect_language(path: Path) -> str | None:
    return SUPPORTED_EXTENSIONS.get(path.suffix.lower())

def should_ignore(path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in path.parts)

def scan_files(root: str, max_file_size_kb: int = 512) -> list[SourceFile]:
    root_path = Path(root).resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Scan path does not exist: {root}")
    files: list[SourceFile] = []
    for path in root_path.rglob("*"):
        if not path.is_file() or should_ignore(path):
            continue
        language = detect_language(path)
        if not language:
            continue
        if path.stat().st_size / 1024 > max_file_size_kb:
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        files.append(SourceFile(path=str(path.relative_to(root_path)), language=language, content=content))
    return files
