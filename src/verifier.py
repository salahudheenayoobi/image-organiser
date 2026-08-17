from collections import defaultdict
from pathlib import Path

from inspector import inspect_lessons
from planner import lesson_summaries, mark_decisions
from scanner import scan_lessons


def verify_pdpa_folder(pdpa_root):
    lessons = scan_lessons(pdpa_root)
    inspections = mark_decisions(inspect_lessons(lessons))
    summaries = lesson_summaries(inspections)
    issues = []

    for item in inspections:
        if item.visible_slide_number is None:
            issues.append(f"Unreadable slide header: {item.original_path}")
            continue

        expected_name = f"slide{item.visible_slide_number}{Path(item.original_path).suffix.lower()}"
        current_name = Path(item.original_path).name

        if item.decision == "Keep" and current_name != expected_name:
            issues.append(
                f"Filename does not match visible slide number: {item.original_path} should be {expected_name}"
            )

    for lesson_folder, items in group_by_lesson(inspections).items():
        seen = defaultdict(list)
        for item in items:
            if item.decision == "Keep" and item.visible_slide_number is not None:
                seen[item.visible_slide_number].append(item.original_path)

        for slide_number, paths in seen.items():
            if len(paths) > 1:
                issues.append(
                    f"Slide {slide_number} appears more than once in {lesson_folder}: {paths}"
                )

    return {
        "summaries": summaries,
        "issues": issues,
        "total_images_inspected": len(inspections),
    }


def group_by_lesson(inspections):
    grouped = defaultdict(list)
    for item in inspections:
        grouped[item.lesson_folder].append(item)
    return grouped
