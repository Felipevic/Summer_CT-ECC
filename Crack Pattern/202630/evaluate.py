'''Evaluate mask AP and a validation-only operating threshold.'''
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from derive_data import DESTINATION
from local_paths import ROOT, output_path, sha256, write_csv, write_json
from mask_io import predict_instances, read_image, width_from_mask, write_png
from prepare_data import pair_files
from train import BEST_WEIGHTS, IMAGE_SIZE, checked_dataset, load_segment_model, select_device

AP_CONF = 0.001
MASK_IOU = 0.50
FINE_WIDTH_PX = 4.0


def reference_masks(label: Path, shape: tuple[int, int]):
    rows = []
    height, width = shape
    for line in label.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        cls, *points = line.split()
        coordinates = np.array(points, dtype=float).reshape(-1, 2)
        pixels = np.round(coordinates * (width, height)).astype(np.int32)
        mask = np.zeros(shape, dtype=np.uint8)
        cv2.fillPoly(mask, [pixels], 1)
        binary = mask.astype(bool)
        measurement = width_from_mask(binary)
        rows.append((int(cls), binary, int(binary.sum()),
                     measurement.get("ancho_grieta_mediana_px", float("inf")) <= FINE_WIDTH_PX))
    return rows


def prediction_events(instances, references):
    unused = set(range(len(references)))
    for index, score, cls, mask in sorted(instances, key=lambda record: (-record[1], record[0])):
        area = int(mask.sum())
        x, y, width, height = cv2.boundingRect(mask.astype(np.uint8))
        region = np.s_[y:y + height, x:x + width]
        options = []
        for ref_index in sorted(unused):
            ref_cls, reference, ref_area, _ = references[ref_index]
            if ref_cls != cls or min(area, ref_area) < MASK_IOU * max(area, ref_area):
                continue
            intersection = np.count_nonzero(mask[region] & reference[region])
            iou = intersection / (area + ref_area - intersection)
            if iou >= MASK_IOU:
                options.append((iou, -ref_index, ref_index))
        matched = max(options)[-1] if options else None
        if matched is not None:
            unused.remove(matched)
        yield {"prediction_index": index, "confidence": score, "tp": int(matched is not None),
               "fine_tp": int(matched is not None and references[matched][3]), "reference_index": matched}


def summarize(threshold, tp, fp, fine_tp, total, fine_total) -> dict:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / total if total else 0.0
    denominator = 4 * precision + recall
    return {"threshold": threshold, "tp": tp, "fp": fp, "fn": total - tp,
            "references": total, "fine_references": fine_total,
            "fine_tp": fine_tp, "precision": precision, "recall": recall,
            "f2": 5 * precision * recall / denominator if denominator else 0.0,
            "fine_recall": fine_tp / fine_total if fine_total else None}


def threshold_table(events, total, fine_total, min_precision: float | None = None):
    grouped = {}
    for event in events:
        score = event["confidence"]
        counts = grouped.setdefault(score, [0, 0, 0])
        counts[0] += event["tp"]
        counts[1] += not event["tp"]
        counts[2] += event["fine_tp"]
    # Include a fixed fallback for a model with zero true positives in validation.
    grouped.setdefault(0.25, [0, 0, 0])
    grouped.setdefault(AP_CONF, [0, 0, 0])
    tp = fp = fine_tp = 0
    table = []
    for score, counts in sorted(grouped.items(), reverse=True):
        tp += counts[0]
        fp += counts[1]
        fine_tp += counts[2]
        table.append(summarize(score, tp, fp, fine_tp, total, fine_total))
    eligible = table
    if min_precision is not None:
        eligible = [row for row in table if row["tp"] and row["precision"] >= min_precision]
    best = max(eligible, key=lambda row: (row["f2"], row["recall"], row["threshold"]), default=None)
    if best is None:
        return table, None
    if best["f2"] == 0:
        best = next(row for row in table if row["threshold"] == 0.25)
    return table, best


