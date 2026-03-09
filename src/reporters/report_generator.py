def combine_results(steps: list, vision_results: list) -> list:
    vision_map = {r["step_id"]: r for r in vision_results}
    rows = []
    for step in steps:
        vision = vision_map.get(step.step_id, {})
        rows.append({
            "step_id": step.step_id,
            "planned": step.planned,
            "action_type": step.action_type.value,
            "log_status": step.reported_status,
            "vision_observed": vision.get("observed", False),
            "vision_confidence": vision.get("confidence", 0.0),
            "evidence": vision.get("evidence", "No evidence"),
        })
    return rows


def classify_step(log_status: str, vision_observed: bool, vision_confidence: float) -> str:
    if vision_confidence < 0.4:
        return "UNCERTAIN"
    if vision_observed and log_status == "COMPLETED_SUCCESSFULLY":
        return "OBSERVED"
    if not vision_observed and log_status == "VERIFICATION_FAILED":
        return "DEVIATION"
    if not vision_observed and log_status == "COMPLETED_SUCCESSFULLY":
        return "DEVIATION"
    if vision_observed and log_status == "VERIFICATION_FAILED":
        return "UNCERTAIN"
    return "UNCERTAIN"


def generate_markdown(rows: list) -> str:
    lines = []
    lines.append("# Hercules Video Analysis — Deviation Report\n")
    lines.append("| Step | Action | Planned | Log Status | Vision | JUnit | Score | Verdict | Evidence |")
    lines.append("|------|--------|---------|------------|--------|-------|-------|---------|----------|")

    for row in rows:
        verdict_icon = {"OBSERVED": " Observed", "DEVIATION": " Deviation", "UNCERTAIN": " Uncertain"}.get(row["verdict"], row["verdict"])
        log_icon = "Correct" if row["log_status"] == "COMPLETED_SUCCESSFULLY" else "Wrong"
        vision_icon = "Correct" if row["vision_observed"] else "Wrong"
        junit_icon = "Correct" if row["junit_score"] == 1.0 else "Wrong"
        evidence = row["evidence"].replace("|", "-")

        lines.append(
            f"| {row['step_id']} "
            f"| {row['action_type']} "
            f"| {row['planned'][:55]}... "
            f"| {log_icon} "
            f"| {vision_icon} "
            f"| {junit_icon} "
            f"| {row['final_score']:.2f} "
            f"| {verdict_icon} "
            f"| {evidence} |"
        )

    total = len(rows)
    observed = sum(1 for r in rows if r["verdict"] == "OBSERVED")
    deviations = sum(1 for r in rows if r["verdict"] == "DEVIATION")
    uncertain = total - observed - deviations

    lines.append(f"\n## Summary")
    lines.append(f"- Total steps: {total}")
    lines.append(f"- Observed: {observed}")
    lines.append(f"- Deviations: {deviations}")
    lines.append(f"- Uncertain: {uncertain}")

    return "\n".join(lines)



def save_report(report_text: str, output_path: str) -> None:
    from pathlib import Path
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report_text, encoding="utf-8")
    print(f"Report saved to: {output.resolve()}")

