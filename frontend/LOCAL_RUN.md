# 本地运行

## 1) 安装本地转码工具

AVI 视频需要先转成浏览器兼容的 MP4。项目支持本地 `ffmpeg`，运行一次：

```powershell
cd D:\Z\graduation_yolo
PowerShell -ExecutionPolicy Bypass -File scripts\local\install_ffmpeg_windows.ps1
```

安装后文件位于 `tools\ffmpeg\bin\ffmpeg.exe`，不需要配置系统 PATH。

## 2) 启用真实检测服务

```powershell
cd D:\Z\graduation_yolo\frontend
python serve_local.py --infer --device cpu --imgsz 512 --weights "D:\Z\graduation_yolo\models\core\yolov8n_cbam_neck\weights\best.pt" --open
```

说明：

- `--infer` 会启用 `/api/health`、`/api/infer` 和 `/api/transcode_video`。
- 如果只运行 `python serve_local.py --open`，只能预览界面，不能做检测。
- CPU 演示建议 `imgsz=512`，视频检测时把 `Frame Interval` 设为 `700~1200 ms` 更稳定。

## 3) AVI 视频使用流程

1. 打开系统后选择 `视频`，上传 `.avi` 文件。
2. 弹出兼容提示后点击 `一键自动转码`。
3. 系统会调用本地 `ffmpeg` 转为 MP4，并自动载入转码后的视频。
4. 点击 `开始检测`，系统按 `Frame Interval` 周期抽帧推理。

## 4) 临时调试权重

如果毕业设计权重不存在，可临时回退到通用权重：

```powershell
python serve_local.py --infer --device cpu --fallback-weights "D:\Z\graduation_yolo\models\pretrained\yolov8n.pt" --open
```
