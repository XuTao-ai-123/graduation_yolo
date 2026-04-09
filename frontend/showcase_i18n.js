const navButtons = document.querySelectorAll(".nav-link, [data-target].primary-button, [data-target].secondary-button, [data-target].ghost-button");
const panels = document.querySelectorAll(".panel");
const langButtons = document.querySelectorAll(".lang-button");

const staticText = {
  ".brand-copy .eyebrow": { en: "Graduation Project", zh: "毕业设计" },
  ".brand-copy h1": { en: "Water Surface Intelligence Console", zh: "水面目标智能检测系统" },
  '.main-nav .nav-link[data-target="home"]': { en: "Overview", zh: "总览" },
  '.main-nav .nav-link[data-target="detect"]': { en: "Workspace", zh: "工作台" },
  '.main-nav .nav-link[data-target="lab"]': { en: "Model Lab", zh: "模型实验室" },
  '.main-nav .nav-link[data-target="history"]': { en: "Records", zh: "记录" },
  '.main-nav .nav-link[data-target="about"]': { en: "System", zh: "系统说明" },
  ".topbar-chip span:last-child": { en: "Stage 1 Ready", zh: "阶段 1 就绪" },
  '.ghost-button[data-target="detect"]': { en: "Launch Demo", zh: "进入演示" },

  "#home .hero-copy .eyebrow": { en: "Maritime Multi-Object Detection", zh: "水面多目标检测" },
  "#home .hero-copy h2": { en: "A calmer way to present serious detection research.", zh: "用更沉稳的界面，呈现更扎实的检测研究。" },
  "#home .hero-copy .hero-lead": {
    en: "Make the system feel like a product reviewers could trust: quiet hierarchy, clear evidence, and a workspace that feels precise instead of busy.",
    zh: "让整个系统看起来像一个值得信任的产品界面：层级克制、证据清楚、工作台准确而不杂乱。",
  },
  "#home .hero-actions .primary-button": { en: "Open Detection Workspace", zh: "进入检测工作台" },
  "#home .hero-actions .secondary-button": { en: "Review Model Comparison", zh: "查看模型对比" },
  "#home .proof-item:nth-child(1) span": { en: "Dataset", zh: "数据集" },
  "#home .proof-item:nth-child(1) strong": { en: "5,490 images / 7,444 boxes", zh: "5,490 张图像 / 7,444 个目标框" },
  "#home .proof-item:nth-child(2) span": { en: "Stage 1", zh: "阶段 1" },
  "#home .proof-item:nth-child(2) strong": { en: "Base and ECA validated on AutoDL", zh: "基线与 ECA 已在 AutoDL 完成验证" },
  "#home .proof-item:nth-child(3) span": { en: "Current readout", zh: "当前结论" },
  "#home .proof-item:nth-child(3) strong": { en: "ECA lifts recall while Base stays tighter at mAP50-95", zh: "ECA 提升召回，基线在 mAP50-95 上更稳" },

  ".command-top .eyebrow": { en: "Product Surface", zh: "产品界面预览" },
  ".command-top h3": { en: "Application Preview", zh: "应用视图" },
  ".command-badges .status-badge.is-live": { en: "Interactive", zh: "可交互" },
  ".command-badges .status-badge:not(.is-live)": { en: "Stage 1", zh: "阶段 1" },
  ".window-title": { en: "Water Surface Detection / Active Workspace", zh: "水面目标检测 / 当前工作区" },
  ".window-badge": { en: "Review Build", zh: "评审版构建" },
  ".sidebar-group:first-child .sidebar-label": { en: "Views", zh: "视图" },
  ".sidebar-group:first-child .sidebar-item:nth-of-type(1)": { en: "Overview", zh: "总览" },
  ".sidebar-group:first-child .sidebar-item:nth-of-type(2)": { en: "Workspace", zh: "工作台" },
  ".sidebar-group:first-child .sidebar-item:nth-of-type(3)": { en: "Model Lab", zh: "模型实验室" },
  ".sidebar-group:first-child .sidebar-item:nth-of-type(4)": { en: "Records", zh: "记录" },
  ".sidebar-group:last-child .sidebar-label": { en: "Models", zh: "模型" },
  ".sidebar-group:last-child .sidebar-note:nth-of-type(1)": { en: "Base", zh: "基线" },
  ".sidebar-group:last-child .sidebar-note:nth-of-type(2)": { en: "ECA", zh: "ECA" },
  ".sidebar-group:last-child .sidebar-note:nth-of-type(3)": { en: "BiFPN next", zh: "BiFPN 下一步" },
  ".mini-kpi:nth-child(1) span": { en: "Recall", zh: "召回率" },
  ".mini-kpi:nth-child(2) span": { en: "Latency", zh: "时延" },
  ".mini-kpi:nth-child(3) span": { en: "Objects", zh: "目标数" },
  ".mini-kpi:nth-child(3) strong": { en: "4 tracked", zh: "4 个目标" },
  ".record-item:nth-child(1) span": { en: "Current emphasis", zh: "当前重点" },
  ".record-item:nth-child(1) strong": { en: "ECA improves target coverage on the test set", zh: "ECA 在测试集上提升了目标覆盖能力" },
  ".record-item:nth-child(2) span": { en: "Baseline strength", zh: "基线优势" },
  ".record-item:nth-child(2) strong": { en: "Base remains slightly stronger at strict localization", zh: "基线在严格定位指标上仍略强" },
  ".hero-ship": { en: "ship 0.92", zh: "船舶 0.92" },
  ".hero-boat": { en: "boat 0.95", zh: "小艇 0.95" },
  ".hero-dock": { en: "dock 0.89", zh: "码头 0.89" },
  ".hero-person": { en: "person 0.87", zh: "人员 0.87" },

  ".headline-metrics .metric-tile:nth-child(1) .metric-label": { en: "System Positioning", zh: "系统定位" },
  ".headline-metrics .metric-tile:nth-child(1) .metric-value": { en: "Research Demo", zh: "研究演示系统" },
  ".headline-metrics .metric-tile:nth-child(1) p": { en: "Looks like a serious applied AI product instead of raw notebook output.", zh: "整体观感更像严肃的应用型 AI 产品，而不是实验笔记页。" },
  ".headline-metrics .metric-tile:nth-child(2) .metric-label": { en: "Stage 1 Result", zh: "阶段 1 结果" },
  ".headline-metrics .metric-tile:nth-child(2) p": { en: "ECA leads the current test-set mAP50 while improving recall materially.", zh: "ECA 在当前测试集上取得更高的 mAP50，并显著提升召回率。" },
  ".headline-metrics .metric-tile:nth-child(3) .metric-label": { en: "Current Risk", zh: "当前风险" },
  ".headline-metrics .metric-tile:nth-child(3) .metric-value": { en: "Small Targets", zh: "小目标" },
  ".headline-metrics .metric-tile:nth-child(3) p": { en: "Minority classes and small objects still define the next experiment focus.", zh: "少样本类别和小目标仍然是下一步实验重点。" },
  ".headline-metrics .metric-tile:nth-child(4) .metric-label": { en: "Next Step", zh: "下一步" },
  ".headline-metrics .metric-tile:nth-child(4) p": { en: "Continue with multi-scale fusion and robustness evaluation experiments.", zh: "继续推进多尺度融合和鲁棒性评估实验。" },

  "#home .overview-grid > :nth-child(1) .eyebrow": { en: "Product Framing", zh: "产品表达" },
  "#home .overview-grid > :nth-child(1) h3": { en: "What this version communicates better", zh: "这版界面更传达什么" },
  "#home .overview-grid > :nth-child(1) li:nth-child(1)": { en: "The system leads with mission, proof, and readiness instead of raw widgets.", zh: "系统优先传达任务价值、证据和成熟度，而不是零散控件。" },
  "#home .overview-grid > :nth-child(1) li:nth-child(2)": { en: "Technical confidence comes from measured metrics, not decorative complexity.", zh: "技术可信度来自真实指标，而不是装饰性的复杂效果。" },
  "#home .overview-grid > :nth-child(1) li:nth-child(3)": { en: "The visual tone stays clean, restrained, and enterprise-like for defense-style presentation.", zh: "整体视觉保持克制、干净，更适合偏工程化和答辩场景的展示。" },
  "#home .overview-grid > :nth-child(2) .eyebrow": { en: "Dataset Snapshot", zh: "数据快照" },
  "#home .overview-grid > :nth-child(2) h3": { en: "Why this task is not trivial", zh: "为什么这个任务并不简单" },
  "#home .overview-grid > :nth-child(2) .list-row:nth-child(1) span": { en: "Input resolution", zh: "输入分辨率" },
  "#home .overview-grid > :nth-child(2) .list-row:nth-child(2) span": { en: "Minority classes", zh: "少样本类别" },
  "#home .overview-grid > :nth-child(2) .list-row:nth-child(3) span": { en: "Key challenge", zh: "核心难点" },
  "#home .overview-grid > :nth-child(2) .list-row:nth-child(3) strong": { en: "small-target detection", zh: "小目标检测" },
  "#home .overview-grid > :nth-child(3) .eyebrow": { en: "Defense Flow", zh: "答辩流程" },
  "#home .overview-grid > :nth-child(3) h3": { en: "Suggested presentation route", zh: "建议的展示顺序" },
  "#home .overview-grid > :nth-child(3) li:nth-child(1)": { en: "Open Overview to establish problem value and technical maturity.", zh: "先在总览页建立任务价值和技术成熟度。" },
  "#home .overview-grid > :nth-child(3) li:nth-child(2)": { en: "Move to Workspace for a guided live detection demonstration.", zh: "再进入工作台演示检测流程和交互。" },
  "#home .overview-grid > :nth-child(3) li:nth-child(3)": { en: "Close on Model Lab to explain why the improvement is scientifically meaningful.", zh: "最后回到模型实验室解释改进为什么有效。" },

  "#detect .section-header .eyebrow": { en: "Detection Workspace", zh: "检测工作台" },
  "#detect .section-header h2": { en: "Inference Control Center", zh: "推理控制中心" },
  "#detect .rail-block:nth-child(1) .rail-title": { en: "Media Input", zh: "媒体输入" },
  ".upload-tile span": { en: "Prototype mode only. Upload updates the label for demo purposes.", zh: "当前是静态原型模式，上传仅用于更新文件名展示。" },
  "#detect .rail-block:nth-child(2) .rail-title": { en: "Model Route", zh: "模型路线" },
  '.model-option[data-model="base"] strong': { en: "YOLOv8n Base", zh: "YOLOv8n 基线" },
  '.model-option[data-model="base"] span': { en: "Best strict localization on current test set", zh: "当前测试集中严格定位指标更优" },
  '.model-option[data-model="eca"] strong': { en: "YOLOv8n + ECA", zh: "YOLOv8n + ECA" },
  '.model-option[data-model="eca"] span': { en: "Higher recall and higher mAP50 in Stage 1", zh: "阶段 1 中召回率和 mAP50 更高" },
  '.model-option[data-model="bifpn"] strong': { en: "YOLOv8n + BiFPN", zh: "YOLOv8n + BiFPN" },
  '.model-option[data-model="bifpn"] span': { en: "Queued for next official experiment", zh: "等待下一轮正式实验" },
  '.model-option[data-model="combo"] strong': { en: "ECA + BiFPN", zh: "ECA + BiFPN" },
  '.model-option[data-model="combo"] span': { en: "Reserved for combination validation", zh: "保留用于组合验证" },
  "#detect .rail-block:nth-child(3) .rail-title": { en: "Thresholds", zh: "阈值设置" },
  "#detect .rail-block:nth-child(4) .rail-title": { en: "Action", zh: "执行操作" },
  ".deploy-note .eyebrow": { en: "Deployment Note", zh: "部署说明" },
  ".deploy-note p": { en: "This UI is ready to connect with a later Flask or FastAPI inference endpoint once the final model is selected.", zh: "确定最终模型后，这套界面可以直接接入 Flask 或 FastAPI 推理接口。" },
  ".workspace-topline .eyebrow": { en: "Result Window", zh: "结果窗口" },
  ".workspace-badges .top-badge:nth-child(1)": { en: "640 input", zh: "640 输入" },
  ".workspace-badges .top-badge:nth-child(2)": { en: "Static demo", zh: "静态演示" },
  ".telemetry-grid .telemetry-card:nth-child(1) span": { en: "Latency", zh: "时延" },
  ".telemetry-grid .telemetry-card:nth-child(2) span": { en: "Instances", zh: "目标数" },
  ".telemetry-grid .telemetry-card:nth-child(3) span": { en: "Main Class", zh: "主类别" },
  ".telemetry-grid .telemetry-card:nth-child(4) span": { en: "Scene Note", zh: "场景说明" },
  ".event-header .eyebrow": { en: "Detection Summary", zh: "检测摘要" },
  ".event-header strong": { en: "Tracked objects and quick explanations", zh: "目标结果与快速说明" },

  "#lab .section-header .eyebrow": { en: "Model Lab", zh: "模型实验室" },
  "#lab .section-header h2": { en: "Experiment Evidence Board", zh: "实验结果看板" },
  "#lab .compare-caption": { en: "Official test-set metrics from Stage 1", zh: "阶段 1 官方测试集指标" },
  "#lab .lab-hero > :nth-child(1) .eyebrow": { en: "Baseline", zh: "基线" },
  "#lab .lab-hero > :nth-child(1) h3": { en: "YOLOv8n Base", zh: "YOLOv8n 基线" },
  "#lab .lab-hero > :nth-child(1) .tag": { en: "Stable", zh: "稳定" },
  "#lab .lab-hero > :nth-child(2) .eyebrow": { en: "Candidate", zh: "候选改进" },
  "#lab .lab-hero > :nth-child(2) h3": { en: "YOLOv8n + ECA Neck", zh: "YOLOv8n + ECA Neck" },
  "#lab .lab-hero > :nth-child(2) .tag": { en: "Current Focus", zh: "当前重点" },
  "#lab .lab-hero > :nth-child(1) .metric-list li:nth-child(1) span": { en: "Precision", zh: "精确率" },
  "#lab .lab-hero > :nth-child(1) .metric-list li:nth-child(2) span": { en: "Recall", zh: "召回率" },
  "#lab .lab-hero > :nth-child(1) .metric-list li:nth-child(3) span": { en: "mAP50", zh: "mAP50" },
  "#lab .lab-hero > :nth-child(1) .metric-list li:nth-child(4) span": { en: "mAP50-95", zh: "mAP50-95" },
  "#lab .lab-hero > :nth-child(2) .metric-list li:nth-child(1) span": { en: "Precision", zh: "精确率" },
  "#lab .lab-hero > :nth-child(2) .metric-list li:nth-child(2) span": { en: "Recall", zh: "召回率" },
  "#lab .lab-hero > :nth-child(2) .metric-list li:nth-child(3) span": { en: "mAP50", zh: "mAP50" },
  "#lab .lab-hero > :nth-child(2) .metric-list li:nth-child(4) span": { en: "mAP50-95", zh: "mAP50-95" },
  ".delta-board .delta-card:nth-child(1) span": { en: "Recall Delta", zh: "召回率变化" },
  ".delta-board .delta-card:nth-child(1) p": { en: "ECA significantly expands target coverage on the test split.", zh: "ECA 在测试集上明显提升了目标覆盖能力。" },
  ".delta-board .delta-card:nth-child(2) span": { en: "mAP50 Delta", zh: "mAP50 变化" },
  ".delta-board .delta-card:nth-child(2) p": { en: "ECA also improves loose-threshold detection quality.", zh: "ECA 也提升了较宽松阈值下的检测质量。" },
  ".delta-board .delta-card:nth-child(3) span": { en: "mAP50-95 Delta", zh: "mAP50-95 变化" },
  ".delta-board .delta-card:nth-child(3) p": { en: "Base remains slightly stronger when localization becomes stricter.", zh: "当定位要求更严格时，基线仍然略占优势。" },
  ".bars-card .bar-row:nth-child(1) .bar-copy span": { en: "Precision", zh: "精确率" },
  ".bars-card .bar-row:nth-child(1) .bar-copy strong": { en: "Base remains slightly cleaner", zh: "基线略更干净" },
  ".bars-card .bar-row:nth-child(2) .bar-copy span": { en: "Recall", zh: "召回率" },
  ".bars-card .bar-row:nth-child(2) .bar-copy strong": { en: "ECA finds more targets", zh: "ECA 能找到更多目标" },
  ".bars-card .bar-row:nth-child(3) .bar-copy span": { en: "mAP50", zh: "mAP50" },
  ".bars-card .bar-row:nth-child(3) .bar-copy strong": { en: "ECA takes the current lead", zh: "ECA 当前领先" },
  ".bars-card .bar-row:nth-child(4) .bar-copy span": { en: "mAP50-95", zh: "mAP50-95" },
  ".bars-card .bar-row:nth-child(4) .bar-copy strong": { en: "Base is still more conservative and stable", zh: "基线更保守也更稳定" },
  "#lab .overview-grid > :nth-child(1) .eyebrow": { en: "Interpretation", zh: "结果解读" },
  "#lab .overview-grid > :nth-child(1) h3": { en: "How to explain the result", zh: "如何解释这组结果" },
  "#lab .overview-grid > :nth-child(1) p": { en: "The ECA module is useful because it increases recall and mAP50, meaning the model becomes more sensitive to target presence. The baseline still preserves a slight edge on mAP50-95, which suggests stronger strict-threshold localization.", zh: "ECA 模块提升了召回率和 mAP50，说明模型更擅长把目标找出来；而基线在 mAP50-95 上仍略优，意味着在更严格阈值下的定位质量依然更稳。" },
  "#lab .overview-grid > :nth-child(2) .eyebrow": { en: "Next Experiment", zh: "下一步实验" },
  "#lab .overview-grid > :nth-child(2) h3": { en: "What should happen after Stage 1", zh: "阶段 1 之后该做什么" },
  "#lab .overview-grid > :nth-child(2) li:nth-child(1)": { en: "Run the BiFPN-style ablation with the same training schedule.", zh: "使用相同训练设置跑 BiFPN 风格消融实验。" },
  "#lab .overview-grid > :nth-child(2) li:nth-child(2)": { en: "Evaluate the combined ECA + BiFPN configuration.", zh: "评估 ECA + BiFPN 的组合效果。" },
  "#lab .overview-grid > :nth-child(2) li:nth-child(3)": { en: "Move into robustness slices for low-light and small-target cases.", zh: "进入弱光和小目标鲁棒性分组测试。" },
  "#lab .overview-grid > :nth-child(3) .eyebrow": { en: "Thesis Value", zh: "论文价值" },
  "#lab .overview-grid > :nth-child(3) h3": { en: "Why this page matters", zh: "为什么这一页重要" },
  "#lab .overview-grid > :nth-child(3) p": { en: "This comparison page turns raw experiment logs into an understandable decision surface, which is exactly what reviewers and teachers want during a defense.", zh: "这一页把原始实验日志转化成清晰可解释的决策界面，非常适合答辩时向老师说明你的改进价值。" },

  "#history .section-header .eyebrow": { en: "Records", zh: "记录" },
  "#history .section-header h2": { en: "Recent Detection Activity", zh: "近期检测活动" },
  "#history .compare-caption": { en: "Prototype sample timeline", zh: "原型示例时间线" },
  "#history .table-head span:nth-child(1)": { en: "Time", zh: "时间" },
  "#history .table-head span:nth-child(2)": { en: "Input", zh: "输入" },
  "#history .table-head span:nth-child(3)": { en: "Model", zh: "模型" },
  "#history .table-head span:nth-child(4)": { en: "Objects", zh: "目标数" },
  "#history .table-head span:nth-child(5)": { en: "Latency", zh: "时延" },
  "#history .table-head span:nth-child(6)": { en: "Status", zh: "状态" },
  "#history .table-row:nth-child(2) span:last-child": { en: "Ready", zh: "完成" },
  "#history .table-row:nth-child(3) span:last-child": { en: "Ready", zh: "完成" },
  "#history .table-row:nth-child(4) span:nth-child(3)": { en: "test split", zh: "测试集" },
  "#history .table-row:nth-child(4) span:last-child": { en: "Archived", zh: "已归档" },

  "#about .section-header .eyebrow": { en: "System", zh: "系统说明" },
  "#about .section-header h2": { en: "Architecture and Positioning", zh: "架构与定位" },
  "#about .overview-grid > :nth-child(1) .eyebrow": { en: "Context", zh: "背景" },
  "#about .overview-grid > :nth-child(1) h3": { en: "Why this system exists", zh: "为什么要做这个系统" },
  "#about .overview-grid > :nth-child(1) p": { en: "Water-surface object detection supports patrol assistance, harbor awareness, and safety monitoring. This project turns YOLOv8-based research into a product-style interface that can be defended clearly.", zh: "水面目标检测可服务于巡检辅助、港口感知与安全监测。本项目把基于 YOLOv8 的研究结果整理成可答辩、可展示的产品化界面。" },
  "#about .overview-grid > :nth-child(2) .eyebrow": { en: "Pipeline", zh: "流程" },
  "#about .overview-grid > :nth-child(2) h3": { en: "Technical route", zh: "技术路线" },
  "#about .overview-grid > :nth-child(2) li:nth-child(1)": { en: "Dataset audit and annotation verification", zh: "数据集审计与标注核验" },
  "#about .overview-grid > :nth-child(2) li:nth-child(2)": { en: "Baseline training and test evaluation", zh: "基线训练与测试评估" },
  "#about .overview-grid > :nth-child(2) li:nth-child(3)": { en: "ECA and later BiFPN ablation analysis", zh: "ECA 以及后续 BiFPN 消融分析" },
  "#about .overview-grid > :nth-child(2) li:nth-child(4)": { en: "Robustness grouping and system-side visualization", zh: "鲁棒性分组测试与系统端展示" },
  "#about .overview-grid > :nth-child(3) .eyebrow": { en: "Integration", zh: "集成" },
  "#about .overview-grid > :nth-child(3) h3": { en: "How this prototype evolves", zh: "这套原型如何继续演化" },
  "#about .overview-grid > :nth-child(3) li:nth-child(1)": { en: "Replace the static demo with a real inference API.", zh: "把静态演示替换成真实推理 API。" },
  "#about .overview-grid > :nth-child(3) li:nth-child(2)": { en: "Read experiment metrics dynamically from CSV or JSON results.", zh: "从 CSV 或 JSON 动态读取实验结果。" },
  "#about .overview-grid > :nth-child(3) li:nth-child(3)": { en: "Extend the model board after BiFPN and robustness experiments are complete.", zh: "在 BiFPN 和鲁棒性实验完成后继续扩展模型看板。" },
};

