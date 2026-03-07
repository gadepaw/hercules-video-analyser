import argparse
from src.parsers.log_parser import parse
from src.analyzers.vision_analyzer import analyze_all
from src.reporters.report_generator import combine_results, generate_markdown, save_report


def main():
    parser = argparse.ArgumentParser(description="Hercules Video Analysis Agent")
    parser.add_argument("--log", required=True, help="Path to agent_inner_logs.json")
    parser.add_argument("--video", required=True, help="Path to video.webm")
    parser.add_argument("--output", default="reports/report.md", help="Output path for report")
    args = parser.parse_args()

    print("Step 1/3: Parsing log file...")
    steps = parse(args.log)
    print(f"  Found {len(steps)} steps")

    print("Step 2/3: Analyzing video...")
    vision_results = analyze_all(args.video, steps)

    print("Step 3/3: Generating report...")
    rows = combine_results(steps, vision_results)
    report = generate_markdown(rows)
    save_report(report, args.output)

    print("\nDone!")


if __name__ == "__main__":
    main()
