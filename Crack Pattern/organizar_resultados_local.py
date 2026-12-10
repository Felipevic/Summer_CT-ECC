"""Build local crack reports from instance masks and the inference CSV."""
from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

KEY = "ruta_relativa"
EDGES = [0, 2, 4, 8, 16, 32, 64, 128, 256, np.inf]
BINS = [f"{a}–<{b}" for a, b in zip(EDGES[:-2], EDGES[1:-1])] + ["≥256"]
WIDTH = "ancho_grieta_media_px"
CSV_ENCODING = "utf-8-sig"


def load_mask(global_dir: Path, name: str, shape: tuple[int, int]) -> np.ndarray:
    path = (global_dir / name).resolve()
    if not path.is_relative_to(global_dir):
        raise ValueError(f"Ruta de máscara fuera de la salida: {path}")
    mask = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if mask is None or mask.shape != shape or np.any((mask != 0) & (mask != 255)):
        raise ValueError(f"Máscara binaria inválida o de dimensión incorrecta: {path}")
    return mask == 255


def analyze_photos(data: pd.DataFrame, global_dir: Path) -> pd.DataFrame:
    reports = []
    for _, rows in data.groupby(KEY, sort=True, dropna=False):
        first = rows.iloc[0]
        statuses = set(rows["estado"])
        if len(statuses) != 1 or not statuses <= {"deteccion", "sin_detecciones", "error", "duplicada"}:
            raise ValueError(f"Estado inconsistente en {first[KEY]}.")
        if first["estado"] != "deteccion" and len(rows) != 1:
            raise ValueError(f"Hay más de una fila sin detecciones para {first[KEY]}.")
        area = total = None
        if first["estado"] in {"deteccion", "sin_detecciones"}:
            shape = int(first["alto_imagen_px"]), int(first["ancho_imagen_px"])
            union = np.zeros(shape, dtype=bool)
            if first["estado"] == "deteccion":
                if rows["indice_prediccion"].isna().any() or rows["indice_prediccion"].duplicated().any():
                    raise ValueError(f"Índice de predicción ausente o repetido en {first[KEY]}.")
                for row in rows.itertuples(index=False):
                    mask = load_mask(global_dir, row.ruta_mascara, shape)
                    if int(mask.sum()) != row.area_mascara_px2:
                        raise ValueError(f"El área de {row.ruta_mascara} no coincide con el CSV.")
                    union |= mask
            area = int(union.sum())
            total = int(union.size)
            if not rows["area_union_px2"].eq(area).all():
                raise ValueError(f"El área de unión no coincide con el CSV para {first[KEY]}.")
        reports.append({
            **first[["mezcla", "dogbone", KEY, "imagen", "indice_foto", "posicion_mm", "estado",
                     "atribucion", "error"]].to_dict(),
            "n_grietas": len(rows) if first["estado"] == "deteccion" else 0,
            "area_agrietada_px2": area, "area_analizada_px2": total,
            "porcentaje_area_agrietada": 100 * area / total if total else None,
        })
    return pd.DataFrame(reports)