const uiState = {
  en: { title: "Water Surface Intelligence Console", currentModel: "Current model: ", idle: "Idle", running: "Inference in progress", finished: "Finished - ", run: "Run Detection", runningButton: "Running...", rerun: "Run Again", export: "Export Result", filePlaceholder: "Select image or video", confidence: "Confidence", iou: "IoU", detectionNote: "Confidence-driven explanation for presentation mode" },
  zh: { title: "水面目标智能检测系统", currentModel: "当前模型：", idle: "待机", running: "推理进行中", finished: "完成 - ", run: "开始检测", runningButton: "检测中...", rerun: "再次检测", export: "导出结果", filePlaceholder: "选择图片或视频", confidence: "置信度", iou: "IoU", detectionNote: "用于答辩展示的置信度说明" },
};

const modelGrid = document.getElementById("model-grid");
const activeModelLabel = document.getElementById("active-model-label");
const latencyValue = document.getElementById("latency-value");
const instanceValue = document.getElementById("instance-value");
const topClassValue = document.getElementById("top-class-value");
const sceneNoteValue = document.getElementById("scene-note-value");
const detectionList = document.getElementById("detection-list");
const resultStage = document.getElementById("result-stage");
const runStatus = document.getElementById("run-status");
const statusPill = document.querySelector(".status-pill");
const fileInput = document.getElementById("media-input");
const fileLabel = document.getElementById("file-label");
const confSlider = document.getElementById("conf-slider");
const iouSlider = document.getElementById("iou-slider");
const confValue = document.getElementById("conf-value");
const iouValue = document.getElementById("iou-value");
const confLabelText = document.getElementById("conf-label-text");
const iouLabelText = document.getElementById("iou-label-text");
const runButton = document.getElementById("run-detect");
const exportButton = document.getElementById("export-button");

