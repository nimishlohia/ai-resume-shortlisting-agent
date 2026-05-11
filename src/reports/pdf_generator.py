"""PDF shortlist report generation with reportlab."""

from __future__ import annotations

from datetime import datetime
import logging
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)
OUTPUT_DIR = Path("outputs")
INCH = 72.0
RUBRIC_FIELDS = (
    ("skills_match", "Skills Match"),
    ("experience_relevance", "Experience Relevance"),
    ("education_and_certs", "Education & Certifications"),
    ("projects_portfolio", "Projects / Portfolio"),
    ("communication_quality", "Communication Quality"),
)


class PDFReportGenerator:
    """Generate ranked candidate shortlist PDF reports."""

    def generate_report(self, candidates: list[Any], output_path: str | Path) -> Path:
        """Generate a PDF report containing ranked candidates and scores."""

        if not candidates:
            raise ValueError("At least one candidate is required for the report.")

        safe_output_path = self._validate_output_path(output_path)
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

            styles = getSampleStyleSheet()
            styles["Title"].fontSize = 18
            styles["Title"].leading = 22
            styles["Heading2"].fontSize = 12
            styles["Heading2"].leading = 15
            styles.add(
                ParagraphStyle(
                    name="Muted",
                    parent=styles["Normal"],
                    textColor=colors.HexColor("#555555"),
                    fontSize=9,
                    leading=12,
                )
            )
            styles.add(
                ParagraphStyle(
                    name="Cell",
                    parent=styles["Normal"],
                    fontSize=8,
                    leading=10,
                )
            )
            styles.add(
                ParagraphStyle(
                    name="CellBold",
                    parent=styles["Cell"],
                    fontName="Helvetica-Bold",
                )
            )
            document = SimpleDocTemplate(
                str(safe_output_path),
                pagesize=letter,
                rightMargin=0.5 * INCH,
                leftMargin=0.5 * INCH,
                topMargin=0.5 * INCH,
                bottomMargin=0.5 * INCH,
            )

            elements: list[Any] = [
                Paragraph("AI Resume Shortlist Report", styles["Title"]),
                Paragraph(
                    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    styles["Muted"],
                ),
                Spacer(1, 0.10 * INCH),
                Paragraph(
                    "Ranked shortlist with 0-10 weighted scores, rubric justifications, recommendations, and HR overrides when available.",
                    styles["Normal"],
                ),
                Spacer(1, 0.18 * INCH),
                self._build_summary_table(candidates, styles),
                Spacer(1, 0.26 * INCH),
            ]

            for candidate in candidates:
                elements.extend(self._build_candidate_section(candidate, styles))

            document.build(elements)
            return safe_output_path
        except Exception as exc:
            logger.exception("Failed to generate PDF report: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to generate PDF report.") from exc

    def _build_summary_table(self, candidates: list[Any], styles: Any) -> Any:
        """Build the ranked shortlist summary table."""

        from reportlab.platypus import Table

        rows = [
            [
                self._cell("Rank", styles, bold=True),
                self._cell("Candidate", styles, bold=True),
                self._cell("Score", styles, bold=True),
                self._cell("Recommendation", styles, bold=True),
            ]
        ]
        for candidate in candidates:
            rows.append(
                [
                    self._cell(str(self._get_value(candidate, "rank", "")), styles),
                    self._cell(
                        self._get_value(candidate, "candidate_name", "Unknown Candidate"),
                        styles,
                    ),
                    self._cell(
                        f"{self._format_score(self._get_value(candidate, 'weighted_total', ''))}/10",
                        styles,
                    ),
                    self._cell(self._get_value(candidate, "recommendation", ""), styles, bold=True),
                ]
            )

        table = Table(
            rows,
            colWidths=[0.55 * INCH, 2.75 * INCH, 0.95 * INCH, 1.6 * INCH],
            repeatRows=1,
        )
        table.setStyle(self._table_style(header=True, recommendation_col=3))
        return table

    def _build_candidate_section(self, candidate: Any, styles: Any) -> list[Any]:
        """Build detailed rubric rows for one candidate."""

        from reportlab.platypus import Paragraph, Spacer, Table

        name = self._get_value(candidate, "candidate_name", "Unknown Candidate")
        rank = self._get_value(candidate, "rank", "")
        recommendation = self._get_value(candidate, "recommendation", "")
        elements: list[Any] = [
            Paragraph(f"#{rank} {name}", styles["Heading2"]),
            Paragraph(
                f"Weighted Total: {self._format_score(self._get_value(candidate, 'weighted_total', ''))}/10 | "
                f"Recommendation: {recommendation}",
                styles["Normal"],
            ),
            Spacer(1, 0.10 * INCH),
        ]

        rows = [
            [
                self._cell("Rubric Dimension", styles, bold=True),
                self._cell("Score", styles, bold=True),
                self._cell("Justification", styles, bold=True),
            ]
        ]
        for field_name, label in RUBRIC_FIELDS:
            score_block = self._get_value(candidate, field_name, {})
            rows.append(
                [
                    self._cell(label, styles),
                    self._cell(
                        f"{self._format_score(self._get_value(score_block, 'score', ''))}/10",
                        styles,
                    ),
                    self._cell(
                        self._get_value(score_block, "justification", ""),
                        styles,
                    ),
                ]
            )

        table = Table(
            rows,
            colWidths=[1.7 * INCH, 0.75 * INCH, 4.0 * INCH],
            repeatRows=1,
        )
        table.setStyle(self._table_style(header=True))
        elements.extend([table])

        override_reason = self._get_value(candidate, "override_reason", "")
        updated_score = self._get_value(candidate, "updated_score", "")
        if override_reason or updated_score != "":
            elements.extend(
                [
                    Spacer(1, 0.12 * INCH),
                    Paragraph(
                        f"Override Updated Score: {self._format_score(updated_score)}/10",
                        styles["CellBold"],
                    ),
                    Paragraph(
                        f"Override Reason: {override_reason}",
                        styles["Cell"],
                    ),
                ]
            )

        elements.append(Spacer(1, 0.3 * INCH))
        return elements

    @staticmethod
    def _cell(text: Any, styles: Any, bold: bool = False) -> Any:
        """Create a wrapped paragraph for table cells."""

        from html import escape
        from reportlab.platypus import Paragraph

        style = styles["CellBold"] if bold else styles["Cell"]
        return Paragraph(escape(str(text)), style)

    @staticmethod
    def _table_style(header: bool = False, recommendation_col: int | None = None) -> Any:
        """Return clean table styling for the PDF report."""

        from reportlab.lib import colors
        from reportlab.platypus import TableStyle

        style = [
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8B8B8")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F7F7")]),
        ]
        if header:
            style.extend(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ]
            )
        if recommendation_col is not None:
            style.extend(
                [
                    ("TEXTCOLOR", (recommendation_col, 1), (recommendation_col, -1), colors.HexColor("#1F5E2E")),
                    ("FONTNAME", (recommendation_col, 1), (recommendation_col, -1), "Helvetica-Bold"),
                ]
            )
        return TableStyle(style)

    @staticmethod
    def _get_value(source: Any, key: str, default: Any = "") -> Any:
        """Read values from dictionaries, Pydantic models, or simple objects."""

        if isinstance(source, dict):
            return source.get(key, default)
        return getattr(source, key, default)

    @staticmethod
    def _format_score(value: Any) -> str:
        """Format score values consistently on the 0-10 scale."""

        if value == "":
            return ""
        try:
            return f"{float(value):.1f}".rstrip("0").rstrip(".")
        except (TypeError, ValueError):
            return str(value)

    @staticmethod
    def _validate_output_path(output_path: str | Path) -> Path:
        """Ensure the PDF report is written safely inside outputs/."""

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        path = Path(output_path)
        if path.suffix.lower() != ".pdf":
            raise ValueError("Output path must end with .pdf.")
        if not path.is_absolute():
            path = OUTPUT_DIR / path.name

        resolved_output_dir = OUTPUT_DIR.resolve()
        resolved_path = path.resolve()
        if resolved_output_dir not in resolved_path.parents:
            raise ValueError("PDF reports must be saved inside the outputs directory.")
        return resolved_path
