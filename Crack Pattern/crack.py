from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from inference_sdk import InferenceHTTPClient
from skimage.morphology import skeletonize


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


@dataclass(frozen=True)
class ImageItem:
    path: Path
    mix: str
    dogbone: str
    index: int
    position_mm: float


def natural_sort_key(value: str) -> list[Any]:
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", value)]


def discover_dogbone_images(
    input_root: Path,
    start_mm: float,
    step_mm: float,
    span_positions: bool,
    dogbone_length_mm: float,
) -> list[ImageItem]:
    image_paths = sorted(
        [path for path in input_root.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS],
        key=lambda path: natural_sort_key(str(path.relative_to(input_root))),
    )
    grouped: dict[Path, list[Path]] = {}
    for image_path in image_paths:
        grouped.setdefault(image_path.parent, []).append(image_path)

    items: list[ImageItem] = []
    for folder, folder_images in sorted(grouped.items(), key=lambda pair: natural_sort_key(str(pair[0]))):
        rel_parts = folder.relative_to(input_root).parts if folder != input_root else ()
        mix = rel_parts[0] if len(rel_parts) >= 1 else input_root.name
        dogbone = folder.name
        count = len(folder_images)
        for index, image_path in enumerate(sorted(folder_images, key=lambda path: natural_sort_key(path.name))):
            if span_positions and count > 1:
                position_mm = start_mm + index * dogbone_length_mm / (count - 1)
            else:
                position_mm = start_mm + index * step_mm
            items.append(
                ImageItem(
                    path=image_path,
                    mix=mix,
                    dogbone=dogbone,
                    index=index,
                    position_mm=position_mm,
                )
            )
    return items


def read_image_size(image_path: Path) -> tuple[int, int]:
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"No se pudo leer la imagen: {image_path}")
    height, width = image.shape[:2]
    return width, height


def mm_per_pixel_for_image(
    image_path: Path,
    fixed_mm_per_pixel: float | None,
    image_width_mm: float | None,
    image_height_mm: float | None,
) -> float | None:
    if fixed_mm_per_pixel is not None:
        return fixed_mm_per_pixel
    if image_width_mm is None and image_height_mm is None:
        return None
    width_px, height_px = read_image_size(image_path)
    if image_width_mm is not None:
        return image_width_mm / width_px
    return image_height_mm / height_px


def make_client(api_key: str, api_url: str) -> InferenceHTTPClient:
    return InferenceHTTPClient(api_url=api_url, api_key=api_key)


def run_roboflow(
    client: InferenceHTTPClient,
    image_path: Path,
    workspace: str,
    workflow_id: str,
    model_id: str | None,
    confidence: float,
    iou_threshold: float,
    max_detections: int,
    class_agnostic_nms: bool,
    use_cache: bool,
    workflow_version_id: str | None,
) -> Any:
    if model_id:
        return client.infer(str(image_path), model_id=model_id)

    return client.run_workflow(
        workspace_name=workspace,
        workflow_id=workflow_id,
        images={"image": str(image_path)},
        parameters={
            "confidence": confidence,
            "iou_threshold": iou_threshold,
            "max_detections": max_detections,
            "class_agnostic_nms": class_agnostic_nms,
        },
        use_cache=use_cache,
        workflow_version_id=workflow_version_id,
    )


def is_prediction_list(value: Any) -> bool:
    if not isinstance(value, list) or not value:
        return False
    if not all(isinstance(item, dict) for item in value):
        return False
    prediction_keys = {"points", "x", "y", "width", "height", "confidence", "class", "class_id"}
    return any(bool(prediction_keys.intersection(item.keys())) for item in value)


def find_prediction_lists(value: Any) -> list[list[dict[str, Any]]]:
    lists: list[list[dict[str, Any]]] = []
    seen: set[int] = set()

    def walk(node: Any) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        if is_prediction_list(node):
            lists.append(node)
            return
        if isinstance(node, dict):
            for child in node.values():
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(value)
    return lists


def flatten_predictions(result: Any) -> list[dict[str, Any]]:
    predictions: list[dict[str, Any]] = []
    for prediction_list in find_prediction_lists(result):
        predictions.extend(prediction_list)
    return predictions


