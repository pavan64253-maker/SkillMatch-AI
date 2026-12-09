"""PDF and CSV export generation for matching analysis reports."""

import csv
import io
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.analysis import Analysis
from app.models.job import Job
from app.models.resume import Resume


def generate_analysis_pdf_bytes(analysis: Analysis, resume: Resume, job: Job) -> bytes:
    """Generate a structured PDF report for a single resume-to-job matching analysis."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=42, bottomMargin=42, leftMargin=44, rightMargin=44)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0f2942"),
        spaceAfter=8,
    )
    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#4c1d95"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body = styles["BodyText"]

    story = [
        Paragraph("SkillMatch AI — Resume-to-Job Analysis Report", title_style),
        Paragraph(f"<b>Analysis ID:</b> #{analysis.id} | <b>Date:</b> {analysis.created_at.strftime('%Y-%m-%d %H:%M UTC')}", body),
        Paragraph(f"<b>Job Title:</b> {job.job_title}", body),
        Paragraph(f"<b>Resume File:</b> {resume.filename} | <b>Candidate:</b> {resume.candidate_name or 'Not extracted'}", body),
        Spacer(1, 10),
        Paragraph("Matching Scores & ML Prediction", h2_style),
    ]

    score_table = Table(
        [
            ["Metric", "Value", "Interpretation"],
            ["Compatibility Score", f"{float(analysis.compatibility_score):.2f}%", analysis.model_prediction],
            ["Supervised ML Model", analysis.model_name, f"Confidence: {float(analysis.model_confidence or 0)*100:.1f}%"],
            ["Required Skill Ratio", f"{float(analysis.skill_match_score)*100:.1f}%", f"{len(analysis.matched_skills or [])} matched / {len(job.required_skills or [])} required"],
            ["TF-IDF Cosine Similarity", f"{float(analysis.tfidf_score):.4f}", "Lexical overlap (not a probability)"],
            ["Sentence-BERT Similarity", f"{float(analysis.semantic_score):.4f}", "Pretrained all-MiniLM-L6-v2 semantic cosine"],
        ],
        colWidths=[150, 110, 250],
    )
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f2942")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(score_table)

    story.append(Paragraph("Skill Breakdown", h2_style))
    story.append(Paragraph(f"<b>Matched Required Skills:</b> {', '.join(analysis.matched_skills or ['None'])}", body))
    story.append(Paragraph(f"<b>Missing Required Skills:</b> {', '.join(analysis.missing_skills or ['None'])}", body))
    story.append(Paragraph(f"<b>Additional Candidate Skills:</b> {', '.join(analysis.additional_skills or ['None'])}", body))

    exp_info = analysis.experience_analysis or {}
    if exp_info.get("summary"):
        story.append(Paragraph("Experience Comparison", h2_style))
        story.append(Paragraph(exp_info["summary"], body))

    shap_reasons = ((analysis.explanation or {}).get("shap") or {}).get("summary_reasons") or []
    if shap_reasons:
        story.append(Paragraph("Explainable AI (SHAP) Summary", h2_style))
        for reason in shap_reasons:
            story.append(Paragraph(f"• {reason}", body))

    doc.build(story)
    return buffer.getvalue()


def generate_analyses_csv(rows: List[tuple]) -> str:
    """Generate CSV content from a list of (Analysis, Resume, Job) tuples."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Analysis ID",
            "Date",
            "Job Title",
            "Resume Filename",
            "Candidate Name",
            "Compatibility Score (%)",
            "Model Prediction",
            "ML Model",
            "TF-IDF Similarity",
            "Semantic Similarity",
            "Required Skill Match Ratio",
            "Matched Skills",
            "Missing Skills",
            "Additional Skills",
            "Status",
        ]
    )
    for analysis, resume, job in rows:
        writer.writerow(
            [
                analysis.id,
                analysis.created_at.isoformat() if analysis.created_at else "",
                job.job_title,
                resume.filename,
                resume.candidate_name or "",
                float(analysis.compatibility_score),
                analysis.model_prediction,
                analysis.model_name,
                float(analysis.tfidf_score),
                float(analysis.semantic_score),
                float(analysis.skill_match_score),
                "; ".join(analysis.matched_skills or []),
                "; ".join(analysis.missing_skills or []),
                "; ".join(analysis.additional_skills or []),
                analysis.status,
            ]
        )
    return output.getvalue()
