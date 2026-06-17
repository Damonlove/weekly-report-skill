#!/usr/bin/env python3
"""周报完整性校验脚本

检查生成的周报是否满足结构、内容、格式方面的最低标准。
可作为 Skill 生成周报后的自动校验步骤，也可独立运行。

用法:
    python validate.py <周报文件路径>
    python validate.py <周报文件路径> --format json    # JSON 输出
    python validate.py <周报文件路径> --minimal          # 最简模式（仅ERROR）
"""

import re
import sys
import json
import argparse
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


# ─── 数据模型 ─────────────────────────────────────────────

@dataclass
class Violation:
    severity: str        # "ERROR" | "WARNING" | "INFO"
    category: str        # "structure" | "content" | "format"
    message: str
    line: Optional[int] = None

    def __str__(self):
        prefix = f"[{self.severity}][{self.category}]"
        loc = f" (line {self.line})" if self.line else ""
        return f"{prefix}{loc}: {self.message}"


@dataclass
class ValidationReport:
    file_path: str
    violations: list = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    @property
    def errors(self):
        return [v for v in self.violations if v.severity == "ERROR"]

    @property
    def warnings(self):
        return [v for v in self.violations if v.severity == "WARNING"]

    @property
    def passed(self):
        return len(self.errors) == 0

    def add(self, severity: str, category: str, message: str, line: Optional[int] = None):
        self.violations.append(Violation(severity, category, message, line))

    def summary(self) -> str:
        lines = []
        lines.append(f"\n{'='*60}")
        lines.append(f"  Validation Report: {self.file_path}")
        lines.append(f"{'='*60}")
        lines.append(f"  Result: {'PASSED' if self.passed else 'FAILED'}")
        lines.append(f"  Errors: {len(self.errors)} | Warnings: {len(self.warnings)} | Info: {len(self.violations) - len(self.errors) - len(self.warnings)}")
        lines.append(f"  Word count: {self.stats.get('word_count', 'N/A')}")
        lines.append(f"  Sections found: {self.stats.get('sections_found', [])}")
        lines.append(f"  Template detected: {self.stats.get('template_detected', 'unknown')}")
        lines.append(f"{'='*60}")

        if self.violations:
            lines.append("\nDetails:")
            for v in self.violations:
                lines.append(f"  {v}")

        lines.append("")
        return "\n".join(lines)


# ─── 校验规则 ─────────────────────────────────────────────

