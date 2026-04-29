# Run Comparison

- Baseline: `yolov8n_cbam_neck`
- Candidate: `yolov8n_cbam_neck_bifpn`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | cbam_neck | cbam_neck |
| neck_fusion | none | bifpn_detect |
| cls_loss | bce | bce |
| attention_layers | 12,15,18,21 | 12,15,18,21 |
| imgsz | 640 | 640 |
| batch | 16 | 16 |
| epochs | 300 | 300 |
| optimizer | SGD | SGD |
| device | 0 | 0 |

## Metrics

| Metric | Baseline | Candidate | Delta |
| --- | --- | --- | --- |
| mAP50 | 0.95975 | 0.94901 | -0.010740 |
| mAP50_95 | 0.67269 | 0.67664 | +0.003950 |
| precision | 0.92414 | 0.90333 | -0.020810 |
| recall | 0.9413 | 0.93733 | -0.003970 |
| time_seconds | 6521.45 | 6347.95 | -173.500000 |

## Notes

- Baseline notes: official cbam neck ablation
- Candidate notes: stage4 mainline cbam+bifpn ablation with bce
