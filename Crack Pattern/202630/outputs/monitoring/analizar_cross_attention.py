"""Summarize mask errors and training curves for the ECC comparison."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from statistics import mean
import sys

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evaluate import reference_masks
from local_paths import write_json
from mask_io import read_image, width_from_mask


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def analyze_split(baseline, variant, data):
    folders = {"base": baseline, "cross_attention": variant}
    predictions = {model: defaultdict(list) for model in folders}
    for model, folder in folders.items():
        for row in read_rows(folder / "predictions.csv"):
            predictions[model][row["image"]].append(row)
    stats = {model: {"hits_by_width": Counter(), "false_positives_by_iou": Counter()} for model in folders}
    totals = Counter()
    scores = {}
    for row in read_rows(variant / "images.csv"):
        name = row["image"]
        refs = reference_masks(data / row["label"], (int(row["height"]), int(row["width"])))
        labels = []
        for _, mask, _, _ in refs:
            width = width_from_mask(mask)["ancho_grieta_mediana_px"]
            labels.append("<=4 px" if width <= 4 else "(4, 8] px" if width <= 8 else ">8 px")
        totals.update(labels)
        for model, folder in folders.items():
            for prediction in predictions[model][name]:
                if prediction["tp"] == "1":
                    label = labels[int(prediction["reference_index"])]
                    stats[model]["hits_by_width"][label] += 1
                    continue
                mask = read_image(folder / prediction["mask"], cv2.IMREAD_GRAYSCALE) > 0
                area = int(mask.sum())
                x, y, w, h = cv2.boundingRect(mask.astype(np.uint8))
                region = np.s_[y:y + h, x:x + w]
                overlaps = [np.count_nonzero(mask[region] & ref[region]) for _, ref, _, _ in refs]
                best = max((shared / (area + ref[2] - shared) for ref, shared in zip(refs, overlaps)), default=0)
                bucket = ">=0.50" if best >= 0.5 else "0.15-0.50" if best >= 0.15 else "<0.15"
                stats[model]["false_positives_by_iou"][bucket] += 1
    for model, folder in folders.items():
        report = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
        assert sum(stats[model]["hits_by_width"].values()) == report["operating_point"]["tp"]
        assert sum(stats[model]["false_positives_by_iou"].values()) == report["operating_point"]["fp"]
        scores[model] = {"mask_ap50_95": report["mask_ap50_95"], "operating_point": report["operating_point"], **stats[model]}
    return {"references_by_width": totals, "results": scores}


def plot_runs(base, variant, monitor, output):
    fig, (ap_ax, loss_ax) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, layout="constrained")
    for folder, name, color in ((base, "YOLO11s base", "#395b9a"), (variant, "YOLO11s con atención cruzada", "#a95428")):
        rows = read_rows(folder / "results.csv")
        epochs = [int(row["epoch"]) for row in rows]
        ap = [100 * float(row["metrics/mAP50-95(M)"]) for row in rows]
        smoothed = [mean(ap[max(0, i - 4):i + 1]) for i in range(len(ap))]
        ap_ax.plot(epochs, ap, color=color, alpha=0.28, linewidth=1)
        ap_ax.plot(epochs, smoothed, color=color, label=name)
        loss_ax.plot(epochs, [float(row["val/seg_loss"]) for row in rows], color=color, label=f"{name}, validación")
        loss_ax.plot(epochs, [float(row["train/seg_loss"]) for row in rows], color=color, linestyle="--", label=f"{name}, entrenamiento")
    ap_ax.scatter(monitor["best_mask_epoch"], 100 * monitor["best_mask_ap50_95"], color="#a95428", zorder=3)
    ap_ax.set(title="mAP de máscara por época y media móvil de cinco épocas", ylabel="mAP50–95 (%)")
    loss_ax.set(xlabel="Época", ylabel="Pérdida de segmentación")
    for axis in (ap_ax, loss_ax):
        axis.axvline(monitor["epoch"], color="#333333", alpha=0.5, linewidth=1, linestyle=":")
        axis.grid(alpha=0.18)
        axis.legend(loc="best", frameon=False, fontsize=9)
    fig.savefig(output, dpi=175)
    plt.close(fig)


if __name__ == "__main__":
    name = "vicente_yolo11s_cross_attention_1024"
    run_root = ROOT / "runs" / "segment"
    variant_run = run_root / name
    monitor = json.loads((variant_run / "mask-monitor.json").read_text(encoding="utf-8"))
    baseline_root = ROOT / "outputs" / "yolo11s-refinement"
    evaluation = ROOT / "outputs" / "evaluation" / name
    plot_runs(run_root / "vicente_yolo11s_1024", variant_run, monitor, evaluation / "curvas.png")
    diagnostics = {}
    for split in ("val", "test"):
        folder = evaluation / split
        if (folder / "predictions.csv").is_file():
            diagnostics[split] = analyze_split(baseline_root / f"{split}-1024", folder, ROOT / "derived" / "ecc-v4-crack" / split)
    write_json(evaluation / "diagnostico.json", diagnostics)
