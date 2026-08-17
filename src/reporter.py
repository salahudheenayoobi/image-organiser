import csv
import json
from pathlib import Path


def ensure_parent(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def write_preview_markdown(path, inspections, summaries):
    path = ensure_parent(path)

    lines = [
        "# Phase 1 Preview Report",
        "",
        "No files were modified while creating this report.",
        "",
    ]

    for lesson_folder, summary in summaries.items():
        lines.extend(
            [
                f"## {lesson_folder}",
                "",
                f"- Total images found: {summary['total_images']}",
                f"- Accepted slides: {summary['accepted_slides']}",
                f"- Duplicate slide numbers: {summary['duplicate_slide_numbers']}",
                f"- Missing slide numbers: {summary['missing_slide_numbers']}",
                f"- Unreadable slide numbers: {summary['unreadable_count']}",
                f"- Wrong Module/Lesson images: {summary['incorrect_folder_count']}",
                f"- Uncertain decisions: {summary['uncertain_count']}",
                f"- Duplicate images to move: {summary['duplicate_count']}",
                f"- Filename conflicts: {summary['filename_conflicts']}",
                "",
                "| Original filename | Generated time | Visible Module | Visible Lesson | Visible Slide | Proposed filename | Decision | Confidence | Reason |",
                "|---|---|---:|---:|---:|---|---|---|---|",
            ]
        )

        lesson_items = [item for item in inspections if item.lesson_folder == lesson_folder]
        for item in lesson_items:
            lines.append(
                "| "
                + " | ".join(
                    [
                        item.original_filename,
                        item.generated_time or "",
                        value_or_blank(item.visible_module_number),
                        value_or_blank(item.visible_lesson_number),
                        value_or_blank(item.visible_slide_number),
                        item.proposed_filename or "",
                        item.decision,
                        item.confidence,
                        item.reason.replace("|", "/"),
                    ]
                )
                + " |"
            )
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_preview_csv(path, inspections):
    path = ensure_parent(path)

    fieldnames = [
        "lesson_folder",
        "original_filename",
        "folder_module_number",
        "folder_lesson_number",
        "visible_module_number",
        "visible_lesson_number",
        "visible_slide_number",
        "generated_time",
        "proposed_filename",
        "decision",
        "reason",
        "confidence",
        "original_path",
    ]

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for item in inspections:
            row = item.to_dict()
            writer.writerow({field: row.get(field) for field in fieldnames})

    return path


def write_json(path, data):
    path = ensure_parent(path)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def value_or_blank(value):
    return "" if value is None else str(value)
