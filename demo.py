from src.parsers.log_parser import parse
from src.parsers.output_parser import parse_xml
from src.analyzers.vision_analyzer import analyze_all
from src.analyzers.triangulator import triangulate
from src.reporters.report_generator import generate_markdown, save_report

LOG_PATH = "sample_data/agent_inner_logs.json"
VIDEO_PATH = "sample_data/video.webm"
XML_PATH = "sample_data/test_result.xml"
OUTPUT_PATH = "reports/report.md"

print(" Parsing log file...")
steps = parse(LOG_PATH)
print(f"  Found {len(steps)} steps")

print(" Parsing test result XML...")
xml_result = parse_xml(XML_PATH)
print(f" Test passed: {xml_result['passed']}")

print(" Analyzing video with Gemini Vision...")
vision_results = analyze_all(VIDEO_PATH, steps)

print("Triangulating signals and generating report...")
rows = triangulate(steps, vision_results, xml_result)
report = generate_markdown(rows)
save_report(report, OUTPUT_PATH)

print("\nDone! Report saved to:", OUTPUT_PATH)
