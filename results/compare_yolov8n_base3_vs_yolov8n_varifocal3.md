# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8n_varifocal3`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | none | none |
| neck_fusion | none | none |
| cls_loss | bce | varifocal |
| attention_layers |  |  |
| imgsz | 640 | 640 |
| batch | 16 | 16 |
| epochs | 300 | 300 |
| optimizer | SGD | SGD |
| device | 0 | 0 |

## Metrics

| Metric | Baseline | Candidate | Delta |
| --- | --- | --- | --- |
| mAP50 | 0.94684 | 0.45978 | -0.487060 |
| mAP50_95 | 0.66955 | 0.33094 | -0.338610 |
| precision | 0.93255 | 0.57191 | -0.360640 |
| recall | 0.91347 | 0.50333 | -0.410140 |
| time_seconds | 6237.57 | 6470.35 | +232.780000 |

## Notes

- Baseline notes: 
- Candidate notes: official varifocal classification loss ablation
