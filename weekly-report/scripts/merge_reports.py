#!/usr/bin/env python3
"""团队成员周报合并脚本

将多个团队成员的周报合并为一份团队汇总周报。
适用于 TL/管理者需要向上汇报的场景。

用法:
    python merge_reports.py alice.md bob.md carol.md                    # 合并并打印
    python merge_reports.py alice.md bob.md -o team_weekly.md           # 保存到文件
    python merge_reports.py *.md -o team_weekly.md --manager "李总"     # 批量合并
    python merge_reports.py alice.md bob.md --format json               # JSON输出

输入要求:
    - 每个文件是一份完整的个人周报（Markdown格式）
    - 文件名建议使用成员姓名（如 alice.md, bob.md）
"""

import re
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional


# ─── 数据模型 ─────────────────────────────────────────────

@dataclass
class MemberReport:
    name: str
    file_path: str
    content: str
    sections: dict = field(default_factory=dict)


@dataclass
class MergedReport:
    members: list
    manager: str = ""
    date_range: str = ""
    sections: dict = field(default_factory=dict)


# ─── 解析逻辑 ─────────────────────────────────────────────

SECTION_KEYWORDS = {
    "progress":    ["重点工作进展", "一、", "Key Achievements", "工作进展"],
    "risks":       ["遇到的问题与风险", "二、", "Issues", "问题与风险"],
    "next_week":   ["下周工作计划", "三、", "Next Week", "下周计划"],
    "coordinate":  ["需要协调的事项", "四、", "Dependencies", "协调事项"],
}


def extract_member_name(file_path: str) -> str:
    """从文件路径提取成员名"""
    stem = Path(file_path).stem
    # 去掉常见的后缀
    stem = re.sub(r"[-_]?(weekly|report|周报|weekly[-_]report)$", "", stem, flags=re.IGNORECASE)
    # 去掉日期后缀
    stem = re.sub(r"[-_]?\d{4}[-_]\d{2}[-_]\d{2}$", "", stem)
    return stem.strip("-_") or Path(file_path).stem


def parse_sections(content: str) -> dict:
    """解析周报的各个章节内容"""
    sections = {}
    lines = content.split("\n")
    current_section = "header"
    section_content = []

    for line in lines:
        stripped = line.strip()
        # 检测是否进入新章节
        matched = None
        for sec_name, keywords in SECTION_KEYWORDS.items():
            for kw in keywords:
                if kw in stripped and (stripped.startswith("#") or stripped.startswith("###")):
                    matched = sec_name
                    break
            if matched:
                break

        if matched and matched != current_section:
            if current_section:
                sections[current_section] = "\n".join(section_content)
            current_section = matched
            section_content = [line]
        else:
            section_content.append(line)

    if current_section:
        sections[current_section] = "\n".join(section_content)

    return sections


def extract_table_rows(section_content: str) -> list:
    """从 Markdown 表格中提取数据行"""
    rows = []
    lines = section_content.split("\n")
    header_found = False
    separator_found = False

    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]

        if not header_found:
            header_found = True
            continue
        if not separator_found and all(re.match(r"^[-: ]+$", c) for c in cells):
            separator_found = True
            continue

        if header_found and separator_found:
            rows.append(cells)

    return rows


def extract_list_items(section_content: str) -> list:
    """从 Markdown 列表中提取条目"""
    items = []
    for line in section_content.split("\n"):
        stripped = line.strip()
        if re.match(r"^[-*]\s", stripped):
            items.append(re.sub(r"^[-*]\s+", "", stripped))
        elif re.match(r"^\d+[\.\)]\s", stripped):
            items.append(re.sub(r"^\d+[\.\)]\s+", "", stripped))
    return items


# ─── 合并逻辑 ─────────────────────────────────────────────

def merge_reports(member_reports: list, manager: str = "") -> MergedReport:
    """合并多个成员周报"""
    merged = MergedReport(
        members=[r.name for r in member_reports],
        manager=manager,
    )

    # 收集所有进展
    all_progress = []
    all_risks = []
    all_next_week = []
    all_coordinate = []

    for report in member_reports:
        sections = parse_sections(report.content)

        # 提取进展
        prog = sections.get("progress", "")
        table_rows = extract_table_rows(prog)
        if table_rows:
            for row in table_rows:
                all_progress.append({"member": report.name, "row": row})
        else:
            items = extract_list_items(prog)
            for item in items:
                if len(item) > 5:
                    all_progress.append({"member": report.name, "row": [item]})

        # 提取风险
        risks = sections.get("risks", "")
        risk_rows = extract_table_rows(risks)
        if risk_rows:
            for row in risk_rows:
                all_risks.append({"member": report.name, "row": row})

        # 提取下周计划
        nw = sections.get("next_week", "")
        items = extract_list_items(nw)
        for item in items:
            if len(item) > 3:
                all_next_week.append({"member": report.name, "item": item})

        # 提取协调事项
        coord = sections.get("coordinate", "")
        items = extract_list_items(coord)
        for item in items:
            if len(item) > 3:
                all_coordinate.append({"member": report.name, "item": item})

    merged.sections = {
        "progress": all_progress,
        "risks": all_risks,
        "next_week": all_next_week,
        "coordinate": all_coordinate,
    }

    return merged


