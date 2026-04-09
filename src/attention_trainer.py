from ultralytics.models.yolo.detect.train import DetectionTrainer
from ultralytics.utils.torch_utils import unwrap_model

from attention import apply_attention_variant
from losses import build_detection_criterion
from neck import apply_neck_variant


class AttentionDetectionTrainer(DetectionTrainer):
    """Detection trainer that injects attention after model construction/loading."""

    attention_variant = "none"
    attention_layers_spec = ""
    neck_variant = "none"
    cls_loss_variant = "bce"
    vfl_gamma = 2.0
    vfl_alpha = 0.75

    def get_model(self, cfg=None, weights=None, verbose=True):
        model = super().get_model(cfg=cfg, weights=weights, verbose=verbose)
        apply_attention_variant(
            model,
            variant=self.attention_variant,
            layers_spec=self.attention_layers_spec,
        )
        apply_neck_variant(model, variant=self.neck_variant)
        return model

    def _setup_train(self):
        super()._setup_train()
        model = unwrap_model(self.model)
        model.criterion = build_detection_criterion(
            model,
            cls_loss=self.cls_loss_variant,
            vfl_gamma=self.vfl_gamma,
            vfl_alpha=self.vfl_alpha,
        )
        print(
            f"[loss] Using classification loss: {self.cls_loss_variant}"
            + (
                f" (gamma={self.vfl_gamma}, alpha={self.vfl_alpha})"
                if self.cls_loss_variant == "varifocal"
                else ""
            )
        )
