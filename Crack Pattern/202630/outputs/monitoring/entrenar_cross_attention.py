"""Monitor the full ECC cross-attention run and retain its best mask checkpoint."""
import ctypes
from math import isfinite
from pathlib import Path
import shutil
from statistics import mean
import sys

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import train
from local_paths import write_json


MASK_AP = "metrics/mAP50-95(M)"
SEG_LOSS = "val/seg_loss"
PATIENCE = 20
MIN_GAIN = 0.003
MIN_EPOCH = 40
TREND_WINDOW = 5
MIN_AP_DROP = 0.02
MIN_VAL_LOSS_RISE = 0.03
TREND_REPEATS = 3
CONTINUOUS = 0x80000000
SYSTEM_REQUIRED = 0x00000001


class Monitor:
    def __init__(self):
        self.anchor_ap = None
        self.anchor_epoch = 0
        self.best_ap = None
        self.best_epoch = None
        self.history = []
        self.regression_count = 0

    def on_save(self, trainer):
        self.keep_awake()
        epoch = trainer.epoch + 1
        current = {
            MASK_AP: float(trainer.metrics[MASK_AP]),
            SEG_LOSS: float(trainer.metrics[SEG_LOSS]),
            "train/seg_loss": float(trainer.label_loss_items(trainer.tloss)["train/seg_loss"]),
        }
        self.history.append(current)
        ap = current[MASK_AP]
        reason = None
        if not all(isfinite(value) for value in current.values()):
            reason = "non_finite_metric"
        else:
            if self.best_ap is None or ap > self.best_ap:
                self.best_ap, self.best_epoch = ap, epoch
                shutil.copyfile(trainer.last, trainer.wdir / "best-mask.pt")
            if self.anchor_ap is None or ap >= self.anchor_ap + MIN_GAIN:
                self.anchor_ap, self.anchor_epoch = ap, epoch
            if len(self.history) >= 2 * TREND_WINDOW:
                recent = self.history[-TREND_WINDOW:]
                previous = self.history[-2 * TREND_WINDOW:-TREND_WINDOW]
                ap_change = mean(row[MASK_AP] for row in recent) - mean(row[MASK_AP] for row in previous)
                val_loss_change = mean(row[SEG_LOSS] for row in recent) / mean(row[SEG_LOSS] for row in previous) - 1
                train_loss_change = mean(row["train/seg_loss"] for row in recent) - mean(row["train/seg_loss"] for row in previous)
                regressing = ap_change <= -MIN_AP_DROP and val_loss_change >= MIN_VAL_LOSS_RISE and train_loss_change < 0
                self.regression_count = self.regression_count + 1 if regressing else 0
            if epoch >= MIN_EPOCH and self.regression_count >= TREND_REPEATS:
                reason = "sustained_validation_regression"
            elif epoch >= MIN_EPOCH and epoch - self.anchor_epoch >= PATIENCE:
                reason = "mask_ap_plateau"

        if reason:
            trainer.stop = True
        elif trainer.stop:
            reason = "epoch_limit" if epoch >= trainer.epochs else "ultralytics_fitness_patience"

        report = {
            "epoch": epoch,
            "best_mask_ap50_95": self.best_ap,
            "best_mask_epoch": self.best_epoch,
            "last_meaningful_improvement_epoch": self.anchor_epoch,
            "consecutive_regressing_windows": self.regression_count,
            "stop_reason": reason,
            "metrics": {name: value if isfinite(value) else None for name, value in current.items()},
            "criteria": {
                "minimum_epoch": MIN_EPOCH,
                "mask_ap_patience_epochs": PATIENCE,
                "minimum_absolute_mask_ap_gain": MIN_GAIN,
                "regression_window_epochs": TREND_WINDOW,
                "required_consecutive_regressions": TREND_REPEATS,
                "minimum_absolute_mask_ap_drop": MIN_AP_DROP,
                "minimum_relative_validation_seg_loss_rise": MIN_VAL_LOSS_RISE,
            },
        }
        target = trainer.save_dir / "mask-monitor.json"
        pending = target.with_suffix(".tmp")
        write_json(pending, report)
        pending.replace(target)
        print(f"ECC MONITOR epoch={epoch} ap={ap:.4f} best_epoch={self.best_epoch} stop={reason}", flush=True)

    def on_end(self, trainer):
        from ultralytics.utils.torch_utils import strip_optimizer

        weights = trainer.wdir / "best-mask.pt"
        if weights.is_file():
            strip_optimizer(weights)

    @staticmethod
    def keep_awake():
        battery = psutil.sensors_battery()
        on_ac = battery is None or battery.power_plugged
        ctypes.windll.kernel32.SetThreadExecutionState(CONTINUOUS | (SYSTEM_REQUIRED if on_ac else 0))


monitor = Monitor()
load_segment_model = train.load_segment_model


def register_monitor(weights, size=None):
    model = load_segment_model(weights, size)
    model.add_callback("on_model_save", monitor.on_save)
    model.add_callback("on_train_end", monitor.on_end)
    return model


if __name__ == "__main__":
    train.load_segment_model = register_monitor
    monitor.keep_awake()
    try:
        train.main()
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(CONTINUOUS)
