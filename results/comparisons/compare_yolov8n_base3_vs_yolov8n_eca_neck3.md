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
| mAP50 | 0.90423 | 0.96164 | +0.057410 |
| mAP50_95 | 0.64684 | 0.67932 | +0.032480 |
| precision | 0.92439 | 0.92069 | -0.003700 |
| recall | 0.84106 | 0.95495 | +0.113890 |
| time_seconds | 28646.9 | 4731.83 | -23915.070000 |

## Notes

- Baseline notes: 
- Candidate notes: official eca neck ablation
