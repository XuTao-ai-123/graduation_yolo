# Frontend

毕业设计前端展示端，定位为单页集成检测控制台（图片/视频/摄像头）。

## 页面入口

- `index.html`: 当前唯一正式入口。

## 核心文件

- `app.js`: 交互逻辑（中英文、参数控制、媒体输入、推理调用）
- `styles.css`: GUI 样式
- `serve_local.py`: 本地静态服务 + 可选推理接口
- `LOCAL_RUN.md`: 启动与演示说明

## 关键特性

- 单页布局：控制、显示、结果同屏。
- 输入源：`图片 / 视频 / 摄像头`。
- 参数可调：`conf / iou / max_det / imgsz / frame_interval / class filter / box style`。
- 推理策略：默认只接受真实后端推理，不自动 mock，不默认回退通用权重。

## 推荐启动

```powershell
cd d:\Z\graduation_yolo\frontend
python serve_local.py --infer --device cpu --imgsz 512 --weights "D:\Z\graduation_yolo\models\core\yolov8n_cbam_neck\weights\best.pt" --open
```
