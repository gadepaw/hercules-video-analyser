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
    lines.append("| Step | Action | Planned | Log Status | Vision | Confidence | Verdict | Evidence |")
    lines.append("|------|--------|---------|------------|--------|------------|---------|----------|")

    for row in rows:
        verdict = classify_step(row["log_status"], row["vision_observed"], row["vision_confidence"])
        verdict_icon = {"OBSERVED": "✅ Observed", "DEVIATION": "❌ Deviation", "UNCERTAIN": "⚠️ Uncertain"}[verdict]
        log_icon = "✅" if row["log_status"] == "COMPLETED_SUCCESSFULLY" else "❌"
        vision_icon = "✅" if row["vision_observed"] else "❌"
        evidence = row["evidence"].replace("|", "-")

        lines.append(
            f"| {row['step_id']} "
            f"| {row['action_type']} "
            f"| {row['planned'][:60]}... "
            f"| {log_icon} {row['log_status']} "
            f"| {vision_icon} "
            f"| {row['vision_confidence']:.2f} "
            f"| {verdict_icon} "
            f"| {evidence} |"
        )

    total = len(rows)
    observed = sum(1 for r in rows if classify_step(r["log_status"], r["vision_observed"], r["vision_confidence"]) == "OBSERVED")
    deviations = sum(1 for r in rows if classify_step(r["log_status"], r["vision_observed"], r["vision_confidence"]) == "DEVIATION")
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

