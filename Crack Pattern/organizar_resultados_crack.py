from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


MIXES = ["(1)", "(2)", "(8)", "(9)"]
BIN_EDGES_UM = [-np.inf, 10, 30, 50, 70, 90, 110, 130, 150, np.inf]
BIN_LABELS_UM = ["<10", "10-30", "30-50", "50-70", "70-90", "90-110", "110-130", "130-150", ">=150"]
BIN_LABELS_UM_120 = ["<30", "30-60", "60-90", "90-120", ">120"]
COLORS = {
    "(1)": "#d7191c",
    "(2)": "#1f5aa6",
    "(8)": "#f28e2b",
    "(9)": "#2ca25f",
}
MIX_TITLES = {
    "(1)": "RDC-0.25-SS",
    "(2)": "RDC-0.3-SS",
    "(8)": "RDC-0.3-RS",
    "(9)": "RDC-0.35-RS",
}
DOGBONE_COLORS = {
    "DB1": "#1f77b4",
    "DB2": "#f28e2b",
    "DB3": "#2ca25f",
}
MIX_DOGBONE_PALETTES = {
    "(1)": {"DB1": "#fff176", "DB2": "#ffdf00", "DB3": "#b59b00"},
    "(2)": {"DB1": "#ff5252", "DB2": "#c00000", "DB3": "#700000"},
    "(8)": {"DB1": "#8ec5ff", "DB2": "#1976d2", "DB3": "#0d47a1"},
    "(9)": {"DB1": "#a5d6a7", "DB2": "#43a047", "DB3": "#1b5e20"},
}
MIX_LEGEND_COLORS = {
    "(1)": "#ffdf00",
    "(2)": "#c00000",
    "(8)": "#1976d2",
    "(9)": "#43a047",
}


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path)


def numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def read_gray(image_path: Path) -> np.ndarray | None:
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        return None
    return cv2.equalizeHist(image)


def read_image_width_px(image_path: Path) -> float | None:
    image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
    if image is None:
        return None
    return float(image.shape[1])


def read_image_dimensions_px(image_path: Path) -> tuple[int, int] | None:
    image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
    if image is None:
        return None
    height_px, width_px = image.shape[:2]
    return int(width_px), int(height_px)


def image_width_calibration_table(measurements: pd.DataFrame, image_width_mm: float) -> pd.DataFrame:
    rows = []
    image_rows = (
        measurements[["mezcla", "dogbone", "ruta_imagen"]]
        .drop_duplicates()
        .sort_values(["mezcla", "dogbone", "ruta_imagen"])
    )

    for (mix, dogbone), group in image_rows.groupby(["mezcla", "dogbone"], sort=False):
        widths = []
        for image_path in group["ruta_imagen"].tolist():
            width = read_image_width_px(Path(str(image_path)))
            if width is not None:
                widths.append(width)
        image_width_px = float(np.median(widths)) if widths else np.nan
        rows.append(
            {
                "mezcla": mix,
                "dogbone": dogbone,
                "metodo_calibracion": "ancho_imagen_asumido",
                "image_width_mm": image_width_mm,
                "image_width_px_mediano": image_width_px,
                "desplazamiento_px_mediano": np.nan,
                "um_por_pixel": image_width_mm * 1000.0 / image_width_px if image_width_px else np.nan,
                "pares_validos": np.nan,
                "pares_detectados": np.nan,
                "cv_desplazamiento": np.nan,
                "estado_calibracion": "ok" if image_width_px else "sin_calibracion",
            }
        )
    return pd.DataFrame(rows)


def estimate_pair_shift_px(first: Path, second: Path) -> dict[str, float] | None:
    first_gray = read_gray(first)
    second_gray = read_gray(second)
    if first_gray is None or second_gray is None:
        return None

    orb = cv2.ORB_create(nfeatures=4000, fastThreshold=7)
    keypoints_1, descriptors_1 = orb.detectAndCompute(first_gray, None)
    keypoints_2, descriptors_2 = orb.detectAndCompute(second_gray, None)
    if descriptors_1 is None or descriptors_2 is None or len(keypoints_1) < 8 or len(keypoints_2) < 8:
        return None

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    matches = matcher.knnMatch(descriptors_1, descriptors_2, k=2)
    good_matches = []
    for pair in matches:
        if len(pair) < 2:
            continue
        match, neighbor = pair
        if match.distance < 0.75 * neighbor.distance:
            good_matches.append(match)
    if len(good_matches) < 12:
        return None

    points_1 = np.float32([keypoints_1[match.queryIdx].pt for match in good_matches])
    points_2 = np.float32([keypoints_2[match.trainIdx].pt for match in good_matches])
    transform, inliers = cv2.estimateAffinePartial2D(
        points_1,
        points_2,
        method=cv2.RANSAC,
        ransacReprojThreshold=5,
        maxIters=2000,
        confidence=0.99,
    )
    if transform is None or inliers is None:
        return None

    inlier_count = int(inliers.sum())
    if inlier_count < 12:
        return None

    dx = float(transform[0, 2])
    dy = float(transform[1, 2])
    return {
        "desplazamiento_px": abs(dx),
        "dx_px": dx,
        "dy_px": dy,
        "inliers": float(inlier_count),
        "matches": float(len(good_matches)),
    }


def robust_shift(values: pd.Series) -> tuple[float | None, pd.Series]:
    valid = values.dropna()
    if valid.empty:
        return None, pd.Series(dtype=bool)
    median = float(valid.median())
    mad = float((valid - median).abs().median())
    tolerance = max(0.20 * median, 2.5 * mad)
    mask = (values - median).abs() <= tolerance
    filtered = values[mask].dropna()
    if filtered.empty:
        return None, mask.fillna(False)
    return float(filtered.median()), mask.fillna(False)


