import json
from pathlib import Path
from dataclasses import asdict
from .models import AuditSummary

def severity_rank(severity: str) -> int:
    return {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}.get(severity, 9)

def write_json_report(summary: AuditSummary, output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"scanned_files": summary.scanned_files, "finding_count": len(summary.findings), "findings": [asdict(f) for f in summary.findings]}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def write_markdown_report(summary: AuditSummary, output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    findings = sorted(summary.findings, key=lambda f: (severity_rank(f.severity), f.file_path, f.line_number))
    counts = {}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    lines = ["# AI Code Audit Report", "", "## 审计概览", "", f"- 扫描文件数：{summary.scanned_files}", f"- 风险发现数：{len(findings)}", "", "### 严重等级统计", ""]
    if counts:
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]:
            if sev in counts:
                lines.append(f"- {sev}: {counts[sev]}")
    else:
        lines.append("- 未发现已知规则命中的风险。")
    lines.append("")
    if findings:
        lines += ["## 风险详情", ""]
    for i, f in enumerate(findings, 1):
        lines += [f"### {i}. [{f.severity}] {f.title}", "", f"- 规则 ID：`{f.rule_id}`", f"- 文件路径：`{f.file_path}`", f"- 行号：`{f.line_number}`"]
        if f.tags:
            lines.append(f"- 标签：{', '.join(f.tags)}")
        lines += ["", "**风险说明：**", "", f.description, "", "**命中代码：**", "", "```text", f.code_snippet, "```", "", "**修复建议：**", "", f.recommendation, ""]
        if f.ai_review:
            lines += ["**AI 复核意见：**", "", f.ai_review, ""]
        lines += ["---", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
