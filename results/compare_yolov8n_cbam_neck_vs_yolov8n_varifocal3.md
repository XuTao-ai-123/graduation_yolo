# Run Comparison

- Baseline: `yolov8n_cbam_neck`
- Candidate: `yolov8n_varifocal3`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | cbam_neck | none |
| neck_fusion | none | none |
| cls_loss | bce | varifocal |
| attention_layers | 12,15,18,21 |  |
| imgsz | 640 | 640 |
| batch | 16 | 16 |
| epochs | 300 | 300 |
| optimizer | SGD | SGD |
| device | 0 | 0 |

## Metrics

| Metric | Baseline | Candidate | Delta |
| --- | --- | --- | --- |
| mAP50 | 0.95975 | 0.45978 | -0.499970 |
| mAP50_95 | 0.67269 | 0.33094 | -0.341750 |
| precision | 0.92414 | 0.57191 | -0.352230 |
| recall | 0.9413 | 0.50333 | -0.437970 |
| time_seconds | 6521.45 | 6470.35 | -51.100000 |

## Notes

- Baseline notes: official cbam neck ablation
- Candidate notes: official varifocal classification loss ablation
