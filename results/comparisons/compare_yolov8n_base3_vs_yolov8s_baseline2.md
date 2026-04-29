# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8s_baseline2`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8s.pt |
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
| mAP50 | 0.90423 | 0.959 | +0.054770 |
| mAP50_95 | 0.64684 | 0.69196 | +0.045120 |
| precision | 0.92439 | 0.91519 | -0.009200 |
| recall | 0.84106 | 0.94476 | +0.103700 |
| time_seconds | 28646.9 | 6008.2 | -22638.700000 |

## Notes

- Baseline notes: 
- Candidate notes: comparison yolov8s baseline v2
