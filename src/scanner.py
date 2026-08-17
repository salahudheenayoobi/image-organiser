from collections import defaultdict
from pathlib import Path


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
DUPLICATES_FOLDER_NAME = "Duplicates"


def is_supported_image(path):
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS


def is_inside_duplicates_folder(path):
    return any(part.lower() == DUPLICATES_FOLDER_NAME.lower() for part in path.parts)


def scan_lessons(pdpa_root):
    root = Path(pdpa_root).resolve()
    if not root.exists():
        raise FileNotFoundError(f"PDPA folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"PDPA path is not a folder: {root}")

    lessons = defaultdict(list)

    for image_path in root.rglob("*"):
        if is_inside_duplicates_folder(image_path):
            continue
        if not is_supported_image(image_path):
            continue

        lesson_folder = image_path.parent
        lessons[lesson_folder].append(image_path)

    return {
        lesson_folder: sorted(images, key=lambda path: path.name.lower())
        for lesson_folder, images in sorted(lessons.items(), key=lambda item: str(item[0]).lower())
    }
