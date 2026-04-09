from __future__ import annotations

from typing import Any

import torch
import torch.nn as nn
from ultralytics.utils.loss import VarifocalLoss, v8DetectionLoss
from ultralytics.utils.tal import make_anchors


CLS_LOSS_CHOICES = ("bce", "varifocal")


class ProposalDetectionLoss(nn.Module, v8DetectionLoss):
    """YOLOv8 detection loss with switchable classification-loss variants."""

    def __init__(
        self,
        model,
        cls_loss: str = "bce",
        vfl_gamma: float = 2.0,
        vfl_alpha: float = 0.75,
        tal_topk: int = 10,
        tal_topk2: int | None = None,
    ):
        if cls_loss not in CLS_LOSS_CHOICES:
            raise ValueError(f"Unsupported classification loss variant: {cls_loss}")
        nn.Module.__init__(self)
        v8DetectionLoss.__init__(self, model, tal_topk=tal_topk, tal_topk2=tal_topk2)
        self.cls_loss = cls_loss
        self.vfl_gamma = float(vfl_gamma)
        self.vfl_alpha = float(vfl_alpha)
        self.varifocal_loss = (
            VarifocalLoss(gamma=self.vfl_gamma, alpha=self.vfl_alpha) if cls_loss == "varifocal" else None
        )

    def forward(
        self,
        preds: dict[str, torch.Tensor] | tuple[torch.Tensor, dict[str, torch.Tensor]],
        batch: dict[str, torch.Tensor],
    ) -> tuple[torch.Tensor, torch.Tensor]:
        return self.loss(self.parse_output(preds), batch)

    def _classification_loss(
        self,
        pred_scores: torch.Tensor,
        target_scores: torch.Tensor,
        target_scores_sum: torch.Tensor,
        dtype: torch.dtype,
    ) -> torch.Tensor:
        target_scores = target_scores.to(dtype)
        if self.varifocal_loss is None:
            return self.bce(pred_scores, target_scores).sum() / target_scores_sum

        # target_scores already carries task-aligned quality for the assigned class,
        # so a simple positive mask is the right label tensor for VFL.
        target_labels = target_scores.gt(0).to(dtype)
        return self.varifocal_loss(pred_scores, target_scores, target_labels) / target_scores_sum

    def get_assigned_targets_and_loss(self, preds: dict[str, torch.Tensor], batch: dict[str, Any]) -> tuple:
        """Calculate box/cls/dfl losses using the selected classification loss variant."""
        loss = torch.zeros(3, device=self.device)
        pred_distri, pred_scores = (
            preds["boxes"].permute(0, 2, 1).contiguous(),
            preds["scores"].permute(0, 2, 1).contiguous(),
        )
        anchor_points, stride_tensor = make_anchors(preds["feats"], self.stride, 0.5)

        dtype = pred_scores.dtype
        batch_size = pred_scores.shape[0]
        imgsz = torch.tensor(preds["feats"][0].shape[2:], device=self.device, dtype=dtype) * self.stride[0]

        targets = torch.cat((batch["batch_idx"].view(-1, 1), batch["cls"].view(-1, 1), batch["bboxes"]), 1)
        targets = self.preprocess(targets.to(self.device), batch_size, scale_tensor=imgsz[[1, 0, 1, 0]])
        gt_labels, gt_bboxes = targets.split((1, 4), 2)
        mask_gt = gt_bboxes.sum(2, keepdim=True).gt_(0.0)

        pred_bboxes = self.bbox_decode(anchor_points, pred_distri)

        _, target_bboxes, target_scores, fg_mask, target_gt_idx = self.assigner(
            pred_scores.detach().sigmoid(),
            (pred_bboxes.detach() * stride_tensor).type(gt_bboxes.dtype),
            anchor_points * stride_tensor,
            gt_labels,
            gt_bboxes,
            mask_gt,
        )

        target_scores_sum = max(target_scores.sum(), 1)
        loss[1] = self._classification_loss(pred_scores, target_scores, target_scores_sum, dtype)

        if fg_mask.sum():
            loss[0], loss[2] = self.bbox_loss(
                pred_distri,
                pred_bboxes,
                anchor_points,
                target_bboxes / stride_tensor,
                target_scores,
                target_scores_sum,
                fg_mask,
                imgsz,
                stride_tensor,
            )

        loss[0] *= self.hyp.box
        loss[1] *= self.hyp.cls
        loss[2] *= self.hyp.dfl
        return (
            (fg_mask, target_gt_idx, target_bboxes, anchor_points, stride_tensor),
            loss,
            loss.detach(),
        )


def build_detection_criterion(
    model,
    cls_loss: str = "bce",
    vfl_gamma: float = 2.0,
    vfl_alpha: float = 0.75,
) -> ProposalDetectionLoss:
    return ProposalDetectionLoss(model, cls_loss=cls_loss, vfl_gamma=vfl_gamma, vfl_alpha=vfl_alpha)
