"""Infer binary masks and measure cracks on local photos."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from derive_data import DOGBONE
from local_paths import PROTECTED, ROOT, output_path, sha256, write_csv, write_json
from mask_io import predict_instances, read_image, width_from_mask, write_png
from prepare_data import IMAGE_SUFFIXES
from train import IMAGE_SIZE, load_segment_model, select_device

FIELDS = [
    "mezcla", "dogbone", "indice_foto", "posicion_mm", "imagen", "ruta_imagen", "ruta_relativa",
    "sha256_imagen", "estado", "atribucion", "clase", "indice_prediccion", "confianza", "ruta_mascara",
    "ancho_imagen_px", "alto_imagen_px", "area_union_px2", "metodo_ancho", "ancho_grieta_media_px",
    "ancho_grieta_mediana_px", "ancho_grieta_max_px", "area_mascara_px2", "longitud_esqueleto_px",
    "ancho_grieta_media_mm", "ancho_grieta_mediana_mm", "ancho_grieta_max_mm", "error",
]


def discover(source: Path, output: Path, step: float | None, start: float, length: float) -> list[dict]:
    folder = source if source.is_dir() else source.parent
    paths = sorted(source.rglob("*")) if source.is_dir() else [source]
    positions = defaultdict(int)
    rows = []
    for path in paths:
        relative = path.relative_to(folder)
        if (not path.is_file() or path.suffix.lower() not in IMAGE_SUFFIXES or path.is_relative_to(output)
                or {"resultados_crack", "resultados_crack_global"}.intersection(relative.parts[:-1])):
            continue
        candidates = (source, *path.parents) if source.is_dir() else tuple(path.parents)
        dogbone = next((p.name for p in candidates if DOGBONE.fullmatch(p.name)), "")
        match = DOGBONE.fullmatch(dogbone)
        index = positions[path.parent]
        positions[path.parent] += 1
        position = start + index * step if step is not None and dogbone and source.is_dir() else None
        if position is not None and not 0 <= position <= length:
            position = None
        row = {"mezcla": match[1] if match else "", "dogbone": dogbone,
               "indice_foto": index if source.is_dir() else None, "posicion_mm": position,
               "imagen": path.name, "ruta_imagen": str(path), "ruta_relativa": relative.as_posix()}
        try:
            row["sha256_imagen"] = sha256(path)
        except OSError as exc:
            row.update(estado="error", error=str(exc))
        rows.append(row)
    return rows


def infer(args) -> None:
    source = args.source.resolve()
    output = output_path(args.output)
    if output.exists():
        raise ValueError(f"Ya existe {output}; indica otra salida.")
    weights = args.weights.resolve()
    model = load_segment_model(weights)
    digest = sha256(weights)
    threshold = args.conf
    if args.threshold:
        settings = json.loads(args.threshold.read_text(encoding="utf-8"))
        if settings["checkpoint_sha256"] != digest or settings["imgsz"] != args.imgsz:
            raise ValueError("El umbral no corresponde al checkpoint o la resolución solicitada.")
        threshold = float(settings["threshold"])
    if not 0 < threshold <= 1:
        raise ValueError("La confianza debe estar en (0, 1].")
    photos = discover(source, output, args.step_mm, args.start_mm, args.test_length_mm)
    if not photos:
        raise ValueError(f"No se encontraron fotos en {source}.")
    duplicates = defaultdict(list)
    for photo in photos:
        duplicates[photo.get("sha256_imagen") or photo["ruta_relativa"]].append(photo)
    groups = list(duplicates.values())[:args.limit]
    photos = [photo for group in groups for photo in group]
    device = select_device(args.device)
    output.mkdir(parents=True, exist_ok=False)
    reports = []
    for group in groups:
        photo, *aliases = group
        if photo.get("estado") == "error":
            reports.append(photo)
            continue
        if len(group) > 1:
            dogs = {row["dogbone"] for row in group}
            mixes = {row["mezcla"] for row in group}
            if len(dogs) > 1:
                photo.update(dogbone="", atribucion="pendiente", posicion_mm=None)
            if len(mixes) > 1:
                photo["mezcla"] = ""
            reports.extend({**alias, "estado": "duplicada", "atribucion": photo.get("atribucion", "")} for alias in aliases)
        path = Path(photo["ruta_imagen"])
        try:
            image = read_image(path)
            height, width = image.shape[:2]
            photo.update(ancho_imagen_px=width, alto_imagen_px=height)
            # Ultralytics NMS uses strict >. Include predictions equal to the frozen F2 threshold.
            floor = float(np.nextafter(np.float32(threshold), np.float32(0)))
            result, instances = predict_instances(model, image, imgsz=args.imgsz, device=device, conf=floor)
            union = np.zeros((height, width), dtype=bool)
            detections = []
            for index, confidence, cls, mask in instances:
                if confidence < threshold:
                    continue
                union |= mask
                relative = Path(photo["ruta_relativa"])
                mask_path = output / "masks" / relative.parent / f"{relative.name}.{index:03d}.png"
                write_png(mask_path, mask.astype(np.uint8) * 255)
                detections.append({"estado": "deteccion", "clase": result.names[cls],
                                   "indice_prediccion": index, "confianza": confidence,
                                   "ruta_mascara": mask_path.relative_to(output).as_posix(),
                                   **width_from_mask(mask)})
                if args.overlays:
                    image[mask] = image[mask] // 2 + np.array([0, 127, 0], dtype=np.uint8)
            if args.overlays:
                write_png(output / "overlays" / (photo["ruta_relativa"] + ".png"), image)
            photo["area_union_px2"] = int(union.sum())
            reports.extend({**photo, **detection} for detection in (detections or [{"estado": "sin_detecciones"}]))
        except (OSError, ValueError, RuntimeError) as exc:
            reports.append({**photo, "estado": "error", "error": str(exc)})
    write_csv(output / "mediciones_crack.csv", reports, FIELDS)
    write_json(output / "inference.json", {"source": str(source), "checkpoint": str(weights), "checkpoint_sha256": digest,
                                           "imgsz": args.imgsz, "confidence": threshold, "step_mm": args.step_mm,
                                           "test_length_mm": args.test_length_mm, "input_files": len(photos),
                                           "unique_photos": len(groups)})
    errors = sum(row["estado"] == "error" for row in reports)
    print(f"{len(photos)} archivos, {len(groups)} fotos únicas, {errors} errores; {output}")
    if errors:
        raise ValueError(f"Consulta las filas con estado=error en {output / 'mediciones_crack.csv'}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROTECTED)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    parser.add_argument("--device", choices=("cuda:0", "cpu"), default="cuda:0")
    point = parser.add_mutually_exclusive_group(required=True)
    point.add_argument("--conf", type=float)
    point.add_argument("--threshold", type=Path)
    parser.add_argument("--step-mm", type=float, help="Avance entre fotos para posición longitudinal.")
    parser.add_argument("--start-mm", type=float, default=0.0)
    parser.add_argument("--test-length-mm", type=float, default=100.0)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--overlays", action="store_true")
    args = parser.parse_args()
    if (args.imgsz < 32 or args.imgsz % 32 or args.limit is not None and args.limit < 1
            or args.step_mm is not None and not (0 < args.step_mm <= args.test_length_mm)
            or not 0 <= args.start_mm <= args.test_length_mm):
        parser.error("Revisa --imgsz, --limit y los parámetros de posición.")
    try:
        infer(args)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