let currentModel = "base";
let currentLang = localStorage.getItem("ws_console_lang") || "zh";
if (currentLang !== "en" && currentLang !== "zh") currentLang = "zh";
let runState = "idle";

function setText(selector, value) {
  const element = document.querySelector(selector);
  if (element) element.textContent = value;
}

function updateLanguageButtons() {
  langButtons.forEach((button) => button.classList.toggle("is-active", button.dataset.lang === currentLang));
}

function applyStaticText() {
  document.documentElement.lang = currentLang === "zh" ? "zh-CN" : "en";
  document.title = uiState[currentLang].title;
  Object.entries(staticText).forEach(([selector, value]) => setText(selector, value[currentLang]));
  updateLanguageButtons();
}

function updateFileLabel() {
  const file = fileInput.files?.[0];
  fileLabel.textContent = file ? file.name : uiState[currentLang].filePlaceholder;
}

function updateSliders() {
  confLabelText.textContent = uiState[currentLang].confidence;
  iouLabelText.textContent = uiState[currentLang].iou;
  confValue.textContent = Number(confSlider.value).toFixed(2);
  iouValue.textContent = Number(iouSlider.value).toFixed(2);
}

function updateRunControls() {
  if (runState === "running") {
    runStatus.textContent = uiState[currentLang].running;
    runButton.textContent = uiState[currentLang].runningButton;
  } else if (runState === "done") {
    runStatus.textContent = `${uiState[currentLang].finished}${modelData[currentModel].label[currentLang]}`;
    runButton.textContent = uiState[currentLang].rerun;
  } else {
    runStatus.textContent = uiState[currentLang].idle;
    runButton.textContent = uiState[currentLang].run;
  }
  exportButton.textContent = uiState[currentLang].export;
}

