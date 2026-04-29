# Robustness Group Manifest

- dataset: `D:\Z\data\yolo_format\dataset.yaml`
- split: `test`
- groups: `6`

| category | group_name | display_name | images | boxes | source | notes |
| --- | --- | --- | --- | --- | --- | --- |
| brightness | brightness_high | strong-light approx | 183 | 244 | auto | Automatic grouping by global mean luminance. Suitable for weak/normal/strong light approximation, not for backlit detection. |
| brightness | brightness_low | weak-light approx | 184 | 246 | auto | Automatic grouping by global mean luminance. Suitable for weak/normal/strong light approximation, not for backlit detection. |
| brightness | brightness_mid | normal-light | 184 | 239 | auto | Automatic grouping by global mean luminance. Suitable for weak/normal/strong light approximation, not for backlit detection. |
| size | size_large | large-target | 411 | 474 | auto | Images are included when they contain at least one box in this size bucket, so size groups can overlap. |
| size | size_medium | medium-target | 164 | 206 | auto | Images are included when they contain at least one box in this size bucket, so size groups can overlap. |
| size | size_small | small-target | 34 | 49 | auto | Images are included when they contain at least one box in this size bucket, so size groups can overlap. |
