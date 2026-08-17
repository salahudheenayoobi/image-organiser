from collections import defaultdict
from datetime import datetime
from pathlib import Path


def mark_decisions(inspections):
    grouped = defaultdict(list)

    for item in inspections:
        if item.visible_slide_number is not None and item.decision not in {"Incorrect Folder"}:
            key = (item.lesson_folder, item.visible_slide_number)
            grouped[key].append(item)

    for item in inspections:
        if item.decision in {"Uncertain", "Incorrect Folder"}:
            continue

        if item.visible_slide_number is None:
            item.decision = "Uncertain"
            item.reason = "Slide number is unreadable."
            item.confidence = "Low"
            continue

    for (_lesson_folder, _slide_number), duplicate_group in grouped.items():
        if len(duplicate_group) == 1:
            item = duplicate_group[0]
            item.decision = "Keep"
            item.reason = "Only readable image found for this slide number."
            item.confidence = "High"
            continue

        accepted = newest_generated_image(duplicate_group)
        for item in duplicate_group:
            if item is accepted:
                item.decision = "Keep"
                item.reason = "Newest generated image kept from duplicate slide-number group."
                item.confidence = "High" if item.generated_time else "Medium"
            else:
                item.decision = "Duplicate"
                item.reason = "Older generated image moved to local Duplicates folder."
                item.confidence = "High" if accepted.generated_time else "Medium"

    return inspections


def newest_generated_image(items):
    return max(items, key=generated_sort_key)


def generated_sort_key(item):
    if item.generated_time:
        try:
            return datetime.fromisoformat(item.generated_time)
        except ValueError:
            pass

    return datetime.fromtimestamp(Path(item.original_path).stat().st_mtime)


def build_operation_plan(inspections):
    operations = []
    duplicate_counts = defaultdict(int)

    for item in inspections:
        source = Path(item.original_path)

        if item.decision == "Keep":
            target = source.with_name(item.proposed_filename)

            if source.resolve() == target.resolve():
                continue

            operations.append(
                {
                    "action": "rename",
                    "source": str(source),
                    "target": str(target),
                }
            )

        if item.decision == "Duplicate":
            key = (item.lesson_folder, item.visible_slide_number)
            duplicate_counts[key] += 1
            duplicate_number = duplicate_counts[key]
            target = (
                Path(item.lesson_folder)
                / "Duplicates"
                / f"slide{item.visible_slide_number}_duplicate{duplicate_number}{source.suffix.lower()}"
            )

            operations.append(
                {
                    "action": "move_duplicate",
                    "source": str(source),
                    "target": str(target),
                }
            )

    return {"operations": operations}


def lesson_summaries(inspections):
    by_lesson = defaultdict(list)
    summaries = {}

    for item in inspections:
        by_lesson[item.lesson_folder].append(item)

    for lesson_folder, items in by_lesson.items():
        readable_slides = [
            item.visible_slide_number
            for item in items
            if item.visible_slide_number is not None
        ]
        duplicate_slide_numbers = sorted(
            slide for slide in set(readable_slides) if readable_slides.count(slide) > 1
        )

        missing_slide_numbers = []
        if readable_slides:
            for slide_number in range(1, max(readable_slides) + 1):
                if slide_number not in readable_slides:
                    missing_slide_numbers.append(slide_number)

        summaries[lesson_folder] = {
            "total_images": len(items),
            "accepted_slides": sorted(
                item.visible_slide_number for item in items if item.decision == "Keep"
            ),
            "duplicate_slide_numbers": duplicate_slide_numbers,
            "missing_slide_numbers": missing_slide_numbers,
            "unreadable_count": sum(item.visible_slide_number is None for item in items),
            "incorrect_folder_count": sum(item.decision == "Incorrect Folder" for item in items),
            "uncertain_count": sum(item.decision == "Uncertain" for item in items),
            "duplicate_count": sum(item.decision == "Duplicate" for item in items),
            "filename_conflicts": find_filename_conflicts(items),
        }

    return summaries


def find_filename_conflicts(items):
    proposed = defaultdict(list)
    conflicts = []

    for item in items:
        if item.proposed_filename:
            proposed[item.proposed_filename].append(item.original_filename)

    for filename, originals in proposed.items():
        if len(originals) > 1:
            conflicts.append({"target": filename, "sources": originals})

    return conflicts