def numeric_value(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    return None


def find_scalar_crack_widths(value: Any) -> list[tuple[str, float]]:
    candidates: list[tuple[str, float]] = []
    key_pattern = re.compile(r"(crack|grieta|ancho|width).*(mean|median|max|mm|px|pixel|pix)", re.IGNORECASE)

    def walk(node: Any, prefix: str = "") -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                child_prefix = f"{prefix}.{key}" if prefix else str(key)
                number = numeric_value(child)
                if number is not None and key_pattern.search(child_prefix):
                    candidates.append((child_prefix, number))
                else:
                    walk(child, child_prefix)
        elif isinstance(node, list):
            for index, child in enumerate(node):
                walk(child, f"{prefix}[{index}]")

    walk(value)
    return candidates


def polygon_points(prediction: dict[str, Any]) -> np.ndarray | None:
    points = prediction.get("points")
    if not points:
        return None

    parsed: list[tuple[float, float]] = []
    for point in points:
        if isinstance(point, dict) and "x" in point and "y" in point:
            parsed.append((float(point["x"]), float(point["y"])))
        elif isinstance(point, (list, tuple)) and len(point) >= 2:
            parsed.append((float(point[0]), float(point[1])))

    if len(parsed) < 3:
        return None
    return np.array(parsed, dtype=np.int32)


def width_from_polygon(
    prediction: dict[str, Any],
    image_width: int,
    image_height: int,
) -> dict[str, float | str | None]:
    points = polygon_points(prediction)
    if points is None:
        return {}

    mask = np.zeros((image_height, image_width), dtype=np.uint8)
    cv2.fillPoly(mask, [points], 1)
    mask_bool = mask.astype(bool)
    if not mask_bool.any():
        return {}

    skeleton = skeletonize(mask_bool)
    if not skeleton.any():
        return {}

    distance = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    local_widths = distance[skeleton] * 2.0
    if local_widths.size == 0:
        return {}

    return {
        "metodo_ancho": "mascara_distancia",
        "ancho_grieta_media_px": float(np.mean(local_widths)),
        "ancho_grieta_mediana_px": float(np.median(local_widths)),
        "ancho_grieta_max_px": float(np.max(local_widths)),
        "area_mascara_px2": float(mask_bool.sum()),
        "longitud_esqueleto_px": float(skeleton.sum()),
    }


def width_from_bbox(prediction: dict[str, Any]) -> dict[str, float | str | None]:
    width = numeric_value(prediction.get("width"))
    height = numeric_value(prediction.get("height"))
    if width is None or height is None:
        return {}
    minor_axis = min(width, height)
    return {
        "metodo_ancho": "bbox_eje_menor_aprox",
        "ancho_grieta_media_px": minor_axis,
        "ancho_grieta_mediana_px": minor_axis,
        "ancho_grieta_max_px": minor_axis,
        "bbox_width_px": width,
        "bbox_height_px": height,
    }


def width_from_prediction_fields(prediction: dict[str, Any]) -> dict[str, float | str | None]:
    field_map = {
        "crack_width_mm": "ancho_grieta_media_mm",
        "width_mm": "ancho_grieta_media_mm",
        "mean_width_mm": "ancho_grieta_media_mm",
        "median_width_mm": "ancho_grieta_mediana_mm",
        "max_width_mm": "ancho_grieta_max_mm",
        "crack_width_px": "ancho_grieta_media_px",
        "width_px": "ancho_grieta_media_px",
        "mean_width_px": "ancho_grieta_media_px",
        "median_width_px": "ancho_grieta_mediana_px",
        "max_width_px": "ancho_grieta_max_px",
        "ancho_grieta_mm": "ancho_grieta_media_mm",
        "ancho_mm": "ancho_grieta_media_mm",
        "ancho_grieta_px": "ancho_grieta_media_px",
        "ancho_px": "ancho_grieta_media_px",
    }
    extracted: dict[str, float | str | None] = {}
    for source_key, target_key in field_map.items():
        value = numeric_value(prediction.get(source_key))
        if value is not None:
            extracted[target_key] = value
    if extracted:
        extracted["metodo_ancho"] = "campo_modelo"
    return extracted


def apply_scale(row: dict[str, Any], mm_per_pixel: float | None) -> None:
    row["mm_por_pixel"] = mm_per_pixel
    if mm_per_pixel is None:
        return
    conversions = {
        "ancho_grieta_media_px": "ancho_grieta_media_mm",
        "ancho_grieta_mediana_px": "ancho_grieta_mediana_mm",
        "ancho_grieta_max_px": "ancho_grieta_max_mm",
        "bbox_width_px": "bbox_width_mm",
        "bbox_height_px": "bbox_height_mm",
    }
    for px_key, mm_key in conversions.items():
        value = row.get(px_key)
        if numeric_value(value) is not None and row.get(mm_key) is None:
            row[mm_key] = float(value) * mm_per_pixel


def build_base_row(item: ImageItem, image_path: Path, input_root: Path) -> dict[str, Any]:
    try:
        relative_path = str(image_path.relative_to(input_root))
    except ValueError:
        relative_path = str(image_path)

    return {
        "mezcla": item.mix,
        "dogbone": item.dogbone,
        "indice_foto": item.index,
        "posicion_mm": item.position_mm,
        "imagen": image_path.name,
        "ruta_imagen": str(image_path),
        "ruta_relativa": relative_path,
        "clase": None,
        "confianza": None,
        "metodo_ancho": None,
        "ancho_grieta_media_px": None,
        "ancho_grieta_mediana_px": None,
        "ancho_grieta_max_px": None,
        "ancho_grieta_media_mm": None,
        "ancho_grieta_mediana_mm": None,
        "ancho_grieta_max_mm": None,
        "bbox_width_px": None,
        "bbox_height_px": None,
        "bbox_width_mm": None,
        "bbox_height_mm": None,
        "area_mascara_px2": None,
        "longitud_esqueleto_px": None,
        "mm_por_pixel": None,
        "error": None,
    }


def prediction_to_row(
    item: ImageItem,
    prediction: dict[str, Any],
    prediction_index: int,
    input_root: Path,
    mm_per_pixel: float | None,
) -> dict[str, Any]:
    image_width, image_height = read_image_size(item.path)
    row = build_base_row(item, item.path, input_root)
    row["indice_prediccion"] = prediction_index
    row["clase"] = prediction.get("class") or prediction.get("class_name")
    row["confianza"] = numeric_value(prediction.get("confidence"))

    measurements = width_from_prediction_fields(prediction)
    if not measurements:
        measurements = width_from_polygon(prediction, image_width, image_height)
    if not measurements:
        measurements = width_from_bbox(prediction)
    row.update(measurements)
    apply_scale(row, mm_per_pixel)
    return row


def scalar_widths_to_rows(
    item: ImageItem,
    result: Any,
    input_root: Path,
    mm_per_pixel: float | None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for index, (field, value) in enumerate(find_scalar_crack_widths(result)):
        row = build_base_row(item, item.path, input_root)
        row["indice_prediccion"] = index
        row["metodo_ancho"] = f"campo_resultado:{field}"
        if field.lower().endswith("mm") or ".mm" in field.lower() or "_mm" in field.lower():
            row["ancho_grieta_media_mm"] = value
        else:
            row["ancho_grieta_media_px"] = value
        apply_scale(row, mm_per_pixel)
        rows.append(row)
    return rows


def save_json(result: Any, output_dir: Path, image_path: Path, input_root: Path) -> None:
    relative = image_path.relative_to(input_root)
    json_path = output_dir / "json_roboflow" / relative.with_suffix(".json")
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)


def summarize_results(measurements: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    measurements.to_csv(output_dir / "mediciones_crack.csv", index=False, encoding="utf-8-sig")

    if measurements.empty:
        pd.DataFrame().to_csv(output_dir / "resumen_por_imagen.csv", index=False, encoding="utf-8-sig")
        pd.DataFrame().to_csv(output_dir / "resumen_por_dogbone.csv", index=False, encoding="utf-8-sig")
        return

    numeric_cols = [
        "ancho_grieta_media_px",
        "ancho_grieta_mediana_px",
        "ancho_grieta_max_px",
        "ancho_grieta_media_mm",
        "ancho_grieta_mediana_mm",
        "ancho_grieta_max_mm",
    ]
    for column in numeric_cols:
        if column in measurements:
            measurements[column] = pd.to_numeric(measurements[column], errors="coerce")

    image_summary = (
        measurements.groupby(["mezcla", "dogbone", "indice_foto", "posicion_mm", "imagen"], dropna=False)
        .agg(
            n_predicciones=("indice_prediccion", "count"),
            ancho_medio_px=("ancho_grieta_media_px", "mean"),
            ancho_mediano_px=("ancho_grieta_mediana_px", "median"),
            ancho_max_px=("ancho_grieta_max_px", "max"),
            ancho_medio_mm=("ancho_grieta_media_mm", "mean"),
            ancho_mediano_mm=("ancho_grieta_mediana_mm", "median"),
            ancho_max_mm=("ancho_grieta_max_mm", "max"),
            errores=("error", lambda values: values.notna().sum()),
        )
        .reset_index()
    )
    image_summary.to_csv(output_dir / "resumen_por_imagen.csv", index=False, encoding="utf-8-sig")

    dogbone_summary = (
        measurements.groupby(["mezcla", "dogbone"], dropna=False)
        .agg(
            n_fotos=("imagen", "nunique"),
            n_predicciones=("indice_prediccion", "count"),
            ancho_medio_px=("ancho_grieta_media_px", "mean"),
            ancho_mediano_px=("ancho_grieta_mediana_px", "median"),
            ancho_max_px=("ancho_grieta_max_px", "max"),
            ancho_medio_mm=("ancho_grieta_media_mm", "mean"),
            ancho_mediano_mm=("ancho_grieta_mediana_mm", "median"),
            ancho_max_mm=("ancho_grieta_max_mm", "max"),
            errores=("error", lambda values: values.notna().sum()),
        )
        .reset_index()
    )
    dogbone_summary.to_csv(output_dir / "resumen_por_dogbone.csv", index=False, encoding="utf-8-sig")


def finite_values(series: pd.Series) -> np.ndarray:
    values = pd.to_numeric(series, errors="coerce").dropna().to_numpy(dtype=float)
    return values[np.isfinite(values)]


def plot_histogram(values: np.ndarray, title: str, xlabel: str, output_path: Path, bins: int) -> None:
    if values.size == 0:
        return
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    ax.hist(values, bins=bins, color="#2f6f73", edgecolor="white")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Frecuencia")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def generate_histograms(measurements: pd.DataFrame, output_dir: Path, bins: int) -> None:
    if measurements.empty:
        return

    hist_dir = output_dir / "histogramas"
    plot_histogram(
        finite_values(measurements["ancho_grieta_media_px"]),
        "Histograma global de ancho de grieta",
        "Ancho medio de grieta [px]",
        hist_dir / "histograma_global_px.png",
        bins,
    )
    plot_histogram(
        finite_values(measurements["ancho_grieta_media_mm"]),
        "Histograma global de ancho de grieta",
        "Ancho medio de grieta [mm]",
        hist_dir / "histograma_global_mm.png",
        bins,
    )

    for (mix, dogbone), group in measurements.groupby(["mezcla", "dogbone"], dropna=False):
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{mix}_{dogbone}")
        plot_histogram(
            finite_values(group["ancho_grieta_media_px"]),
            f"Ancho de grieta - {mix} {dogbone}",
            "Ancho medio de grieta [px]",
            hist_dir / f"{safe_name}_px.png",
            bins,
        )
        plot_histogram(
            finite_values(group["ancho_grieta_media_mm"]),
            f"Ancho de grieta - {mix} {dogbone}",
            "Ancho medio de grieta [mm]",
            hist_dir / f"{safe_name}_mm.png",
            bins,
        )


def batched(items: list[ImageItem], limit: int | None) -> Iterable[ImageItem]:
    if limit is None:
        yield from items
        return
    yield from items[:limit]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analiza fotos de grietas con Roboflow y genera CSVs e histogramas.",
    )
    parser.add_argument("--input", type=Path, default=Path("."), help="Carpeta raíz con las carpetas de Dogbone.")
    parser.add_argument("--output", type=Path, default=Path("resultados_crack"), help="Carpeta de resultados.")
    parser.add_argument("--api-url", default="https://serverless.roboflow.com")
    parser.add_argument("--api-key", default=os.getenv("ROBOFLOW_API_KEY"), help="API key de Roboflow. También sirve ROBOFLOW_API_KEY.")
    parser.add_argument("--workspace", default="particle-tracking-velocimetry")
    parser.add_argument("--workflow-id", default="ecc-cracks-v2-logic")
    parser.add_argument("--workflow-version-id", default=None)
    parser.add_argument("--model-id", default=None, help="Opcional: usa inferencia directa con model_id en vez de workflow.")
    parser.add_argument("--confidence", type=float, default=0.4)
    parser.add_argument("--iou-threshold", type=float, default=0.3)
    parser.add_argument("--max-detections", type=int, default=300)
    parser.add_argument("--class-agnostic-nms", action="store_true")
    parser.add_argument("--no-cache", action="store_true")
    parser.add_argument("--start-mm", type=float, default=0.0)
    parser.add_argument("--position-step-mm", type=float, default=5.0)
    parser.add_argument("--dogbone-length-mm", type=float, default=100.0)
    parser.add_argument(
        "--span-positions",
        action="store_true",
        help="Distribuye las fotos de cada Dogbone entre 0 y dogbone-length-mm en vez de usar saltos fijos.",
    )
    parser.add_argument("--mm-per-pixel", type=float, default=None, help="Calibración directa para convertir px a mm.")
    parser.add_argument(
        "--image-width-mm",
        type=float,
        default=None,
        help="Ancho real cubierto por cada foto. Si la foto cubre 5 mm horizontalmente, usa 5.",
    )
    parser.add_argument(
        "--image-height-mm",
        type=float,
        default=None,
        help="Alto real cubierto por cada foto. Alternativa a --image-width-mm.",
    )
    parser.add_argument("--bins", type=int, default=20, help="Número de bins de los histogramas.")
    parser.add_argument("--limit", type=int, default=None, help="Procesa solo las primeras N imágenes.")
    parser.add_argument("--save-json", action="store_true", help="Guarda la respuesta cruda de Roboflow por imagen.")
    parser.add_argument("--dry-run", action="store_true", help="Solo lista cuántas imágenes se procesarían.")
    parser.add_argument("--stop-on-error", action="store_true", help="Detiene el proceso ante el primer error.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_root = args.input.resolve()
    output_dir = args.output.resolve()

    items = discover_dogbone_images(
        input_root=input_root,
        start_mm=args.start_mm,
        step_mm=args.position_step_mm,
        span_positions=args.span_positions,
        dogbone_length_mm=args.dogbone_length_mm,
    )
    selected_items = list(batched(items, args.limit))

    by_dogbone: dict[tuple[str, str], int] = {}
    for item in selected_items:
        by_dogbone[(item.mix, item.dogbone)] = by_dogbone.get((item.mix, item.dogbone), 0) + 1

    print(f"Imágenes encontradas: {len(items)}")
    print(f"Imágenes a procesar: {len(selected_items)}")
    for (mix, dogbone), count in sorted(by_dogbone.items(), key=lambda pair: natural_sort_key(str(pair[0]))):
        print(f"  {mix} / {dogbone}: {count} fotos")

    if args.dry_run:
        return

    if not args.api_key:
        raise SystemExit(
            "Falta la API key. En PowerShell usa: $env:ROBOFLOW_API_KEY='TU_API_KEY' "
            "o pasa --api-key TU_API_KEY."
        )

    client = make_client(api_key=args.api_key, api_url=args.api_url)
    rows: list[dict[str, Any]] = []

    for counter, item in enumerate(selected_items, start=1):
        print(f"[{counter}/{len(selected_items)}] {item.path}")
        scale = None
        try:
            scale = mm_per_pixel_for_image(
                image_path=item.path,
                fixed_mm_per_pixel=args.mm_per_pixel,
                image_width_mm=args.image_width_mm,
                image_height_mm=args.image_height_mm,
            )
            result = run_roboflow(
                client=client,
                image_path=item.path,
                workspace=args.workspace,
                workflow_id=args.workflow_id,
                model_id=args.model_id,
                confidence=args.confidence,
                iou_threshold=args.iou_threshold,
                max_detections=args.max_detections,
                class_agnostic_nms=args.class_agnostic_nms,
                use_cache=not args.no_cache,
                workflow_version_id=args.workflow_version_id,
            )
            if args.save_json:
                save_json(result, output_dir, item.path, input_root)

            predictions = flatten_predictions(result)
            if predictions:
                for prediction_index, prediction in enumerate(predictions):
                    rows.append(prediction_to_row(item, prediction, prediction_index, input_root, scale))
            else:
                scalar_rows = scalar_widths_to_rows(item, result, input_root, scale)
                if scalar_rows:
                    rows.extend(scalar_rows)
                else:
                    row = build_base_row(item, item.path, input_root)
                    row["indice_prediccion"] = None
                    row["mm_por_pixel"] = scale
                    row["error"] = "Roboflow no devolvio predicciones ni campos de ancho reconocibles"
                    rows.append(row)
        except Exception as exc:
            if args.stop_on_error:
                raise
            row = build_base_row(item, item.path, input_root)
            row["indice_prediccion"] = None
            row["mm_por_pixel"] = scale
            row["error"] = str(exc)
            rows.append(row)

    measurements = pd.DataFrame(rows)
    summarize_results(measurements, output_dir)
    generate_histograms(measurements, output_dir, args.bins)
    print(f"Resultados guardados en: {output_dir}")


if __name__ == "__main__":
    main()
