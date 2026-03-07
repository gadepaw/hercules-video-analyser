# Hercules Video Analysis Agent

A multi-signal verification pipeline that detects deviations between what the Hercules AI testing agent *claimed* to do (in its planning log) and what *actually happened* (in the browser recording).

---

## What It Does

Hercules is an AI-powered browser testing agent. After a test run, it produces a planning log, a video recording, and a JUnit XML test result. Sometimes Hercules *claims* it completed a step, but the video shows otherwise.

This agent cross-references three sources of truth per test step:
- **Planning log** — what the agent reported as completed
- **Video recording** — what the browser visually did (verified by Gemini Vision)
- **Test output** — the final pass/fail result

Each step is classified as `Observed`, `Deviation`, or `Uncertain`.

---

## Architecture

```
agent_inner_logs.json ──► Log Parser ──────────────────────────┐
                                                                ▼
video.webm ────────────► Vision Analyzer (Gemini) ──► Report Generator ──► report.md
                                                                ▲
test_result.xml ────────────────────────────────────────────────┘
```

### Signal Weights (Layer 1)
| Signal | Source | Weight |
|--------|--------|--------|
| Vision | Gemini Vision API | 0.5 |
| Log-reported status | agent_inner_logs.json | 0.3 |
| Test output | test_result.xml | 0.2 |

### Verdict Logic
| Log Status | Vision Observed | Verdict |
|------------|----------------|---------|
| SUCCESS | True | ✅ Observed |
| SUCCESS | False | ❌ Deviation |
| FAILED | False | ❌ Deviation |
| FAILED | True | ⚠️ Uncertain |
| confidence < 0.4 | any | ⚠️ Uncertain |

---

## Setup

```bash
git clone <repo-url>
cd hercules-video-analyzer

pip install -r requirements.txt

cp .env.example .env
# Add your Gemini API key to .env
```

Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com).

---

## Usage

```bash
python main.py \
  --log path/to/agent_inner_logs.json \
  --video path/to/video.webm \
  --output reports/report.md
```

The report is saved as a Markdown file at the specified output path.

---

## Sample Output

| Step | Action | Planned | Log Status | Vision | Confidence | Verdict |
|------|--------|---------|------------|--------|------------|---------|
| 1 | navigate | Navigate to https://wrangler.in... | ✅ SUCCESS | ✅ | 1.00 | ✅ Observed |
| 2 | click | Click the Search icon... | ✅ SUCCESS | ❌ | 1.00 | ❌ Deviation |
| 3 | enter_text | Enter 'Rainbow sweater'... | ✅ SUCCESS | ❌ | 1.00 | ❌ Deviation |
| 4 | filter | Apply the 'Turtle Neck' filter... | ✅ SUCCESS | ❌ | 1.00 | ❌ Deviation |
| 5 | assert | Assert 'Turtle Neck' filter available... | ❌ FAILED | ❌ | 1.00 | ❌ Deviation |

**Summary:** 1 Observed, 4 Deviations, 0 Uncertain

The pipeline identified that while the agent reported steps 2–4 as completed, the video evidence shows the search interaction and Turtle Neck filter were never successfully executed — consistent with the final test failure.

---

## Project Structure

```
hercules-video-analyzer/
├── main.py                        ← CLI entry point
├── requirements.txt
├── .env.example
├── sample_data/                   ← Sample Hercules artifacts
│   ├── agent_inner_logs.json
│   ├── test_result.xml
│   └── video.webm
└── src/
    ├── models/
    │   └── schemas.py             ← Pydantic data models
    ├── parsers/
    │   └── log_parser.py          ← Parses Hercules planning log
    ├── analyzers/
    │   └── vision_analyzer.py     ← Step-conditioned Gemini Vision queries
    └── reporters/
        └── report_generator.py    ← Deviation report generator
```

---

## Tech Stack

- **OpenCV** — video frame extraction
- **Google Gemini** (`gemini-3.1-flash-lite-preview`) — multimodal vision analysis
- **Pydantic** — data validation and schemas
- **Python 3.x** — no LangChain, no AutoGen wrappers
