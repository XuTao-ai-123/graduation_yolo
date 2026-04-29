# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov5s_baseline2`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov5s.pt |
| attention | none | none |
| neck_fusion | none | none |
| cls_loss | bce | bce |
| attention_layers |  |  |
| imgsz | 640 | 640 |
| batch | 16 | 16 |
| epochs | 300 | 300 |
| optimizer | SGD | SGD |
| device | 0 | 0 |

## Metrics

| Metric | Baseline | Candidate | Delta |
| --- | --- | --- | --- |
| mAP50 | 0.90423 | 0.9573 | +0.053070 |
| mAP50_95 | 0.64684 | 0.68053 | +0.033690 |
| precision | 0.92439 | 0.91196 | -0.012430 |
| recall | 0.84106 | 0.93592 | +0.094860 |
| time_seconds | 28646.9 | 4522.53 | -24124.370000 |

## Notes

- Baseline notes: 
- Candidate notes: comparison yolov5s baseline v2
