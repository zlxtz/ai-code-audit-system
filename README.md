# AI Code Audit System

一个用于演示和二次开发的 **AI 驱动代码自动化审计与安全漏洞检测系统**。

本项目适合作为 GitHub 仓库初始版本，包含本地代码扫描 CLI、规则引擎漏洞检测、AI 复核与修复建议接口、Markdown / JSON 报告输出、GitHub Actions 自动审计示例。

> 说明：本项目定位为防御性安全工具，用于帮助开发者发现自己项目中的潜在安全风险。默认不会执行被扫描代码。

## 系统架构

```text
ai-code-audit-system
├── ai_code_audit/
│   ├── __main__.py         # python -m 入口
│   ├── cli.py              # 命令行入口
│   ├── config.py           # 配置读取
│   ├── scanner.py          # 文件扫描与代码片段提取
│   ├── rules.py            # 静态规则引擎
│   ├── ai_reviewer.py      # AI 安全审计复核
│   ├── models.py           # 数据模型
│   └── report.py           # 报告生成
├── examples/vulnerable_demo/ # 演示用测试代码
├── .github/workflows/audit.yml
├── docs/ARCHITECTURE.md
├── pyproject.toml
└── README.md
```

```text
目标代码仓库 -> 文件扫描 Scanner -> 规则审计 Rule Engine -> 风险发现 Findings -> AI 复核，可选 -> Markdown / JSON 报告
```

## 功能

当前内置检测类型包括：

- 硬编码 API Key / Token / Password
- Python `eval` / `exec`
- Python `subprocess(..., shell=True)`
- Python `pickle.load` / `pickle.loads`
- 不安全 YAML 反序列化
- JavaScript `innerHTML`
- Node.js `child_process.exec`
- Java `Runtime.getRuntime().exec`
- 疑似 SQL 拼接
- 弱随机数用于安全场景
- 关闭 TLS 证书校验

AI 模块默认不开启。开启后，系统会将规则命中的代码片段、文件路径、行号和风险类型发送给兼容 OpenAI Chat Completions 格式的模型接口，让模型输出风险复核、可能影响和修复建议。

## 快速开始

```bash
git clone https://github.com/yourname/ai-code-audit-system.git
cd ai-code-audit-system

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e .
```

扫描演示项目：

```bash
python -m ai_code_audit scan examples/vulnerable_demo --out reports/audit-report.md --json reports/audit-report.json
```

扫描自己的项目：

```bash
python -m ai_code_audit scan /path/to/your/project --out reports/audit-report.md
```

## 开启 AI 复核

```bash
export AI_AUDIT_API_KEY="your-api-key"
export AI_AUDIT_BASE_URL="https://api.example.com/v1"
export AI_AUDIT_MODEL="your-model-name"

python -m ai_code_audit scan ./your-project --use-ai --out reports/ai-audit-report.md
```

没有配置 API Key 时，系统仍然会运行基础规则扫描。

## GitHub Actions

项目包含 `.github/workflows/audit.yml`。你可以在 GitHub 仓库配置 Secret：

```text
AI_AUDIT_API_KEY
AI_AUDIT_BASE_URL
AI_AUDIT_MODEL
```

然后每次 push / pull request 时自动生成审计报告。

## 后续扩展

- 接入 Semgrep / Bandit / ESLint Security 插件
- 增加 Web Dashboard
- 增加代码差异扫描，只审计 PR 改动
- 接入企业知识库安全规范
- 输出 SARIF 格式接入 GitHub Code Scanning
- 增加多语言规则库
- 增加自动修复 Patch 生成功能

## 防御用途声明

本项目仅用于合法、授权的代码安全审计、漏洞检测和安全开发流程建设。请勿用于未授权目标、攻击测试或规避安全检测。
