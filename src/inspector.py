import re
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

import pytesseract
from PIL import Image


HEADER_RE = re.compile(
    r"Module\s+(\d+).*?Lesson\s+(\d+).*?Slide\s+(\d+)",
    re.IGNORECASE | re.DOTALL,
)

FOLDER_NUMBER_RE = re.compile(r"(Module|Lesson)\s+(\d+)", re.IGNORECASE)
GENERATED_FILENAME_RE = re.compile(
    r"ChatGPT Image (?P<month>[A-Za-z]+) (?P<day>\d{1,2}), (?P<year>\d{4}), "
    r"(?P<hour>\d{1,2})_(?P<minute>\d{2})_(?P<second>\d{2}) (?P<ampm>AM|PM)",
    re.IGNORECASE,
)


@dataclass
class ImageInspection:
    lesson_folder: str
    original_path: str
    original_filename: str
    folder_module_number: int | None
    folder_lesson_number: int | None
    visible_module_number: int | None
    visible_lesson_number: int | None
    visible_slide_number: int | None
    generated_time: str | None
    proposed_filename: str | None
    ocr_text: str
    decision: str
    reason: str
    confidence: str

    def to_dict(self):
        return asdict(self)


def extract_text(image_path):
    try:
        with Image.open(image_path) as image:
            return pytesseract.image_to_string(image)
    except Exception as exc:
        return f"OCR_ERROR: {exc}"


def parse_header(text):
    match = HEADER_RE.search(text or "")
    if not match:
        return None, None, None

    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def parse_folder_number(path, label):
    path = Path(path)
    for part in reversed(path.parts):
        match = FOLDER_NUMBER_RE.search(part)
        if match and match.group(1).lower() == label.lower():
            return int(match.group(2))
    return None


def parse_generated_time(filename):
    match = GENERATED_FILENAME_RE.search(filename)
    if not match:
        return None

    raw_value = (
        f"{match.group('month')} {match.group('day')} {match.group('year')} "
        f"{match.group('hour')}:{match.group('minute')}:{match.group('second')} {match.group('ampm')}"
    )

    try:
        return datetime.strptime(raw_value, "%b %d %Y %I:%M:%S %p")
    except ValueError:
        try:
            return datetime.strptime(raw_value, "%B %d %Y %I:%M:%S %p")
        except ValueError:
            return None


def inspect_image(image_path, lesson_folder):
    image_path = Path(image_path)
    lesson_folder = Path(lesson_folder)

    ocr_text = extract_text(image_path)
    visible_module, visible_lesson, visible_slide = parse_header(ocr_text)
    folder_module = parse_folder_number(lesson_folder, "Module")
    folder_lesson = parse_folder_number(lesson_folder, "Lesson")
    generated_time = parse_generated_time(image_path.name)

    proposed_filename = None
    decision = "Uncertain"
    reason = "Header could not be read clearly."
    confidence = "Low"

    if ocr_text.startswith("OCR_ERROR:"):
        reason = ocr_text

    if visible_slide is not None:
        proposed_filename = f"slide{visible_slide}{image_path.suffix.lower()}"

        if visible_module != folder_module or visible_lesson != folder_lesson:
            decision = "Incorrect Folder"
            reason = "Visible module or lesson number does not match the containing folder."
            confidence = "Medium"
        else:
            decision = "Pending"
            reason = "Readable header found. Duplicate checks still need to run."
            confidence = "Medium"

    return ImageInspection(
        lesson_folder=str(lesson_folder),
        original_path=str(image_path),
        original_filename=image_path.name,
        folder_module_number=folder_module,
        folder_lesson_number=folder_lesson,
        visible_module_number=visible_module,
        visible_lesson_number=visible_lesson,
        visible_slide_number=visible_slide,
        generated_time=generated_time.isoformat(sep=" ") if generated_time else None,
        proposed_filename=proposed_filename,
        ocr_text=ocr_text,
        decision=decision,
        reason=reason,
        confidence=confidence,
    )


def inspect_lessons(lessons):
    results = []
    for lesson_folder, image_paths in lessons.items():
        for image_path in image_paths:
            results.append(inspect_image(image_path, lesson_folder))
    return results