def aggregate(photos: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    return (photos.assign(
        procesada=photos["estado"].isin(["deteccion", "sin_detecciones"]),
        sin_detecciones=photos["estado"].eq("sin_detecciones"),
        con_error=photos["estado"].eq("error"),
        duplicada=photos["estado"].eq("duplicada"),
        sin_atribucion=photos["atribucion"].eq("pendiente") & photos["estado"].ne("duplicada"),
    ).groupby(keys, dropna=False).agg(
        n_archivos=(KEY, "size"), n_fotos_procesadas=("procesada", "sum"),
        n_fotos_sin_detecciones=("sin_detecciones", "sum"), n_fotos_error=("con_error", "sum"),
        n_archivos_duplicados=("duplicada", "sum"), n_fotos_sin_atribucion=("sin_atribucion", "sum"),
        n_grietas=("n_grietas", "sum"), area_agrietada_px2=("area_agrietada_px2", lambda s: s.sum(min_count=1)),
        area_analizada_px2=("area_analizada_px2", lambda s: s.sum(min_count=1)),
    ).reset_index().assign(
        porcentaje_area_agrietada=lambda rows: 100 * rows["area_agrietada_px2"] / rows["area_analizada_px2"],
    ))


def distribution(detections: pd.DataFrame, groups: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    records = []
    for group in groups[keys].itertuples(index=False, name=None):
        selected = detections
        for name, value in zip(keys, group):
            selected = selected[selected[name].eq(value)]
        counts, _ = np.histogram(selected[WIDTH].dropna(), bins=EDGES)
        records.extend({**dict(zip(keys, group)), "rango_px": label, "n_grietas": int(count)}
                       for label, count in zip(BINS, counts))
    return pd.DataFrame(records, columns=[*keys, "rango_px", "n_grietas"])


def histogram(binned: pd.DataFrame, column: str, path: Path, title: str) -> None:
    figure, axes = plt.subplots(figsize=(10, 4.5))
    labels = list(binned[column].unique())
    x = np.arange(len(BINS))
    width = 0.8 / max(1, len(labels))
    for index, label in enumerate(labels):
        counts = binned[binned[column].eq(label)].set_index("rango_px")["n_grietas"].reindex(BINS)
        axes.bar(x + (index - (len(labels) - 1) / 2) * width, counts, width=width, label=label)
    axes.set(title=title, xlabel="Ancho medio por instancia (px)", ylabel="Detecciones por foto")
    axes.set_xticks(x, BINS)
    if labels:
        axes.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def section_width(mask: np.ndarray, x: float, y: float, dx: float, dy: float) -> float | None:
    norm = np.hypot(dx, dy)
    if not np.isfinite([x, y, norm]).all() or norm == 0:
        raise ValueError("Coordenadas o dirección de sección inválidas.")
    length = float(np.hypot(*mask.shape))
    offsets = np.arange(-length, length + 0.25, 0.25)
    offsets -= offsets[np.argmin(abs(offsets))]
    xx = np.floor(x + offsets * dx / norm + 0.5).astype(int)
    yy = np.floor(y + offsets * dy / norm + 0.5).astype(int)
    inside = (xx >= 0) & (xx < mask.shape[1]) & (yy >= 0) & (yy < mask.shape[0])
    sampled = np.zeros_like(inside)
    sampled[inside] = mask[yy[inside], xx[inside]]
    center = np.argmin(abs(offsets))
    if not sampled[center]:
        return None
    outside = np.flatnonzero(~sampled)
    left = outside[outside < center][-1]
    right = outside[outside > center][0]
    if not inside[left] or not inside[right]:
        return None
    return float(offsets[right - 1] - offsets[left + 1] + 0.25)


def compare_manual(global_dir: Path, source: Path, detections: pd.DataFrame) -> None:
    reference = pd.read_csv(source)
    required = {KEY, "referencia_id", "x_px", "y_px", "dx", "dy", "ancho_referencia_px"}
    if not required.issubset(reference) or reference.duplicated([KEY, "referencia_id"]).any():
        raise ValueError(f"Se requieren IDs únicos por foto y columnas {sorted(required)}.")
    by_photo = {name: group for name, group in detections.groupby(KEY)}
    rows = []
    for ref in reference.to_dict(orient="records"):
        expected = float(ref["ancho_referencia_px"])
        if not np.isfinite(expected) or expected <= 0:
            raise ValueError(f"Ancho de referencia inválido: {ref['referencia_id']}")
        candidates = []
        for item in by_photo.get(ref[KEY], detections.iloc[0:0]).itertuples(index=False):
            mask = load_mask(global_dir, item.ruta_mascara, (int(item.alto_imagen_px), int(item.ancho_imagen_px)))
            width = section_width(mask, *(float(ref[key]) for key in ("x_px", "y_px", "dx", "dy")))
            if width is not None:
                candidates.append((item.indice_prediccion, width))
        prediction, result = candidates[0] if len(candidates) == 1 else (None, None)
        rows.append({**ref, "indice_prediccion": prediction, "ancho_predicho_px": result,
                     "error_firmado_px": result - expected if result is not None else None,
                     "estado": "emparejada" if len(candidates) == 1 else "ambigua" if candidates else "sin_coincidencia"})
    detail = pd.DataFrame(rows, columns=[*reference.columns, "indice_prediccion", "ancho_predicho_px",
                                        "error_firmado_px", "estado"])
    error = pd.to_numeric(detail["error_firmado_px"], errors="coerce")
    detail.to_csv(global_dir / "comparacion_manual.csv", index=False, encoding=CSV_ENCODING)
    pd.DataFrame([{"referencias": len(reference), "emparejadas": error.count(),
                   "cobertura": error.count() / len(reference) if len(reference) else None,
                   "mae_px": error.abs().mean(), "sesgo_prediccion_menos_referencia_px": error.mean()}]
                 ).to_csv(global_dir / "resumen_comparacion_manual.csv", index=False, encoding=CSV_ENCODING)


def organize_local(global_dir: Path, data: pd.DataFrame, reference: Path | None) -> None:
    data = data.assign(mezcla=data["mezcla"].fillna("Sin mezcla identificada"), dogbone=data["dogbone"].fillna(""))
    photos = analyze_photos(data, global_dir)
    detections = data[data["estado"].eq("deteccion")]
    assigned_photos = photos[photos["atribucion"].ne("pendiente") & photos["dogbone"].ne("")]
    assigned_detections = detections[detections["atribucion"].ne("pendiente") & detections["dogbone"].ne("")]
    by_dogbone = aggregate(assigned_photos, ["mezcla", "dogbone"])
    by_mix = aggregate(photos, ["mezcla"])
    tables = {"resumen_por_imagen": photos, "resumen_por_dogbone": by_dogbone, "resumen_por_mezcla": by_mix,
              "area_agrietada_por_imagen": photos, "area_agrietada_por_dogbone": by_dogbone, "area_agrietada_por_mezcla": by_mix}
    for name, table in tables.items():
        table.to_csv(global_dir / f"{name}.csv", index=False, encoding=CSV_ENCODING)

    directory = global_dir / "histogramas_por_mezcla"
    directory.mkdir(exist_ok=True)
    binned_mix = distribution(detections, by_mix, ["mezcla"])
    binned_dogbone = distribution(assigned_detections, by_dogbone, ["mezcla", "dogbone"])
    binned_mix.to_csv(directory / "distribucion_por_mezcla_px.csv", index=False, encoding=CSV_ENCODING)
    binned_dogbone.to_csv(directory / "distribucion_por_dogbone_px.csv", index=False, encoding=CSV_ENCODING)
    histogram(binned_mix, "mezcla", directory / "histograma_por_mezcla_px.png", "Grietas por mezcla")
    for index, (mix, frame) in enumerate(binned_dogbone.groupby("mezcla"), 1):
        histogram(frame, "dogbone", directory / f"histograma_dogbones_{index}_px.png", f"Grietas por Dogbone · {mix}")
    if reference:
        compare_manual(global_dir, reference, detections)
    print(f"Tablas y distribuciones en píxeles: {global_dir}")