function renderModel(modelKey) {
  const data = modelData[modelKey];
  if (!data) return;
  currentModel = modelKey;

  document.querySelectorAll(".model-option").forEach((chip) => chip.classList.toggle("is-selected", chip.dataset.model === modelKey));

  activeModelLabel.textContent = `${uiState[currentLang].currentModel}${data.label[currentLang]}`;
  latencyValue.textContent = data.latency;
  instanceValue.textContent = data.instances;
  topClassValue.textContent = data.topClass[currentLang];
  sceneNoteValue.textContent = data.sceneNote[currentLang];

  resultStage.innerHTML = `<div class="scene-overlay ${data.theme}"></div><div class="scene-grid"></div>`;
  data.boxes.forEach((box) => {
    const node = document.createElement("div");
    node.className = box.classes;
    node.textContent = box.label[currentLang];
    if (box.style) node.style.cssText = box.style;
    resultStage.appendChild(node);
  });

  detectionList.innerHTML = "";
  data.detections.forEach((item) => {
    const row = document.createElement("div");
    row.className = "detection-item";
    row.innerHTML = `<span class="badge ${item.badge}">${item.cls[currentLang]}</span><div class="detection-copy"><strong>${item.detail[currentLang]}</strong><p>${uiState[currentLang].detectionNote}</p></div><span class="score-pill">${item.score}</span>`;
    detectionList.appendChild(row);
  });

  updateRunControls();
}

