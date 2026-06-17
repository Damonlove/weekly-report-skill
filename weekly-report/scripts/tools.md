# 工具定义清单

> 本文件列出周报 Skill 可用的所有工具/脚本，以及它们在 Skill 上下文中的调用方式

---

## 工具 1: validate.py — 周报完整性校验

| 属性 | 值 |
|------|-----|
| **路径** | `scripts/validate.py` |
| **语言** | Python 3.8+ |
| **用途** | 对生成的周报进行结构、内容、格式三方面自动检查 |
| **触发时机** | Step 4 输出周报后自动执行，或用户要求"检查周报"时 |

### 执行方式

```bash
# 基础用法：检查周报文件
python scripts/validate.py <report_file.md>

# 仅显示错误级别（用于自动校验）
python scripts/validate.py <report_file.md> --minimal

# JSON 输出（用于程序化消费）
python scripts/validate.py <report_file.md> --format json

# 自定义字数范围
python scripts/validate.py <report_file.md> --min-words 150 --max-words 1500
```

### 退出码

| 退出码 | 含义 |
|--------|------|
| 0 | 通过（无 ERROR 级别违规） |
| 1 | 不通过（存在 ERROR 级别违规） |

### 检查项目

| 类别 | 检查 | 级别 |
|------|------|------|
| 结构 | 4个必要章节完整 | ERROR |
| 结构 | 文件存在+可读 | ERROR |
| 内容 | 字数 > 最小值 | ERROR |
| 内容 | 无敏感词 | ERROR |
| 内容 | 字数充足性 | WARNING |
| 内容 | 模糊词（"很多"、"大幅"等） | WARNING |
| 内容 | 量化指标占比 | WARNING |
| 格式 | H2标题数量 | WARNING |
| 格式 | 表格使用 | INFO |

### Skill 中使用模式

在 SKILL.md 的 Step 4（输出周报）之后：

```
Step 4a: 自动校验
  1. 将生成的周报临时保存
  2. 运行 python scripts/validate.py <temp_file> --minimal
  3. 如果通过 → 进入 Step 5（用户审阅）
  4. 如果失败 → 自动修正后重新输出
```

---

## 工具 2: merge_reports.py — 多人周报合并

| 属性 | 值 |
|------|-----|
| **路径** | `scripts/merge_reports.py` |
| **语言** | Python 3.8+ |
| **用途** | 将多个团队成员的周报合并为一份团队汇总周报 |
| **触发时机** | TL/管理者说"汇总团队周报"、"合并周报"时 |

### 执行方式

```bash
# 合并多个成员周报并打印
python scripts/merge_reports.py alice.md bob.md carol.md

# 合并并保存到文件
python scripts/merge_reports.py *.md -o team_weekly.md

# 批量合并 + 指定管理者
python scripts/merge_reports.py *.md -o team_weekly.md --manager "李总"

# JSON 输出
python scripts/merge_reports.py *.md --format json

# 指定日期范围
python scripts/merge_reports.py *.md --date-range "06.11-06.15"
```

### 输入要求

- 每个文件是完整的个人周报（Markdown格式）
- 由本 Skill 生成的标准格式周报解析效果最佳
- 文件名将作为成员名（如 `alice.md` → "alice"）

### 输出

合并后的团队周报包含：
1. 团队进展汇总（按成员分组）
2. 团队风险汇总（统一表格）
3. 下周团队计划（按成员分组）
4. 需协调事项（按成员分组）

---

## 工具 3: read_file（内置）

| 属性 | 值 |
|------|-----|
| **类型** | Claude 内置能力 |
| **用途** | 读取用户上传的工作记录文件 |
| **支持格式** | TXT, CSV, Markdown (.md), JSON |

### Skill 中使用

在 SKILL.md 的 Step 1（收集信息）中：

```
If 用户提供了文件路径:
  使用 read_file 读取文件内容
  将内容作为工作记录输入
  继续 Step 2
```

---

## 工具 4: save_file（内置）

| 属性 | 值 |
|------|-----|
| **类型** | Claude 内置能力 / Write 工具 |
| **用途** | 保存生成的周报为文件 |
| **触发时机** | Step 6 — 用户确认满意后 |

### 文件命名规则

- 技术开发：`weekly-report-{name}-{YYYY-MM-DD}.md`
- 团队汇总：`team-weekly-{YYYY-MM-DD}.md`
- 中文命名：`周报-{姓名}-{YYYY-MM-DD}.md`

---

## 工具扩展规划（远期）

| 工具 | 说明 | 优先级 |
|------|------|--------|
| `get_calendar_events` | 通过 MCP 从日历提取本周会议/事件 | P3 |
| `get_task_list` | 通过 MCP 从 Jira/Linear 拉取本周任务 | P3 |
| `get_git_commits` | 通过 MCP 从 GitHub 拉取代码提交 | P3 |
| `send_email` | 通过 MCP 发送周报到指定收件人 | P4 |
| `schedule_trigger` | 每周五定时提醒写周报 | P4 |

---

## 工具错误处理

所有工具调用遵循统一的错误处理策略：

```
try:
    调用工具
except 文件未找到:
    告知用户文件路径有误，请确认
except 权限不足:
    告知用户文件无法访问
except 超时:
    重试 1 次 → 仍失败则告知用户并建议手动操作
except 未知错误:
    列出错误信息，建议用户检查环境配置
```
