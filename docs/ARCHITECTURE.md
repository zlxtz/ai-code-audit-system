# Architecture

## 核心模块

| 模块 | 作用 |
|---|---|
| Scanner | 遍历仓库，读取支持的源码文件 |
| Rule Engine | 使用内置规则进行静态风险检测 |
| AI Reviewer | 将高风险发现交给大模型复核并生成修复建议 |
| Reporter | 输出 Markdown / JSON 审计报告 |
| CI Workflow | 在 GitHub Actions 中自动执行审计 |

## 数据流

```text
Repository -> SourceFile[] -> Finding[] -> AI Review -> AuditSummary -> Report
```

## 设计原则

1. 默认安全：不执行被扫描代码。
2. 可离线运行：无 API Key 也能完成基础规则扫描。
3. 可扩展：规则、模型供应商、报告格式都可以独立扩展。
4. 防御用途：只面向授权代码审计和安全开发流程。
