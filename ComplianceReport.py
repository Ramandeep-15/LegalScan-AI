from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER


class ComplianceReport:

    def __init__(self, output_path="compliance_report.pdf"):
        self.output_path = output_path
        self.styles = getSampleStyleSheet()

    def generate(self, result):
        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            rightMargin=35,
            leftMargin=35,
            topMargin=35,
            bottomMargin=35
        )

        elements = []

        title = self.styles["Title"]
        title.alignment = TA_CENTER

        elements.append(
            Paragraph("LegalScan AI - Compliance Report", title)
        )
        elements.append(Spacer(1, 12))

        verdict = result.get("verdict", "UNKNOWN")

        elements.append(
            Paragraph(
                f"<b>Overall Result:</b> {verdict}",
                self.styles["Heading2"]
            )
        )
        elements.append(Spacer(1, 12))

        metadata = result.get("metadata", {})

        summary = [
            ["Category", str(metadata.get("commodity_category", "N/A"))],
            ["Imported", str(metadata.get("is_imported", "N/A"))],
            ["Perishable", str(metadata.get("is_perishable", "N/A"))]
        ]

        summary_table = Table(summary, colWidths=[150, 350])

        summary_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ]))

        elements.append(summary_table)
        elements.append(Spacer(1, 18))

        elements.append(
            Paragraph("Declaration Checks", self.styles["Heading2"])
        )
        elements.append(Spacer(1, 8))

        field_data = [
            ["Declaration", "Rule", "Status"]
        ]

        for field in result.get("field_results", []):
            field_data.append([
                field.get("label", "N/A"),
                field.get("rule_ref", "N/A"),
                field.get("status", "N/A")
            ])

        field_table = Table(
            field_data,
            colWidths=[280, 100, 120],
            repeatRows=1
        )

        field_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTSIZE", (0, 0), (-1, -1), 8)
        ]))

        elements.append(field_table)
        elements.append(Spacer(1, 18))

        elements.append(
            Paragraph("Violations", self.styles["Heading2"])
        )
        elements.append(Spacer(1, 6))

        violations = result.get("violations", [])

        if violations:
            for violation in violations:
                elements.append(
                    Paragraph(
                        f"<b>{violation.get('label', 'Violation')}</b> "
                        f"({violation.get('rule_ref', 'N/A')})<br/>"
                        f"{violation.get('reason', '')}",
                        self.styles["BodyText"]
                    )
                )
                elements.append(Spacer(1, 6))
        else:
            elements.append(
                Paragraph(
                    "No violations detected.",
                    self.styles["BodyText"]
                )
            )

        elements.append(Spacer(1, 14))

        elements.append(
            Paragraph("Review Required", self.styles["Heading2"])
        )
        elements.append(Spacer(1, 6))

        review_items = []

        for warning in result.get("warnings", []):
            review_items.append(
                warning.get(
                    "reason",
                    warning.get("component", "Visual review required")
                )
            )

        if review_items:
            for item in review_items:
                elements.append(
                    Paragraph(
                        f"• {item}",
                        self.styles["BodyText"]
                    )
                )
                elements.append(Spacer(1, 4))
        else:
            elements.append(
                Paragraph(
                    "No review items.",
                    self.styles["BodyText"]
                )
            )

        elements.append(Spacer(1, 14))

        elements.append(
            Paragraph("Detected Evidence", self.styles["Heading2"])
        )
        elements.append(Spacer(1, 6))

        evidence = []

        for field in result.get("field_results", []):
            matched_text = field.get("matched_text")

            if matched_text and field.get("status") == "PASS":
                evidence.append(
                    f"{field.get('label')}: {matched_text}"
                )

        if evidence:
            for item in evidence:
                elements.append(
                    Paragraph(
                        f"• {item}",
                        self.styles["BodyText"]
                    )
                )
        else:
            elements.append(
                Paragraph(
                    "No detected evidence available.",
                    self.styles["BodyText"]
                )
            )

        elements.append(Spacer(1, 18))

        elements.append(
            Paragraph(
                "AI-assisted screening output. Final statutory determination "
                "remains subject to officer review.",
                self.styles["BodyText"]
            )
        )

        doc.build(elements)

        return self.output_path