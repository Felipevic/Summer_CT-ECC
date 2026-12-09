"""Widths measured from a binary instance mask."""
import cv2
import numpy as np
from skimage.morphology import skeletonize


def width_from_mask(mask: np.ndarray) -> dict[str, float | str]:
    binary = mask.astype(bool)
    if not binary.any():
        return {}
    skeleton = skeletonize(binary)
    if not skeleton.any():
        return {}
    # Pad with background so cracks touching the frame have a finite distance.
    padded = np.pad(binary.astype(np.uint8), 1)
    distance = cv2.distanceTransform(padded, cv2.DIST_L2, 5)[1:-1, 1:-1]
    widths = 2.0 * distance[skeleton]
    return {
        "metodo_ancho": "mascara_distancia",
        "ancho_grieta_media_px": float(np.mean(widths)),
        "ancho_grieta_mediana_px": float(np.median(widths)),
        "ancho_grieta_max_px": float(np.max(widths)),
        "area_mascara_px2": int(binary.sum()),
        "longitud_esqueleto_px": int(skeleton.sum()),
    }
