# Class Mapping Audit

Generated: 2026-04-24 02:34:55

## Dataset Roots

- yolo_format: `D:\Z\data\yolo_format`
- MAST: `D:\Z\data\MAST`
- SeaShips: `D:\Z\data\SeaShips`

## Executive Summary

- The current `yolo_format` dataset is composed of filename patterns consistent with `SeaShips` and `MAST`; no `SMD`-style source was detected in the present file naming scheme.
- `MAST` entries were not semantically remapped into the new 5-class ontology; the original class ids `0-4` were largely copied straight through while the displayed class names changed.
- The most severe consequence is that the current `person`, `dock`, and `buoy` labels are not backed by the intended original semantics.

## yolo_format Source Composition

| Source | Images | ship | boat | buoy | person | dock |
| --- | --- | --- | --- | --- | --- | --- |
| SeaShips | 4094 | 2871 | 2189 | 0 | 0 | 0 |
| MAST | 1388 | 637 | 306 | 92 | 410 | 928 |
| Other | 0 | 0 | 0 | 0 | 0 | 0 |

## MAST Audit

| Orig ID | MAST Name | Orig Boxes | Preserved Boxes | New ID | New Name | Status | Sample Image |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | a | 637 | 637 | 0 | ship | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\3dBV0L6pcJi_jpg.rf.1319d0ec82f2f679586310fb1d5e3e2a.jpg |
| 1 | buoy | 307 | 307 | 1 | boat | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\1-otc_22_1img2_1_jpg.rf.d5f643542c2d78334b222596be77bea8.jpg |
| 2 | civilianship | 101 | 92 | 2 | buoy | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\img_102_jpg.rf.869674b82524d1237d56851ac751a069.jpg |
| 3 | container | 410 | 410 | 3 | person | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\2778062_jpg.rf.ecc8c3e9212d509d02a0f8bfd9145d0b.jpg |
| 4 | cruise | 928 | 928 | 4 | dock | high_risk_id_reused_name_changed | D:\Z\data\MAST\train\images\1001524_jpg.rf.bec7c609387eb1a74ff455cebdf63d81.jpg |
| 5 | fish-b | 515 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\-2022-01-19-5-06-27_png_jpg.rf.448a8be4b453f43fd3bd17fc2c7a2035.jpg |
| 6 | fishing ship | 680 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\fishing-0000_bmp_jpg.rf.9aae012587c44afc278ad903d23be16f.jpg |
| 7 | human | 2128 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\10001_jpg.rf.7c31d839878a426d136e467db176e5b8.jpg |
| 8 | tug boat | 579 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\Rebocador-0000_bmp_jpg.rf.9525fc09c79d788d6e1f5daee70812fd.jpg |
| 9 | warship1 | 9 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\img_223_jpg.rf.c09d9e070a17d4d39017f2a9afcd793b.jpg |
| 10 | warship2 | 628 | 0 |  |  | dropped | D:\Z\data\MAST\train\images\1001804_jpg.rf.12d6c19b25b81d8502499763714607e3.jpg |

### MAST Findings

- MAST original class 7 ('human') is entirely absent from the current yolo_format labels.
- Current yolo_format class 3 ('person') is fed by MAST original class 3 ('container').
- Current yolo_format class 4 ('dock') is fed by MAST original class 4 ('cruise').
- Current yolo_format class 2 ('buoy') is fed by MAST original class 2 ('civilianship').
- Current yolo_format class 1 ('boat') receives MAST original class 1 ('buoy').
- MAST original class 0 ('a') was copied into yolo_format class 0 ('ship'); the original label name is ambiguous and needs manual review.

## SeaShips Audit

| SeaShips Class | Selected Objects | Selected Images | Mapping (matched files only) |
| --- | --- | --- | --- |
| bulk cargo carrier | 423 | 403 | (none from matched files) |
| container ship | 901 | 898 | 0:ship=748 |
| fishing boat | 2190 | 1539 | 1:boat=1698 |
| general cargo ship | 1505 | 1426 | 0:ship=1335 |
| ore carrier | 329 | 329 | (none from matched files) |
| passenger ship | 474 | 455 | 0:ship=407 |

### SeaShips Findings

- SeaShips 'fishing boat' maps to yolo_format class 1 ('boat') in matched files.
- SeaShips 'container ship' maps to yolo_format class 0 ('ship') in matched files.
- SeaShips 'general cargo ship' maps to yolo_format class 0 ('ship') in matched files.
- SeaShips 'passenger ship' maps to yolo_format class 0 ('ship') in matched files.
- 724 SeaShips-derived label files contain fewer YOLO boxes than the source XML objects.

## Data Quality Risks

- SeaShips exact XML-to-YOLO object counts matched for `3377` files.
- SeaShips files with fewer YOLO boxes than source XML objects: `724`.
- SeaShips files with more YOLO boxes than source XML objects: `0`.
- MAST files missing from the current yolo subset during audit: `0`.
- MAST files with label-line count mismatch during audit: `0`.

### SeaShips Count-Loss Examples

- `000019`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'passenger ship']
- `000020`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'passenger ship']
- `000105`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'passenger ship']
- `000109`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'passenger ship']
- `000167`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'container ship']
- `000168`: source XML objects=2, YOLO boxes=1, source classes=['container ship', 'ore carrier']
- `000169`: source XML objects=2, YOLO boxes=1, source classes=['ore carrier', 'container ship']
- `000441`: source XML objects=2, YOLO boxes=1, source classes=['general cargo ship', 'bulk cargo carrier']
- `000442`: source XML objects=2, YOLO boxes=1, source classes=['general cargo ship', 'bulk cargo carrier']
- `000443`: source XML objects=2, YOLO boxes=1, source classes=['general cargo ship', 'bulk cargo carrier']
- `000512`: source XML objects=2, YOLO boxes=1, source classes=['bulk cargo carrier', 'general cargo ship']
- `000538`: source XML objects=2, YOLO boxes=1, source classes=['bulk cargo carrier', 'general cargo ship']

## Recommended Next Step

- Rebuild the 5-class dataset from source data with an explicit mapping table instead of reusing raw class ids.
- Do not start new training on the current `yolo_format` labels until the MAST branch is remapped and the SeaShips object-loss issue is reviewed.
