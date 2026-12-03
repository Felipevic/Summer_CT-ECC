"""Prepare and validate a Roboflow YOLO instance-segmentation dataset."""

from __future__ import annotations

import argparse
import math
import random
import shutil
import stat
from collections import Counter
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

import cv2
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "dataset"
DATA_YAML = DATA_DIR / "data.yaml"
SEED = 42
IMAGE_SUFFIXES = {".bmp", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
SPLIT_NAMES = ("train", "val", "test")
Pair = tuple[Path, Path]


@dataclass(frozen=True)
class Dataset:
    names: list[str]
    splits: dict[str, Path]


def find_zip() -> Path:
    folders = (Path.cwd(), Path.cwd() / "data", ROOT, ROOT / "data")
    archives = sorted({path.resolve() for folder in folders for path in folder.glob("*.zip")})
    if len(archives) != 1:
        found = ", ".join(str(path) for path in archives) or "ninguno"
        raise ValueError(f"Se esperaba un ZIP; encontrados: {found}. Indica --zip.")
    return archives[0]


def extract_zip(source: Path, destination: Path) -> None:
    with ZipFile(source) as archive:
        for entry in archive.infolist():
            relative = PurePosixPath(entry.filename)
            if (
                not relative.parts
                or relative.is_absolute()
                or ".." in relative.parts
                or any(character in entry.filename for character in "\\:")
                or stat.S_ISLNK(entry.external_attr >> 16)
            ):
                raise ValueError(f"Ruta no válida en el ZIP: {entry.filename}")
            target = destination.joinpath(*relative.parts)
            if entry.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            if target.exists():
                # Roboflow can emit several identical copies of data.yaml.
                if target.name == "data.yaml" and target.read_bytes() == archive.read(entry):
                    continue
                raise ValueError(f"Entrada duplicada en el ZIP: {entry.filename}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as member, target.open("xb") as output:
                shutil.copyfileobj(member, output)


def load_yaml(path: Path) -> dict[str, object]:
    data = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"YAML inválido: {path}")
    return data


def class_names(data: dict[str, object]) -> list[str]:
    names = data.get("names")
    if isinstance(names, dict):
        if set(names) != set(range(len(names))):
            raise ValueError("Los IDs en names deben ser enteros consecutivos desde 0.")
        names = [names[index] for index in range(len(names))]
    if not isinstance(names, list) or not names or any(
        not isinstance(name, str) or not name.strip() for name in names
    ):
        raise ValueError("Define los nombres de las clases en data.yaml o con --names.")
    if len(set(names)) != len(names) or data.get("nc", len(names)) != len(names):
        raise ValueError("nc debe coincidir con la cantidad de nombres de clase únicos.")
    return names


def load_dataset(data_yaml: Path) -> Dataset:
    data = load_yaml(data_yaml)
    root_value = data.get("path", ".")
    if not isinstance(root_value, str):
        raise ValueError("path debe ser un directorio.")
    root = data_yaml.parent / root_value
    splits: dict[str, Path] = {}
    for name in SPLIT_NAMES:
        image_dir = data.get(name)
        if name == "test" and image_dir is None:
            continue
        if not isinstance(image_dir, str) or not image_dir:
            raise ValueError(f"Falta la ruta para {name} en {data_yaml}.")
        splits[name] = (root / image_dir).resolve()
    if len(set(splits.values())) != len(splits):
        raise ValueError("Cada split debe tener un directorio de imágenes distinto.")
    return Dataset(class_names(data), splits)


def index_files(folder: Path, suffixes: set[str], *, flat: bool = False) -> dict[Path, Path]:
    if not folder.is_dir():
        raise ValueError(f"No existe el directorio {folder}.")
    index: dict[Path, Path] = {}
    paths = folder.iterdir() if flat else folder.rglob("*")
    for path in sorted(paths):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        if flat and path.name in {"README.roboflow.txt", "README.dataset.txt"}:
            continue
        key = path.relative_to(folder).with_suffix("")
        if key in index:
            raise ValueError(f"Nombre ambiguo en {folder}: {key}")
        index[key] = path
    return index


def pair_files(images: Path, labels: Path, *, flat: bool = False) -> list[Pair]:
    image_index = index_files(images, IMAGE_SUFFIXES, flat=flat)
    label_index = index_files(labels, {".txt"}, flat=flat)
    missing = image_index.keys() - label_index.keys()
    orphaned = label_index.keys() - image_index.keys()
    if missing or orphaned:
        raise ValueError(
            f"{images}: {len(missing)} imágenes sin etiqueta "
            f"({', '.join(map(str, sorted(missing)[:5]))}) y "
            f"{len(orphaned)} etiquetas sin imagen "
            f"({', '.join(map(str, sorted(orphaned)[:5]))})."
        )
    if not image_index:
        raise ValueError(f"No hay imágenes en {images}.")
    return [(image, label_index[key]) for key, image in image_index.items()]


def polygon_classes(label: Path, class_count: int) -> Counter[int]:
    counts: Counter[int] = Counter()
    for line_number, line in enumerate(label.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue  # YOLO uses empty files for explicit background images.
        class_id, *coordinates = line.split()
        location = f"{label}:{line_number}"
        if not class_id.isascii() or not class_id.isdecimal() or int(class_id) >= class_count:
            raise ValueError(f"{location}: ID de clase inválido ({class_id}).")
        if len(coordinates) < 6 or len(coordinates) % 2:
            raise ValueError(f"{location}: se requieren al menos tres pares x y.")
        try:
            values = [float(value) for value in coordinates]
        except ValueError as error:
            raise ValueError(f"{location}: coordenadas no numéricas.") from error
        if any(not 0.0 <= value <= 1.0 for value in values):
            raise ValueError(f"{location}: coordenadas no finitas o fuera de [0, 1].")
        points = list(zip(values[::2], values[1::2]))
        origin_x, origin_y = points[0]
        twice_area = math.fsum(
            (x - origin_x) * (next_y - origin_y) - (next_x - origin_x) * (y - origin_y)
            for (x, y), (next_x, next_y) in zip(points, points[1:])
        )
        if len(set(points)) < 3 or twice_area == 0:
            raise ValueError(f"{location}: polígono degenerado (área cero).")
        counts[int(class_id)] += 1
    return counts


def validate_image(image: Path) -> None:
    raw = image.read_bytes()
    if not raw or (image.suffix.lower() in {".jpg", ".jpeg"} and not raw.endswith(b"\xff\xd9")):
        raise ValueError(f"Imagen vacía o JPEG truncado: {image}")
    # imdecode supports paths containing Unicode on Windows.
    decoded = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if decoded is None or min(decoded.shape[:2]) < 10:
        raise ValueError(f"Imagen ilegible o menor de 10 píxeles por lado: {image}")


def validate_dataset(dataset: Dataset, *, exclude_invalid_train: bool = False) -> None:
    exclusions: list[Pair] = []
    errors: list[str] = []
    for split, images in dataset.splits.items():
        if images.name != "images":
            raise ValueError(f"{split} debe apuntar a una carpeta images: {images}")
        pairs = pair_files(images, images.with_name("labels"))
        instances: Counter[int] = Counter()
        backgrounds = valid = 0
        for image, label in pairs:
            try:
                if label.name != image.with_suffix(".txt").name:
                    raise ValueError(f"Nombre de etiqueta incompatible con YOLO: {label}")
                validate_image(image)
                counts = polygon_classes(label, len(dataset.names))
            except (ValueError, OSError, cv2.error) as error:
                if exclude_invalid_train and split == "train":
                    print(f"Se excluye {image.name} de la copia local: {error}")
                    exclusions.append((image, label))
                else:
                    errors.append(str(error))
                continue
            valid += 1
            backgrounds += not counts
            instances.update(counts)
        print(f"{split}: {valid}/{len(pairs)} pares válidos, {backgrounds} fondos, "
              f"{sum(instances.values())} polígonos.")
        print("  Por clase: " + ", ".join(
            f"{name}={instances[index]}" for index, name in enumerate(dataset.names)
        ))
        if split == "train" and not instances:
            errors.append("train debe contener al menos un polígono válido.")
    if errors:
        raise ValueError("Falló la validación:\n  " + "\n  ".join(errors))
    for image, label in exclusions:
        image.unlink()
        label.unlink()


def existing_splits(root: Path) -> dict[str, Path]:
    aliases = {"train": ("train",), "val": ("val", "valid"), "test": ("test",)}
    splits: dict[str, Path] = {}
    for name, candidates in aliases.items():
        folders = [root / candidate for candidate in candidates if (root / candidate).exists()]
        if len(folders) > 1:
            raise ValueError(f"Hay más de una carpeta para {name}: {folders}")
        if folders:
            splits[name] = folders[0] / "images"
    if splits and not {"train", "val"}.issubset(splits):
        raise ValueError("Un dataset dividido requiere train y val (o valid).")
    return splits


def split_flat_dataset(root: Path) -> dict[str, Path]:
    flat = not (root / "images").exists() and not (root / "labels").exists()
    images = root if flat else root / "images"
    labels = root if flat else root / "labels"
    pairs = pair_files(images, labels, flat=flat)
    if len(pairs) < 3:
        raise ValueError("Se requieren al menos tres imágenes para crear tres splits.")
    random.Random(SEED).shuffle(pairs)
    # Round the holdout sizes and retain at least one image in each split.
    test_size = max(1, round(len(pairs) * 0.05))
    val_size = max(1, round(len(pairs) * 0.15))
    train_size = len(pairs) - val_size - test_size
    val_end = train_size + val_size
    groups = (pairs[:train_size], pairs[train_size:val_end], pairs[val_end:])
    splits = {name: root / name / "images" for name in SPLIT_NAMES}
    for name, group in zip(SPLIT_NAMES, groups):
        for image, label in group:
            for source, source_root, folder in ((image, images, "images"), (label, labels, "labels")):
                target = root / name / folder / source.relative_to(source_root)
                target.parent.mkdir(parents=True, exist_ok=True)
                source.rename(target)
    return splits


def prepare(
    source: Path, destination: Path, names: list[str] | None, *, dry_run: bool,
    exclude_invalid_train: bool,
) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".ecc-", dir=destination.parent) as staging:
        extracted = Path(staging)
        extract_zip(source, extracted)
        children = list(extracted.iterdir())
        root = children[0] if len(children) == 1 and children[0].is_dir() else extracted
        original_yaml = root / "data.yaml"
        metadata = load_yaml(original_yaml) if original_yaml.is_file() else {}
        if names is not None:
            metadata["names"] = names
        classes = class_names(metadata)
        splits = existing_splits(root) or split_flat_dataset(root)
        validate_dataset(Dataset(classes, splits), exclude_invalid_train=exclude_invalid_train)
        if dry_run:
            return
        paths = {
            split: (destination / splits[split].relative_to(root)).as_posix() if split in splits else None
            for split in SPLIT_NAMES
        }
        config = {"path": destination.as_posix(), **paths, "nc": len(classes), "names": classes}
        original_yaml.write_text(
            yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )
        root.rename(destination)
    print(f"Dataset preparado en {destination / 'data.yaml'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="Ruta del ZIP de Roboflow.")
    parser.add_argument("--dataset-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--names", nargs="+", help="Nombres de clase explícitos en orden de ID.")
    parser.add_argument("--dry-run", action="store_true", help="Valida sin escribir el dataset final.")
    parser.add_argument(
        "--exclude-invalid-train", action="store_true",
        help="Excluye pares inválidos de train solo al crear una nueva copia local.",
    )
    args = parser.parse_args()
    destination = args.dataset_dir.resolve()
    try:
        if destination.exists():
            if args.zip or args.exclude_invalid_train or args.names:
                raise ValueError(f"Ya existe {destination}. Para otra copia, indica --dataset-dir.")
            validate_dataset(load_dataset(destination / "data.yaml"))
        else:
            prepare(
                args.zip or find_zip(), destination, args.names, dry_run=args.dry_run,
                exclude_invalid_train=args.exclude_invalid_train,
            )
    except (OSError, ValueError, BadZipFile, yaml.YAMLError) as error:
        parser.exit(1, f"Error: {error}\n")
    print("Integridad verificada.")


if __name__ == "__main__":
    main()
