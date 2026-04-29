# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8n_ca_neck`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | none | ca_neck |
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
| mAP50 | 0.94684 | 0.95859 | +0.011750 |
| mAP50_95 | 0.66955 | 0.67257 | +0.003020 |
| precision | 0.93255 | 0.91782 | -0.014730 |
| recall | 0.91347 | 0.94119 | +0.027720 |
| time_seconds | 6237.57 | 6604.59 | +367.020000 |

## Notes

- Baseline notes: 
- Candidate notes: official ca neck ablation
