import argparse
from pathlib import Path

from inspector import inspect_lessons
from organiser import apply_plan
from planner import build_operation_plan, lesson_summaries, mark_decisions
from reporter import write_json, write_preview_csv, write_preview_markdown
from scanner import scan_lessons
from verifier import verify_pdpa_folder


def inspect_command(args):
    lessons = scan_lessons(args.pdpa_folder)
    inspections = mark_decisions(inspect_lessons(lessons))
    summaries = lesson_summaries(inspections)
    plan = build_operation_plan(inspections)

    reports_dir = Path(args.reports_dir)
    plans_dir = Path(args.plans_dir)

    markdown_path = write_preview_markdown(
        reports_dir / "phase1_preview.md",
        inspections,
        summaries,
    )
    csv_path = write_preview_csv(reports_dir / "phase1_preview.csv", inspections)
    plan_path = write_json(plans_dir / "approved_plan.json", plan)

    print(f"Preview report written: {markdown_path}")
    print(f"CSV report written: {csv_path}")
    print(f"Draft operation plan written: {plan_path}")
    print("Review the report before running apply.")


def apply_command(args):
    completed = apply_plan(args.plan)
    print(f"Completed operations: {len(completed)}")


def verify_command(args):
    result = verify_pdpa_folder(args.pdpa_folder)
    output_path = write_json(Path(args.reports_dir) / "final_verification.json", result)

    print(f"Verification report written: {output_path}")
    print(f"Images inspected: {result['total_images_inspected']}")
    print(f"Issues found: {len(result['issues'])}")


def build_parser():
    parser = argparse.ArgumentParser(description="Inspect, plan, organise and verify PDPA slide images.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser("inspect", help="Create Phase 1 preview reports only.")
    inspect_parser.add_argument("pdpa_folder")
    inspect_parser.add_argument("--reports-dir", default="reports")
    inspect_parser.add_argument("--plans-dir", default="plans")
    inspect_parser.set_defaults(func=inspect_command)

    apply_parser = subparsers.add_parser("apply", help="Apply an approved operation plan.")
    apply_parser.add_argument("plan")
    apply_parser.set_defaults(func=apply_command)

    verify_parser = subparsers.add_parser("verify", help="Verify the organised PDPA folder.")
    verify_parser.add_argument("pdpa_folder")
    verify_parser.add_argument("--reports-dir", default="reports")
    verify_parser.set_defaults(func=verify_command)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
