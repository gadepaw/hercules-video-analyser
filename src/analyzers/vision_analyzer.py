import cv2
import base64
import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pathlib import Path
from src.models.schemas import PlannedStep, ActionType

load_dotenv("hvs.env")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def extract_frames(video_path: str, num_steps: int, frames_per_step: int = 3) -> list[list[str]]:
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps

    step_duration = duration / num_steps
    all_step_frames = []

    for step_idx in range(num_steps):
        step_start = step_idx * step_duration
        step_end = step_start + step_duration
        timestamps = [step_start + (step_end - step_start) * (i / (frames_per_step - 1))
                      for i in range(frames_per_step)]

        step_frames = []
        for ts in timestamps:
            cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
            ret, frame = cap.read()
            if ret:
                _, buffer = cv2.imencode(".jpg", frame)
                b64 = base64.b64encode(buffer).decode("utf-8")
                step_frames.append(b64)

        all_step_frames.append(step_frames)

    cap.release()
    return all_step_frames


def build_prompt(step: PlannedStep) -> str:
    action_hints = {
        ActionType.NAVIGATE: "a page navigation or URL change",
        ActionType.CLICK: "a click or button press",
        ActionType.ENTER_TEXT: "text being typed into a field",
        ActionType.FILTER: "a filter option being selected",
        ActionType.ASSERT: "a specific condition visible on screen",
        ActionType.OTHER: "a browser interaction",
    }
    hint = action_hints.get(step.action_type, "a browser interaction")

    return f"""You are verifying a browser automation test step.

Claimed action: {step.planned}
Action type: {hint}

Look at these sequential browser screenshots and answer:
1. Was this action visibly performed?
2. What is your confidence (0.0 to 1.0)?
3. What evidence supports your answer?

Respond ONLY in this exact JSON format:
{{
  "observed": true or false,
  "confidence": 0.0 to 1.0,
  "evidence": "one sentence description of what you see"
}}"""


def analyze_step(step: PlannedStep, frames: list[str]) -> dict:
    prompt = build_prompt(step)

    image_parts = [
        types.Part.from_bytes(
            data=base64.b64decode(frame),
            mime_type="image/jpeg"
        )
        for frame in frames
    ]

    contents = image_parts + [prompt]

    try:
        response = client.models.generate_content(
            model = "gemini-3.1-flash-lite-preview",
            contents=contents
        )
        text = response.text.strip()

        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]

        result = json.loads(text)
        return {
            "step_id": step.step_id,
            "observed": result.get("observed", False),
            "confidence": float(result.get("confidence", 0.5)),
            "evidence": result.get("evidence", "No evidence provided"),
        }

    except Exception as e:
        return {
            "step_id": step.step_id,
            "observed": False,
            "confidence": 0.0,
            "evidence": f"Analysis failed: {str(e)}",
        }


def analyze_all(video_path: str, steps: list[PlannedStep]) -> list[dict]:
    print(f"Extracting frames from video...")
    all_frames = extract_frames(video_path, num_steps=len(steps))

    results = []
    for i, step in enumerate(steps):
        print(f"Analyzing step {step.step_id}: {step.planned[:60]}...")
        frames = all_frames[i]
        result = analyze_step(step, frames)
        results.append(result)

    return results
