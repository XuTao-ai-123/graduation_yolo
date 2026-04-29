# Class Mapping Audit

Generated: 2026-04-24 02:49:51

## Dataset Roots

- yolo_format: `D:\Z\data\yolo_format_v3`
- MAST: `D:\Z\data\MAST`
- SeaShips: `D:\Z\data\SeaShips`

- This audit checks whether the rebuilt dataset remains traceable to source labels after prefix-based renaming.
- For rebuilt datasets, the main expectation is structurally valid splits plus source traceability for later balancing and extension.
## Executive Summary

- The current dataset is composed of filename patterns consistent with `SeaShips` and `MAST`; no `SMD`-style source was detected in the present file naming scheme.
- The active target ontology contains `4` classes: `ship, boat, buoy, person`.

## yolo_format Source Composition

| Source | Images | ship | boat | buoy | person |
| --- | --- | --- | --- | --- | --- |
| SeaShips | 7000 | 7031 | 2190 | 0 | 0 |
| MAST | 4601 | 3393 | 1094 | 307 | 2125 |
| Other | 0 | 0 | 0 | 0 | 0 |

## MAST Audit

| Orig ID | MAST Name | Orig Boxes | Preserved Boxes | New ID | New Name | Status | Sample Image |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | a | 637 | 637 | 0 | ship | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\3dBV0L6pcJi_jpg.rf.1319d0ec82f2f679586310fb1d5e3e2a.jpg |
| 1 | buoy | 307 | 307 | 2 | buoy | single_remap | D:\Z\data\MAST\train\images\1-otc_22_1img2_1_jpg.rf.d5f643542c2d78334b222596be77bea8.jpg |
| 2 | civilianship | 101 | 101 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\img_102_jpg.rf.869674b82524d1237d56851ac751a069.jpg |
| 3 | container | 410 | 410 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\2778062_jpg.rf.ecc8c3e9212d509d02a0f8bfd9145d0b.jpg |
| 4 | cruise | 928 | 928 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\1001524_jpg.rf.bec7c609387eb1a74ff455cebdf63d81.jpg |
| 5 | fish-b | 515 | 515 | 1 | boat | single_remap | D:\Z\data\MAST\train\images\-2022-01-19-5-06-27_png_jpg.rf.448a8be4b453f43fd3bd17fc2c7a2035.jpg |
| 6 | fishing ship | 680 | 680 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\fishing-0000_bmp_jpg.rf.9aae012587c44afc278ad903d23be16f.jpg |
| 7 | human | 2128 | 2125 | 3 | person | single_remap | D:\Z\data\MAST\train\images\10001_jpg.rf.7c31d839878a426d136e467db176e5b8.jpg |
| 8 | tug boat | 579 | 579 | 1 | boat | single_remap | D:\Z\data\MAST\train\images\Rebocador-0000_bmp_jpg.rf.9525fc09c79d788d6e1f5daee70812fd.jpg |
| 9 | warship1 | 9 | 9 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\img_223_jpg.rf.c09d9e070a17d4d39017f2a9afcd793b.jpg |
| 10 | warship2 | 628 | 628 | 0 | ship | single_remap | D:\Z\data\MAST\train\images\1001804_jpg.rf.12d6c19b25b81d8502499763714607e3.jpg |

### MAST Findings

- MAST original class 0 ('a') was copied into yolo_format class 0 ('ship'); the original label name is ambiguous and needs manual review.

## SeaShips Audit

| SeaShips Class | Selected Objects | Selected Images | Mapping (matched files only) |
| --- | --- | --- | --- |
| bulk cargo carrier | 1952 | 1811 | 0:ship=1952 |
| container ship | 901 | 898 | 0:ship=901 |
| fishing boat | 2190 | 1539 | 1:boat=2190 |
| general cargo ship | 1505 | 1426 | 0:ship=1505 |
| ore carrier | 2199 | 2084 | 0:ship=2199 |
| passenger ship | 474 | 455 | 0:ship=474 |

### SeaShips Findings

- SeaShips 'fishing boat' maps to yolo_format class 1 ('boat') in matched files.
- SeaShips 'container ship' maps to yolo_format class 0 ('ship') in matched files.
- SeaShips 'general cargo ship' maps to yolo_format class 0 ('ship') in matched files.
- SeaShips 'passenger ship' maps to yolo_format class 0 ('ship') in matched files.

## Data Quality Risks

- SeaShips exact XML-to-YOLO object counts matched for `7000` files.
- SeaShips files with fewer YOLO boxes than source XML objects: `0`.
- SeaShips files with more YOLO boxes than source XML objects: `0`.
- MAST files missing from the current yolo subset during audit: `0`.
- MAST files with label-line count mismatch during audit: `0`.

### SeaShips Count-Loss Examples

- No count-loss examples recorded.

## Recommended Next Step

- Use this rebuilt dataset as the new training baseline instead of the old mislabeled `yolo_format`.
- Improve minority classes next, especially `buoy`, then add `SMD` conversion if video generalization is the next target.
