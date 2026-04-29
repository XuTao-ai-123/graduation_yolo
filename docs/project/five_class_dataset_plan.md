# Five-Class Dataset Plan

## Current Status

- `D:\Z\data\yolo_format`:
  old 5-class dataset, but label semantics were audited as incorrect.
- `D:\Z\data\yolo_format_v3`:
  corrected 4-class core dataset with `ship / boat / buoy / person`.
- `dock`:
  not reliably available from the current local source datasets (`MAST / SeaShips / SMD`).

## Dock Recovery Strategy

Use `WaterScenes` as the primary public source for real `dock` annotations:

- `Pier -> dock`
- `Buoy -> buoy`
- `Sailor -> person`
- `Ship / Vessel -> ship`
- `Boat / Kayak -> boat`

## Expected Local Layout

Place the official WaterScenes YOLO detection dataset under one of these paths:

- `D:\Z\data\WaterScenes`
- or any custom path passed to the script

The folder should contain:

- `dataset.yaml`
- `train/images`, `train/labels`
- `val/images`, `val/labels`
- `test/images`, `test/labels`

## Build Command

```powershell
python D:\Z\graduation_yolo\scripts\data\build_five_class_dataset.py `
  --base-root D:\Z\data\yolo_format_v3 `
  --waterscenes-root D:\Z\data\WaterScenes `
  --output-root D:\Z\data\yolo_format_v5
```

## Output

- `D:\Z\data\yolo_format_v5\dataset.yaml`
- `D:\Z\data\yolo_format_v5\FIVE_CLASS_SUMMARY.md`

## Rule

Do not train the final 5-class model until `dock` comes from real source labels and the new dataset summary has been checked.