def validation_sha(pairs, folder: Path, names: list[str]) -> str:
    identity = hashlib.sha256(json.dumps(names).encode())
    for image, label in pairs:
        identity.update(f"{image.relative_to(folder)}:{sha256(image)}:{sha256(label)}\n".encode())
    return identity.hexdigest()


def evaluate(args) -> None:
    from ultralytics.data.utils import check_det_dataset

    data_yaml = args.data.resolve()
    dataset = checked_dataset(data_yaml)
    split = args.split or ("test" if "test" in dataset.splits else "val")
    images = dataset.splits.get(split)
    if images is None:
        raise ValueError(f"El YAML no define el split {split}.")
    yolo_data = check_det_dataset(str(data_yaml), autodownload=False, split=split)
    if Path(yolo_data[split]) != images:
        raise ValueError(f"Ultralytics resolvió un directorio distinto para {split}.")
    pairs = pair_files(images, images.with_name("labels"))
    val = dataset.splits["val"]
    val_pairs = pairs if split == "val" else pair_files(val, val.with_name("labels"))
    weights = args.weights.resolve()
    model = load_segment_model(weights)
    if list(model.names.values()) != dataset.names:
        raise ValueError(f"Las clases del checkpoint no coinciden con {data_yaml}.")
    model_id = weights.parent.parent.name if weights.parent.name == "weights" else weights.stem
    partition = "independent" if split == "test" and images.parent.name == "independent" else split
    output = output_path(args.output or ROOT / "outputs" / "evaluation" / model_id / partition)
    if output.exists():
        raise ValueError(f"Ya existe {output}. Elige otra salida con --output.")
    protocol = {"checkpoint_sha256": sha256(weights), "validation_sha256": validation_sha(val_pairs, val, dataset.names),
                "imgsz": args.imgsz, "mask_iou": MASK_IOU, "fine_median_width_px_max": FINE_WIDTH_PX,
                "ap_conf_floor": AP_CONF}
    if split == "test":
        frozen_path = args.threshold or ROOT / "outputs" / "evaluation" / model_id / "val" / "threshold.json"
        frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
        if any(frozen.get(key) != value for key, value in protocol.items()):
            raise ValueError("El umbral no corresponde al checkpoint, validación o protocolo actual.")
        threshold = float(frozen["threshold"])
        if not AP_CONF <= threshold <= 1:
            raise ValueError("Umbral congelado fuera del intervalo del protocolo.")
        min_precision = frozen.get("min_precision")
    else:
        min_precision = args.min_precision
    device = select_device(args.device)
    output.mkdir(parents=True, exist_ok=False)
    metrics = model.val(data=str(data_yaml), split=split, imgsz=args.imgsz, batch=args.batch, workers=0,
                        conf=AP_CONF, max_det=300, device=device, project=str(output), name="ultralytics",
                        plots=False, save_json=False)
    report = {**protocol, "checkpoint": str(weights), "data": str(data_yaml), "split": split,
              "partition": partition, "images": len(pairs), "mask_ap50": float(metrics.seg.map50),
              "mask_ap50_95": float(metrics.seg.map), "min_precision": min_precision}

    events = []
    photo_rows = []
    total = fine_total = 0
    for image_path, label in pairs:
        image = read_image(image_path)
        references = reference_masks(label, image.shape[:2])
        total += len(references)
        fine_total += sum(ref[3] for ref in references)
        _, instances = predict_instances(model, image, imgsz=args.imgsz, device=device, conf=AP_CONF)
        rel = image_path.relative_to(images)
        photo_rows.append({"image": rel.as_posix(), "label": label.relative_to(images.parent).as_posix(),
                           "width": image.shape[1], "height": image.shape[0], "references": len(references),
                           "fine_references": sum(ref[3] for ref in references)})
        events.extend({"image": rel.as_posix(), **event} for event in prediction_events(instances, references))
    if split == "val":
        table, selected = threshold_table(events, total, fine_total, min_precision)
        write_csv(output / "threshold_sweep.csv", table, list(table[0]))
        if selected is None:
            write_csv(output / "images.csv", photo_rows, list(photo_rows[0]))
            write_json(output / "metrics.json", {**report, "operating_point": None})
            print(f"Ningún umbral alcanza precisión ≥ {min_precision:.1%} con aciertos; {output}")
            return
        threshold = selected["threshold"]
    else:
        accepted = [row for row in events if row["confidence"] >= threshold]
        tp = sum(row["tp"] for row in accepted)
        selected = summarize(threshold, tp, len(accepted) - tp, sum(row["fine_tp"] for row in accepted),
                             total, fine_total)

    exported = []
    by_photo = {}
    for event in events:
        if event["confidence"] >= threshold:
            by_photo.setdefault(event["image"], {})[event["prediction_index"]] = event
    for image_path, label in pairs:
        rel = image_path.relative_to(images)
        if not args.overlays and rel.as_posix() not in by_photo:
            continue
        image = read_image(image_path)
        _, instances = predict_instances(model, image, imgsz=args.imgsz, device=device, conf=AP_CONF)
        selected_instances = by_photo.get(rel.as_posix(), {})
        for index, confidence, _, mask in instances:
            if index not in selected_instances:
                continue
            if confidence != selected_instances[index]["confidence"]:
                raise ValueError(f"Cambió la predicción al exportar {rel}, instancia {index}.")
            mask_path = output / "masks" / rel.parent / f"{rel.name}.{index:03d}.png"
            write_png(mask_path, mask.astype(np.uint8) * 255)
            exported.append({**selected_instances[index], "mask": mask_path.relative_to(output).as_posix()})
            if args.overlays:
                tint = (0, 127, 0) if selected_instances[index]["tp"] else (0, 0, 127)
                image[mask] = image[mask] // 2 + np.array(tint, dtype=np.uint8)
        if args.overlays:
            matched = {row["reference_index"] for row in selected_instances.values()}
            for index, (_, mask, _, _) in enumerate(reference_masks(label, image.shape[:2])):
                if index not in matched:
                    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    cv2.drawContours(image, contours, -1, (255, 205, 0), 1)
            write_png(output / "overlays" / rel.parent / f"{rel.name}.png", image)
    if len(exported) != selected["tp"] + selected["fp"]:
        raise ValueError("El número de máscaras exportadas no coincide con las detecciones evaluadas.")
    write_csv(output / "images.csv", photo_rows, list(photo_rows[0]))
    write_csv(output / "predictions.csv", exported,
              ["image", "prediction_index", "confidence", "tp", "fine_tp", "reference_index", "mask"])
    write_json(output / "metrics.json", {**report, "operating_point": selected})
    if split == "val":
        write_json(output / "threshold.json", {**protocol, "threshold": threshold,
                                               "min_precision": min_precision, "validation": selected})
    print(f"{partition}: máscara mAP50={report['mask_ap50']:.4f}; mAP50–95={report['mask_ap50_95']:.4f}; {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DESTINATION / "data.yaml")
    parser.add_argument("--weights", type=Path, default=BEST_WEIGHTS)
    parser.add_argument("--split", choices=("val", "test"))
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    parser.add_argument("--batch", type=int, default=2)
    parser.add_argument("--device", choices=("cuda:0", "cpu"), default="cuda:0")
    parser.add_argument("--threshold", type=Path, help="Archivo threshold.json congelado en validación para test.")
    parser.add_argument("--min-precision", type=float,
                        help="Precisión mínima en (0, 1] para elegir el umbral con --split val.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--overlays", action="store_true")
    args = parser.parse_args()
    if args.imgsz < 32 or args.imgsz % 32 or args.batch < 1:
        parser.error("Revisa --imgsz y --batch.")
    if args.threshold and args.split == "val":
        parser.error("El umbral se selecciona en val; --threshold se usa en test.")
    if args.min_precision is not None and (args.split != "val" or not 0 < args.min_precision <= 1):
        parser.error("--min-precision requiere --split val y un valor en (0, 1].")
    try:
        evaluate(args)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
