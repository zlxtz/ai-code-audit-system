import json
import urllib.request
import urllib.error
from .config import AppConfig
from .models import Finding

SYSTEM_PROMPT = """你是一个防御性代码安全审计助手。
你的任务是复核静态规则命中的代码片段，判断风险是否成立，并给出安全修复建议。
不要提供攻击步骤、漏洞利用脚本、绕过检测方式或对未授权目标的攻击指导。
输出中文，结构清晰，包含：1. 风险是否成立 2. 可能影响 3. 修复建议 4. 安全替代方案
"""

def build_review_prompt(finding: Finding) -> str:
    return f"""
请复核以下代码安全风险。

规则 ID：{finding.rule_id}
风险标题：{finding.title}
严重等级：{finding.severity}
文件路径：{finding.file_path}
行号：{finding.line_number}

规则描述：
{finding.description}

命中代码片段：
```text
{finding.code_snippet}
```

请判断该风险是否真实成立，并给出面向开发者的修复建议。
"""

def review_finding_with_ai(finding: Finding, config: AppConfig) -> str:
    if not config.ai_api_key:
        return "AI 复核未启用：未配置 AI_AUDIT_API_KEY。"
    url = config.ai_base_url.rstrip("/") + "/chat/completions"
    payload = {"model": config.ai_model, "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": build_review_prompt(finding)}], "temperature": 0.2}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {config.ai_api_key}"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=config.ai_timeout_seconds) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        return f"AI 复核失败：HTTP {exc.code}\n{body[:500]}"
    except Exception as exc:
        return f"AI 复核失败：{exc}"

def apply_ai_reviews(findings: list[Finding], config: AppConfig, limit: int = 10) -> list[Finding]:
    priority = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    for finding in sorted(findings, key=lambda x: priority.get(x.severity, 9))[:limit]:
        finding.ai_review = review_finding_with_ai(finding, config)
    return findings
