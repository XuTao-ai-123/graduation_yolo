# Local Evidence Status

- Summary: `results/tables/experiment_summary.csv`
- Run count: `8`
- Visible run count: `8`
- Generated comparisons: `6`

## Runs

| run_name | mAP50 | mAP50-95 | precision | recall | time_seconds | best_pt |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| yolov8n_base3 | 0.94684 | 0.66955 | 0.93255 | 0.91347 | 6237.57 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_base3/weights/best.pt |
| yolov8n_eca_neck3 | 0.95816 | 0.67031 | 0.92555 | 0.94544 | 7062.55 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_eca_neck3/weights/best.pt |
| yolov8n_ca_neck | 0.95859 | 0.67257 | 0.91782 | 0.94119 | 6604.59 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_ca_neck/weights/best.pt |
| yolov8n_cbam_neck | 0.95975 | 0.67269 | 0.92414 | 0.9413 | 6521.45 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_cbam_neck/weights/best.pt |
| yolov8n_cbam_neck_bifpn | 0.94901 | 0.67664 | 0.90333 | 0.93733 | 6347.95 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_cbam_neck_bifpn/weights/best.pt |
| yolov8n_varifocal3 | 0.45978 | 0.33094 | 0.57191 | 0.50333 | 6470.35 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8n_varifocal3/weights/best.pt |
| yolov5s_baseline2 | 0.94947 | 0.67636 | 0.91196 | 0.94225 | 6597.59 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov5s_baseline2/weights/best.pt |
| yolov8s_baseline2 | 0.95918 | 0.69094 | 0.91774 | 0.94452 | 6263.38 | /root/autodl-tmp/graduation_yolo/runs/detect/outputs/yolov8s_baseline2/weights/best.pt |

## Comparisons

- `results/compare_yolov8n_base3_vs_yolov8n_eca_neck3.md`
- `results/compare_yolov8n_base3_vs_yolov8n_ca_neck.md`
- `results/compare_yolov8n_base3_vs_yolov8n_cbam_neck.md`
- `results/compare_yolov8n_base3_vs_yolov8n_varifocal3.md`
- `results/compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md`
- `results/compare_yolov8n_base3_vs_yolov8n_cbam_neck_bifpn.md`
