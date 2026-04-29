# 可插入论文的公式材料（基于现有项目）

## 第2章建议公式

### 式(2-1) ECA注意力权重
```latex
\mathbf{w}=\sigma\left(\operatorname{Conv1D}\left(\operatorname{GAP}(\mathbf{X})\right)\right)
```

### 式(2-2) CA注意力输出
```latex
\mathbf{Y}=\mathbf{X}\odot \mathbf{A}_h \odot \mathbf{A}_w
```

### 式(2-3) CBAM通道与空间联合注意力
```latex
\mathbf{F}'=M_c(\mathbf{F})\odot \mathbf{F},\qquad
\mathbf{F}''=M_s(\mathbf{F}')\odot \mathbf{F}'
```

## 第4章建议公式

### 式(4-1) BiFPN风格加权融合
```latex
\mathbf{F}_{out}=\frac{\sum_{i=1}^{N} w_i \cdot \operatorname{Resize}(\mathbf{F}_i)}{\sum_{i=1}^{N} w_i + \varepsilon}
```

### 式(4-2) Varifocal分类损失
```latex
L_{\mathrm{VFL}}=
\begin{cases}
-q\left(q\log(p)+(1-q)\log(1-p)\right), & y=1 \\
-\alpha p^{\gamma}\log(1-p), & y=0
\end{cases}
```

其中，$p$ 为预测置信度，$q$ 为质量标签，$\alpha$ 和 $\gamma$ 为损失权重超参数。

## 第5章建议公式

### 式(5-1) 精确率
```latex
\mathrm{Precision}=\frac{TP}{TP+FP}
```

### 式(5-2) 召回率
```latex
\mathrm{Recall}=\frac{TP}{TP+FN}
```

### 式(5-3) 平均精度均值
```latex
\mathrm{mAP}=\frac{1}{C}\sum_{c=1}^{C} AP_c
```
