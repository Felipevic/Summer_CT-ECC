"""Evaluate YOLO11 segmentation and save mask overlays."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

import cv2
import yaml

from prepare_data import DATA_YAML, IMAGE_SUFFIXES, ROOT, index_files, load_dataset
from train import BEST_WEIGHTS, IMAGE_SIZE, select_device

if TYPE_CHECKING:
    from ultralytics import YOLO
    from ultralytics.utils.metrics import SegmentMetrics


def print_metrics(metrics: SegmentMetrics, split: str) -> None:
    print(f"Métricas ({split})")
    print(f"{'Tipo':<8} {'mAP50':>10} {'mAP50-95':>10} {'Precision':>10} {'Recall':>10}")
    for name, metric in (("Box", metrics.box), ("Mask", metrics.seg)):
        print(f"{name:<8} {metric.map50:10.4f} {metric.map:10.4f} "
              f"{metric.mp:10.4f} {metric.mr:10.4f}")


def save_predictions(
    model: YOLO, images: Path, output: Path, *, imgsz: int, device: str, conf: float,
) -> None:
    sources = index_files(images, IMAGE_SUFFIXES)
    if not sources:
        raise ValueError(f"No hay imágenes para inferencia en {images}.")
    for key, image in sources.items():
        result = model.predict(
            source=str(image), imgsz=imgsz, device=device, conf=conf,
            retina_masks=True, verbose=False,
        )[0]
        target = output / key.parent / f"{key.name}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        ok, encoded = cv2.imencode(".png", result.plot(boxes=False))
        if not ok:
            raise OSError(f"No se pudo codificar {target}.")
        encoded.tofile(target)
    print(f"{len(sources)} predicciones guardadas en {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_YAML)
    parser.add_argument("--weights", type=Path, default=BEST_WEIGHTS)
    parser.add_argument("--split", choices=("val", "test"), help="Split para métricas; test si existe.")
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    parser.add_argument("--conf", type=float, default=0.25, help="Confianza solo para visualización.")
    args = parser.parse_args()
    if args.imgsz < 32 or args.imgsz % 32 or not 0.0 <= args.conf <= 1.0:
        parser.error("--imgsz debe ser múltiplo positivo de 32 y --conf estar en [0, 1].")
    data_yaml = args.data.resolve()
    try:
        dataset = load_dataset(data_yaml)
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.exit(1, f"Error: {error}\n")
    prediction_split = "test" if "test" in dataset.splits else "val"
    split = args.split or prediction_split
    if split not in dataset.splits:
        parser.error(f"El YAML no define el split {split}.")
    weights = args.weights.resolve()
    if not weights.is_file():
        parser.error(f"No existe el checkpoint {weights}.")

    from ultralytics import YOLO

    device, _ = select_device()
    model = YOLO(str(weights))
    if model.task != "segment":
        parser.error(f"El checkpoint debe ser de segmentación: {weights}.")
    outputs = ROOT / "outputs"
    metrics = model.val(
        data=str(data_yaml), split=split, imgsz=args.imgsz, batch=4, device=device,
        project=str(outputs), name="evaluation", plots=False,
    )
    print_metrics(metrics, split)
    save_predictions(
        model, dataset.splits[prediction_split], outputs / "predictions" / prediction_split,
        imgsz=args.imgsz, device=device, conf=args.conf,
    )


if __name__ == "__main__":
    main()
