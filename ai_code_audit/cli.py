import argparse
from .config import load_config
from .scanner import scan_files
from .rules import run_rules
from .ai_reviewer import apply_ai_reviews
from .report import write_markdown_report, write_json_report
from .models import AuditSummary

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-code-audit", description="AI-driven automated code audit and vulnerability detection framework")
    subparsers = parser.add_subparsers(dest="command", required=True)
    scan = subparsers.add_parser("scan", help="Scan a local source code directory")
    scan.add_argument("path", help="Path to the source code directory")
    scan.add_argument("--out", default="reports/audit-report.md", help="Markdown report output path")
    scan.add_argument("--json", default=None, help="Optional JSON report output path")
    scan.add_argument("--use-ai", action="store_true", help="Enable AI review for high-risk findings")
    scan.add_argument("--ai-limit", type=int, default=10, help="Max findings reviewed by AI")
    scan.add_argument("--fail-on-high", action="store_true", help="Exit with code 2 if HIGH findings exist")
    return parser

def cmd_scan(args: argparse.Namespace) -> int:
    config = load_config()
    source_files = scan_files(args.path, max_file_size_kb=config.max_file_size_kb)
    findings = run_rules(source_files)
    if args.use_ai and findings:
        findings = apply_ai_reviews(findings, config, limit=args.ai_limit)
    summary = AuditSummary(scanned_files=len(source_files), findings=findings)
    write_markdown_report(summary, args.out)
    if args.json: write_json_report(summary, args.json)
    print(f"Scanned files: {summary.scanned_files}")
    print(f"Findings: {len(summary.findings)}")
    print(f"Markdown report: {args.out}")
    if args.json: print(f"JSON report: {args.json}")
    has_high = any(f.severity in {"HIGH", "CRITICAL"} for f in findings)
    if args.fail_on_high and has_high:
        print("High severity finding detected. Failing build.")
        return 2
    return 0

def main() -> None:
    parser = build_parser(); args = parser.parse_args()
    if args.command == "scan": raise SystemExit(cmd_scan(args))
    parser.print_help(); raise SystemExit(1)

if __name__ == "__main__": main()
