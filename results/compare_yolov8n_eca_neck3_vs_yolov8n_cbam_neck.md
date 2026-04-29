# Run Comparison

- Baseline: `yolov8n_eca_neck3`
- Candidate: `yolov8n_cbam_neck`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | eca_neck | cbam_neck |
| neck_fusion | none | none |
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
| mAP50 | 0.95816 | 0.95975 | +0.001590 |
| mAP50_95 | 0.67031 | 0.67269 | +0.002380 |
| precision | 0.92555 | 0.92414 | -0.001410 |
| recall | 0.94544 | 0.9413 | -0.004140 |
| time_seconds | 7062.55 | 6521.45 | -541.100000 |

## Notes

- Baseline notes: official eca neck ablation
- Candidate notes: official cbam neck ablation
