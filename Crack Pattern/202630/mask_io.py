"""Read images and export original-resolution instance masks."""
from pathlib import Path
import sys

import cv2
import numpy as np

from local_paths import ROOT

# The same width implementation serves the historical and local entry points.
sys.path.insert(0, str(ROOT.parent))
from crack_measurement import width_from_mask


def read_image(path: Path, flags: int = cv2.IMREAD_COLOR) -> np.ndarray:
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), flags)
    if image is None:
        raise ValueError(f"No se pudo decodificar {path}")
    return image


def write_png(path: Path, pixels: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(".png", pixels)
    if not ok:
        raise OSError(f"No se pudo codificar {path}.")
    path.write_bytes(encoded.tobytes())


def predict_instances(model, image: np.ndarray, *, imgsz: int, device: str, conf: float):
    result = model.predict(
        image, imgsz=imgsz, device=device, conf=conf, max_det=300,
        retina_masks=True, verbose=False, save=False,
    )[0]
    masks = None if result.masks is None else result.masks.data
    if tuple(result.orig_shape) != image.shape[:2]:
        raise ValueError("La predicción cambió las dimensiones de la foto original.")
    if masks is None:
        if len(result.boxes):
            raise ValueError("El modelo entregó detecciones sin máscara.")
        return result, []
    if tuple(masks.shape[1:]) != image.shape[:2] or len(masks) != len(result.boxes):
        raise ValueError("Las máscaras no coinciden con la foto original o el número de predicciones.")
    instances = []
    boxes = result.boxes.cpu()
    for index, mask in enumerate(masks.cpu().numpy()):
        binary = mask > 0.5
        if binary.any():
            instances.append((index, float(boxes.conf[index]), int(boxes.cls[index]), binary))
    return result, instances
