import argparse
from src.parsers.log_parser import parse
from src.parsers.output_parser import parse_xml
from src.analyzers.vision_analyzer import analyze_all
from src.analyzers.triangulator import triangulate
from src.reporters.report_generator import generate_markdown, save_report


def main():
    parser = argparse.ArgumentParser(description="Hercules Video Analysis Agent")
    parser.add_argument("--log", required=True, help="Path to agent_inner_logs.json")
    parser.add_argument("--video", required=True, help="Path to video.webm")
    parser.add_argument("--xml", required=True, help="Path to test_result.xml")
    parser.add_argument("--output", default="reports/report.md", help="Output path for report")
    args = parser.parse_args()

    print("Step 1/4: Parsing log file...")
    steps = parse(args.log)
    print(f"  Found {len(steps)} steps")

    print("Step 2/4: Parsing test result XML...")
    xml_result = parse_xml(args.xml)
    print(f"  Test passed: {xml_result['passed']}")

    print("Step 3/4: Analyzing video with Gemini Vision...")
    vision_results = analyze_all(args.video, steps)

    print("Step 4/4: Triangulating signals and generating report...")
    rows = triangulate(steps, vision_results, xml_result)
    report = generate_markdown(rows)
    save_report(report, args.output)

    print("\nDone!")


if __name__ == "__main__":
    main()