def registration_calibration_table(
    measurements: pd.DataFrame,
    step_mm: float,
    min_shift_px: float,
    max_shift_px: float,
) -> pd.DataFrame:
    rows = []
    image_rows = (
        measurements[["mezcla", "dogbone", "indice_foto", "ruta_imagen"]]
        .drop_duplicates()
        .sort_values(["mezcla", "dogbone", "indice_foto"])
    )

    for (mix, dogbone), group in image_rows.groupby(["mezcla", "dogbone"], sort=False):
        pair_rows = []
        paths = [Path(path) for path in group["ruta_imagen"].tolist()]
        for first, second in zip(paths, paths[1:]):
            estimate = estimate_pair_shift_px(first, second)
            if estimate is None:
                continue
            dx = estimate["desplazamiento_px"]
            dy = estimate["dy_px"]
            is_candidate = (
                min_shift_px <= dx <= max_shift_px
                and abs(dy) <= max(150.0, 0.25 * dx)
                and estimate["inliers"] >= 25
            )
            pair_rows.append(
                {
                    "mezcla": mix,
                    "dogbone": dogbone,
                    "imagen_1": first.name,
                    "imagen_2": second.name,
                    "desplazamiento_px": dx,
                    "dx_px": estimate["dx_px"],
                    "dy_px": dy,
                    "inliers": int(estimate["inliers"]),
                    "matches": int(estimate["matches"]),
                    "candidato": is_candidate,
                }
            )

        pairs = pd.DataFrame(pair_rows)
        if pairs.empty or not pairs["candidato"].any():
            rows.append(
                {
                    "mezcla": mix,
                    "dogbone": dogbone,
                    "metodo_calibracion": "registro_avance_entre_fotos",
                    "image_width_mm": np.nan,
                    "image_width_px_mediano": np.nan,
                    "desplazamiento_px_mediano": np.nan,
                    "um_por_pixel": np.nan,
                    "pares_validos": 0,
                    "pares_detectados": len(pairs),
                    "cv_desplazamiento": np.nan,
                    "estado_calibracion": "sin_calibracion",
                }
            )
            continue

        candidate_values = pairs.loc[pairs["candidato"], "desplazamiento_px"]
        median_shift, robust_mask = robust_shift(candidate_values)
        filtered_values = candidate_values[robust_mask]
        if median_shift is None or len(filtered_values) < 3:
            rows.append(
                {
                    "mezcla": mix,
                    "dogbone": dogbone,
                    "metodo_calibracion": "registro_avance_entre_fotos",
                    "image_width_mm": np.nan,
                    "image_width_px_mediano": np.nan,
                    "desplazamiento_px_mediano": np.nan,
                    "um_por_pixel": np.nan,
                    "pares_validos": int(len(filtered_values)),
                    "pares_detectados": len(pairs),
                    "cv_desplazamiento": np.nan,
                    "estado_calibracion": "insuficiente",
                }
            )
            continue

        cv = float(filtered_values.std(ddof=0) / filtered_values.mean()) if len(filtered_values) > 1 else 0.0
        rows.append(
            {
                "mezcla": mix,
                "dogbone": dogbone,
                "metodo_calibracion": "registro_avance_entre_fotos",
                "image_width_mm": np.nan,
                "image_width_px_mediano": np.nan,
                "desplazamiento_px_mediano": median_shift,
                "um_por_pixel": step_mm * 1000.0 / median_shift,
                "pares_validos": int(len(filtered_values)),
                "pares_detectados": len(pairs),
                "cv_desplazamiento": cv,
                "estado_calibracion": "ok" if cv <= 0.18 else "revisar",
            }
        )

    return pd.DataFrame(rows)


def add_width_columns(measurements: pd.DataFrame, calibration: pd.DataFrame) -> pd.DataFrame:
    data = measurements.copy()
    data["ancho_grieta_media_px"] = numeric(data["ancho_grieta_media_px"])
    data["ancho_grieta_mediana_px"] = numeric(data["ancho_grieta_mediana_px"])
    data["ancho_grieta_max_px"] = numeric(data["ancho_grieta_max_px"])
    data["ancho_grieta_media_mm"] = numeric(data["ancho_grieta_media_mm"])
    calibration_cols = [
        "mezcla",
        "dogbone",
        "metodo_calibracion",
        "image_width_mm",
        "image_width_px_mediano",
        "desplazamiento_px_mediano",
        "um_por_pixel",
        "estado_calibracion",
    ]
    data = data.merge(calibration[calibration_cols], on=["mezcla", "dogbone"], how="left")
    data["ancho_grieta_media_um"] = data["ancho_grieta_media_px"] * data["um_por_pixel"]
    data["ancho_grieta_mediana_um"] = data["ancho_grieta_mediana_px"] * data["um_por_pixel"]
    data["ancho_grieta_max_um"] = data["ancho_grieta_max_px"] * data["um_por_pixel"]
    data["mm_por_pixel"] = data["um_por_pixel"] / 1000.0
    data["ancho_grieta_media_mm"] = data["ancho_grieta_media_um"] / 1000.0
    data["ancho_grieta_mediana_mm"] = data["ancho_grieta_mediana_um"] / 1000.0
    data["ancho_grieta_max_mm"] = data["ancho_grieta_max_um"] / 1000.0
    data["area_mascara_px2"] = numeric(data["area_mascara_px2"])
    data["area_grieta_mm2"] = data["area_mascara_px2"] * data["mm_por_pixel"] ** 2
    data["tiene_grieta"] = data["ancho_grieta_media_px"].notna()
    data["error"] = data["error"].fillna("") if "error" in data else ""
    data["estado"] = "deteccion"
    no_detection = (~data["tiene_grieta"]) & data["error"].str.contains(
        "no devolvio predicciones",
        case=False,
        na=False,
    )
    data.loc[no_detection, "estado"] = "sin_deteccion"
    data.loc[no_detection, "error"] = ""
    data.loc[(~data["tiene_grieta"]) & (data["estado"] != "sin_deteccion"), "estado"] = "sin_ancho"
    data.loc[data["error"].astype(str).str.len() > 0, "estado"] = "error"
    return data


def crack_rows(measurements: pd.DataFrame) -> pd.DataFrame:
    """Devuelve detecciones unicas; una prediccion no se cuenta dos veces."""
    detections = measurements[measurements["tiene_grieta"]].copy()
    image_key = "ruta_relativa" if "ruta_relativa" in detections else "ruta_imagen"
    prediction_index = numeric(detections["indice_prediccion"])
    has_prediction_index = prediction_index.notna()
    duplicate_key = ["mezcla", "dogbone", image_key, "indice_prediccion"]
    exact_duplicate = has_prediction_index & detections.duplicated(duplicate_key, keep="first")
    return detections.loc[~exact_duplicate].copy()


