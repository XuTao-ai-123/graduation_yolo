# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8n_cbam_neck`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | none | cbam_neck |
| neck_fusion | none | none |
| cls_loss | bce | bce |
| attention_layers |  | 12,15,18,21 |
| imgsz | 640 | 640 |
| batch | 16 | 16 |
| epochs | 300 | 300 |
| optimizer | SGD | SGD |
| device | 0 | 0 |

## Metrics

| Metric | Baseline | Candidate | Delta |
| --- | --- | --- | --- |
| mAP50 | 0.94684 | 0.95975 | +0.012910 |
| mAP50_95 | 0.66955 | 0.67269 | +0.003140 |
| precision | 0.93255 | 0.92414 | -0.008410 |
| recall | 0.91347 | 0.9413 | +0.027830 |
| time_seconds | 6237.57 | 6521.45 | +283.880000 |

## Notes

- Baseline notes: 
- Candidate notes: official cbam neck ablation