class WeeklyReportValidator:
    """周报校验器 — 每项检查独立，互不影响"""

    # 四个必要章节的匹配模式
    SECTION_PATTERNS = {
        "progress":   re.compile(r"#{1,3}\s*(本周工作总结|重点工作进展|Key Achievements|一[、\.])", re.IGNORECASE),
        "risks":      re.compile(r"#{1,3}\s*(遇到.*问题|问题.*风险|Issues.*Risks|二[、\.])", re.IGNORECASE),
        "next_week":  re.compile(r"#{1,3}\s*(下周.*[计工]|下.*计划|Next Week|三[、\.])", re.IGNORECASE),
        "coordinate": re.compile(r"#{1,3}\s*(需?要?.*协[调助].*|协调.*事项|Dependencies|四[、\.])", re.IGNORECASE),
    }

    # 禁止出现的敏感词
    SENSITIVE_PATTERNS = [
        re.compile(r"薪[资酬水]", re.IGNORECASE),
        re.compile(r"(裁[员撤]|layoff|fire[d]?)", re.IGNORECASE),
        re.compile(r"(晋升|promotion).*(?:决定|结果|名单)", re.IGNORECASE),
        re.compile(r"(股票|期权|股权|stock option).*(?:授予|分配|grant)", re.IGNORECASE),
    ]

    # 模糊词检测
    VAGUE_WORDS = [
        "很多", "大量", "显著", "巨大", "大幅", "极大",
        "some", "many", "a lot", "significant", "huge", "big",
        "大幅度", "极大的", "很多次",
    ]

    # 流水账关键词（说明没有提炼成果）
    WATERFALL_PATTERNS = [
        re.compile(r"参[加与].*(?:会|会议|meeting)\s*$", re.IGNORECASE),
        re.compile(r"^[#\s]*日常.*$", re.IGNORECASE),
        re.compile(r"处理了.*各种", re.IGNORECASE),
    ]

    def __init__(self, min_words: int = 100, max_words: int = 2000):
        self.min_words = min_words
        self.max_words = max_words

    def validate(self, file_path: str) -> ValidationReport:
        path = Path(file_path)
        if not path.exists():
            report = ValidationReport(file_path)
            report.add("ERROR", "structure", f"File not found: {file_path}")
            return report

        content = path.read_text(encoding="utf-8")
        lines = content.split("\n")
        report = ValidationReport(file_path)

        # ── 结构检查 ──
        self._check_structure(content, lines, report)
        # ── 内容检查 ──
        self._check_content(content, lines, report)
        # ── 格式检查 ──
        self._check_format(content, lines, report)
        # ── 统计 ──
        self._collect_stats(content, report)

        return report

    def _check_structure(self, content: str, lines: list, report: ValidationReport):
        """检查四个必要章节是否存在"""
        found_sections = {}
        for section_name, pattern in self.SECTION_PATTERNS.items():
            match = pattern.search(content)
            found_sections[section_name] = match is not None

        missing = [k for k, v in found_sections.items() if not v]
        if missing:
            report.add("ERROR", "structure",
                       f"Missing required sections: {missing}")

        if len(missing) >= 2:
            report.add("ERROR", "structure",
                       "Report is missing 2+ required sections — likely not a valid weekly report")

        report.stats["sections_found"] = [k for k, v in found_sections.items() if v]

    def _check_content(self, content: str, lines: list, report: ValidationReport):
        """内容质量检查"""
        word_count = len(re.sub(r"\s+", "", content))
        report.stats["word_count"] = word_count

        # 字数检查
        if word_count < self.min_words:
            report.add("ERROR", "content",
                       f"Content too short: {word_count} chars (minimum: {self.min_words})")
        elif word_count < 200:
            report.add("WARNING", "content",
                       f"Content is brief: {word_count} chars — consider adding more detail")
        if word_count > self.max_words:
            report.add("WARNING", "content",
                       f"Content very long: {word_count} chars — consider trimming")

        # 敏感词检查
        for pattern in self.SENSITIVE_PATTERNS:
            for i, line in enumerate(lines, 1):
                if pattern.search(line):
                    report.add("ERROR", "content",
                               f"Potential sensitive content detected: '{line.strip()[:60]}...'", line=i)

        # 模糊词检查
        for word in self.VAGUE_WORDS:
            p = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
            for i, line in enumerate(lines, 1):
                if p.search(line):
                    report.add("WARNING", "content",
                               f"Vague word '{word}' — consider using a specific number instead", line=i)

        # 流水账检测
        for pattern in self.WATERFALL_PATTERNS:
            for i, line in enumerate(lines, 1):
                if pattern.search(line.strip()):
                    report.add("INFO", "content",
                               f"Potential waterfall-log entry: '{line.strip()[:60]}'", line=i)

        # 量化指标检测 — 含数字的行数占比
        lines_with_numbers = sum(1 for l in lines if re.search(r"\d+", l))
        ratio = lines_with_numbers / max(len(lines), 1)
        report.stats["quantified_ratio"] = round(ratio, 2)
        if ratio < 0.15:
            report.add("WARNING", "content",
                       f"Low quantified ratio ({ratio:.0%}) — consider adding more metrics and numbers")

    def _check_format(self, content: str, lines: list, report: ValidationReport):
        """格式规范检查"""
        # Markdown 标题格式
        h2_count = 0
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("## ") and not stripped.startswith("### "):
                h2_count += 1
            # 检查标题是否顶格（无前导空格在标题前）
            if stripped.startswith("#") and not line.startswith("#"):
                # 找到第一列非#的行
                pass

        report.stats["h2_count"] = h2_count
        if h2_count < 2:
            report.add("WARNING", "format", "Report has fewer than 2 level-2 headings")

        # 表格格式检查
        table_lines = [l for l in lines if "|" in l]
        report.stats["table_lines"] = len(table_lines)
        if len(table_lines) == 0:
            report.add("INFO", "format", "No table found — tables recommended for structured progress reporting")

    def _collect_stats(self, content: str, report: ValidationReport):
        """收集统计信息"""
        # 检测模板类型
        if re.search(r"技术|tech|模块|项目/模块|module", content, re.IGNORECASE):
            report.stats["template_detected"] = "technical"
        elif re.search(r"管理|manage|团队产出|Team Output", content, re.IGNORECASE):
            report.stats["template_detected"] = "management"
        elif re.search(r"业务|business|需求|requirement", content, re.IGNORECASE):
            report.stats["template_detected"] = "business"
        else:
            report.stats["template_detected"] = "generic"

        # 工作项数量（表格行 — 表头）
        table_content = re.findall(r"^\|.*\|$", content, re.MULTILINE)
        report.stats["table_rows"] = max(len(table_content) - 1, 0)  # subtract header


# ─── CLI ──────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Validate a weekly report Markdown file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python validate.py weekly-report-2026-06-17.md
  python validate.py report.md --format json
  python validate.py report.md --minimal
  python validate.py report.md --min-words 150 --max-words 1500
        """
    )
    parser.add_argument("file", help="Path to the weekly report Markdown file")
    parser.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")
    parser.add_argument("--minimal", action="store_true",
                        help="Only show ERROR level violations, not warnings or info")
    parser.add_argument("--min-words", type=int, default=100,
                        help="Minimum character count (default: 100)")
    parser.add_argument("--max-words", type=int, default=2000,
                        help="Maximum character count (default: 2000)")

    args = parser.parse_args()

    validator = WeeklyReportValidator(min_words=args.min_words, max_words=args.max_words)
    report = validator.validate(args.file)

    if args.minimal:
        report.violations = [v for v in report.violations if v.severity == "ERROR"]

    if args.format == "json":
        violations_json = [
            {"severity": v.severity, "category": v.category,
             "message": v.message, "line": v.line}
            for v in report.violations
        ]
        output = {
            "file": report.file_path,
            "passed": report.passed,
            "error_count": len(report.errors),
            "warning_count": len(report.warnings),
            "stats": report.stats,
            "violations": violations_json,
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(report.summary())

    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()