def measurement_summary_tables(measurements: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Recrea los resumenes originales por imagen y por dogbone."""
    data = measurements.copy()
    numeric_cols = [
        "ancho_grieta_media_px",
        "ancho_grieta_mediana_px",
        "ancho_grieta_max_px",
        "ancho_grieta_media_mm",
        "ancho_grieta_mediana_mm",
        "ancho_grieta_max_mm",
        "indice_prediccion",
    ]
    for column in numeric_cols:
        data[column] = numeric(data[column])

    image_summary = (
        data.groupby(
            ["mezcla", "dogbone", "indice_foto", "posicion_mm", "imagen"],
            dropna=False,
        )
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
    dogbone_summary = (
        data.groupby(["mezcla", "dogbone"], dropna=False)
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
    return image_summary, dogbone_summary


def counts_by_bins(values_um: pd.Series) -> pd.Series:
    bins = pd.cut(values_um.dropna(), bins=BIN_EDGES_UM, labels=BIN_LABELS_UM, right=False)
    return bins.value_counts(sort=False).reindex(BIN_LABELS_UM, fill_value=0).astype(int)


def counts_by_bins_120(values_um: pd.Series) -> pd.Series:
    """Bins de 30 um: 90-120 incluye 120 y el ultimo contiene solo valores >120."""
    values = numeric(values_um).dropna()
    conditions = [
        values < 30,
        (values >= 30) & (values < 60),
        (values >= 60) & (values < 90),
        (values >= 90) & (values <= 120),
        values > 120,
    ]
    assigned = pd.Series(
        np.select(conditions, BIN_LABELS_UM_120, default=None),
        index=values.index,
        dtype="object",
    ).dropna()
    return assigned.value_counts().reindex(BIN_LABELS_UM_120, fill_value=0).astype(int)


def count_tables(
    measurements: pd.DataFrame,
    detections: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Cuenta todas las fotos y grietas observadas, sin normalizar por cantidad de fotos."""
    image_key = "ruta_relativa" if "ruta_relativa" in measurements else "ruta_imagen"
    per_image = measurements[["mezcla", "dogbone", image_key]].drop_duplicates()
    detection_counts = (
        detections.groupby(["mezcla", "dogbone", image_key], as_index=False, observed=True)
        .size()
        .rename(columns={"size": "n_grietas"})
    )
    per_image = per_image.merge(
        detection_counts,
        on=["mezcla", "dogbone", image_key],
        how="left",
        validate="one_to_one",
    )
    per_image["n_grietas"] = per_image["n_grietas"].fillna(0).astype(int)
    per_image["tiene_grieta"] = per_image["n_grietas"] > 0

    per_dogbone = (
        per_image.groupby(["mezcla", "dogbone"], as_index=False, observed=True)
        .agg(
            n_fotos=(image_key, "size"),
            n_fotos_con_grieta=("tiene_grieta", "sum"),
            n_grietas=("n_grietas", "sum"),
        )
    )
    integer_cols = ["n_fotos", "n_fotos_con_grieta", "n_grietas"]
    per_dogbone[integer_cols] = per_dogbone[integer_cols].astype(int)
    per_dogbone["n_fotos_sin_grieta"] = per_dogbone["n_fotos"] - per_dogbone["n_fotos_con_grieta"]
    per_dogbone["grietas_por_foto"] = per_dogbone["n_grietas"] / per_dogbone["n_fotos"]
    per_dogbone["porcentaje_fotos_con_grieta"] = (
        100.0 * per_dogbone["n_fotos_con_grieta"] / per_dogbone["n_fotos"]
    )
    per_dogbone["grietas_por_foto_con_grieta"] = (
        per_dogbone["n_grietas"] / per_dogbone["n_fotos_con_grieta"].replace(0, np.nan)
    )

    rows = []
    for mix, group in per_dogbone.groupby("mezcla", sort=False, observed=True):
        total_photos = int(group["n_fotos"].sum())
        total_positive = int(group["n_fotos_con_grieta"].sum())
        total_cracks = int(group["n_grietas"].sum())
        rows.append(
            {
                "mezcla": mix,
                "n_dogbones": int(len(group)),
                "n_fotos_total": total_photos,
                "n_fotos_con_grieta_total": total_positive,
                "n_grietas_total": total_cracks,
                "grietas_por_foto_agrupado": total_cracks / total_photos,
                "porcentaje_fotos_con_grieta_agrupado": 100.0 * total_positive / total_photos,
                "grietas_por_foto_con_grieta_agrupado": (
                    total_cracks / total_positive if total_positive else np.nan
                ),
                "n_fotos_media_db": float(group["n_fotos"].mean()),
                "n_fotos_de_db": float(group["n_fotos"].std(ddof=1)) if len(group) > 1 else 0.0,
                "n_grietas_media_db": float(group["n_grietas"].mean()),
                "n_grietas_de_db": float(group["n_grietas"].std(ddof=1)) if len(group) > 1 else 0.0,
            }
        )
    return per_dogbone, pd.DataFrame(rows)


def width_distribution_tables(
    detections: pd.DataFrame,
    per_dogbone: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Distribuye los conteos observados por Dogbone y por mezcla, sin reescalarlos."""
    rows = []
    for dogbone_row in per_dogbone.itertuples(index=False):
        dogbone_detections = detections[
            (detections["mezcla"] == dogbone_row.mezcla)
            & (detections["dogbone"] == dogbone_row.dogbone)
        ]
        counts = counts_by_bins(dogbone_detections["ancho_grieta_media_um"])
        for bin_label in BIN_LABELS_UM:
            raw_count = int(counts[bin_label])
            rows.append(
                {
                    "mezcla": dogbone_row.mezcla,
                    "dogbone": dogbone_row.dogbone,
                    "rango_ancho_um": bin_label,
                    "n_fotos": int(dogbone_row.n_fotos),
                    "n_grietas_dogbone": int(dogbone_row.n_grietas),
                    "numero_grietas_bin": raw_count,
                    "porcentaje_grietas_bin": (
                        100.0 * raw_count / dogbone_row.n_grietas
                        if dogbone_row.n_grietas
                        else np.nan
                    ),
                }
            )
    per_dogbone_bin = pd.DataFrame(rows)

    mix_rows = []
    for (mix, bin_label), group in per_dogbone_bin.groupby(
        ["mezcla", "rango_ancho_um"], sort=False, observed=True
    ):
        total_in_bin = int(group["numero_grietas_bin"].sum())
        total_in_mix = int(group["n_grietas_dogbone"].sum())
        mix_rows.append(
            {
                "mezcla": mix,
                "rango_ancho_um": bin_label,
                "n_dogbones": int(group["dogbone"].nunique()),
                "n_fotos_total": int(group["n_fotos"].sum()),
                "n_grietas_total_mezcla": total_in_mix,
                "numero_grietas_bin": total_in_bin,
                "porcentaje_grietas_bin": 100.0 * total_in_bin / total_in_mix if total_in_mix else np.nan,
            }
        )
    return per_dogbone_bin, pd.DataFrame(mix_rows)


def cracked_area_tables(
    measurements: pd.DataFrame,
    detections: pd.DataFrame,
    test_length_mm: float,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Calcula area de mascaras / area total fotografiada por imagen, Dogbone y mezcla."""
    image_key = "ruta_relativa" if "ruta_relativa" in measurements else "ruta_imagen"
    image_columns = ["mezcla", "dogbone", image_key, "ruta_imagen", "um_por_pixel"]
    unique_images = measurements[image_columns].drop_duplicates(["mezcla", "dogbone", image_key])

    image_rows = []
    for row in unique_images.itertuples(index=False):
        dimensions = read_image_dimensions_px(Path(str(row.ruta_imagen)))
        width_px, height_px = dimensions if dimensions is not None else (np.nan, np.nan)
        image_rows.append(
            {
                "mezcla": row.mezcla,
                "dogbone": row.dogbone,
                image_key: getattr(row, image_key),
                "ruta_imagen": row.ruta_imagen,
                "ancho_imagen_px": width_px,
                "alto_imagen_px": height_px,
                "area_analizada_px2": width_px * height_px,
                "um_por_pixel": row.um_por_pixel,
            }
        )
    per_image = pd.DataFrame(image_rows)

    area_detections = detections.copy()
    area_detections["area_mascara_px2"] = numeric(area_detections["area_mascara_px2"])
    crack_area = (
        area_detections.groupby(["mezcla", "dogbone", image_key], as_index=False, observed=True)
        .agg(
            n_grietas=("tiene_grieta", "size"),
            n_grietas_con_area=("area_mascara_px2", "count"),
            area_grietas_px2=("area_mascara_px2", lambda values: values.sum(min_count=1)),
        )
    )
    per_image = per_image.merge(
        crack_area,
        on=["mezcla", "dogbone", image_key],
        how="left",
        validate="one_to_one",
    )
    per_image[["n_grietas", "n_grietas_con_area"]] = (
        per_image[["n_grietas", "n_grietas_con_area"]].fillna(0).astype(int)
    )
    no_cracks = per_image["n_grietas"] == 0
    per_image.loc[no_cracks, "area_grietas_px2"] = 0.0
    per_image["mm_por_pixel"] = numeric(per_image["um_por_pixel"]) / 1000.0
    per_image["alto_imagen_mm"] = per_image["alto_imagen_px"] * per_image["mm_por_pixel"]
    per_image["area_grietas_mm2"] = per_image["area_grietas_px2"] * per_image["mm_por_pixel"] ** 2
    per_image["area_analizada_mm2"] = per_image["area_analizada_px2"] * per_image["mm_por_pixel"] ** 2
    per_image["ratio_area_agrietada"] = per_image["area_grietas_px2"] / per_image["area_analizada_px2"]
    per_image["porcentaje_area_agrietada"] = 100.0 * per_image["ratio_area_agrietada"]
    per_image["estado_area"] = "ok"
    per_image.loc[per_image["area_analizada_px2"].isna(), "estado_area"] = "imagen_no_disponible"
    per_image.loc[
        per_image["n_grietas_con_area"] < per_image["n_grietas"], "estado_area"
    ] = "area_mascara_incompleta"
    per_image.loc[
        per_image["area_grietas_px2"] > per_image["area_analizada_px2"], "estado_area"
    ] = "area_mascara_supera_imagen"

    def aggregate(group_columns: list[str]) -> pd.DataFrame:
        grouped = (
            per_image.groupby(group_columns, as_index=False, observed=True)
            .agg(
                n_fotos=(image_key, "size"),
                n_fotos_con_dimension=("area_analizada_px2", "count"),
                n_grietas=("n_grietas", "sum"),
                n_grietas_con_area=("n_grietas_con_area", "sum"),
                area_grietas_px2=("area_grietas_px2", lambda values: values.sum(min_count=1)),
                area_analizada_px2=("area_analizada_px2", lambda values: values.sum(min_count=1)),
                area_grietas_mm2=("area_grietas_mm2", lambda values: values.sum(min_count=1)),
                area_analizada_mm2=("area_analizada_mm2", lambda values: values.sum(min_count=1)),
            )
        )
        grouped["ratio_area_agrietada"] = grouped["area_grietas_px2"] / grouped["area_analizada_px2"]
        grouped["porcentaje_area_agrietada"] = 100.0 * grouped["ratio_area_agrietada"]
        grouped["estado_area"] = np.where(
            (grouped["n_fotos_con_dimension"] == grouped["n_fotos"])
            & (grouped["n_grietas_con_area"] == grouped["n_grietas"]),
            "ok",
            "incompleto",
        )
        return grouped

    per_dogbone = aggregate(["mezcla", "dogbone"])
    median_heights = (
        per_image.groupby(["mezcla", "dogbone"], observed=True)["alto_imagen_mm"]
        .median()
        .rename("alto_banda_ensayo_mm")
        .reset_index()
    )
    per_dogbone = per_dogbone.merge(
        median_heights,
        on=["mezcla", "dogbone"],
        how="left",
        validate="one_to_one",
    )
    per_dogbone["largo_ensayo_mm"] = test_length_mm
    per_dogbone["area_ensayo_nominal_mm2"] = (
        per_dogbone["largo_ensayo_mm"] * per_dogbone["alto_banda_ensayo_mm"]
    )
    per_dogbone["ratio_area_agrietada_ensayo"] = (
        per_dogbone["area_grietas_mm2"] / per_dogbone["area_ensayo_nominal_mm2"]
    )
    per_dogbone["porcentaje_area_agrietada_ensayo"] = (
        100.0 * per_dogbone["ratio_area_agrietada_ensayo"]
    )
    per_mix = aggregate(["mezcla"])
    dogbone_counts = per_dogbone.groupby("mezcla", observed=True)["dogbone"].nunique()
    per_mix["n_dogbones"] = per_mix["mezcla"].map(dogbone_counts).astype(int)
    nominal_area = (
        per_dogbone.groupby("mezcla", as_index=False, observed=True)
        .agg(
            area_ensayo_nominal_mm2=("area_ensayo_nominal_mm2", "sum"),
            largo_ensayo_mm=("largo_ensayo_mm", "first"),
        )
    )
    per_mix = per_mix.merge(nominal_area, on="mezcla", how="left", validate="one_to_one")
    per_mix["ratio_area_agrietada_ensayo"] = (
        per_mix["area_grietas_mm2"] / per_mix["area_ensayo_nominal_mm2"]
    )
    per_mix["porcentaje_area_agrietada_ensayo"] = 100.0 * per_mix["ratio_area_agrietada_ensayo"]
    return per_image, per_dogbone, per_mix


def write_area_summary_excel(area_per_mix: pd.DataFrame, output_path: Path) -> None:
    """Exporta el resumen de area con una variable por columna y formato legible."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Resumen por mezcla"
    sheet.sheet_view.showGridLines = False

    headers = [
        "Mezcla",
        "Dogbones",
        "Fotografias analizadas",
        "Grietas unicas",
        "Area agrietada (mm2)",
        "Area total de ensayo (mm2)",
        "Ratio (adimensional)",
        "Area agrietada (%)",
    ]
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    title_cell = sheet.cell(row=1, column=1, value="Area agrietada por mezcla")
    title_cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="1F4E78")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[1].height = 25

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    thin_gray = Side(style="thin", color="B7C9D6")
    for column, header in enumerate(headers, start=1):
        cell = sheet.cell(row=3, column=column, value=header)
        cell.font = Font(bold=True, color="1F1F1F")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=thin_gray)
    sheet.row_dimensions[3].height = 34

    ordered = area_per_mix.set_index("mezcla").reindex(MIXES).reset_index()
    for row_number, row in enumerate(ordered.itertuples(index=False), start=4):
        ratio = float(row.ratio_area_agrietada_ensayo)
        values = [
            MIX_TITLES[str(row.mezcla)],
            int(row.n_dogbones),
            int(row.n_fotos),
            int(row.n_grietas),
            float(row.area_grietas_mm2),
            float(row.area_ensayo_nominal_mm2),
            ratio,
            ratio,
        ]
        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row=row_number, column=column, value=value)
            cell.alignment = Alignment(
                horizontal="left" if column == 1 else "center",
                vertical="center",
            )

    total_row = 4 + len(ordered)
    total_crack_area = float(ordered["area_grietas_mm2"].sum())
    total_test_area = float(ordered["area_ensayo_nominal_mm2"].sum())
    total_ratio = total_crack_area / total_test_area if total_test_area else np.nan
    total_values = [
        "TOTAL",
        int(ordered["n_dogbones"].sum()),
        int(ordered["n_fotos"].sum()),
        int(ordered["n_grietas"].sum()),
        total_crack_area,
        total_test_area,
        total_ratio,
        total_ratio,
    ]
    for column, value in enumerate(total_values, start=1):
        cell = sheet.cell(row=total_row, column=column, value=value)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="E2F0D9")
        cell.alignment = Alignment(horizontal="left" if column == 1 else "center")
        cell.border = Border(top=thin_gray)

    for row_number in range(4, total_row + 1):
        sheet.cell(row=row_number, column=5).number_format = "0.000"
        sheet.cell(row=row_number, column=6).number_format = "0.00"
        sheet.cell(row=row_number, column=7).number_format = "0.000000"
        sheet.cell(row=row_number, column=8).number_format = "0.000%"

    table = Table(displayName="TablaAreaAgrietada", ref=f"A3:H{total_row}")
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    sheet.add_table(table)
    sheet.freeze_panes = "A4"
    widths = [18, 12, 23, 17, 23, 29, 23, 21]
    for column, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(column)].width = width

    notes = workbook.create_sheet("Metodologia")
    notes.sheet_view.showGridLines = False
    notes.append(["Campo", "Definicion"])
    definitions = [
        ("Area agrietada", "Suma de area_mascara_px2 convertida a mm2 con la calibracion de cada Dogbone."),
        ("Area total de ensayo", "Suma, por Dogbone, de 100 mm por la altura fisica mediana de la banda fotografiada."),
        ("Ratio", "Area agrietada dividida por area total de ensayo."),
        ("Porcentaje", "El mismo ratio mostrado con formato porcentual."),
        ("Duplicados", "Una misma combinacion de mezcla, Dogbone, imagen e indice de prediccion se cuenta una sola vez."),
    ]
    for definition in definitions:
        notes.append(definition)
    for cell in notes[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center")
    notes.column_dimensions["A"].width = 24
    notes.column_dimensions["B"].width = 105
    for row in notes.iter_rows(min_row=2, max_col=2):
        row[0].font = Font(bold=True)
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    notes.freeze_panes = "A2"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)


def crack_pattern_characterization(
    detections: pd.DataFrame,
    per_dogbone: pd.DataFrame,
    area_per_dogbone: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Resume conteos reales, anchos por Dogbone y area total fotografiada por mezcla."""
    width_by_dogbone = (
        detections.groupby(["mezcla", "dogbone"], as_index=False, observed=True)
        .agg(
            ancho_medio_grieta_um=("ancho_grieta_media_um", "mean"),
            ancho_maximo_grieta_um=("ancho_grieta_max_um", "max"),
        )
    )
    dogbone_table = per_dogbone.merge(
        width_by_dogbone,
        on=["mezcla", "dogbone"],
        how="left",
        validate="one_to_one",
    )
    dogbone_table = dogbone_table.merge(
        area_per_dogbone,
        on=["mezcla", "dogbone"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_area"),
    )

    rows = []
    for mix, group in dogbone_table.groupby("mezcla", sort=False, observed=True):
        row: dict[str, float | int | str] = {
            "mezcla": mix,
            "n_dogbones": int(len(group)),
            "n_fotos_total": int(group["n_fotos"].sum()),
            "numero_grietas_total": int(group["n_grietas"].sum()),
            "area_grietas_total_mm2": float(group["area_grietas_mm2"].sum()),
            "area_analizada_total_mm2": float(group["area_analizada_mm2"].sum()),
            "area_ensayo_nominal_total_mm2": float(group["area_ensayo_nominal_mm2"].sum()),
        }
        row["ratio_area_agrietada_imagenes_total"] = (
            row["area_grietas_total_mm2"] / row["area_analizada_total_mm2"]
            if row["area_analizada_total_mm2"]
            else np.nan
        )
        row["porcentaje_area_agrietada_imagenes_total"] = (
            100.0 * row["ratio_area_agrietada_imagenes_total"]
        )
        row["ratio_area_agrietada_ensayo_total"] = (
            row["area_grietas_total_mm2"] / row["area_ensayo_nominal_total_mm2"]
            if row["area_ensayo_nominal_total_mm2"]
            else np.nan
        )
        row["porcentaje_area_agrietada_ensayo_total"] = (
            100.0 * row["ratio_area_agrietada_ensayo_total"]
        )
        for source, prefix in [
            ("ancho_medio_grieta_um", "ancho_medio_grieta_um"),
            ("ancho_maximo_grieta_um", "ancho_maximo_grieta_um"),
        ]:
            values = group[source].dropna()
            row[f"{prefix}_media_db"] = float(values.mean()) if not values.empty else np.nan
            row[f"{prefix}_de_db"] = float(values.std(ddof=1)) if len(values) > 1 else 0.0
        rows.append(row)
    numeric_table = pd.DataFrame(rows)

    def mean_sd(row: pd.Series, prefix: str) -> str:
        return f"{row[f'{prefix}_media_db']:.1f} ± {row[f'{prefix}_de_db']:.1f}"

    formatted_rows = []
    for _, row in numeric_table.iterrows():
        formatted_rows.append(
            {
                "Tipo de ECC": MIX_TITLES[str(row["mezcla"])],
                "Fotos analizadas": str(int(row["n_fotos_total"])),
                "Numero total de grietas": str(int(row["numero_grietas_total"])),
                "Ancho medio de grieta (um)": mean_sd(row, "ancho_medio_grieta_um"),
                "Ancho maximo de grieta (um)": mean_sd(row, "ancho_maximo_grieta_um"),
                "Area agrietada / ensayo (%)": f"{row['porcentaje_area_agrietada_ensayo_total']:.3f}",
            }
        )
    return dogbone_table, numeric_table, pd.DataFrame(formatted_rows)


def save_note(
    output_dir: Path,
    calibration_mode: str,
    image_width_mm: float,
    step_mm: float,
    test_length_mm: float,
    mix_calibration: pd.DataFrame,
) -> None:
    calibration_text = mix_calibration.to_string(index=False)
    if calibration_mode == "image-width":
        scale_text = (
            "ESCALA USADA\n"
            f"- Se volvio a la escala anterior: {image_width_mm} mm asociados al ancho de la imagen.\n"
            "- Conversion usada por Dogbone: um/px = image_width_mm * 1000 / image_width_px.\n"
            "- El avance de 5 mm entre fotos se usa como posicion longitudinal, no para aumentar la escala.\n"
            "- La calibracion por registro entre fotos se descarto para los resultados principales porque aumento demasiado los anchos.\n"
        )
    else:
        scale_text = (
            "ESCALA USADA\n"
            f"- Las fotos avanzan {step_mm} mm a lo largo del largo de ensayo.\n"
            "- Para cada Dogbone se estimo el desplazamiento en pixeles entre fotos consecutivas.\n"
            "- Conversion usada: um/px = avance_um / desplazamiento_px_mediano.\n"
        )
    note = (
        "Resultados de crack pattern\n"
        "===========================\n\n"
        "La inferencia de Roboflow se ejecuto sobre las imagenes de esta mezcla.\n"
        "El ancho en pixeles proviene de la mascara de segmentacion mediante distancia al esqueleto.\n\n"
        f"{scale_text}"
        "- Las columnas en pixeles no dependen de esta calibracion.\n"
        "- Los conteos usan todas las fotos observadas y no se normalizan a 20 fotos.\n"
        "- Las predicciones repetidas con la misma imagen e indice se cuentan una sola vez.\n"
        "- El ratio de area es la suma de area_mascara_px2 dividida por el area total de las imagenes analizadas.\n"
        f"- El ratio nominal de ensayo usa {test_length_mm:g} mm por la altura fisica mediana de la imagen para cada Dogbone.\n"
        "- Sin los poligonos originales no es posible unir mascaras diferentes que se solapen espacialmente.\n\n"
        "Calibracion por Dogbone:\n"
        f"{calibration_text}\n"
    )
    (output_dir / "NOTA_CALIBRACION.txt").write_text(note, encoding="utf-8")


def plot_single_mix(mix: str, bin_counts: pd.Series, output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.0, 4.4), dpi=300)
    x = np.arange(len(BIN_LABELS_UM))
    ax.bar(x, bin_counts.to_numpy(), width=0.72, color=COLORS[mix], label=mix)
    ax.set_xticks(x)
    ax.set_xticklabels(BIN_LABELS_UM, fontsize=8)
    ax.set_ylabel("Number of Cracks", fontsize=10, fontweight="bold")
    ax.set_xlabel("Crack Width (µm)", fontsize=10, fontweight="bold")
    ax.set_title(f"Distribucion de ancho de grieta - mezcla {mix}", fontsize=11)
    ax.legend(frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_mix_by_dogbone(
    mix: str,
    mix_detections: pd.DataFrame,
    mix_dogbones: pd.DataFrame,
    output_path: Path,
) -> None:
    """Grafica los conteos observados de cada Dogbone, sin reescalarlos."""
    dogbones = mix_dogbones.sort_values("dogbone")["dogbone"].tolist()
    fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=300)
    x = np.arange(len(BIN_LABELS_UM))
    width = 0.78 / max(1, len(dogbones))
    offsets = (np.arange(len(dogbones)) - (len(dogbones) - 1) / 2) * width
    ymax = 0.0

    for offset, dogbone in zip(offsets, dogbones):
        db_label = str(dogbone).split("_")[-1]
        db_detections = mix_detections[mix_detections["dogbone"] == dogbone]
        counts = counts_by_bins(db_detections["ancho_grieta_media_um"]).astype(float)
        values = counts.to_numpy()
        ymax = max(ymax, float(values.max(initial=0.0)))
        ax.bar(
            x + offset,
            values,
            width=width,
            color=DOGBONE_COLORS.get(db_label, "#7f7f7f"),
            label=db_label,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(BIN_LABELS_UM, fontsize=8)
    ax.set_xlabel("Crack Width (µm)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Number of Cracks", fontsize=10, fontweight="bold")
    ax.set_title(MIX_TITLES[mix], fontsize=12, fontweight="bold")
    ax.set_ylim(0, max(1.0, ymax * 1.18))
    ax.legend(frameon=False, fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_all_mixes_by_dogbone(
    detections: pd.DataFrame,
    per_dogbone: pd.DataFrame,
    output_path: Path,
    bin_labels: list[str] = BIN_LABELS_UM,
    counts_function=counts_by_bins,
    title: str = "Crack Width Distribution by ECC Mixture and Dogbone",
) -> None:
    """Un solo grafico con todos los dogbones y familias de color por mezcla."""
    fig, ax = plt.subplots(figsize=(13.8, 6.6), dpi=300)
    x = np.arange(len(bin_labels))
    series = []
    for mix in MIXES:
        dogbones = per_dogbone[per_dogbone["mezcla"] == mix].sort_values("dogbone")
        for dogbone in dogbones["dogbone"].tolist():
            db_label = str(dogbone).split("_")[-1]
            series.append((mix, dogbone, db_label))

    width = 0.84 / len(series)
    offsets = (np.arange(len(series)) - (len(series) - 1) / 2) * width
    ymax = 0.0
    for offset, (mix, dogbone, db_label) in zip(offsets, series):
        db_detections = detections[
            (detections["mezcla"] == mix) & (detections["dogbone"] == dogbone)
        ]
        counts = counts_function(db_detections["ancho_grieta_media_um"]).astype(float)
        values = counts.to_numpy()
        ymax = max(ymax, float(values.max(initial=0.0)))
        ax.bar(
            x + offset,
            values,
            width=width,
            color=MIX_DOGBONE_PALETTES[mix][db_label],
            edgecolor="#ffffff",
            linewidth=0.35,
        )

    ax.set_title(
        title,
        fontsize=13,
        fontweight="bold",
        pad=16,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(bin_labels, fontsize=8.5)
    ax.set_xlabel("Crack Width (µm)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Number of Cracks", fontsize=11, fontweight="bold")
    ax.set_ylim(0, max(1.0, ymax * 1.18))
    legend_handles = [
        Patch(facecolor=MIX_LEGEND_COLORS[mix], edgecolor="none", label=MIX_TITLES[mix])
        for mix in MIXES
    ]
    ax.legend(
        handles=legend_handles,
        frameon=False,
        fontsize=8.5,
        ncol=4,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.01),
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, linewidth=0.6)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(output_path)
    plt.close(fig)


def plot_grouped_panel(
    all_counts: pd.DataFrame,
    groups: list[list[str]],
    output_path: Path,
) -> None:
    fig, axes = plt.subplots(len(groups), 1, figsize=(7.2, 7.8), dpi=300, sharex=True)
    if len(groups) == 1:
        axes = [axes]

    x = np.arange(len(BIN_LABELS_UM))
    for ax, group in zip(axes, groups):
        width = 0.72 / len(group)
        offsets = (np.arange(len(group)) - (len(group) - 1) / 2) * width
        for offset, mix in zip(offsets, group):
            ax.bar(
                x + offset,
                all_counts[mix].to_numpy(),
                width=width,
                color=COLORS[mix],
                label=mix,
            )
        ymax = max(5, int(all_counts[group].to_numpy().max()))
        ax.set_ylim(0, ymax + max(3, int(ymax * 0.18)))
        ax.set_xticks(x)
        ax.set_xticklabels(BIN_LABELS_UM, fontsize=8)
        ax.tick_params(axis="x", labelbottom=True)
        ax.set_xlabel("Crack Width (um)", fontsize=10, fontweight="bold")
        ax.set_ylabel("Number of Cracks", fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8, loc="upper right")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", alpha=0.18, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_all_mixes(all_counts: pd.DataFrame, output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=300)
    x = np.arange(len(BIN_LABELS_UM))
    width = 0.78 / len(MIXES)
    offsets = (np.arange(len(MIXES)) - (len(MIXES) - 1) / 2) * width
    for offset, mix in zip(offsets, MIXES):
        ax.bar(x + offset, all_counts[mix].to_numpy(), width=width, color=COLORS[mix], label=mix)
    ax.set_xticks(x)
    ax.set_xticklabels(BIN_LABELS_UM, fontsize=8)
    ax.set_ylabel("Number of Cracks", fontsize=10, fontweight="bold")
    ax.set_xlabel("Crack Width (um)", fontsize=10, fontweight="bold")
    ax.set_title("Distribucion de ancho de grieta por mezcla", fontsize=11)
    ax.legend(frameon=False, fontsize=8, ncol=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.2, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_characterization_table(
    formatted_table: pd.DataFrame,
    output_path: Path,
) -> None:
    """Dibuja una tabla sin bordes verticales, similar a una tabla de articulo."""
    fig, ax = plt.subplots(figsize=(13.2, 3.55), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.94,
        "Resumen de caracterizacion del patron de grietas",
        ha="center",
        va="center",
        fontsize=11,
        fontfamily="DejaVu Serif",
    )
    column_x = [0.08, 0.21, 0.34, 0.52, 0.70, 0.89]
    headers = [
        "Tipo de ECC",
        "Fotos\nanalizadas",
        "Numero total\nde grietas",
        "Ancho medio de\ngrieta (um)",
        "Ancho maximo de\ngrieta (um)",
        "Area agrietada /\narea de ensayo (%)",
    ]
    ax.hlines(0.84, 0.025, 0.975, color="black", linewidth=0.8)
    for x, header in zip(column_x, headers):
        ax.text(
            x,
            0.74,
            header,
            ha="center",
            va="center",
            fontsize=8.8,
            fontfamily="DejaVu Serif",
        )
    ax.hlines(0.63, 0.025, 0.975, color="black", linewidth=0.55)

    row_y = np.linspace(0.54, 0.18, len(formatted_table))
    for y, (_, row) in zip(row_y, formatted_table.iterrows()):
        values = row.tolist()
        for x, value in zip(column_x, values):
            ax.text(
                x,
                y,
                str(value),
                ha="center",
                va="center",
                fontsize=8.9,
                fontfamily="DejaVu Serif",
            )
    ax.hlines(0.10, 0.025, 0.975, color="black", linewidth=0.8)
    ax.text(
        0.025,
        0.035,
        "Valores: media ± desviacion estandar entre dogbones.",
        ha="left",
        va="center",
        fontsize=7.6,
        fontstyle="italic",
        fontfamily="DejaVu Serif",
        alpha=0.0,
    )
    ax.text(
        0.025,
        0.035,
        "Anchos: media +/- desviacion estandar entre Dogbones. Area de ensayo: 100 mm por la altura fisica de la banda fotografiada.",
        ha="left",
        va="center",
        fontsize=7.2,
        fontstyle="italic",
        fontfamily="DejaVu Serif",
    )
    fig.tight_layout(pad=0.4)
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Organiza resultados de grietas por mezcla.")
    parser.add_argument("--global-dir", type=Path, default=Path("resultados_crack_global"))
    parser.add_argument(
        "--calibration-mode",
        choices=["image-width", "step-registration"],
        default=None,
        help="image-width reproduce la escala anterior; step-registration usa el avance entre fotos.",
    )
    parser.add_argument("--image-width-mm", type=float, default=5.0, help="Ancho real asociado a la imagen completa.")
    parser.add_argument("--step-mm", type=float, default=5.0, help="Avance real entre fotos consecutivas.")
    parser.add_argument("--test-length-mm", type=float, default=100.0, help="Largo nominal de ensayo para el ratio de area.")
    parser.add_argument("--min-shift-px", type=float, default=200.0)
    parser.add_argument("--max-shift-px", type=float, default=1200.0)
    parser.add_argument("--reference-csv", type=Path, help="Referencias manuales sobre las máscaras locales.")
    args = parser.parse_args()

    if args.test_length_mm <= 0:
        parser.error("--test-length-mm debe ser mayor que cero")

    global_dir = args.global_dir.resolve()
    crack_dir = Path(__file__).resolve().parent
    protected = (crack_dir / "202610").resolve()
    if global_dir.is_relative_to(protected) or Path.cwd().resolve().is_relative_to(protected):
        parser.error("202610 es de solo lectura. Indica --global-dir fuera de 202610.")
    raw_measurements = read_csv(global_dir / "mediciones_crack.csv")
    if "ruta_mascara" in raw_measurements.columns:
        from organizar_resultados_local import organize_local

        if not global_dir.is_relative_to((crack_dir / "202630").resolve()):
            parser.error("Las salidas locales de --global-dir deben quedar dentro de 202630.")
        if args.calibration_mode:
            parser.error("Las mediciones locales se organizan en píxeles.")
        try:
            organize_local(global_dir, raw_measurements, args.reference_csv)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Error: {exc}\n")
        return
    if args.reference_csv:
        parser.error("--reference-csv requiere mediciones locales con máscaras.")
    args.calibration_mode = args.calibration_mode or "image-width"
    if args.calibration_mode == "step-registration":
        calibration = registration_calibration_table(
            measurements=raw_measurements,
            step_mm=args.step_mm,
            min_shift_px=args.min_shift_px,
            max_shift_px=args.max_shift_px,
        )
    else:
        calibration = image_width_calibration_table(
            measurements=raw_measurements,
            image_width_mm=args.image_width_mm,
        )
    measurements = add_width_columns(raw_measurements, calibration)
    detections = crack_rows(measurements)
    duplicates_removed = int(measurements["tiene_grieta"].sum()) - len(detections)
    image_summary, dogbone_summary = measurement_summary_tables(raw_measurements)
    per_dogbone, mix_comparability = count_tables(measurements, detections)
    area_per_image, area_per_dogbone, area_per_mix = cracked_area_tables(
        measurements,
        detections,
        args.test_length_mm,
    )
    width_per_dogbone, width_per_mix = width_distribution_tables(detections, per_dogbone)
    characterization_db, characterization_numeric, characterization_formatted = (
        crack_pattern_characterization(detections, per_dogbone, area_per_dogbone)
    )

    global_hist_dir = global_dir / "histogramas_por_mezcla"
    global_hist_dir.mkdir(parents=True, exist_ok=True)
    measurements.to_csv(global_dir / "mediciones_crack_limpio.csv", index=False, encoding="utf-8-sig")
    calibration.to_csv(global_dir / "calibracion_por_dogbone.csv", index=False, encoding="utf-8-sig")
    image_summary.to_csv(global_dir / "resumen_por_imagen.csv", index=False, encoding="utf-8-sig")
    dogbone_summary.to_csv(global_dir / "resumen_por_dogbone.csv", index=False, encoding="utf-8-sig")
    per_dogbone.to_csv(global_dir / "comparabilidad_por_dogbone.csv", index=False, encoding="utf-8-sig")
    mix_comparability.to_csv(global_dir / "comparabilidad_por_mezcla.csv", index=False, encoding="utf-8-sig")
    area_per_image.to_csv(global_dir / "area_agrietada_por_imagen.csv", index=False, encoding="utf-8-sig")
    area_per_dogbone.to_csv(global_dir / "area_agrietada_por_dogbone.csv", index=False, encoding="utf-8-sig")
    area_per_mix.to_csv(global_dir / "area_agrietada_por_mezcla.csv", index=False, encoding="utf-8-sig")
    write_area_summary_excel(
        area_per_mix,
        global_dir / "resumen_area_agrietada_por_mezcla.xlsx",
    )
    characterization_db.to_csv(
        global_dir / "caracterizacion_patron_grietas_por_dogbone.csv",
        index=False,
        encoding="utf-8-sig",
    )
    characterization_numeric.to_csv(
        global_dir / "tabla_resumen_patron_grietas_numerica.csv",
        index=False,
        encoding="utf-8-sig",
    )
    characterization_formatted.to_csv(
        global_dir / "tabla_resumen_patron_grietas.csv",
        index=False,
        encoding="utf-8-sig",
    )
    width_per_dogbone.to_csv(
        global_hist_dir / "distribucion_ancho_observada_por_dogbone_um.csv",
        index=False,
        encoding="utf-8-sig",
    )
    width_per_mix.to_csv(
        global_hist_dir / "distribucion_ancho_observada_por_mezcla_um.csv",
        index=False,
        encoding="utf-8-sig",
    )

    all_counts = pd.DataFrame(index=BIN_LABELS_UM)
    for mix in MIXES:
        mix_dir = Path(mix) / "resultados_crack"
        tables_dir = mix_dir / "tablas"
        hist_dir = mix_dir / "histogramas"
        tables_dir.mkdir(parents=True, exist_ok=True)
        hist_dir.mkdir(parents=True, exist_ok=True)

        mix_measurements = measurements[measurements["mezcla"] == mix].copy()
        mix_image_summary = image_summary[image_summary["mezcla"] == mix].copy()
        mix_dogbone_summary = dogbone_summary[dogbone_summary["mezcla"] == mix].copy()
        mix_detections = detections[detections["mezcla"] == mix].copy()
        mix_calibration = calibration[calibration["mezcla"] == mix].copy()
        mix_dogbones = per_dogbone[per_dogbone["mezcla"] == mix].copy()
        mix_width_distribution = width_per_dogbone[width_per_dogbone["mezcla"] == mix].copy()
        mix_area_images = area_per_image[area_per_image["mezcla"] == mix].copy()
        mix_area_dogbones = area_per_dogbone[area_per_dogbone["mezcla"] == mix].copy()
        mix_area_summary = area_per_mix[area_per_mix["mezcla"] == mix].copy()

        mix_measurements.to_csv(tables_dir / "mediciones_crack.csv", index=False, encoding="utf-8-sig")
        mix_image_summary.to_csv(tables_dir / "resumen_por_imagen.csv", index=False, encoding="utf-8-sig")
        mix_dogbone_summary.to_csv(tables_dir / "resumen_por_dogbone.csv", index=False, encoding="utf-8-sig")
        mix_calibration.to_csv(tables_dir / "calibracion_por_dogbone.csv", index=False, encoding="utf-8-sig")
        mix_dogbones.to_csv(tables_dir / "comparabilidad_por_dogbone.csv", index=False, encoding="utf-8-sig")
        mix_width_distribution.to_csv(
            tables_dir / "distribucion_ancho_observada_por_dogbone_um.csv",
            index=False,
            encoding="utf-8-sig",
        )
        mix_area_images.to_csv(tables_dir / "area_agrietada_por_imagen.csv", index=False, encoding="utf-8-sig")
        mix_area_dogbones.to_csv(tables_dir / "area_agrietada_por_dogbone.csv", index=False, encoding="utf-8-sig")
        mix_area_summary.to_csv(tables_dir / "area_agrietada_por_mezcla.csv", index=False, encoding="utf-8-sig")
        counts = counts_by_bins(mix_detections["ancho_grieta_media_um"])
        all_counts[mix] = counts
        counts_table = counts.rename("numero_grietas").reset_index()
        counts_table.columns = ["rango_ancho_um", "numero_grietas"]
        counts_table.to_csv(
            tables_dir / "distribucion_ancho_um.csv",
            index=False,
            encoding="utf-8-sig",
        )
        plot_mix_by_dogbone(
            mix=mix,
            mix_detections=mix_detections,
            mix_dogbones=mix_dogbones,
            output_path=hist_dir / "histograma_ancho_grieta_por_dogbone_um.png",
        )
        save_note(
            mix_dir,
            args.calibration_mode,
            args.image_width_mm,
            args.step_mm,
            args.test_length_mm,
            mix_calibration,
        )

    all_counts.to_csv(
        global_hist_dir / "distribucion_ancho_por_mezcla_um.csv",
        encoding="utf-8-sig",
        index_label="rango_ancho_um",
    )
    plot_all_mixes_by_dogbone(
        detections=detections,
        per_dogbone=per_dogbone,
        output_path=global_hist_dir / "histograma_comparativo_4_mezclas_por_dogbone_um.png",
    )
    plot_all_mixes_by_dogbone(
        detections=detections,
        per_dogbone=per_dogbone,
        output_path=(
            global_hist_dir
            / "histograma_comparativo_4_mezclas_por_dogbone_hasta_120_um.png"
        ),
        bin_labels=BIN_LABELS_UM_120,
        counts_function=counts_by_bins_120,
        title="Crack Width Distribution by ECC Mixture (30 µm Bins)",
    )
    plot_characterization_table(
        formatted_table=characterization_formatted,
        output_path=global_hist_dir / "tabla_resumen_patron_grietas.png",
    )

    print(f"Detecciones unicas con ancho medido: {len(detections)}")
    print(f"Duplicados exactos omitidos: {duplicates_removed}")
    for mix in MIXES:
        print(f"{mix}: {int((detections['mezcla'] == mix).sum())} grietas")
    print("CSV globales y por mezcla regenerados.")
    print(f"Resultados por mezcla guardados en: {', '.join(str(Path(m) / 'resultados_crack') for m in MIXES)}")
    print("Cada histograma muestra los conteos observados en todas las fotos, sin normalizacion.")


if __name__ == "__main__":
    main()
