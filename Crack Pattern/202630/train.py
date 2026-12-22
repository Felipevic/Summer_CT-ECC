'''Train or resume YOLO11 instance segmentation on the local ECC dataset.'''
from __future__ import annotations

import argparse
import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
import re
import subprocess

from derive_data import DESTINATION
from local_paths import PROTECTED, ROOT, output_path, sha256, write_json
from prepare_data import SEED, load_dataset, pair_files, validate_dataset

IMAGE_SIZE = 1024
RUNS = ROOT / "runs" / "segment"
RUN_NAME = "vicente_yolo11n_1024"
BEST_WEIGHTS = RUNS / RUN_NAME / "weights" / "best.pt"


def select_device(request: str = "cuda:0") -> str:
    import torch

    if request == "cpu":
        return request
    if not torch.cuda.is_available():
        raise ValueError("CUDA no está disponible. Comprueba el driver NVIDIA y las ruedas de PyTorch CUDA.")
    try:
        result = torch.ones(4, device=request).sum().item()
        if result != 4:
            raise ValueError(f"Resultado CUDA inesperado: {result}")
    except RuntimeError as exc:
        raise ValueError(f"Falló la operación de verificación en {request}: {exc}") from exc
    print(f"{torch.cuda.get_device_name(0)}, CUDA {torch.version.cuda}, suma en CUDA={result:.0f}.")
    return request


def checked_dataset(data_yaml: Path):
    dataset = load_dataset(data_yaml)
    for images in dataset.splits.values():
        # Ultralytics can create label caches and repair invalid JPEGs in place.
        for directory in (images, images.with_name("labels")):
            if directory.resolve().is_relative_to(PROTECTED):
                raise ValueError("Se requiere una copia local para train/val/test fuera de 202610.")
            if any(p.resolve().is_relative_to(PROTECTED) for p in directory.rglob("*")):
                raise ValueError(f"El dataset contiene enlaces a 202610: {directory}")
    return dataset


def dataset_identity(data_yaml: Path, dataset) -> dict:
    contents = hashlib.sha256()
    for split, images in sorted(dataset.splits.items()):
        for image, label in pair_files(images, images.with_name("labels")):
            contents.update(f"{split}/{image.relative_to(images).as_posix()}\n"
                            f"{sha256(image)}\n{sha256(label)}\n".encode())
    manifest = data_yaml.with_name("manifest.csv")
    return {"yaml_sha256": sha256(data_yaml), "files_sha256": contents.hexdigest(),
            "manifest_sha256": sha256(manifest) if manifest.is_file() else None,
            "names": dataset.names}


def load_segment_model(weights: Path, size: str | None = None):
    from ultralytics import YOLO

    if weights.suffix.lower() != ".pt" or not weights.is_file():
        raise ValueError(f"Se requiere un checkpoint .pt local: {weights}")
    model = YOLO(str(weights))
    if model.task != "segment":
        raise ValueError(f"El checkpoint debe ser de segmentación: {weights}")
    yaml = model.model.yaml
    if size and ("yolo11" not in Path(yaml.get("yaml_file", "")).name.lower() or yaml.get("scale") != size):
        raise ValueError(f"El checkpoint no corresponde a YOLO11{size}-seg: {weights}")
    return model


