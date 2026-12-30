"""Author-confirmed OCR versions and compatibility aliases."""
import json
from pathlib import Path

REGISTRY_PATH = Path(__file__).resolve().parents[1] / "model_registry.json"
REGISTRY = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
MODELS = {entry["key"]: entry["display_name"] for entry in REGISTRY["models"]}
MODEL_IDS = {entry["display_name"]: entry["hugging_face_id"] for entry in REGISTRY["models"]}
ALIASES = {entry["legacy_label"]: entry["display_name"] for entry in REGISTRY["models"]}


def canonical_model(value):
    return ALIASES.get(value, value)


def canonical_model_columns(frame):
    """Read old model-family labels without changing the underlying measurements."""
    frame = frame.copy()
    for column in ["model", "model_a", "model_b"]:
        if column in frame: frame[column] = frame[column].map(canonical_model)
    if "direction" in frame:
        for old, new in ALIASES.items():
            frame["direction"] = frame.direction.replace(old + " has better mean", new + " has better mean")
    return frame