function showPanel(target) {
  panels.forEach((panel) => panel.classList.toggle("is-visible", panel.id === target));
  document.querySelectorAll(".nav-link").forEach((button) => button.classList.toggle("is-active", button.dataset.target === target));
}

function applyLanguage(lang) {
  currentLang = lang;
  localStorage.setItem("ws_console_lang", currentLang);
  applyStaticText();
  updateFileLabel();
  updateSliders();
  renderModel(currentModel);
}

function startMockDetection() {
  runState = "running";
  runButton.disabled = true;
  statusPill.classList.add("is-running");
  updateRunControls();
  window.setTimeout(() => {
    runState = "done";
    runButton.disabled = false;
    renderModel(currentModel);
  }, 1000);
}

navButtons.forEach((button) => button.addEventListener("click", () => button.dataset.target && showPanel(button.dataset.target)));
langButtons.forEach((button) => button.addEventListener("click", () => applyLanguage(button.dataset.lang)));
modelGrid?.addEventListener("click", (event) => {
  const chip = event.target.closest(".model-option");
  if (!chip || chip.classList.contains("is-disabled")) return;
  renderModel(chip.dataset.model);
});
fileInput?.addEventListener("change", updateFileLabel);
confSlider?.addEventListener("input", updateSliders);
iouSlider?.addEventListener("input", updateSliders);
runButton?.addEventListener("click", startMockDetection);

applyLanguage(currentLang);
showPanel("home");
