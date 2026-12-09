"""Derive the one-class ECC dataset from the annotated checkout or the original ZIP."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
from shutil import copyfile, rmtree
from tempfile import TemporaryDirectory

import yaml

from local_paths import PROTECTED, ROOT, output_path, sha256, write_csv
from prepare_data import (
    IMAGE_SUFFIXES, SPLIT_NAMES, class_names, extract_zip, index_files, load_yaml,
    polygon_classes, validate_image,
)

RESERVED = {"(8)_DB1", "(8)_DB2", "(8)_DB3", "(9)_DB1", "(9)_DB2"}
DESTINATION = ROOT / "derived" / "ecc-v4-crack"
DOGBONE = re.compile(r"(\(\d+\))_DB\d+", re.IGNORECASE)


def source_name(path: Path) -> str:
    stem = path.name.split(".rf.")[0]
    return re.sub(r"_(jpe?g|png|bmp|tiff?|webp)$", r".\1", stem, flags=re.I).casefold()


def inventory(directory: Path) -> list[dict]:
    if not directory.is_dir():
        raise ValueError(f"No se encontró el directorio de fotos: {directory}")
    rows = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        dogbone = next((part for part in path.relative_to(directory).parts[:-1] if DOGBONE.fullmatch(part)), "")
        if not dogbone:
            continue
        rows.append({"path": path, "dogbone": dogbone, "mix": DOGBONE.fullmatch(dogbone)[1], "sha256": sha256(path)})
    return rows


def config_text(splits: dict[str, str]) -> str:
    return yaml.safe_dump({**splits, "nc": 1, "names": ["Crack"]}, sort_keys=False)


def build(source: Path, work: Path, photos: Path, annotations: Path | None, confirmed: set[str]) -> None:
    if class_names(load_yaml(source / "data.yaml")) != ["3", "Crack"]:
        raise ValueError("Se requiere el export ECC v4 con clases ['3', 'Crack'].")
    inventory_rows = inventory(photos)
    by_name = defaultdict(list)
    by_hash = defaultdict(list)
    for row in inventory_rows:
        by_name[row["path"].name.casefold()].append(row)
        by_hash[row["sha256"]].append(row)
    holdout = {row["sha256"] for row in inventory_rows if row["dogbone"] in RESERVED}
    if {row["dogbone"] for row in inventory_rows if row["sha256"] in holdout} != RESERVED:
        raise ValueError("El inventario debe incluir las cinco probetas reservadas sin hashes compartidos con otras probetas.")
    held_names = {row["path"].name.casefold() for row in inventory_rows if row["sha256"] in holdout}

    seen = {}
    manifest = []
    counts = defaultdict(int)
    for split in SPLIT_NAMES:
        folder = "valid" if split == "val" and (source / "valid").is_dir() else split
        images = index_files(source / folder / "images", IMAGE_SUFFIXES)
        labels = index_files(source / folder / "labels", {".txt"})
        if labels.keys() - images.keys():
            raise ValueError(f"Hay etiquetas huérfanas en {folder}.")
        for key, image in images.items():
            origin = source_name(image)
            image_sha = sha256(image)
            matches = by_name[origin] + by_hash[image_sha]
            original_hashes = {row["sha256"] for row in matches}
            linked = [row for digest in original_hashes for row in by_hash[digest]]
            dogbones = sorted({row["dogbone"] for row in linked})
            if origin in held_names or image_sha in holdout or original_hashes & holdout:
                raise ValueError(f"Foto reservada encontrada en {split}: {image}")
            label = labels.get(key)
            row = {
                "source_photo": origin, "variant": image.relative_to(source).as_posix(),
                "dogbone": "|".join(dogbones), "mix": "|".join(sorted({item["mix"] for item in linked})),
                "sha256": image_sha, "source_sha256": "|".join(sorted(original_hashes)),
                "label_sha256": sha256(label) if label else "",
                "split": split, "derived_image": "", "action": "", "detail": "",
            }
            manifest.append(row)
            if label is None:
                if split != "train":
                    raise ValueError(f"Falta etiqueta de {split}: {image}")
                row["action"] = "excluded_missing_label"
                continue
            try:
                validate_image(image)
                polygon_classes(label, 2)
            except (OSError, ValueError) as exc:
                if split != "train":
                    raise
                row.update(action="excluded_invalid", detail=str(exc).replace(str(source), "."))
                continue
            polygons = [line.split() for line in label.read_text(encoding="utf-8").splitlines() if line.strip()]
            if not polygons and image_sha not in confirmed:
                if split != "train":
                    raise ValueError(f"Fondo de {split} sin confirmar: {image}")
                row["action"] = "excluded_unconfirmed_background"
                continue
            crack = [points for class_id, *points in polygons if class_id == "1"]
            crack_coordinates = {tuple(map(float, points)) for points in crack}
            duplicates = [points for class_id, *points in polygons if class_id == "0"]
            if any(tuple(map(float, points)) not in crack_coordinates for points in duplicates):
                raise ValueError(f"Clase 3 sin polígono Crack idéntico en {label}.")
            for group in [("source", origin), ("sha", image_sha), *[("sha", h) for h in original_hashes],
                          *[("dogbone", name) for name in dogbones]]:
                if seen.setdefault(group, split) != split:
                    raise ValueError(f"El grupo {group} aparece en más de una partición.")
            image_target = work / split / "images" / image.relative_to(source / folder / "images")
            label_target = work / split / "labels" / key.parent / (key.name + ".txt")
            image_target.parent.mkdir(parents=True, exist_ok=True)
            label_target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(image, image_target)
            label_target.write_text("".join("0 " + " ".join(points) + "\n" for points in crack), encoding="utf-8")
            row.update(derived_image=image_target.relative_to(work).as_posix(),
                       action="remapped_crack" if polygons else "confirmed_background",
                       detail=f"removed_duplicates={len(duplicates)}" if duplicates else "")
            counts[split] += 1

    independent = []
    for digest in sorted(holdout):
        entries = by_hash[digest]
        first = entries[0]
        image = first["path"]
        validate_image(image)
        target = work / "independent" / "images" / f"{digest}{image.suffix.lower()}"
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(image, target)
        label = annotations / f"{digest}.txt" if annotations else None
        state = "pending"
        if label and label.is_file():
            instances = polygon_classes(label, 1)
            if instances or digest in confirmed:
                label_target = work / "independent" / "labels" / label.name
                label_target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(label, label_target)
                state = "annotated" if instances else "confirmed_background"
        for entry in entries:
            independent.append({"sha256": digest, "source_path": entry["path"].relative_to(photos).as_posix(),
                                "source_dogbone": entry["dogbone"], "mix": entry["mix"],
                                "attribution": "pending" if len(entries) > 1 else entry["dogbone"],
                                "derived_image": target.relative_to(work).as_posix(),
                                "expected_label": f"{digest}.txt", "status": state})
    if not all(counts[s] for s in SPLIT_NAMES):
        raise ValueError(f"Partición vacía: {dict(counts)}")
    splits = {s: f"{s}/images" for s in SPLIT_NAMES}
    if independent and all(row["status"] != "pending" for row in independent):
        (work / "independent.yaml").write_text(config_text({**splits, "test": "independent/images"}), encoding="utf-8")
    write_csv(work / "manifest.csv", manifest, list(manifest[0]))
    write_csv(work / "independent_inventory.csv", independent, list(independent[0]))
    pending = [row for row in independent if row["status"] == "pending"]
    write_csv(work / "independent_pending.csv", pending, list(independent[0]))
    (work / "data.yaml").write_text(config_text(splits), encoding="utf-8")
    print(f"{dict(counts)}; prueba independiente: {len(holdout)} fotos únicas, {len({r['sha256'] for r in pending})} pendientes.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "dataset")
    parser.add_argument("--zip", type=Path, help="Usar el ZIP original como alternativa a --source.")
    parser.add_argument("--output", type=Path, default=DESTINATION)
    parser.add_argument("--photos", type=Path, default=PROTECTED)
    parser.add_argument("--independent-labels", type=Path)
    parser.add_argument("--confirmed-backgrounds", type=Path, help="Archivo con un SHA-256 confirmado por línea.")
    args = parser.parse_args()
    try:
        target = output_path(args.output)
        if target.exists():
            raise ValueError(f"Ya existe {target}; indica otra salida.")
        confirmed = (set(args.confirmed_backgrounds.read_text(encoding="utf-8-sig").lower().split())
                     if args.confirmed_backgrounds else set())
        if any(not re.fullmatch("[a-f0-9]{64}", digest) for digest in confirmed):
            raise ValueError("Cada línea de fondos confirmados debe tener un SHA-256.")
        target.mkdir(parents=True, exist_ok=False)
        try:
            if args.zip:
                with TemporaryDirectory(prefix=".prepare-", dir=target.parent) as temporary:
                    source = Path(temporary)
                    extract_zip(args.zip, source)
                    build(source, target, args.photos.resolve(), args.independent_labels, confirmed)
            else:
                build(args.source.resolve(), target, args.photos.resolve(), args.independent_labels, confirmed)
        except BaseException:
            rmtree(target)
            raise
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