def generate_markdown(merged: MergedReport, date_range: str = "") -> str:
    """生成合并后的团队周报 Markdown"""
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    friday = monday + timedelta(days=4)
    if not date_range:
        date_range = f"{monday.strftime('%m.%d')}-{friday.strftime('%m.%d')}"

    lines = []
    lines.append(f"# 团队周报汇总 — {date_range}")
    lines.append("")
    lines.append(f"**团队成员：** {', '.join(merged.members)}（共 {len(merged.members)} 人）")
    if merged.manager:
        lines.append(f"**汇总人：** {merged.manager}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # ── 团队进展汇总 ──
    lines.append("## 一、团队进展汇总")
    lines.append("")
    if merged.sections["progress"]:
        # 按成员分组输出
        current_member = None
        for item in merged.sections["progress"]:
            if item["member"] != current_member:
                current_member = item["member"]
                lines.append(f"### {current_member}")
                lines.append("")
            row = item["row"]
            if len(row) >= 2:
                lines.append(f"- **{row[0]}** — {row[1] if len(row) > 1 else ''}{' → ' + row[2] if len(row) > 2 else ''}")
            else:
                lines.append(f"- {row[0]}")
        lines.append("")
    else:
        lines.append("（本周无进展记录）")
        lines.append("")

    # ── 团队风险汇总 ──
    lines.append("## 二、团队风险汇总")
    lines.append("")
    if merged.sections["risks"]:
        lines.append("| 负责人 | 问题 | 影响 | 应对 |")
        lines.append("|--------|------|------|------|")
        for item in merged.sections["risks"]:
            row = item["row"]
            member = item["member"]
            lines.append(f"| {member} | {row[0] if len(row) > 0 else '-'} | {row[1] if len(row) > 1 else '-'} | {row[2] if len(row) > 2 else '-'} |")
        lines.append("")
    else:
        lines.append("✅ 本周团队无重大风险报告。")
        lines.append("")

    # ── 下周重点 ──
    lines.append("## 三、下周团队工作计划")
    lines.append("")
    if merged.sections["next_week"]:
        current_member = None
        for item in merged.sections["next_week"]:
            if item["member"] != current_member:
                current_member = item["member"]
                lines.append(f"### {current_member}")
                lines.append("")
            lines.append(f"- {item['item']}")
        lines.append("")
    else:
        lines.append("（待各成员更新）")
        lines.append("")

    # ── 协调事项 ──
    lines.append("## 四、需协调事项")
    lines.append("")
    if merged.sections["coordinate"]:
        current_member = None
        for item in merged.sections["coordinate"]:
            if item["member"] != current_member:
                current_member = item["member"]
                lines.append(f"### {current_member}")
                lines.append("")
            lines.append(f"- {item['item']}")
        lines.append("")
    else:
        lines.append("本周无跨部门协调需求。")
        lines.append("")

    lines.append("---")
    lines.append(f"*报告由 weekly-report skill 自动生成于 {today.strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")

    return "\n".join(lines)


def generate_json(merged: MergedReport, date_range: str = "") -> str:
    """生成 JSON 格式的合并结果"""
    output = {
        "members": merged.members,
        "manager": merged.manager,
        "date_range": date_range,
        "progress_count": len(merged.sections["progress"]),
        "risk_count": len(merged.sections["risks"]),
        "next_week_count": len(merged.sections["next_week"]),
        "coordinate_count": len(merged.sections["coordinate"]),
        "sections": merged.sections,
    }
    return json.dumps(output, ensure_ascii=False, indent=2)


# ─── CLI ──────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Merge multiple weekly reports into a team summary",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python merge_reports.py alice.md bob.md carol.md
  python merge_reports.py *.md -o team_weekly.md
  python merge_reports.py alice.md bob.md --manager "李总" -o team.md
  python merge_reports.py *.md --format json
        """
    )
    parser.add_argument("files", nargs="+", help="Member weekly report files (Markdown)")
    parser.add_argument("-o", "--output", help="Output file path (prints to stdout if not specified)")
    parser.add_argument("--manager", default="", help="Manager name for the report header")
    parser.add_argument("--date-range", default="", help="Date range string (e.g., '06.11-06.15')")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown",
                        help="Output format (default: markdown)")

    args = parser.parse_args()

    # 读取所有文件
    member_reports = []
    errors = []
    for file_path in args.files:
        path = Path(file_path)
        if not path.exists():
            errors.append(f"File not found: {file_path}")
            continue
        content = path.read_text(encoding="utf-8")
        if len(content.strip()) < 50:
            errors.append(f"File too short (likely empty or invalid): {file_path}")
            continue
        name = extract_member_name(file_path)
        member_reports.append(MemberReport(name=name, file_path=file_path, content=content))

    if errors:
        print("Errors reading files:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        if not member_reports:
            print("No valid reports to merge.", file=sys.stderr)
            sys.exit(1)

    # 合并
    merged = merge_reports(member_reports, manager=args.manager)

    # 输出
    if args.format == "json":
        output = generate_json(merged, args.date_range)
    else:
        output = generate_markdown(merged, args.date_range)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Team report saved to: {args.output}")
        print(f"   Members: {len(member_reports)} | Items: {len(merged.sections['progress'])}")
    else:
        print(output)


if __name__ == "__main__":
    main()
