"""Fuse YOLO11 feature maps with cross-attention from P4 to P5."""
from __future__ import annotations

import torch
from torch import nn
from ultralytics.models.yolo.segment import SegmentationTrainer
from ultralytics.nn.modules import C2PSA, C3k2, Concat
from ultralytics.utils import LOGGER


class CrossAttentionFusion(nn.Module):
    """Enrich lateral P4 before concatenating it with upsampled P5."""

    def __init__(self, p4_channels: int, p5_channels: int):
        super().__init__()
        self.attention = nn.MultiheadAttention(
            p4_channels, num_heads=4, kdim=p5_channels, vdim=p5_channels, batch_first=True,
        )
        self.attention_norm = nn.LayerNorm(p4_channels)
        self.mlp = nn.Sequential(
            nn.Linear(p4_channels, 2 * p4_channels),
            nn.GELU(),
            nn.Linear(2 * p4_channels, p4_channels),
        )
        self.output_norm = nn.LayerNorm(p4_channels)

    def forward(self, features: list[torch.Tensor]) -> torch.Tensor:
        upsampled_p5, p4, p5 = features
        p4_tokens = p4.flatten(2).transpose(1, 2)
        p5_tokens = p5.flatten(2).transpose(1, 2)
        attended_p4, _ = self.attention(
            query=p4_tokens, key=p5_tokens, value=p5_tokens, need_weights=False,
        )
        tokens = self.attention_norm(p4_tokens + attended_p4)
        tokens = self.output_norm(tokens + self.mlp(tokens))
        enriched_p4 = tokens.transpose(1, 2).reshape_as(p4)
        return torch.cat((upsampled_p5, enriched_p4), dim=1)


class CrossAttentionTrainer(SegmentationTrainer):
    """Build the same fusion layer for training and checkpoint resumption."""

    def get_model(self, cfg=None, weights=None, verbose: bool = True):
        model = super().get_model(cfg=cfg, verbose=False)
        p4, p5, concat = (model.model[i] for i in (6, 10, 12))
        if (not isinstance(p4, C3k2) or not isinstance(p5, C2PSA)
                or not isinstance(concat, Concat) or concat.f != [-1, 6] or concat.d != 1):
            raise ValueError("El bloque necesita la primera fusión P4/P5 de YOLO11-seg.")

        # Preserve the original output channels and layer indices for weight transfer.
        fusion = CrossAttentionFusion(p4.cv2.conv.out_channels, p5.cv2.conv.out_channels)
        fusion.i, fusion.f, fusion.type = concat.i, [*concat.f, p5.i], type(fusion).__name__
        fusion.np = sum(parameter.numel() for parameter in fusion.parameters())
        model.model[concat.i] = fusion
        model.save = sorted(set(model.save) | {p5.i})
        model.yaml["ecc_cross_attention"] = True
        if verbose:
            LOGGER.info(f"CrossAttentionFusion en capa {fusion.i}: Q de P4 ({p4.i}), K/V de P5 ({p5.i}).")
        if weights is not None:
            model.load(weights)
        return model
