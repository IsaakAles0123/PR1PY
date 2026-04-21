#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer


def register_fonts() -> tuple[str, str]:
    regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", regular))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", bold))
    return "DejaVuSans", "DejaVuSans-Bold"


def parse_markdown(md_text: str) -> list[tuple[str, str]]:
    parsed: list[tuple[str, str]] = []
    for raw_line in md_text.splitlines():
        line = raw_line.strip()
        if not line:
            parsed.append(("spacer", ""))
            continue
        if line.startswith("# "):
            parsed.append(("h1", line[2:].strip()))
        elif line.startswith("## "):
            parsed.append(("h2", line[3:].strip()))
        elif line.startswith("### "):
            parsed.append(("h3", line[4:].strip()))
        elif line.startswith("- "):
            parsed.append(("li", line[2:].strip()))
        else:
            parsed.append(("p", line))
    return parsed


def create_styles(font: str, font_bold: str) -> dict[str, ParagraphStyle]:
    sample = getSampleStyleSheet()
    styles = {
        "h1": ParagraphStyle(
            "ResumeH1",
            parent=sample["Heading1"],
            fontName=font_bold,
            fontSize=18,
            leading=22,
            textColor=colors.black,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "ResumeH2",
            parent=sample["Heading2"],
            fontName=font_bold,
            fontSize=13,
            leading=16,
            textColor=colors.black,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "h3": ParagraphStyle(
            "ResumeH3",
            parent=sample["Heading3"],
            fontName=font_bold,
            fontSize=11,
            leading=14,
            textColor=colors.black,
            spaceBefore=6,
            spaceAfter=2,
        ),
        "p": ParagraphStyle(
            "ResumeBody",
            parent=sample["BodyText"],
            fontName=font,
            fontSize=10.5,
            leading=14,
            textColor=colors.black,
            spaceAfter=3,
        ),
        "li": ParagraphStyle(
            "ResumeListItem",
            parent=sample["BodyText"],
            fontName=font,
            fontSize=10.5,
            leading=14,
            textColor=colors.black,
            leftIndent=4,
        ),
    }
    return styles


def md_inline_to_html(text: str) -> str:
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("—", "&#8212;")
    )
    escaped = escaped.replace("**", "<b>", 1).replace("**", "</b>", 1) if "**" in escaped else escaped
    while "**" in escaped:
        escaped = escaped.replace("**", "<b>", 1).replace("**", "</b>", 1)
    return escaped


def build_pdf(input_md: Path, output_pdf: Path) -> None:
    font, font_bold = register_fonts()
    styles = create_styles(font, font_bold)
    parsed = parse_markdown(input_md.read_text(encoding="utf-8"))

    doc = SimpleDocTemplate(
        str(output_pdf),
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=16 * mm,
        title="Резюме",
        author="Алескеров Исаак Вагифович",
    )

    story = []
    list_buffer: list[ListItem] = []

    def flush_list() -> None:
        nonlocal list_buffer
        if list_buffer:
            story.append(
                ListFlowable(
                    list_buffer,
                    bulletType="bullet",
                    start="circle",
                    leftIndent=10,
                    bulletFontName=font,
                    bulletFontSize=8,
                )
            )
            story.append(Spacer(1, 2))
            list_buffer = []

    for kind, text in parsed:
        if kind == "spacer":
            flush_list()
            story.append(Spacer(1, 4))
            continue

        if kind == "li":
            list_buffer.append(ListItem(Paragraph(md_inline_to_html(text), styles["li"])))
            continue

        flush_list()
        story.append(Paragraph(md_inline_to_html(text), styles.get(kind, styles["p"])))

    flush_list()
    doc.build(story)


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python3 build_resume_pdf.py <input.md> <output.pdf>")
        return 1

    input_md = Path(sys.argv[1]).resolve()
    output_pdf = Path(sys.argv[2]).resolve()

    if not input_md.exists():
        print(f"Input file does not exist: {input_md}")
        return 1

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    build_pdf(input_md, output_pdf)
    print(f"PDF created: {output_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
