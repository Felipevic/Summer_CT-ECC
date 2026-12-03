"""Train YOLO11 instance segmentation on ECC Cracks."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from prepare_data import DATA_YAML, ROOT, SEED, load_dataset, validate_dataset

IMAGE_SIZE = 1024
RUNS = ROOT / "runs" / "segment"
RUN_NAME = "ecc_cracks"
BEST_WEIGHTS = RUNS / RUN_NAME / "weights" / "best.pt"


def select_device() -> tuple[str, int]:
    import torch

    if torch.cuda.is_available():
        return "cuda:0", -1
    if torch.backends.mps.is_available():
        return "mps", 4  # Ultralytics AutoBatch profiles CUDA only.
    return "cpu", 4


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_YAML)
    parser.add_argument("--model-size", choices=("n", "s"), default="n")
    parser.add_argument("--epochs", type=int, default=150)
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    parser.add_argument("--batch", type=int, help="Sobrescribe el batch seleccionado por hardware.")
    parser.add_argument("--run-name", default=RUN_NAME, help="Nombre para un entrenamiento nuevo.")
    parser.add_argument("--dry-run", action="store_true", help="Valida datos sin cargar el modelo.")
    args = parser.parse_args()
    if args.epochs < 1 or args.imgsz < 32 or args.imgsz % 32:
        parser.error("--epochs debe ser positivo y --imgsz un múltiplo positivo de 32.")
    if args.batch is not None and args.batch < 1:
        parser.error("--batch debe ser positivo.")
    if Path(args.run_name).name != args.run_name or args.run_name in {"", ".", ".."}:
        parser.error("--run-name debe ser un nombre de carpeta.")
    data_yaml = args.data.resolve()
    try:
        validate_dataset(load_dataset(data_yaml))
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.exit(1, f"Error: {error}\n")
    if args.dry_run:
        print("Integridad verificada. Dry-run completado.")
        return

    from ultralytics import YOLO

    run_dir = RUNS / args.run_name
    if run_dir.exists():
        parser.error(f"Ya existe {run_dir}. Usa otro --run-name para conservar esa corrida.")
    device, batch = select_device()
    batch = args.batch if args.batch is not None else batch
    weights = ROOT / f"yolo11{args.model_size}-seg.pt"
    print(f"Entrenamiento con {weights.name}, dispositivo={device}, batch={batch}.")
    model = YOLO(str(weights), task="segment")
    model.train(
        data=str(data_yaml),
        device=device,
        batch=batch,
        imgsz=args.imgsz,
        epochs=args.epochs,
        patience=30,
        seed=SEED,
        deterministic=True,
        degrees=15.0,
        scale=0.3,
        fliplr=0.5,
        flipud=0.5,
        mosaic=0.5,
        close_mosaic=15,
        hsv_h=0.015,
        hsv_s=0.3,
        hsv_v=0.3,
        project=str(RUNS),
        name=args.run_name,
        save=True,
    )
    best = Path(model.trainer.best)
    if not best.is_file():
        parser.exit(1, f"Error: no se generó el checkpoint {best}.\n")
    print(f"Mejor checkpoint guardado en {best}")


if __name__ == "__main__":
    main()
