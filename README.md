# Image Organiser

A Python tool for inspecting course slide images, reading the visible slide
number from each image, and safely renaming files to `slide1.png`,
`slide2.png`, `slide3.png`, and so on.

The tool is designed for folders that contain Modules and Lessons.

## What This Tool Does

This tool:

- Scans a course image folder.
- Finds images inside `Module X/Lesson X` folders.
- Ignores existing `Duplicates` folders.
- Uses OCR to read the visible header text inside each image.
- Extracts the visible Module number, Lesson number, and Slide number.
- Checks that the visible Module/Lesson matches the folder location.
- Proposes new filenames such as `slide1.png`.
- Detects duplicate slide numbers inside the same Lesson.
- Keeps the newest generated image when duplicates exist.
- Moves older duplicates into that Lesson's `Duplicates` folder.
- Creates a preview report before modifying files.
- Applies changes only after you run the apply command.
- Verifies the final result.

The tool does not edit, crop, regenerate, delete, or overwrite images.

## Required Folder Structure

The top-level folder can have any name.

For example, all of these are valid:

```text
PDPA/
My Course Slides/
Employee Training Images/
```

Inside that folder, the structure must be:

```text
Course Folder/
├── Module 1/
│   ├── Lesson 1/
│   ├── Lesson 2/
│   └── ...
├── Module 2/
│   ├── Lesson 1/
│   └── ...
└── ...
```

After organising, each Lesson folder should look like:

```text
Lesson 1/
├── slide1.png
├── slide2.png
├── slide3.png
└── ...
```

If duplicates are found:

```text
Lesson 1/
├── slide1.png
├── slide2.png
└── Duplicates/
    ├── slide2_duplicate1.png
    └── slide2_duplicate2.png
```

Slide numbering restarts inside every Lesson folder.

## Expected Image Header

Each image should contain a visible header like:

```text
Module 1 - Module Name | Lesson 2 - Lesson Name | Slide 3
```

The tool uses the visible `Slide X` value inside the image. It does not use the
old filename to decide the slide number.

## Project Structure

```text
image-organiser/
├── src/
│   ├── scanner.py
│   ├── inspector.py
│   ├── planner.py
│   ├── reporter.py
│   ├── organiser.py
│   ├── verifier.py
│   └── main.py
├── reports/
├── plans/
├── tests/
├── requirements.txt
└── README.md
```

## What Each Python File Does

`src/scanner.py`

Scans the course folder recursively, finds supported image files, and ignores
folders named `Duplicates`.

`src/inspector.py`

Opens each image, runs OCR, extracts visible Module/Lesson/Slide numbers, and
parses the generated timestamp from ChatGPT image filenames.

`src/planner.py`

Decides what should happen to each image. It marks images as `Keep`,
`Duplicate`, `Incorrect Folder`, or `Uncertain`, then builds the operation plan.

`src/reporter.py`

Creates the Phase 1 preview report in Markdown and CSV format. Also writes JSON
files such as the operation plan.

`src/organiser.py`

Applies the approved operation plan. It safely renames accepted images and moves
duplicates using temporary filenames to avoid collisions.

`src/verifier.py`

Scans the folder again after applying changes and checks whether the final
filenames match the visible slide numbers.

`src/main.py`

Provides the command-line interface:

```powershell
python src\main.py inspect ".\Course Folder"
python src\main.py apply ".\plans\approved_plan.json"
python src\main.py verify ".\Course Folder"
```

## Setup

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install Python packages:

```powershell
pip install -r requirements.txt
```

## Install Tesseract OCR

This project uses `pytesseract`, but `pytesseract` is only a Python wrapper.
You must also install the actual Tesseract OCR application.

Install Tesseract for Windows, then make sure this folder is in your Windows
PATH:

```text
C:\Program Files\Tesseract-OCR
```

Also make sure English language data exists here:

```text
C:\Program Files\Tesseract-OCR\tessdata\eng.traineddata
```

Check Tesseract:

```powershell
tesseract --version
```

Check available languages:

```powershell
tesseract --list-langs
```

You should see:

```text
eng
```

## Workflow

### 1. Add Your Course Folder

Put your course folder inside the project:

```text
image-organiser/
└── PDPA/
    ├── Module 1/
    │   ├── Lesson 1/
    │   └── Lesson 2/
    └── Module 2/
```

The folder does not have to be called `PDPA`. If it is called
`My Course Slides`, use that name in the commands.

### 2. Run Inspection

```powershell
python src\main.py inspect ".\PDPA"
```

Or:

```powershell
python src\main.py inspect ".\My Course Slides"
```

This creates:

```text
reports\phase1_preview.md
reports\phase1_preview.csv
plans\approved_plan.json
```

No files are renamed or moved during inspection.

### 3. Review The Preview Report

Open:

```text
reports\phase1_preview.md
```

Check:

- `Visible Module`
- `Visible Lesson`
- `Visible Slide`
- `Proposed filename`
- `Decision`
- `Reason`

Only continue if the report looks correct.

### 4. Apply The Approved Plan

```powershell
python src\main.py apply ".\plans\approved_plan.json"
```

This renames accepted images and moves duplicates.

### 5. Verify The Result

```powershell
python src\main.py verify ".\PDPA"
```

Or use your custom folder name:

```powershell
python src\main.py verify ".\My Course Slides"
```

This creates:

```text
reports\final_verification.json
```

## Duplicate Rule

If two or more images inside the same Lesson folder show the same visible slide
number:

- The newest generated image is kept.
- Older images are moved into that Lesson folder's `Duplicates` folder.

The generated timestamp is read from filenames like:

```text
ChatGPT Image Aug 17, 2026, 02_11_47 PM (1).png
```

Example:

```text
Lesson 1/
├── slide2.png
└── Duplicates/
    ├── slide2_duplicate1.png
    └── slide2_duplicate2.png
```

## Safety Rules

The tool:

- Does not delete files.
- Does not overwrite files.
- Does not edit image content.
- Does not rename Module or Lesson folders.
- Does not move images between Lessons.
- Does not process images already inside `Duplicates`.
- Does not apply changes during Phase 1 inspection.

## Troubleshooting

If all images are `Uncertain`, check the `Reason` column in the report.

If you see:

```text
tesseract is not installed or it's not in your PATH
```

Tesseract is not installed or Windows cannot find it.

If you see:

```text
Failed loading language 'eng'
```

The English OCR language file is missing. Make sure this file exists:

```text
C:\Program Files\Tesseract-OCR\tessdata\eng.traineddata
```

If the report is correct but the plan is empty, it usually means there are no
files that need to be renamed or moved.

## Example Commands

For a folder named `PDPA`:

```powershell
python src\main.py inspect ".\PDPA"
python src\main.py apply ".\plans\approved_plan.json"
python src\main.py verify ".\PDPA"
```

For a folder named `My Course Slides`:

```powershell
python src\main.py inspect ".\My Course Slides"
python src\main.py apply ".\plans\approved_plan.json"
python src\main.py verify ".\My Course Slides"
```
