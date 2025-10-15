from typing import Dict, Any, List
import pandas as pd


def compare_student_with_lecture(student_df: pd.DataFrame, lecture_df: pd.DataFrame) -> Dict[str, Any]:
    """Very simple comparator: column presence and basic stats.

    Returns a dict summary that can be extended to include formula validation,
    semantic comparisons, and rule-based checks.
    """
    report: Dict[str, Any] = {"checks": []}

    # Column check
    missing_cols = [c for c in lecture_df.columns if c not in student_df.columns]
    extra_cols = [c for c in student_df.columns if c not in lecture_df.columns]
    report["checks"].append({
        "type": "schema",
        "missing_columns": missing_cols,
        "extra_columns": extra_cols,
    })

    # For shared numeric columns, compare mean/std as proxy
    numeric_shared = [c for c in student_df.columns if c in lecture_df.columns]
    diffs: List[Dict[str, Any]] = []
    for c in numeric_shared:
        try:
            s_mean = pd.to_numeric(student_df[c], errors="coerce").mean()
            l_mean = pd.to_numeric(lecture_df[c], errors="coerce").mean()
            if pd.notna(s_mean) and pd.notna(l_mean):
                diffs.append({"column": c, "student_mean": float(s_mean), "lecture_mean": float(l_mean)})
        except Exception:
            continue
    report["checks"].append({"type": "basic_stats", "differences": diffs})

    return report
