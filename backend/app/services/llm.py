from typing import List, Dict, Any
import os
import json

from app.core.config import settings


SYSTEM_PROMPT = (
    "You are a course-aligned tutor. You must answer only within the context "
    "of the professor's lecture materials and the student's uploaded work. "
    "If information is missing, ask for the relevant file or section. "
    "Provide step-by-step guidance that reinforces the course path."
)


def build_context(user_id: str, lecture_dir: str, data_dir: str, reports_dir: str) -> Dict[str, Any]:
    lecture_snippets: List[str] = []
    for root, _, files in os.walk(lecture_dir):
        for f in files:
            if f.lower().endswith((".txt", ".md")):
                try:
                    with open(os.path.join(root, f), "r") as lf:
                        lecture_snippets.append(lf.read()[:4000])
                except Exception:
                    continue

    # Load latest report if exists
    user_reports_dir = os.path.join(reports_dir, user_id)
    latest_report = None
    if os.path.exists(user_reports_dir):
        # pick most recent by mtime
        reports = [os.path.join(user_reports_dir, f) for f in os.listdir(user_reports_dir) if f.endswith(".json")]
        if reports:
            latest_report = max(reports, key=os.path.getmtime)

    latest_report_content = None
    if latest_report:
        try:
            with open(latest_report, "r") as rf:
                latest_report_content = json.load(rf)
        except Exception:
            latest_report_content = None

    return {
        "system": SYSTEM_PROMPT,
        "lecture": lecture_snippets,
        "latest_report": latest_report_content,
    }


def fake_llm_answer(context: Dict[str, Any], question: str) -> str:
    # Placeholder: In production, call OpenAI with constrained prompt and context
    pieces = []
    if context.get("latest_report"):
        pieces.append("I reviewed your latest comparison report.")
    if context.get("lecture"):
        pieces.append("I'm aligning with your lecture materials.")
    preface = " ".join(pieces) or "I'll align with your course materials."
    return f"{preface} For your question, here's how to proceed: break the problem into steps, compare formulas and data against the lecture's template, and correct discrepancies noted in the report."
