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
| mAP50 | 0.90423 | 0.45812 | -0.446110 |
| mAP50_95 | 0.64684 | 0.33115 | -0.315690 |
| precision | 0.92439 | 0.57172 | -0.352670 |
| recall | 0.84106 | 0.50512 | -0.335940 |
| time_seconds | 28646.9 | 6338.9 | -22308.000000 |

## Notes

- Baseline notes: 
- Candidate notes: official varifocal classification loss ablation
