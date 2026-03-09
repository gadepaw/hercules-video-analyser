# Hercules Video Analysis Agent

A multi-signal verification pipeline that detects deviations between what the Hercules AI testing agent *claimed* to do (in its planning log) and what *actually happened* (in the browser recording).

---

## What It Does

Hercules is an AI-powered browser testing agent. After a test run, it produces a planning log, a video recording, and a JUnit XML test result. Sometimes Hercules *claims* it completed a step, but the video shows otherwise.

This agent cross-references three independent signals per test step and triangulates them into a confidence score:

- **Vision** (weight: 0.5) — Gemini Vision analyzes video frames to check if each action was visually performed
- **Log-reported status** (weight: 0.2) — what the agent's browser reported after each step
- **JUnit XML result** (weight: 0.3) — the final test pass/fail outcome

Each step is classified as `Observed`, `Deviation`, or `Uncertain` based on the triangulated score.

---

## Architecture

```
agent_inner_logs.json ──► Log Parser ──────────────────────────────┐
                                                                    ▼
video.webm ────────────► Vision Analyzer (Gemini) ──► Triangulator ──► Report Generator ──► report.md
                                                           ^
test_result.xml ────────► Output Parser ───────────────────┘
```

### Signal Weights
| Signal | Source | Weight |
|--------|--------|--------|
| Vision | Gemini Vision API on video frames | 0.5 |
| JUnit XML | test_result.xml pass/fail | 0.3 |
| Log-reported status | agent_inner_logs.json | 0.2 |

### Verdict Thresholds
| Score | Verdict |
|-------|---------|
| >= 0.7 | Observed |
| >= 0.4 | Uncertain |
| < 0.4 | Deviation |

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

**Quick demo** (uses sample data included in the repo):

```bash
python demo.py
```

**Full CLI** (point to your own Hercules artifacts):

```bash
python main.py \
  --log path/to/agent_inner_logs.json \
  --video path/to/video.webm \
  --xml path/to/test_result.xml \
  --output reports/report.md
```

---

## Sample Output

| Step | Action | Planned | Log Status | Vision | JUnit | Score | Verdict |
|------|--------|---------|------------|--------|-------|-------|---------|
| 1 | navigate | Navigate to https://wrangler.in... | Correct | Correct | Wrong | 0.70 | Observed |
| 2 | click | Click the Search icon... | Correct | Wrong | Wrong | 0.20 | Deviation |
| 3 | enter_text | Enter 'Rainbow sweater'... | Correct | Wrong | Wrong | 0.20 | Deviation |
| 4 | filter | Apply the 'Turtle Neck' filter... | Correct | Wrong | Wrong | 0.20 | Deviation |
| 5 | assert | Assert 'Turtle Neck' filter available... | Wrong | Wrong | Wrong | 0.00 | Deviation |

**Summary:** 1 Observed, 4 Deviations, 0 Uncertain

The pipeline identified that while the agent reported steps 2-4 as completed, the video evidence shows the search interaction and Turtle Neck filter were never successfully executed — consistent with the final test failure.

---

## Project Structure

```
hercules-video-analyzer/
├── main.py                         CLI entry point (with arguments)
├── demo.py                         Quick demo using sample data
├── requirements.txt
├── .env.example
├── sample_data/                    Sample Hercules artifacts
│   ├── agent_inner_logs.json
│   ├── test_result.xml
│   └── video.webm
└── src/
    ├── models/
    │   └── schemas.py              Pydantic data models
    ├── parsers/
    │   ├── log_parser.py           Parses Hercules planning log
    │   └── output_parser.py        Parses JUnit XML test result
    ├── analyzers/
    │   ├── vision_analyzer.py      Step-conditioned Gemini Vision queries
    │   └── triangulator.py         Multi-signal confidence scoring
    └── reporters/
        └── report_generator.py     Deviation report generator
```

---

## Tech Stack

- **OpenCV** — video frame extraction
- **Google Gemini** (`gemini-3.1-flash-lite-preview`) — multimodal vision analysis
- **Pydantic** — data validation and schemas
- **Python 3.x** — no LangChain, no AutoGen wrappers
