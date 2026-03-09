from src.parsers.output_parser import get_junit_score


def triangulate(steps: list, vision_results: list, xml_result: dict) -> list:
    junit_score = get_junit_score(xml_result)
    vision_map = {r["step_id"]: r for r in vision_results}

    results = []
    for step in steps:
        vision = vision_map.get(step.step_id, {})
        vision_observed = vision.get("observed", False)
        vision_confidence = vision.get("confidence", 0.0)

        vision_score = vision_confidence if vision_observed else 0.0
        log_score = 1.0 if step.reported_status == "COMPLETED_SUCCESSFULLY" else 0.0

        final_score = round(vision_score * 0.5 + junit_score * 0.3 + log_score * 0.2, 2)

        if final_score >= 0.7:
            verdict = "OBSERVED"
        elif final_score >= 0.4:
            verdict = "UNCERTAIN"
        else:
            verdict = "DEVIATION"

        results.append({
            "step_id": step.step_id,
            "planned": step.planned,
            "action_type": step.action_type.value,
            "log_status": step.reported_status,
            "vision_observed": vision_observed,
            "vision_confidence": vision_confidence,
            "evidence": vision.get("evidence", "No evidence"),
            "junit_score": junit_score,
            "final_score": final_score,
            "verdict": verdict,
        })

    return results