def git_output(*args: str) -> str | None:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def train(args, data_yaml: Path, dataset) -> None:
    import torch
    import ultralytics
    from ultralytics.utils.downloads import attempt_download_asset

    from cross_attention import CrossAttentionTrainer

    identity = dataset_identity(data_yaml, dataset)
    device = select_device()
    torch.cuda.reset_peak_memory_stats()
    if args.resume:
        weights = output_path(args.resume)
        run_dir = weights.parent.parent
        if weights.name != "last.pt" or weights.parent.name != "weights" or run_dir.parent != RUNS:
            raise ValueError("--resume requiere runs/segment/<corrida>/weights/last.pt.")
        provenance_file = run_dir / "provenance.json"
        provenance = json.loads(provenance_file.read_text(encoding="utf-8"))
        if provenance["dataset"] != identity:
            raise ValueError("El dataset o su manifiesto cambió desde el inicio de esta corrida.")
        model = load_segment_model(weights, provenance["model_size"])
        state = model.ckpt
        completed = state.get("epoch", -1) + 1
        if not state.get("optimizer") or not 0 < completed < state["train_args"]["epochs"]:
            raise ValueError("last.pt no tiene estado reanudable. Usa --initial-weights para una corrida nueva.")
        print(f"Reanudando {run_dir.name} desde la época {completed + 1}.")
        provenance.setdefault("resumes", []).append(
            {"completed_epoch": completed, "checkpoint_sha256": sha256(weights), "code_revision": git_output("rev-parse", "HEAD")})
        write_json(provenance_file, provenance)
        trainer = CrossAttentionTrainer if model.model.yaml.get("ecc_cross_attention") else None
        model.train(trainer=trainer, resume=True, data=str(data_yaml), device=device, save_dir=str(run_dir))
    else:
        run_dir = output_path(RUNS / args.run_name)
        if run_dir.exists():
            raise ValueError(f"Ya existe {run_dir}. Usa otro --run-name.")
        if args.initial_weights:
            weights = args.initial_weights.resolve()
        else:
            weights = Path(attempt_download_asset(str(output_path(ROOT / f"yolo11{args.model_size}-seg.pt")))).resolve()
        model = load_segment_model(weights, args.model_size)
        use_cross_attention = args.cross_attention or model.model.yaml.get("ecc_cross_attention", False)
        trainer = CrossAttentionTrainer if use_cross_attention else None
        run_dir.mkdir(parents=True, exist_ok=False)
        provenance_file = run_dir / "provenance.json"
        provenance = {
            "code_revision": git_output("rev-parse", "HEAD"),
            "code_changes": git_output("status", "--porcelain"),
            "dataset_yaml": str(data_yaml), "dataset": identity, "model_size": args.model_size,
            "cross_attention": use_cross_attention,
            "initial_weights": str(weights), "initial_sha256": sha256(weights),
            "initial_source": "local" if args.initial_weights else "Ultralytics official release",
            "device": torch.cuda.get_device_name(0), "runtime_cuda": torch.version.cuda,
            "python": platform.python_version(), "torch": torch.__version__,
            "ultralytics": ultralytics.__version__,
            "dependencies": sorted(f"{dist.metadata['Name']}=={dist.version}" for dist in metadata.distributions()),
        }
        write_json(provenance_file, provenance)
        model.train(
            trainer=trainer, data=str(data_yaml), device=device, batch=args.batch, imgsz=args.imgsz,
            epochs=args.epochs, patience=30, seed=SEED, deterministic=True, amp=True,
            degrees=15.0, scale=0.3, fliplr=0.5, flipud=0.5, mosaic=0.5,
            close_mosaic=min(15, max(0, args.epochs - 1)), hsv_h=0.015, hsv_s=0.3, hsv_v=0.3,
            project=str(RUNS), name=args.run_name, exist_ok=True, save=True,
            fraction=args.fraction, workers=args.workers, plots=False,
        )
    required = [run_dir / "weights" / name for name in ("best.pt", "last.pt")]
    required += [run_dir / name for name in ("args.yaml", "results.csv")]
    if missing := [str(path) for path in required if not path.is_file()]:
        raise ValueError(f"Faltan artefactos de entrenamiento: {', '.join(missing)}")
    provenance["best_sha256"] = sha256(required[0])
    provenance["effective_batch"] = model.trainer.batch_size
    provenance["effective_amp"] = bool(model.trainer.amp)
    provenance["cuda_peak_allocated_mib"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
    provenance["cuda_peak_reserved_mib"] = round(torch.cuda.max_memory_reserved() / 2**20, 1)
    write_json(provenance_file, provenance)
    print(f"Pesos: {required[0]}; VRAM reservada por PyTorch: {provenance['cuda_peak_reserved_mib']} MiB.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DESTINATION / "data.yaml")
    parser.add_argument("--model-size", choices=("n", "s"), default="n")
    parser.add_argument("--epochs", type=int, default=150)
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    parser.add_argument("--batch", type=int, default=2)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--fraction", type=float, default=1.0)
    parser.add_argument("--run-name", default=RUN_NAME)
    parser.add_argument("--cross-attention", action="store_true", help="Activa atención cruzada P4/P5 en una corrida nueva.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--initial-weights", type=Path, help="Checkpoint YOLO11-seg para una corrida nueva.")
    mode.add_argument("--resume", type=Path, help="last.pt de una corrida interrumpida.")
    mode.add_argument("--dry-run", action="store_true", help="Valida datos sin cargar el modelo.")
    args = parser.parse_args()
    if args.resume and args.cross_attention:
        parser.error("--resume recupera la arquitectura del checkpoint. Omite --cross-attention.")
    if (args.epochs < 1 or args.imgsz < 32 or args.imgsz % 32 or args.batch < 1
            or args.workers < 0 or not 0 < args.fraction <= 1):
        parser.error("Revisa --epochs, --imgsz, --batch, --workers y --fraction.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.run_name):
        parser.error("--run-name debe ser un nombre de carpeta sencillo.")
    try:
        data_yaml = args.data.resolve()
        dataset = checked_dataset(data_yaml)
        validate_dataset(dataset)
        if not args.dry_run:
            train(args, data_yaml, dataset)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
