def build_scan_summary(ai_score: float, plagiarism_score: float, matches: int) -> str:
    ai_label = "high" if ai_score >= 0.7 else "moderate" if ai_score >= 0.4 else "low"
    return (
        f"AI risk is {ai_label} at {int(ai_score * 100)} percent, with "
        f"{int(plagiarism_score * 100)} percent plagiarism likelihood and "
        f"{matches} highlighted source matches."
    )
