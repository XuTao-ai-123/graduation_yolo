# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8n_eca_neck3`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | none | eca_neck |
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
| mAP50 | 0.94684 | 0.95816 | +0.011320 |
| mAP50_95 | 0.66955 | 0.67031 | +0.000760 |
| precision | 0.93255 | 0.92555 | -0.007000 |
| recall | 0.91347 | 0.94544 | +0.031970 |
| time_seconds | 6237.57 | 7062.55 | +824.980000 |

## Notes

- Baseline notes: 
- Candidate notes: official eca neck ablation
