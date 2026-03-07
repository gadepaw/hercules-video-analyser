import json
from pathlib import Path
from src.models.schemas import PlannedStep, ActionType, StepStatus


def load_log_file(path: str) -> dict: 
    log_path = Path(path)

    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {path}")

    with open(log_path, "r", encoding="utf-8") as f:
        data = json.load(f) #Parses the json file. 

    if "planner_agent" not in data:
        raise ValueError("Expected 'planner_agent' key not found in log file")

    return data


def extract_steps(data: dict) -> list[dict]:
    messages = data["planner_agent"] 
    steps = []
    step_id = 1

    for i, message in enumerate(messages):
        if message.get("role") != "assistant":
            continue

        content = message.get("content", {})
        if not isinstance(content, dict):
            continue

        next_step_summary = content.get("next_step_summary", "").strip()
        is_assert = content.get("is_assert", False)
        terminate = content.get("terminate", "no")

        reported_text = None
        is_passed = content.get("is_passed", False)
        reported_status = "COMPLETED_SUCCESSFULLY" if is_passed else "VERIFICATION_FAILED" if is_assert else "UNKNOWN"


        if i + 1 < len(messages):
            next_message = messages[i + 1]
            if next_message.get("role") == "user":
                raw = next_message.get("content", "")
                reported_text = raw[:500] if isinstance(raw, str) else None

                if "COMPLETED_SUCCESSFULLY" in (raw or ""):
                    reported_status = "COMPLETED_SUCCESSFULLY"
                elif "VERIFICATION_FAILED" in (raw or ""):
                    reported_status = "VERIFICATION_FAILED"

        if next_step_summary:
            steps.append({
                "step_id": step_id,
                "is_assert": is_assert,
                "planned": next_step_summary,
                "reported": reported_text,
                "reported_status": reported_status,
                "terminate": terminate == "yes",
            })
            step_id += 1

    return steps

def infer_action_type(planned: str, is_assert: bool) -> ActionType:
    if is_assert:
        return ActionType.ASSERT

    text = planned.lower()

    if any(word in text for word in ["navigate", "go to", "open", "url", "visit"]):
        return ActionType.NAVIGATE
    
    if any(word in text for word in ["click", "press", "tap"]):
        return ActionType.CLICK

    if any(word in text for word in ["enter", "type", "search for", "fill"]):
        return ActionType.ENTER_TEXT

    if any(word in text for word in ["filter", "select filter", "apply filter"]):
        return ActionType.FILTER

    

    return ActionType.OTHER


def parse(log_path: str) -> list[PlannedStep]:
    data = load_log_file(log_path)
    raw_steps = extract_steps(data)

    planned_steps = []
    for raw in raw_steps:
        step = PlannedStep(
            step_id=raw["step_id"],
            is_assert=raw["is_assert"],
            action_type=infer_action_type(raw["planned"], raw["is_assert"]),
            planned=raw["planned"],
            reported=raw["reported"],
            reported_status=raw["reported_status"],
        )
        planned_steps.append(step)

    return planned_steps
