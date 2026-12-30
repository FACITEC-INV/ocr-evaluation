"""Generate new synthetic documents or replay recorded deterministic degradations."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image
from .augmentation import transform
from .research_schemas import RESEARCH_TRANSFORMS, ACTIVE_RESEARCH_CODES
from .schemas import Transform
from .synthetic import reference_layout, render, versions


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def generate(output, count, seed):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a new output directory to protect existing datasets")
    output.mkdir(parents=True, exist_ok=True)
    images = output / "images"; images.mkdir()
    template = reference_layout()
    for element in template.elements:
        if element.kind == "field": element.show_label = True
    truths, metadata = [], []
    for index in range(count):
        base_seed = (seed + index*100003) % 2**32
        identity = f"NEW_S{index+1:04d}"
        image, truth, spatial = render(template, base_seed)
        path = images / (identity + ".png"); image.save(path)
        truths.append({"filename": path.name, "image_id": identity, "origin_id": identity, **truth})
        metadata.append({"image_id": identity, "origin_id": identity, "filename": path.name, "transformation": "original", "severity": "none", "seed": base_seed, "width": image.width, "height": image.height, "transformation_parameters": "{}"})
        for variant, code in enumerate(ACTIVE_RESEARCH_CODES, 1):
            spec = RESEARCH_TRANSFORMS[code]
            step = Transform(name=spec["operation"], minimum=spec["values"][0], maximum=spec["values"][0])
            variant_seed = (base_seed + variant) % 2**32
            result, _, applied = transform(image, spatial, [step], variant_seed, synthetic=True)
            child = identity + "_" + code + "_mild"
            path = images / (child + ".png"); result.save(path)
            truths.append({"filename": path.name, "image_id": child, "origin_id": identity, **truth})
            metadata.append({"image_id": child, "origin_id": identity, "filename": path.name, "transformation": code, "severity": "mild", "seed": variant_seed, "width": result.width, "height": result.height, "transformation_parameters": json.dumps(applied)})
    write_rows(output / "ground_truth.csv", truths)
    write_rows(output / "metadata.csv", metadata)
    (output / "configuration.json").write_text(json.dumps({"base_seed": seed, "count": count, "seed_formula": "(base_seed + document_index * 100003 + variant_index) mod 2**32", "template": template.model_dump(mode="json"), "versions": versions()}, indent=2), encoding="utf-8")
    print(json.dumps({"originals": count, "augmented": count*7, "historical_dataset": False}))


def replay(originals, metadata, output):
    originals, output = Path(originals), Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a new output directory")
    output.mkdir(parents=True, exist_ok=True)
    with Path(metadata).open(encoding="utf-8") as stream: rows = list(csv.DictReader(stream))
    log = []
    for row in rows:
        code = row["transformation"]
        if code not in ACTIVE_RESEARCH_CODES:
            raise ValueError("Replay supports the seven deterministic study transformations")
        parameters = json.loads(row["transformation_parameters"])
        value = parameters["value"]
        step = Transform(name=RESEARCH_TRANSFORMS[code]["operation"], minimum=value, maximum=value)
        filename = row["image_id"] + ".png"
        if Path(filename).name != filename or Path(row["original_filename"]).name != row["original_filename"]:
            raise ValueError("Unsafe image path")
        with Image.open(originals / row["original_filename"]) as image:
            # The seven selected transformations have fixed parameters and do not
            # depend on a random draw. Zero is an execution seed, not a recovered historical seed.
            result, _, _ = transform(image, [], [step], 0, synthetic=False)
        result.save(output / filename)
        log.append({"image_id": row["image_id"], "execution_seed": 0, "historical_seed_recovered": False,
                    "sha256": hashlib.sha256((output / filename).read_bytes()).hexdigest()})
    write_rows(output / "replay_log.csv", log)
    print(json.dumps({"replayed": len(log)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    new = actions.add_parser("generate")
    new.add_argument("--count", type=int, default=100)
    new.add_argument("--seed", type=int, default=42)
    new.add_argument("--output", type=Path, required=True)
    old = actions.add_parser("replay")
    old.add_argument("--originals", type=Path, required=True)
    old.add_argument("--metadata", type=Path, required=True)
    old.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "generate":
        if not 1 <= args.count <= 10000 or not 0 <= args.seed < 2**32:
            parser.error("Count or seed outside permitted range")
        generate(args.output, args.count, args.seed)
    else:
        replay(args.originals, args.metadata, args.output)


if __name__ == "__main__": main()
