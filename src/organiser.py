import json
import uuid
from pathlib import Path


def load_plan(plan_path):
    return json.loads(Path(plan_path).read_text(encoding="utf-8"))


def apply_plan(plan_path):
    plan = load_plan(plan_path)
    operations = plan.get("operations", [])

    temp_moves = []
    completed = []

    for operation in operations:
        source = Path(operation["source"])
        target = Path(operation["target"])

        if not source.exists():
            raise FileNotFoundError(f"Source file does not exist: {source}")
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite existing file: {target}")

        target.parent.mkdir(parents=True, exist_ok=True)
        temp_path = source.with_name(f".tmp_{uuid.uuid4().hex}{source.suffix.lower()}")

        source.rename(temp_path)
        temp_moves.append((temp_path, target, operation))

    for temp_path, target, operation in temp_moves:
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite existing file: {target}")

        if operation["action"] == "move_duplicate":
            target.parent.mkdir(parents=True, exist_ok=True)

        temp_path.rename(target)
        completed.append({"source": operation["source"], "target": str(target)})

    return completed
