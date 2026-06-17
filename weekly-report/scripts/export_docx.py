#!/usr/bin/env python3
"""Markdown 周报 → .docx 转换脚本

解析周报 Markdown 文件，生成格式化的 .docx 文档。
保留：标题层级、表格、中文字体、页眉页脚。
列表转为手动编号文本（避免 numbering.xml schema 兼容问题）。

用法:
    python export_docx.py report.md                          # 生成 report.docx
    python export_docx.py report.md -o weekly.docx           # 指定输出路径
    python export_docx.py report.md --print-js               # 仅打印 JS 脚本（调试）
"""

import re
import sys
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass


# ─── Markdown 解析 ───────────────────────────────────────

@dataclass
class TableRow:
    cells: list

@dataclass
class ListItem:
    text: str
    indent_level: int = 0
    is_ordered: bool = False
    order_index: int = 0


def parse_report(content: str) -> dict:
    """解析 Markdown 周报，返回结构化数据"""
    lines = content.split("\n")
    result = {"title": "", "sections": []}

    current_section = None
    current_table_rows = []
    in_table = False
    in_frontmatter = False

    for i, raw_line in enumerate(lines):
        line = raw_line.rstrip()

        if line == "---" and i == 0:
            in_frontmatter = True
            continue
        if in_frontmatter:
            if line == "---":
                in_frontmatter = False
            continue
        # 跳过分割线（不在 frontmatter 中）
        if re.match(r"^[-]{3,}$", line):
            continue
        # 跳过程序块
        if line.startswith("```"):
            continue

        md_rule_match = re.match(r"^[-]{3,}$", line)
        if md_rule_match:
            continue

        h_match = re.match(r"^(#{1,3})\s+(.+)", line)
        if h_match:
            if current_section is not None and current_table_rows:
                _flush_table(current_section, current_table_rows)
                current_table_rows = []

            level = len(h_match.group(1))
            title = h_match.group(2).strip()
            if level == 1:
                result["title"] = title
            else:
                current_section = {"type": f"h{level}", "title": title, "items": []}
                result["sections"].append(current_section)
            in_table = False
            continue

        if "|" in line:
            stripped = line.strip()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^[-: ]+$", c) for c in cells if c):
                continue
            if not in_table:
                in_table = True
                current_table_rows = []
            current_table_rows.append(TableRow(cells=cells))
            continue
        else:
            if in_table and current_table_rows:
                if current_section is not None:
                    _flush_table(current_section, current_table_rows)
                current_table_rows = []
            in_table = False

        list_match = re.match(r"^(\s*)[-*]\s+(.+)", line)
        ordered_match = re.match(r"^(\s*)(\d+)[\.\)]\s+(.+)", line)
        if list_match or ordered_match:
            if current_section is not None:
                if list_match:
                    indent = len(list_match.group(1))
                    text = list_match.group(2).strip()
                    current_section["items"].append(
                        ListItem(text=text, indent_level=indent // 2))
                elif ordered_match:
                    indent = len(ordered_match.group(1))
                    text = ordered_match.group(3).strip()
                    current_section["items"].append(
                        ListItem(text=text, indent_level=indent // 2,
                                 is_ordered=True,
                                 order_index=int(ordered_match.group(2))))
            continue

        stripped = line.strip()
        # 跳过引用行
        if stripped.startswith("> "):
            continue
        if stripped and current_section is not None and not (
            stripped.startswith("#") or stripped.startswith("|")
            or re.match(r"^[-*]\s", stripped) or re.match(r"^\d+[\.\)]", stripped)
        ):
            current_section["items"].append(stripped)

    if current_section is not None and current_table_rows:
        _flush_table(current_section, current_table_rows)

    return result


def _flush_table(section: dict, rows: list):
    if not rows:
        return
    headers = rows[0].cells
    data_rows = [r.cells for r in rows[1:]]
    section["items"].append({"type": "table", "headers": headers, "rows": data_rows})


# ─── JS 生成 ──────────────────────────────────────────────

def _esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")

def _q(s):
    return f"'{s}'"


def generate_js(parsed: dict) -> str:
    sections = parsed.get("sections", [])
    title = parsed.get("title", "Weekly Report")
    TABLE_WIDTH = 9026
    today_str = datetime.now().strftime('%Y-%m-%d')
    indent = "      "

    L = []           # line accumulator
    A = L.append      # shortcut

    A("// Auto-generated by export_docx.py")
    A("const fs = require('fs');")
    A("const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,")
    A("  Header, Footer, AlignmentType, HeadingLevel, BorderStyle,")
    A("  WidthType, ShadingType, PageNumber } = require('docx');")
    A("")
    A("const border = { style: BorderStyle.SINGLE, size: 1, color: 'B0C4DE' };")
    A("const borders = { top: border, bottom: border, left: border, right: border };")
    A("const cellMargins = { top: 80, bottom: 80, left: 120, right: 120 };")
    A("const headerShading = { fill: '2E75B6', type: ShadingType.CLEAR };")
    A("const altShading = { fill: 'F2F7FB', type: ShadingType.CLEAR };")
    A("")
    A("function makeTable(headers, rows, colWidths) {")
    A("  const hRow = new TableRow({ children: headers.map((h, i) => new TableCell({")
    A("    borders, cellMargins, shading: headerShading, width: { size: colWidths[i], type: WidthType.DXA },")
    A("    children: [new Paragraph({ children: [new TextRun({ text: h, bold: true, font: 'Microsoft YaHei', size: 20, color: 'FFFFFF' })] })]")
    A("  }))});")
    A("  const dRows = rows.map((row, ri) => new TableRow({ children: row.map((cell, ci) => new TableCell({")
    A("    borders, cellMargins, shading: ri % 2 === 1 ? altShading : undefined,")
    A("    width: { size: colWidths[ci], type: WidthType.DXA },")
    A("    children: [new Paragraph({ children: [new TextRun({ text: cell, font: 'Microsoft YaHei', size: 20 })] })]")
    A("  }))}));")
    A("  const totalWidth = colWidths.reduce((a, b) => a + b, 0);")
    A("  return new Table({")
    A("    width: { size: totalWidth, type: WidthType.DXA },")
    A("    columnWidths: colWidths,")
    A("    rows: [hRow, ...dRows],")
    A("  });")
    A("}")
    A("")

    A("const doc = new Document({")
    A("  styles: {")
    A("    default: { document: { run: { font: 'Microsoft YaHei', size: 22 } } },")
    A("    paragraphStyles: [")
    A("      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,")
    A("        run: { size: 36, bold: true, font: 'Microsoft YaHei', color: '2E75B6' },")
    A("        paragraph: { spacing: { before: 360, after: 240 }, outlineLevel: 0 } },")
    A("      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,")
    A("        run: { size: 28, bold: true, font: 'Microsoft YaHei', color: '1A5C8A' },")
    A("        paragraph: { spacing: { before: 240, after: 180 }, outlineLevel: 1 } },")
    A("      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,")
    A("        run: { size: 24, bold: true, font: 'Microsoft YaHei' },")
    A("        paragraph: { spacing: { before: 180, after: 120 }, outlineLevel: 2 } },")
    A("    ],")
    A("  },")
    A("  sections: [{")
    A("    properties: {")
    A("      page: {")
    A("        size: { width: 11906, height: 16838 },")
    A("        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },")
    A("      },")
    A("    },")
    A("    headers: {")
    A("      default: new Header({ children: [new Paragraph({")
    A("        alignment: AlignmentType.RIGHT,")
    A(f"        children: [new TextRun({{ text: {_q(_esc(title))}, font: 'Microsoft YaHei', size: 18, color: '888888' }})],")
    A("      })] }),")
    A("    },")
    A("    footers: {")
    A("      default: new Footer({ children: [new Paragraph({")
    A("        alignment: AlignmentType.CENTER,")
    A("        children: [new TextRun({ text: 'Page ', font: 'Microsoft YaHei', size: 18, color: '888888' }),")
    A("                   new TextRun({ children: [PageNumber.CURRENT], font: 'Microsoft YaHei', size: 18, color: '888888' })],")
    A("      })] }),")
    A("    },")
    A("    children: [")
    A("")

    # Title
    A(f"{indent}new Paragraph({{ heading: HeadingLevel.HEADING_1, children: [new TextRun({_q(_esc(title))})] }}),")
    A(f"{indent}new Paragraph({{ spacing: {{ after: 200 }}, children: [new TextRun({{ text: 'Generated: {today_str}', font: 'Microsoft YaHei', size: 18, color: '888888' }})] }}),")
    A("")

    for section in sections:
        sec_title = section.get("title", "")
        sec_type = section.get("type", "h2")
        heading_map = {"h2": "HeadingLevel.HEADING_2", "h3": "HeadingLevel.HEADING_3"}
        hl = heading_map.get(sec_type, "HeadingLevel.HEADING_2")

        A(f"{indent}new Paragraph({{ heading: {hl}, children: [new TextRun({_q(_esc(sec_title))})] }}),")

        for item in section.get("items", []):
            if isinstance(item, dict) and item.get("type") == "table":
                headers = item["headers"]
                rows = item["rows"]
                ncols = len(headers)
                if ncols == 0:
                    continue
                cw = TABLE_WIDTH // ncols
                col_widths = [str(cw)] * ncols
                h_cells = ", ".join(_q(_esc(h)) for h in headers)

                A(f"{indent}// Table: {_esc(sec_title)[:40]}")
                A(f"{indent}makeTable(")
                A(f"{indent}  [{h_cells}],")
                A(f"{indent}  [")
                for row in rows:
                    padded = list(row) + [""] * max(0, ncols - len(row))
                    r_cells = ", ".join(_q(_esc(c)[:200]) for c in padded[:ncols])
                    A(f"{indent}    [{r_cells}],")
                A(f"{indent}  ],")
                A(f"{indent}  [{', '.join(col_widths)}]")
                A(f"{indent}),")
                A("")

            elif isinstance(item, ListItem):
                # 手动编号文本 — 避免 numbering.xml schema 兼容问题
                if item.is_ordered:
                    prefix = f"{item.order_index}. "
                else:
                    prefix = "• "
                text = _esc(item.text)
                A(f"{indent}new Paragraph({{ spacing: {{ after: 60 }},")
                A(f"{indent}  children: [new TextRun({{ text: '{prefix}{text}', font: 'Microsoft YaHei' }})] }}),")

            elif isinstance(item, str):
                clean = item.strip()
                if not clean or clean in (">", "---", "***"):
                    continue
                bold_match = re.match(r"^\*\*(.+)\*\*$", clean)
                if bold_match:
                    A(f"{indent}new Paragraph({{ spacing: {{ after: 120 }},")
                    A(f"{indent}  children: [new TextRun({{ text: {_q(_esc(bold_match.group(1)))}, bold: true, font: 'Microsoft YaHei' }})] }}),")
                else:
                    A(f"{indent}new Paragraph({{ spacing: {{ after: 80 }},")
                    A(f"{indent}  children: [new TextRun({{ text: {_q(_esc(clean))}, font: 'Microsoft YaHei' }})] }}),")

        A(f"{indent}new Paragraph({{ spacing: {{ after: 120 }}, children: [] }}),")

    A("    ],")
    A("  }],")
    A("});")
    A("")
    A("Packer.toBuffer(doc).then(buffer => fs.writeFileSync(process.argv[2] || 'weekly_report.docx', buffer));")
    A("console.log('DOCX generated successfully.');")

    return "\n".join(L)


# ─── 主流程 ───────────────────────────────────────────────

def get_npm_root():
    try:
        r = subprocess.run("npm root -g", capture_output=True, text=True, shell=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def export_docx(md_path: str, output_path: str, print_js: bool = False) -> bool:
    md_file = Path(md_path)
    if not md_file.exists():
        print(f"[ERROR] File not found: {md_path}", file=sys.stderr)
        return False

    content = md_file.read_text(encoding="utf-8")
    parsed = parse_report(content)
    js_code = generate_js(parsed)

    if print_js:
        sys.stdout.buffer.write(js_code.encode("utf-8"))
        sys.stdout.flush()
        return True

    npm_root = get_npm_root()

    with tempfile.TemporaryDirectory() as tmpdir:
        js_path = Path(tmpdir) / "build.js"
        js_path.write_text(js_code, encoding="utf-8")
        out_abs = str(Path(output_path).absolute())

        result = subprocess.run(
            f'node "{js_path}" "{out_abs}"',
            capture_output=True, text=True, shell=True, timeout=30,
            env={**__import__("os").environ, "NODE_PATH": npm_root},
            encoding="utf-8", errors="replace",
        )

        if result.returncode != 0:
            print(f"[ERROR] docx-js build failed:", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            if "Cannot find module 'docx'" in result.stderr:
                print("\n[FIX] Install docx-js globally:", file=sys.stderr)
                print("  npm install -g docx", file=sys.stderr)
            return False

        print(result.stdout.strip())

    out = Path(output_path)
    if out.exists():
        print(f"  [OK] {output_path} ({out.stat().st_size:,} bytes)")
        return True
    return False


# ─── CLI ──────────────────────────────────────────────────

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Convert Markdown weekly report to .docx")
    parser.add_argument("input", help="Input Markdown file")
    parser.add_argument("-o", "--output", help="Output .docx path (default: <input>.docx)")
    parser.add_argument("--print-js", action="store_true", help="Print generated JS instead of building")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = args.output or str(input_path.with_suffix(".docx"))

    ok = export_docx(args.input, output_path, print_js=args.print_js)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
