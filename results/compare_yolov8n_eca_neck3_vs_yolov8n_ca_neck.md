# Run Comparison

- Baseline: `yolov8n_eca_neck3`
- Candidate: `yolov8n_ca_neck`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | eca_neck | ca_neck |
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
| mAP50 | 0.95816 | 0.95859 | +0.000430 |
| mAP50_95 | 0.67031 | 0.67257 | +0.002260 |
| precision | 0.92555 | 0.91782 | -0.007730 |
| recall | 0.94544 | 0.94119 | -0.004250 |
| time_seconds | 7062.55 | 6604.59 | -457.960000 |

## Notes

- Baseline notes: official eca neck ablation
- Candidate notes: official ca neck ablation
