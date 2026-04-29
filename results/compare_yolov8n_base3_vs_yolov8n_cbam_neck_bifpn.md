# Run Comparison

- Baseline: `yolov8n_base3`
- Candidate: `yolov8n_cbam_neck_bifpn`

## Setup

| Field | Baseline | Candidate |
| --- | --- | --- |
| model_init | yolov8n.pt | yolov8n.pt |
| attention | none | cbam_neck |
| neck_fusion | none | bifpn_detect |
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
| mAP50 | 0.94684 | 0.94901 | +0.002170 |
| mAP50_95 | 0.66955 | 0.67664 | +0.007090 |
| precision | 0.93255 | 0.90333 | -0.029220 |
| recall | 0.91347 | 0.93733 | +0.023860 |
| time_seconds | 6237.57 | 6347.95 | +110.380000 |

## Notes

- Baseline notes: 
- Candidate notes: stage4 mainline cbam+bifpn ablation with bce
