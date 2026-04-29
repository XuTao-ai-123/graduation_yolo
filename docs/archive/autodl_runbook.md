# AutoDL 运行说明

## 什么时候开始配 AutoDL

现在就可以开始配。

原因：

- 本地这边已经完成了数据审计、训练链路联调、`ECA`/`BiFPN` 改造联调、鲁棒性分组工具联调。
- 当前本地环境是 CPU，只适合 smoke test，不适合正式的 300 epoch 毕设实验。
- 正式实验一旦开始，就建议放到 AutoDL/GPU 上连续跑。

## 你需要上传什么

建议在 AutoDL 工作目录下保持这样的结构：

```text
workspace/
├─ graduation_yolo/
│  ├─ src/
│  ├─ scripts/
│  ├─ docs/
│  ├─ requirements.txt
│  └─ README.md
└─ data/
   └─ yolo_format/
      ├─ dataset.yaml
      ├─ train/
      ├─ val/
      └─ test/
```

说明：

- `dataset.yaml` 里的 `train/val/test` 是相对路径，所以 `dataset.yaml` 必须和这三个目录保持同级。
- 上传时不要只传 `dataset.yaml`，要连同 `train/val/test` 一起传。

## AutoDL 首次配置

进入实例后先执行：

```bash
cd /root/autodl-tmp
nvidia-smi
python -V
pip install -r graduation_yolo/requirements.txt
```

如果你的 AutoDL 工作目录不是 `/root/autodl-tmp`，把下面命令里的路径按实际情况替换即可。

## 先跑哪几组

建议正式实验顺序：

1. `yolov8n_base`
2. `yolov8n_eca_neck`
3. `yolov8n_bifpn_detect`
4. `yolov8n_eca_neck_bifpn`

这样最符合论文写法：先基线，再单模块消融，最后组合实验。

## 单条正式命令示例

```bash
cd /root/autodl-tmp/graduation_yolo

python src/train.py \
  --model yolov8n.pt \
  --data "/root/autodl-tmp/data/yolo_format/dataset.yaml" \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --project outputs \
  --name yolov8n_base
```

## 四组实验批量命令

可以直接参考：

`scripts/autodl_run_official.sh`

## 训练完成后下载什么

每组至少保留这些文件：

- `weights/best.pt`
- `results.csv`
- `args.yaml`
- `experiment_meta.yaml`
- `results.png`
- `confusion_matrix.png`（如果有）

## 什么时候再回到本地

等 AutoDL 至少跑完前两组：

- `yolov8n_base`
- `yolov8n_eca_neck`

拿到权重后，就可以回本地做：

- 汇总实验表
- 生成对比表
- 跑鲁棒性分组评估
- 写论文里的结果分析
