import re
from dataclasses import dataclass
from .models import SourceFile, Finding

@dataclass(frozen=True)
class Rule:
    rule_id: str
    title: str
    severity: str
    pattern: str
    description: str
    recommendation: str
    languages: set[str] | None = None
    tags: tuple[str, ...] = ()

RULES: list[Rule] = [
    Rule("SECRET-001", "疑似硬编码敏感凭证", "HIGH", r"(?i)\b(api[_-]?key|secret|password|passwd|token|access[_-]?key)\b\s*[:=]\s*[\"'][^\"']{8,}[\"']", "代码中疑似包含硬编码密钥、Token 或密码。泄露后可能导致接口被滥用或数据被访问。", "将敏感信息迁移到环境变量、密钥管理系统或 CI/CD Secret，不要提交到代码仓库。", None, ("secret", "credential")),
    Rule("PY-001", "Python eval / exec 动态执行风险", "HIGH", r"\b(eval|exec)\s*\(", "eval/exec 会执行动态字符串，如果输入可控，可能导致任意代码执行。", "避免使用 eval/exec。优先使用安全解析器、白名单映射或明确的函数调用。", {"python"}, ("rce", "python")),
    Rule("PY-002", "subprocess shell=True 命令注入风险", "HIGH", r"subprocess\.(run|Popen|call|check_output)\s*\([^)]*shell\s*=\s*True", "shell=True 会通过系统 shell 执行命令，如果命令拼接了用户输入，可能导致命令注入。", "使用参数数组调用命令，关闭 shell=True，并对输入进行严格白名单校验。", {"python"}, ("command-injection", "python")),
    Rule("PY-003", "Pickle 反序列化风险", "HIGH", r"\bpickle\.(load|loads)\s*\(", "pickle 反序列化不可信数据可能触发任意代码执行。", "不要对不可信输入使用 pickle。可替换为 JSON、MessagePack 或经过签名校验的数据格式。", {"python"}, ("deserialization", "python")),
    Rule("PY-004", "不安全 YAML 反序列化", "MEDIUM", r"\byaml\.load\s*\(", "yaml.load 在错误配置下可能反序列化任意对象，带来安全风险。", "使用 yaml.safe_load，并确保输入来源可信。", {"python"}, ("deserialization", "yaml")),
    Rule("JS-001", "innerHTML 可能导致 XSS", "MEDIUM", r"\.innerHTML\s*=", "直接写入 innerHTML 时，如果内容包含用户输入，可能导致跨站脚本攻击。", "使用 textContent、模板转义、DOMPurify 或框架内置安全渲染机制。", {"javascript", "typescript"}, ("xss", "frontend")),
    Rule("JS-002", "Node child_process.exec 命令注入风险", "HIGH", r"child_process\.(exec|execSync)\s*\(", "child_process.exec 会通过 shell 执行命令，如果拼接用户输入，可能导致命令注入。", "优先使用 execFile/spawn，并传入参数数组；对用户输入进行白名单校验。", {"javascript", "typescript"}, ("command-injection", "nodejs")),
    Rule("JAVA-001", "Java Runtime.exec 命令执行风险", "HIGH", r"Runtime\.getRuntime\(\)\.exec\s*\(", "直接执行系统命令可能带来命令注入或权限滥用风险。", "避免拼接命令字符串；使用 ProcessBuilder 参数数组并限制可执行命令范围。", {"java"}, ("command-injection", "java")),
    Rule("SQL-001", "疑似 SQL 字符串拼接", "MEDIUM", r"(?i)(select|insert|update|delete)\s+.*[\"']?\s*\+|[\"']\s*\+\s*.*\b(where|from|values)\b", "SQL 语句疑似通过字符串拼接构造，可能存在 SQL 注入风险。", "使用参数化查询、PreparedStatement、ORM 参数绑定或查询构造器。", None, ("sql-injection", "database")),
    Rule("CRYPTO-001", "弱随机数用于安全上下文风险", "MEDIUM", r"\b(Math\.random|random\.random)\s*\(", "普通随机数不适合生成 Token、验证码、密码重置链接等安全敏感值。", "安全场景使用加密安全随机数，例如 Python secrets / Java SecureRandom / Node crypto。", None, ("crypto", "random")),
    Rule("TLS-001", "关闭 TLS 证书校验", "HIGH", r"(verify\s*=\s*False|rejectUnauthorized\s*:\s*false)", "关闭证书校验会使 HTTPS 连接暴露在中间人攻击风险下。", "生产环境必须开启证书校验；如需测试环境例外，应加显式环境判断和注释。", None, ("tls", "transport-security")),
]

def _line_number(content: str, start_index: int) -> int:
    return content.count("\n", 0, start_index) + 1

def _snippet(content: str, line_number: int, radius: int = 2) -> str:
    lines = content.splitlines()
    start = max(0, line_number - radius - 1)
    end = min(len(lines), line_number + radius)
    return "\n".join(f"{idx + 1}: {lines[idx]}" for idx in range(start, end))

def run_rules(source_files: list[SourceFile]) -> list[Finding]:
    findings: list[Finding] = []
    for source in source_files:
        for rule in RULES:
            if rule.languages and source.language not in rule.languages:
                continue
            for match in re.finditer(rule.pattern, source.content, flags=re.MULTILINE):
                line = _line_number(source.content, match.start())
                findings.append(Finding(rule.rule_id, rule.title, rule.severity, source.path, line, _snippet(source.content, line), rule.description, rule.recommendation, tags=list(rule.tags)))
    return findings
