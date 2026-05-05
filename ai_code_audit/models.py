from dataclasses import dataclass, field
from typing import Optional

@dataclass
class SourceFile:
    path: str
    language: str
    content: str

@dataclass
class Finding:
    rule_id: str
    title: str
    severity: str
    file_path: str
    line_number: int
    code_snippet: str
    description: str
    recommendation: str
    ai_review: Optional[str] = None
    tags: list[str] = field(default_factory=list)

@dataclass
class AuditSummary:
    scanned_files: int
    findings: list[Finding]
