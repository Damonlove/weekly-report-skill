# Weekly Report Skill

将散乱的工作记录自动生成结构化专业周报的 Claude Code Skill。支持三种模板和 Markdown + Word 双版本输出。

## 功能

- **输入零散，输出结构** — 任意形式的零散工作记录（文本、聊天、便签、文件）提炼为四章节专业周报
- **三种模板** — 技术团队（按模块分组）/ 业务团队（按需求分组）/ 管理汇报（按工作类别分组），自动匹配，可手动切换
- **智能提炼** — 从"做了什么"提取"达成了什么"，量化指标优先；信息不足时友好追问，不编造、不硬猜
- **双版本输出** — Markdown（版本管理） + Word（正式提交），一步到位
- **敏感信息过滤** — 自动拒绝处理薪资、人事变动等敏感内容

## 安装

将 `weekly-report/` 文件夹放到 Claude Code 项目的 `.claude/skills/` 目录下：

```
.claude/
    └── skills/
        └── weekly-report/
            ├── SKILL.md
            ├── references/
            ├── assets/
            └── scripts/
```

Claude Code 启动时自动发现。如需 Word 输出：

```bash
npm install -g docx
```

## 使用

在 Claude Code 中直接说 `帮我写周报`，然后把工作记录丢给它。支持散乱文本、聊天记录、Markdown 列表、本地文件、中英文混合输入。也可手动切换模板：

> 用管理视角重新生成

## 项目结构

### weekly-report/ — Skill 本体

```text
weekly-report/
├── SKILL.md              # Skill 主文件（YAML 元数据 + 6 步工作流指令）
├── references/
│   ├── templates.md      # 三套周报模板（技术/业务/管理）及选择规则
│   └── style-guide.md    # 写作风格指南：5 个核心原则 + 用词规范
├── assets/
│   └── example-report.md # 4 个 Few-shot 示例（技术/管理/产品/英文）
└── scripts/
    ├── export_docx.py     # Markdown → Word (.docx) 转换
    ├── validate.py        # 周报完整性校验（结构/敏感词/量化率）
    ├── merge_reports.py   # 多人周报合并为团队汇总
    └── tools.md           # 工具定义与调用说明
```

| 文件 | 功能 |
| :--- | :--- |
| `SKILL.md` | Skill 入口。YAML frontmatter 定义触发词，主体包含 6 步指令：收集信息 → 归类提炼 → 选择模板 → 输出周报 → 审阅修改 → 双版本保存 |
| `references/templates.md` | 三套模板完整定义。技术版按模块分组、业务版按需求分组、管理版按工作类别分组，含归类方法和输出示例 |
| `references/style-guide.md` | 写作规范：成果式 > 流水账、量化 > 模糊、5 条核心原则 + 用词规范 + 常见修改回应 |
| `assets/example-report.md` | 四种高质量示例，覆盖中英文和三套模板的完整输出 |
| `scripts/export_docx.py` | Markdown → .docx。解析标题/表格/列表，生成 A4 排版、微软雅黑、蓝色主题表格、页眉页脚的 Word 文件 |
| `scripts/validate.py` | 自动校验：四章节完整性、敏感词、模糊词、字数、量化率，支持 JSON 输出 |
| `scripts/merge_reports.py` | 多人周报合并：解析个人周报 → 按成员分组的团队汇总，支持 Markdown/JSON 输出 |

### tests/ — 测试与评测

```text
tests/
├── test_cases.md               # 5 组测试用例（不同角色和输入复杂度）
├── test_results.md             # R1 功能测试结果（40 项）
├── success_samples.md          # M2 验证通过的优质周报样本库
├── sample_tech_report.md       # 技术周报测试样本
├── evaluation_plan.md          # M5 评测计划（65 项）
├── r2_quality_report.md        # R2 质量评估报告（5 维度，4.67/5.0）
├── r3_robustness_report.md     # R3 鲁棒性测试报告（15 项）
├── m5_summary_report.md        # M5 综合评测报告
├── m6_acceptance_report.md     # M6 用户验收报告
└── fixtures/
    ├── report_f01_tech_standard.md  # 标准技术周报（正常输入）
    ├── report_f04_manager.md        # 管理汇报周报（多项目输入）
    ├── report_v02_bad.md            # 异常用例：缺少章节
    ├── report_v03_sensitive.md      # 异常用例：含敏感词
    └── report_m6_acceptance.md      # 验收用例：完整输出参考
```

| 文件 | 功能 |
| :--- | :--- |
| `test_cases.md` | 5 组覆盖技术开发/产品/管理/外企/极简输入的标准测试用例 |
| `test_results.md` | R1 功能测试记录：触发准确率 20 用例 + 核心流程 10 场景对比 |
| `success_samples.md` | M2 对话测试中提炼的成功输出，用于 Skill 的 Few-shot 学习 |
| `evaluation_plan.md` | M5 评测执行计划：R1 功能 (40项) + R2 质量 (10份) + R3 鲁棒性 (15项) |
| `r2_quality_report.md` | 10 份周报 × 5 维度评分，加权平均 **4.67 / 5.0** |
| `r3_robustness_report.md` | 边界输入/异常处理/对抗测试/压力测试/多语言 15 项全通过 |
| `m5_summary_report.md` | 三轮评测累计 65 项，通过率 100% |
| `m6_acceptance_report.md` | 真实场景验收 + Checklist + 两周试用方案 + 反馈模板 |
| `fixtures/` | 测试用的 Markdown 周报文件，覆盖正常/异常/边界输入 |

## 质量

| 轮次 | 内容 | 通过率 | 关键指标 |
| :--- | :--- | :--- | :--- |
| R1 功能 | 40 项 | 100% | 触发准确率 20/20、核心流程 10/10、工具调用 10/10 |
| R2 质量 | 10 份 | 100% | 综合 **4.67 / 5.0**（结构 4.85 / 内容 4.80 / 提炼 4.40 / 格式 4.55 / 语言 4.55） |
| R3 鲁棒性 | 15 项 | 100% | 边界 / 异常 / 对抗 / 压力 / 多语言全覆盖 |

## 致谢

- [Anthropic](https://anthropic.com) — [The Complete Guide to Building Skills for Claude](https://claude.com/blog/complete-guide-to-building-skills-for-claude) 为本项目的三层渐进式披露架构和工作流设计提供了核心指导
- [Datawhale](https://github.com/datawhalechina) — *AI Skill 制作完整教程* 提供了饱和式 Skill 制作流程和评测体系的方法论

## 许可

MIT License
