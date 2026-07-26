"""
PDF export functionality for YouLearn AI.
Generates professional PDFs for summaries, notes, quizzes, and flashcards.
"""

from datetime import datetime
from typing import Any
from pathlib import Path
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from utils.logger import logger
import config


def create_summary_pdf(
    video_title: str,
    summary_type: str,
    summary_text: str,
    filename: str | None = None
) -> Path | None:
    """Create a PDF from summary text."""
    try:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"summary_{timestamp}.pdf"

        filepath = config.EXPORTS_DIR / filename
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1f77b4"),
            spaceAfter=30,
            alignment=TA_CENTER,
        )

        story.append(Paragraph(f"{video_title}", title_style))
        story.append(Paragraph(f"<b>Summary Type:</b> {summary_type}", styles["Normal"]))
        story.append(Spacer(1, 0.3 * inch))

        for line in summary_text.split("\n"):
            if line.strip():
                story.append(Paragraph(line, styles["Normal"]))
            else:
                story.append(Spacer(1, 0.1 * inch))

        story.append(Spacer(1, 0.3 * inch))
        footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(f"<i>{footer_text}</i>", styles["Normal"]))

        doc.build(story)
        logger.info(f"PDF created: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"Error creating summary PDF: {e}")
        return None


def create_quiz_pdf(
    video_title: str,
    questions: list[dict[str, Any]],
    filename: str | None = None
) -> Path | None:
    """Create a PDF from quiz questions."""
    try:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"quiz_{timestamp}.pdf"

        filepath = config.EXPORTS_DIR / filename
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1f77b4"),
            spaceAfter=20,
            alignment=TA_CENTER,
        )

        story.append(Paragraph(f"{video_title} - Quiz", title_style))
        story.append(Spacer(1, 0.2 * inch))

        for i, q in enumerate(questions, 1):
            story.append(Paragraph(f"<b>Q{i}. {q.get('question', '')}</b>", styles["Normal"]))

            if q.get("type") == "MCQ":
                options = q.get("options", [])
                for opt in options:
                    story.append(Paragraph(f"   ☐ {opt}", styles["Normal"]))
            elif q.get("type") == "True/False":
                story.append(Paragraph("   ☐ True", styles["Normal"]))
                story.append(Paragraph("   ☐ False", styles["Normal"]))

            story.append(Spacer(1, 0.2 * inch))

        story.append(Spacer(1, 0.2 * inch))
        footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(f"<i>{footer_text}</i>", styles["Normal"]))

        doc.build(story)
        logger.info(f"Quiz PDF created: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"Error creating quiz PDF: {e}")
        return None


def create_flashcard_pdf(
    video_title: str,
    flashcards: list[dict[str, str]],
    filename: str | None = None
) -> Path | None:
    """Create a PDF from flashcards."""
    try:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"flashcards_{timestamp}.pdf"

        filepath = config.EXPORTS_DIR / filename
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1f77b4"),
            spaceAfter=20,
            alignment=TA_CENTER,
        )

        story.append(Paragraph(f"{video_title} - Flashcards", title_style))
        story.append(Spacer(1, 0.2 * inch))

        for i, card in enumerate(flashcards, 1):
            story.append(Paragraph(f"<b>Card {i}</b>", styles["Heading2"]))
            story.append(Paragraph(f"<b>Q:</b> {card.get('question', '')}", styles["Normal"]))
            story.append(Paragraph(f"<b>A:</b> {card.get('answer', '')}", styles["Normal"]))
            story.append(Spacer(1, 0.3 * inch))

        story.append(Spacer(1, 0.2 * inch))
        footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(f"<i>{footer_text}</i>", styles["Normal"]))

        doc.build(story)
        logger.info(f"Flashcards PDF created: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"Error creating flashcards PDF: {e}")
        return None
