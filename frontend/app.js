
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const refs = {
    navTabs: Array.from(document.querySelectorAll(".nav-tab")),
    tabPanels: Array.from(document.querySelectorAll(".tab-panel")),
    stepItems: Array.from(document.querySelectorAll(".step-item")),
    presetBtns: Array.from(document.querySelectorAll(".preset-btn")),
    detectModeBtns: Array.from(document.querySelectorAll(".detect-mode-btn")),
    filterBtns: Array.from(document.querySelectorAll(".filter-btn")),

    langBtn: $("langBtn"),
    backendBadge: $("backendBadge"),
    detectBadge: $("detectBadge"),
    headerModel: $("headerModel"),

    btnInputImage: $("btnInputImage"),
    btnInputVideo: $("btnInputVideo"),
    btnInputWebcam: $("btnInputWebcam"),
    imageInput: $("imageInput"),
    videoInput: $("videoInput"),
    btnUpload: $("btnUpload"),
    btnStart: $("btnStart"),
    btnStop: $("btnStop"),
    btnClear: $("btnClear"),
    btnSave: $("btnSave"),
    btnReloadBackend: $("btnReloadBackend"),

    modelSelect: $("modelSelect"),
    modelCountHint: $("modelCountHint"),
    modelHint: $("modelHint"),
    modelScenarioBubble: $("modelScenarioBubble"),
    modelScenarioTitle: $("modelScenarioTitle"),
    modelScenarioText: $("modelScenarioText"),
    weightPolicySelect: $("weightPolicySelect"),
    customWeightsInput: $("customWeightsInput"),
    weightHint: $("weightHint"),

    confSlider: $("confSlider"),
    iouSlider: $("iouSlider"),
    confValue: $("confValue"),
    iouValue: $("iouValue"),
    imgszInput: $("imgszInput"),
    maxDetInput: $("maxDetInput"),
    tileSizeInput: $("tileSizeInput"),
    tileOverlapInput: $("tileOverlapInput"),
    minAreaInput: $("minAreaInput"),
    frameIntervalInput: $("frameIntervalInput"),
    classFilterSelect: $("classFilterSelect"),
    btnApplySuggest: $("btnApplySuggest"),
    btnDualCheck: $("btnDualCheck"),
    dualCheckStatus: $("dualCheckStatus"),
    autoDualCheck: $("autoDualCheck"),
    detectModeHint: $("detectModeHint"),
    smartSuggestText: $("smartSuggestText"),

    sourceBadge: $("sourceBadge"),
    modeBadge: $("modeBadge"),
    previewStage: $("previewStage"),
    previewImage: $("previewImage"),
    previewVideo: $("previewVideo"),
    frameCanvas: $("frameCanvas"),
    overlayLayer: $("overlayLayer"),
    emptyState: $("emptyState"),

    resultVerdictTag: $("resultVerdictTag"),
    resultVerdictText: $("resultVerdictText"),
    resultCount: $("resultCount"),
    resultAvgConf: $("resultAvgConf"),
    resultLatency: $("resultLatency"),
    resultCountStatus: $("resultCountStatus"),
    resultAvgConfStatus: $("resultAvgConfStatus"),
    resultLatencyStatus: $("resultLatencyStatus"),
    classCountList: $("classCountList"),
    resultTableBody: $("resultTableBody"),

    runtimeLogPanel: $("runtimeLogPanel"),
    runtimeLogCount: $("runtimeLogCount"),
    runtimeLogList: $("runtimeLogList"),
    btnLogToggle: $("btnLogToggle"),
    btnLogDownload: $("btnLogDownload"),
    btnLogClear: $("btnLogClear"),
    videoCompatPopup: $("videoCompatPopup"),
    videoCompatDesc: $("videoCompatDesc"),
    videoCompatCmd: $("videoCompatCmd"),
    videoCompatProgressWrap: $("videoCompatProgressWrap"),
    videoCompatProgressBar: $("videoCompatProgressBar"),
    videoCompatProgressText: $("videoCompatProgressText"),
    btnVideoCompatTranscode: $("btnVideoCompatTranscode"),
    btnVideoCompatCopy: $("btnVideoCompatCopy"),
    btnVideoCompatClose: $("btnVideoCompatClose"),

    compareCanvas: $("compareCanvas"),
    compareTableBody: $("compareTableBody"),
    btnCompareBenchmark: $("btnCompareBenchmark"),
    compareTopN: $("compareTopN"),
    compareTopHint: $("compareTopHint"),
    compareLiveDot: $("compareLiveDot"),
    compareProgressBar: $("compareProgressBar"),
    compareProgressText: $("compareProgressText"),
    compareBenchmarkStatus: $("compareBenchmarkStatus"),
    cmpBest50Model: $("cmpBest50Model"),
    cmpBest50Value: $("cmpBest50Value"),
    cmpBest95Model: $("cmpBest95Model"),
    cmpBest95Value: $("cmpBest95Value"),
    cmpRecoModel: $("cmpRecoModel"),
    cmpRecoText: $("cmpRecoText"),

    sysBackendStat: $("sysBackendStat"),
    sysWarnCount: $("sysWarnCount"),
    sysErrorCount: $("sysErrorCount"),
    sysLatestWeights: $("sysLatestWeights"),
    sysModelCount: $("sysModelCount"),
    systemLogList: $("systemLogList"),
  };

  const PRESET = {
    fast: { conf: 0.32, iou: 0.45, imgsz: 640, max_det: 80, tile: 0, overlap: 0.25, frame: 900 },
    balanced: { conf: 0.30, iou: 0.5, imgsz: 896, max_det: 120, tile: 0, overlap: 0.25, frame: 700 },
    accurate: { conf: 0.34, iou: 0.55, imgsz: 960, max_det: 160, tile: 0, overlap: 0.2, frame: 600 },
    small: { conf: 0.12, iou: 0.5, imgsz: 960, max_det: 260, tile: 640, overlap: 0.3, frame: 800 },
  };
  const DEFAULT_DISPLAY_MODEL = "yolov8n_cbam_neck";
  const VIDEO_SAFE_MODEL_ORDER = ["yolov8n_base3", "yolov8n_cbam_neck", "yolov8n_ca_neck", "yolov8n_eca_neck3"];
  const VIDEO_SAFE_PARAM_PACK = { conf: 0.42, iou: 0.45, imgsz: 768, maxDet: 100 };
  const CLASS_COLORS = { ship: "#14d5ff", boat: "#00ff88", buoy: "#ffcc33", person: "#ff6b7f", dock: "#8fa7ff" };

  const I18N = {
    zh: {
      subtitle: "水域多目标检测与实验展示系统",
      tab_workbench: "检测工作台",
      tab_compare: "实验对比",
      tab_system: "系统与日志",
      sec_input: "输入源",
      sec_model: "模型选择",
      model_display: "展示模型",
      sec_weights: "权重策略",
      sec_params: "检测参数",
      param_preset: "参数预设",
      preset_fast: "快速",
      preset_balanced: "平衡",
      preset_accurate: "高精度",
      preset_small: "小目标优先",
      smart_title: "智能建议",
      smart_wait: "上传样本后将自动给出建议阈值。",
      smart_apply: "应用建议阈值",
      detect_mode_title: "检测策略",
      detect_mode_fast: "快速模式",
      detect_mode_robust: "稳健模式(推荐)",
      detect_mode_full: "全模型强制模式",
      detect_mode_hint_fast: "单模型快速检测，速度最快，适合预览。",
      detect_mode_hint_robust: "先单模型检测，不稳定时自动触发全模型双重检测。",
      detect_mode_hint_full: "每次都执行全模型评估并自动回填最佳模型复检，最稳但更慢。",
      detect_mode_applied: (m) => `检测策略已切换：${m}`,
      detect_mode_full_start: "全模型强制模式：开始全模型检测。",
      smart_auto_toggle: "结果波动时自动双重检测",
      smart_auto_on: "自动双重检测：已开启",
      smart_auto_off: "自动双重检测：已关闭",
      smart_auto_trigger: "检测结果波动较大，已自动触发双重检测。",
      smart_auto_started: "自动双重检测进行中：全模型评估 + 推荐参数复检。",
      smart_dual_run: "执行全模型双重检测",
      smart_hint_upload: (m, c, i, s, md, note) => `建议：模型=${m} | conf=${c.toFixed(2)} iou=${i.toFixed(2)} imgsz=${s} max_det=${md}${note ? ` | ${note}` : ""}`,
      smart_hint_benchmark: (m, c, i, s, md) => `双重检测推荐：模型=${m} | conf=${c.toFixed(2)} iou=${i.toFixed(2)} imgsz=${s} max_det=${md}`,
      smart_unstable_tip: "当前结果波动较大，建议执行“全模型双重检测”。",
      result_verdict: "检测结论",
      result_overview: "结果概览",
      class_stats: "类别统计",
      det_table: "检测明细",
      runtime_log: "运行日志",
      upload: "上传",
      start_detect: "开始检测",
      stop: "停止",
      clear: "清空",
      save: "保存结果",
      drop_hint: "拖拽文件到此处，或点击上传",
      frame_tip: "预览区固定比例显示，检测框叠加在原图上方",
      flow_title: "检测流程",
      step_input_title: "选择输入",
      step_input_desc: "图片 / 视频 / 摄像头",
      step_model_title: "选择模型",
      step_model_desc: "可查看模型适用场景",
      step_param_title: "设置参数",
      step_param_desc: "支持快速预设与细调",
      step_result_title: "开始检测",
      step_result_desc: "获取结论与明细结果",
      kpi_targets: "目标数",
      kpi_conf: "平均置信度",
      kpi_latency: "时延(ms)",
      download: "下载",
      refresh: "刷新",
      backend: "后端",
      detect_status: "检测状态",
      btn_image: "图片",
      btn_video: "视频",
      btn_webcam: "摄像头",
      weight_policy: "策略",
      weight_auto: "按模型自动",
      weight_latest: "最新 best.pt",
      weight_custom: "自定义路径",
      custom_weights: "自定义权重",
      param_conf: "conf（置信度阈值）",
      param_iou: "iou（NMS阈值）",
      param_imgsz: "imgsz（推理尺寸）",
      param_max_det: "max_det（最多目标数）",
      param_tile_size: "tile_size（切片尺寸）",
      param_tile_overlap: "tile_overlap（切片重叠率）",
      param_min_area: "min_area（最小面积过滤）",
      frame_interval: "视频间隔(ms)（流式抽帧）",
      class_filter: "类别过滤（仅显示选中类）",
      all: "全部",
      th_class: "类别",
      th_conf: "置信度",
      th_box: "框",
      exp_chart: "实验对比图",
      exp_table: "详细实验数据",
      exp_topn: "图表展示模型数",
      exp_topn_hint: (n) => `图表展示前 ${n} 名，完整数据见下方表格`,
      exp_best50: "mAP50 最优",
      exp_best95: "mAP50-95 最优",
      exp_reco: "推荐主线",
      exp_delta95: "相对基线 Δ95",
      exp_run_all: "全模型实测（当前样本）",
      exp_idle: "尚未执行动态实测",
      exp_single_running: "单次检测中…",
      exp_stream_running: (n, ms) => `视频流检测中：第 ${n} 帧 · ${ms}ms/帧`,
      exp_running: (i, n, m) => `动态实测进行中：${i}/${n} (${m})`,
      exp_done: (n) => `动态实测完成：已评估 ${n} 个模型`,
      exp_choose: (m) => `已识别最佳模型：${m}`,
      exp_runtime_best: (s, c, ms) => `实测最优 score=${s.toFixed(3)} | 目标=${c} | ${ms} ms`,
      rt_count: "实测目标数",
      rt_conf: "实测均值置信度",
      rt_latency: "实测时延(ms)",
      rt_score: "实测评分",
      model: "模型",
      tag: "标签",
      time_ms: "训练时长(s)",
      remark: "备注",
      sys_title: "系统状态与日志",
      sys_subtitle: "后端连接、环境检测、完整运行日志",
      backend_link: "后端连接",
      warn_count: "警告",
      error_count: "错误",
      latest_weights: "最新权重",
      model_count: "模型数量",
      full_log: "完整运行日志",
      ready: "就绪", working: "检测中", stopped: "已停止", expand: "展开", collapse: "收起",
      stream_started: "流式检测已启动",
      stream_stopped: "流式检测已停止",
      stream_frame_retry: (m) => `视频帧暂不可用，已跳过当前帧：${m}`,
      stream_temporal_prune: (n) => `时序防抖已抑制 ${n} 个瞬时疑似误检`,
      source_image: "IMAGE", source_video: "VIDEO", source_webcam: "WEBCAM", mode_idle: "IDLE", mode_running: "RUNNING", mode_stopped: "STOPPED",
      no_log: "暂无日志", class_empty: "无目标", infer_disabled: "后端未开启推理", infer_fail: (m) => `后端推理失败：${m}`, infer_ok: (n, ms) => `检测完成：${n} 个目标，耗时 ${ms} ms`,
      preset_applied: (n) => `参数预设已切换：${n}`, verdict_wait: "待检测", verdict_desc_wait: "完成一次检测后将在此给出结论建议。",
      verdict_empty: "无目标", verdict_desc_empty: "当前画面未发现可信目标，系统已抑制可疑误检。",
      verdict_stable: "稳定可用", verdict_usable: "可用建议复核", verdict_review: "需复核", verdict_risk: "高风险",
      verdict_desc_stable: "检测结果稳定，可作为展示主结果。", verdict_desc_usable: "结果整体可用，建议抽样核验关键目标。", verdict_desc_review: "结果波动较大，建议调整阈值或更换模型。", verdict_desc_risk: "当前结果可信度较低，不建议直接用于结论。",
      kpi_targets_empty: "未检出目标", kpi_targets_good: "目标检出正常", kpi_conf_good: "置信度较高", kpi_conf_mid: "置信度中等", kpi_conf_low: "置信度偏低", kpi_latency_fast: "实时性良好", kpi_latency_ok: "实时性可接受", kpi_latency_slow: "时延偏高",
      backend_refresh_ok: "后端状态已刷新", backend_refresh_fail: "后端连接失败", model_count_hint: (t, u, m) => `模型总数 ${t}，可用 ${u}，不可用 ${m}`,
      runtime_count: (n) => `${n} 条`, policy_auto: "按模型自动选择权重", policy_latest: "使用后端最新 best.pt", policy_custom: "使用自定义权重路径",
      infer_zero_tip: "未检出目标：若确认画面里有小目标，可切到“小目标优先”预设，或将 conf 逐步下调到 0.20~0.25 后重试。",
      video_avi_hint: "检测到 AVI 文件：浏览器可能无法解码，可能出现黑屏或停在 0:00。",
      video_avi_ffmpeg: "建议先转码为 MP4(H.264) 后再上传：ffmpeg -i input.avi -c:v libx264 -pix_fmt yuv420p -movflags +faststart -an output.mp4",
      video_decode_fail: "视频解码失败（浏览器不支持当前编码）。建议转为 MP4(H.264 + AAC)。",
      video_decode_fail_avi: "AVI 解码失败（浏览器常见兼容问题）。建议转为 MP4(H.264 + AAC) 后重试。",
      video_load_timeout: "视频加载超时，请更换视频或重新上传。",
      video_load_timeout_avi: "AVI 视频加载超时（常见于编码不兼容）。建议先转为 MP4(H.264)。",
      video_popup_title: "视频格式兼容提示",
      video_popup_desc_avi: "检测到 AVI 文件。浏览器可能黑屏或卡在 0:00，建议先转码为 MP4(H.264)。",
      video_popup_desc_decode_fail: "AVI 已触发解码失败，当前浏览器无法播放该编码。请先转码后再上传。",
      video_popup_desc_timeout: "AVI 已触发加载超时，通常是编码不兼容。请先转码后再上传。",
      video_popup_cmd_label: "推荐转码命令",
      video_popup_auto_transcode: "一键自动转码",
      video_popup_transcoding: "转码中...",
      video_popup_progress_upload: (p) => `上传中 ${p}%`,
      video_popup_progress_transcode: (p) => `服务器转码中 ${p}%`,
      video_popup_progress_download: (p) => `下载结果中 ${p}%`,
      video_popup_progress_done: "转码完成",
      video_popup_copy: "复制命令",
      video_popup_close: "我知道了",
      video_popup_copied: "转码命令已复制到剪贴板。",
      video_popup_copy_fail: "复制失败，请手动复制转码命令。",
      video_transcode_start: "开始自动转码，请稍候...",
      video_transcode_done: (n, ms) => `自动转码完成：${n}（${ms} ms）`,
      video_transcode_failed: (m) => `自动转码失败：${m}`,
      video_transcode_install_ffmpeg: "本地未找到 ffmpeg。请先运行：PowerShell -ExecutionPolicy Bypass -File scripts\\local\\install_ffmpeg_windows.ps1",
      benchmark_need_input: "请先准备一个可检测输入（图片/视频帧/摄像头画面）",
      benchmark_busy: "全模型实测正在运行，请稍候",
      benchmark_one_fail: (m, e) => `${m} 实测失败：${e}`,
      dualcheck_start: "双重检测已启动：先全模型评估，再自动回填推荐参数复检。",
      dualcheck_done: "双重检测已完成，已更新推荐模型与阈值。",
      dualcheck_idle: "双重检测待命（点击“执行全模型双重检测”）",
      benchmark_preparing: "正在准备全模型实测...",
    },
    en: {
      subtitle: "Water Multi-Object Detection Dashboard",
      tab_workbench: "Workbench",
      tab_compare: "Experiment Compare",
      tab_system: "System & Logs",
      sec_input: "Input Source",
      sec_model: "Model Selection",
      model_display: "Display Model",
      sec_weights: "Weights Policy",
      sec_params: "Detection Parameters",
      param_preset: "Parameter Presets",
      preset_fast: "Fast",
      preset_balanced: "Balanced",
      preset_accurate: "High Accuracy",
      preset_small: "Small Object",
      smart_title: "Smart Assist",
      smart_wait: "Upload a sample to get suggested thresholds.",
      smart_apply: "Apply Suggested Threshold",
      detect_mode_title: "Detection Strategy",
      detect_mode_fast: "Fast Mode",
      detect_mode_robust: "Robust Mode (Recommended)",
      detect_mode_full: "Force All-Model Mode",
      detect_mode_hint_fast: "Single-model quick inference for fast preview.",
      detect_mode_hint_robust: "Run single-model first, auto trigger all-model dual-check on unstable results.",
      detect_mode_hint_full: "Always run all-model benchmark and auto re-check with the best setup. Most stable but slower.",
      detect_mode_applied: (m) => `Detection strategy switched: ${m}`,
      detect_mode_full_start: "Force all-model mode: benchmark all models now.",
      smart_auto_toggle: "Auto dual-check on unstable results",
      smart_auto_on: "Auto dual-check: ON",
      smart_auto_off: "Auto dual-check: OFF",
      smart_auto_trigger: "Unstable result detected. Auto dual-check is triggered.",
      smart_auto_started: "Auto dual-check running: all-model benchmark + recommended re-check.",
      smart_dual_run: "Run Dual Check (All Models)",
      smart_hint_upload: (m, c, i, s, md, note) => `Suggested: model=${m} | conf=${c.toFixed(2)} iou=${i.toFixed(2)} imgsz=${s} max_det=${md}${note ? ` | ${note}` : ""}`,
      smart_hint_benchmark: (m, c, i, s, md) => `Dual-check recommendation: model=${m} | conf=${c.toFixed(2)} iou=${i.toFixed(2)} imgsz=${s} max_det=${md}`,
      smart_unstable_tip: "Result looks unstable, run dual-check with all models.",
      result_verdict: "Detection Verdict",
      result_overview: "Result Overview",
      class_stats: "Class Distribution",
      det_table: "Detection Details",
      runtime_log: "Runtime Logs",
      upload: "Upload",
      start_detect: "Start Detection",
      stop: "Stop",
      clear: "Clear",
      save: "Save Result",
      drop_hint: "Drop files here, or click Upload",
      frame_tip: "Fixed-ratio preview with overlay detections",
      flow_title: "Workflow",
      step_input_title: "Select Input",
      step_input_desc: "Image / Video / Webcam",
      step_model_title: "Select Model",
      step_model_desc: "Hover for scenario details",
      step_param_title: "Tune Parameters",
      step_param_desc: "Use presets or manual tuning",
      step_result_title: "Run Detection",
      step_result_desc: "Get verdict and details",
      kpi_targets: "Target Count",
      kpi_conf: "Avg Confidence",
      kpi_latency: "Latency (ms)",
      download: "Download",
      refresh: "Refresh",
      backend: "Backend",
      detect_status: "Detect Status",
      btn_image: "Image",
      btn_video: "Video",
      btn_webcam: "Webcam",
      weight_policy: "Policy",
      weight_auto: "Auto by model",
      weight_latest: "Latest best.pt",
      weight_custom: "Custom path",
      custom_weights: "Custom weights",
      param_conf: "conf (confidence threshold)",
      param_iou: "iou (NMS threshold)",
      param_imgsz: "imgsz (inference size)",
      param_max_det: "max_det (max detections)",
      param_tile_size: "tile_size (tile crop size)",
      param_tile_overlap: "tile_overlap (tile overlap ratio)",
      param_min_area: "min_area (min area filter)",
      frame_interval: "Frame interval (ms) (stream sampling)",
      class_filter: "Class filter",
      all: "All",
      th_class: "Class",
      th_conf: "Confidence",
      th_box: "Box",
      exp_chart: "Experiment Chart",
      exp_table: "Experiment Table",
      exp_topn: "Chart Model Count",
      exp_topn_hint: (n) => `Chart shows top ${n}; full results are in the table below`,
      exp_best50: "Best mAP50",
      exp_best95: "Best mAP50-95",
      exp_reco: "Recommended Mainline",
      exp_delta95: "Delta95 vs Baseline",
      exp_run_all: "Benchmark All Models (Current Sample)",
      exp_idle: "Dynamic benchmark not started",
      exp_single_running: "Single inference running...",
      exp_stream_running: (n, ms) => `Streaming detection: frame ${n} · ${ms}ms/frame`,
      exp_running: (i, n, m) => `Benchmarking ${i}/${n} (${m})`,
      exp_done: (n) => `Benchmark complete: ${n} models evaluated`,
      exp_choose: (m) => `Best model identified: ${m}`,
      exp_runtime_best: (s, c, ms) => `Best runtime score=${s.toFixed(3)} | targets=${c} | ${ms} ms`,
      rt_count: "RT Targets",
      rt_conf: "RT Avg Conf",
      rt_latency: "RT Latency (ms)",
      rt_score: "RT Score",
      model: "Model",
      tag: "Tag",
      time_ms: "Train Time (s)",
      remark: "Remark",
      sys_title: "System Status and Logs",
      sys_subtitle: "Backend connectivity, environment and runtime logs",
      backend_link: "Backend Link",
      warn_count: "Warnings",
      error_count: "Errors",
      latest_weights: "Latest Weights",
      model_count: "Model Count",
      full_log: "Full Runtime Logs",
      ready: "Ready", working: "Running", stopped: "Stopped", expand: "Expand", collapse: "Collapse",
      stream_started: "Streaming detection started",
      stream_stopped: "Streaming detection stopped",
      stream_frame_retry: (m) => `Frame not ready, skipped this cycle: ${m}`,
      stream_temporal_prune: (n) => `Temporal stabilization removed ${n} transient false alarms`,
      source_image: "IMAGE", source_video: "VIDEO", source_webcam: "WEBCAM", mode_idle: "IDLE", mode_running: "RUNNING", mode_stopped: "STOPPED",
      no_log: "No logs", class_empty: "No targets", infer_disabled: "Inference API disabled", infer_fail: (m) => `Inference failed: ${m}`, infer_ok: (n, ms) => `Inference done: ${n}, ${ms} ms`,
      preset_applied: (n) => `Preset switched: ${n}`, verdict_wait: "Waiting", verdict_desc_wait: "Run one detection to generate verdict summary.",
      verdict_empty: "No Target", verdict_desc_empty: "No reliable target is found in the current frame, and suspicious false positives were suppressed.",
      verdict_stable: "Stable", verdict_usable: "Usable / Verify", verdict_review: "Need Review", verdict_risk: "High Risk",
      verdict_desc_stable: "Result is stable and suitable for presentation.", verdict_desc_usable: "Overall usable, please spot-check key targets.", verdict_desc_review: "Result varies, tune thresholds or model.", verdict_desc_risk: "Confidence is low, not for final conclusion.",
      kpi_targets_empty: "No targets found", kpi_targets_good: "Targets detected", kpi_conf_good: "Confidence high", kpi_conf_mid: "Confidence medium", kpi_conf_low: "Confidence low", kpi_latency_fast: "Realtime-ready", kpi_latency_ok: "Latency acceptable", kpi_latency_slow: "Latency high",
      backend_refresh_ok: "Backend refreshed", backend_refresh_fail: "Backend unreachable", model_count_hint: (t, u, m) => `Total ${t}, usable ${u}, missing ${m}`,
      runtime_count: (n) => `${n} items`, policy_auto: "Auto by model", policy_latest: "Use latest best.pt", policy_custom: "Use custom weights",
      infer_zero_tip: "No targets found: if small targets do exist, try the Small Object preset or lower conf gradually to 0.20~0.25.",
      video_avi_hint: "AVI detected: browser decoding may fail, causing black screen or 0:00 freeze.",
      video_avi_ffmpeg: "Convert to MP4(H.264) first: ffmpeg -i input.avi -c:v libx264 -pix_fmt yuv420p -movflags +faststart -an output.mp4",
      video_decode_fail: "Video decode failed (codec unsupported by browser). Convert to MP4(H.264 + AAC).",
      video_decode_fail_avi: "AVI decode failed (common browser compatibility issue). Convert to MP4(H.264 + AAC) and retry.",
      video_load_timeout: "Video load timed out. Please re-upload or use another file.",
      video_load_timeout_avi: "AVI load timed out (usually codec incompatibility). Convert to MP4(H.264) first.",
      video_popup_title: "Video Format Compatibility",
      video_popup_desc_avi: "AVI detected. Browsers may freeze at black screen/0:00. Convert to MP4(H.264) first.",
      video_popup_desc_decode_fail: "AVI decode failed. This browser cannot play the current codec. Please transcode first.",
      video_popup_desc_timeout: "AVI load timed out, usually due to codec incompatibility. Please transcode first.",
      video_popup_cmd_label: "Recommended Transcode Command",
      video_popup_auto_transcode: "Auto Transcode",
      video_popup_transcoding: "Transcoding...",
      video_popup_progress_upload: (p) => `Uploading ${p}%`,
      video_popup_progress_transcode: (p) => `Server transcoding ${p}%`,
      video_popup_progress_download: (p) => `Downloading ${p}%`,
      video_popup_progress_done: "Transcode complete",
      video_popup_copy: "Copy Command",
      video_popup_close: "Close",
      video_popup_copied: "Transcode command copied to clipboard.",
      video_popup_copy_fail: "Copy failed. Please copy the command manually.",
      video_transcode_start: "Auto transcode started, please wait...",
      video_transcode_done: (n, ms) => `Auto transcode complete: ${n} (${ms} ms)`,
      video_transcode_failed: (m) => `Auto transcode failed: ${m}`,
      video_transcode_install_ffmpeg: "Local ffmpeg is missing. Run: PowerShell -ExecutionPolicy Bypass -File scripts\\local\\install_ffmpeg_windows.ps1",
      benchmark_need_input: "Please provide an input first (image/video frame/webcam frame)",
      benchmark_busy: "Benchmark is running, please wait",
      benchmark_one_fail: (m, e) => `${m} benchmark failed: ${e}`,
      dualcheck_start: "Dual check started: benchmark all models then auto re-check with recommended setup.",
      dualcheck_done: "Dual check complete. Recommended model and thresholds updated.",
      dualcheck_idle: "Dual check is idle (click Run Dual Check).",
      benchmark_preparing: "Preparing all-model benchmark...",
    },
  };

  const state = {
    lang: "zh", sourceMode: "image", backend: { ok: false, inferAvailable: false, latestBest: "", forcedWeights: "", models: [] },
    logs: [], logFilter: "all", runtimeCollapsed: true, streamTimer: null, streamLoopBusy: false, streamFrameCount: 0, streamIntervalMs: 0, streamLastWarnAt: 0, streamLastInferLogAt: 0, streamPrevDetections: [], streamLastTemporalLogAt: 0, inferInFlight: false,
    webcamStream: null, objectUrl: "", media: { type: "", file: null }, selectedModel: DEFAULT_DISPLAY_MODEL, compareRows: [], lastResult: null,
    compareRefreshTimer: null, compareAnimFrame: null, runtimeBench: {}, benchmarkBusy: false, benchmarkProgress: { i: 0, total: 0, model: "--" }, compareRunError: "", chartTopN: 8,
    smartSuggest: null, unstableWarned: false, autoDualCheck: true, autoDualPending: false, autoDualRunning: false, autoDualCooldownUntil: 0, detectMode: "robust",
    videoCompat: {
      visible: false,
      cmd: "",
      descKey: "video_popup_desc_avi",
      transcodeBusy: false,
      progress: 0,
      progressStage: "upload",
    },
  };

  const t = (k, ...a) => { const v = I18N[state.lang][k]; return typeof v === "function" ? v(...a) : v || k; };
  const toNumber = (x, d = 0) => (Number.isFinite(Number(x)) ? Number(x) : d);
  const esc = (s) => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
  const ts = () => new Date().toLocaleTimeString("zh-CN", { hour12: false });
  const fmtPath = (p) => (!p ? "" : (String(p).length > 44 ? `...${String(p).slice(-44)}` : String(p)));
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  function setDetectBadge(mode) {
    refs.detectBadge.classList.remove("ok", "warn", "bad");
    refs.detectBadge.classList.add(mode === "ready" ? "ok" : mode === "working" ? "warn" : "bad");
    refs.detectBadge.textContent = t(mode === "ready" ? "ready" : mode === "working" ? "working" : "stopped");
  }

  function setBenchmarkStatus(text, cls) {
    if (!refs.compareBenchmarkStatus) return;
    refs.compareBenchmarkStatus.classList.remove("idle", "running", "done", "warn", "bad");
    if (cls) refs.compareBenchmarkStatus.classList.add(cls);
    refs.compareBenchmarkStatus.textContent = text || t("exp_idle");
    refs.compareBenchmarkStatus.title = refs.compareBenchmarkStatus.textContent;
  }

  function setDualCheckStatus(text, cls) {
    if (!refs.dualCheckStatus) return;
    refs.dualCheckStatus.classList.remove("idle", "running", "done", "bad");
    refs.dualCheckStatus.classList.add(cls || "idle");
    refs.dualCheckStatus.textContent = text || t("dualcheck_idle");
    refs.dualCheckStatus.title = refs.dualCheckStatus.textContent;
  }

  function buildAviTranscodeCmd(file) {
    const srcName = String(file?.name || "input.avi");
    const dstStem = srcName.replace(/\.[^/.]+$/, "") || "output";
    return `ffmpeg -i "${srcName}" -c:v libx264 -pix_fmt yuv420p -movflags +faststart -an "${dstStem}_h264.mp4"`;
  }

  function videoProgressText(stage, percent) {
    const p = clamp(Math.round(toNumber(percent, 0)), 0, 100);
    if (stage === "upload") return t("video_popup_progress_upload", p);
    if (stage === "download") return t("video_popup_progress_download", p);
    if (stage === "done") return t("video_popup_progress_done");
    return t("video_popup_progress_transcode", p);
  }

  function setVideoCompatProgress(stage, percent) {
    const popup = state.videoCompat || {};
    popup.progressStage = stage || popup.progressStage || "transcode";
    if (Number.isFinite(percent)) {
      popup.progress = clamp(Math.round(percent), 0, 100);
    } else if (popup.progressStage === "transcode") {
      const cur = toNumber(popup.progress, 40);
      popup.progress = clamp(cur + Math.max(1, (90 - cur) * 0.08), 35, 90);
    }
    state.videoCompat = popup;
    renderVideoCompatPopup();
  }

  function renderVideoCompatPopup() {
    if (!refs.videoCompatPopup) return;
    const popup = state.videoCompat || {};
    refs.videoCompatPopup.hidden = !popup.visible;
    if (refs.videoCompatDesc) refs.videoCompatDesc.textContent = t(popup.descKey || "video_popup_desc_avi");
    if (refs.videoCompatCmd) refs.videoCompatCmd.textContent = popup.cmd || buildAviTranscodeCmd(state.media?.file);
    const busy = Boolean(popup.transcodeBusy);
    if (refs.btnVideoCompatTranscode) {
      refs.btnVideoCompatTranscode.disabled = busy;
      refs.btnVideoCompatTranscode.textContent = busy ? t("video_popup_transcoding") : t("video_popup_auto_transcode");
    }
    if (refs.btnVideoCompatCopy) refs.btnVideoCompatCopy.disabled = busy;
    if (refs.btnVideoCompatClose) refs.btnVideoCompatClose.disabled = busy;
    if (refs.videoCompatProgressWrap) refs.videoCompatProgressWrap.hidden = !busy;
    if (busy && refs.videoCompatProgressBar) {
      refs.videoCompatProgressBar.style.width = `${clamp(toNumber(popup.progress, 0), 0, 100)}%`;
    }
    if (busy && refs.videoCompatProgressText) {
      refs.videoCompatProgressText.textContent = videoProgressText(popup.progressStage || "transcode", popup.progress);
    }
  }

  function showVideoCompatPopup(file, descKey = "video_popup_desc_avi") {
    state.videoCompat = {
      visible: true,
      cmd: buildAviTranscodeCmd(file),
      descKey,
      transcodeBusy: false,
      progress: 0,
      progressStage: "upload",
    };
    renderVideoCompatPopup();
  }

  function hideVideoCompatPopup() {
    state.videoCompat.visible = false;
    state.videoCompat.transcodeBusy = false;
    state.videoCompat.progress = 0;
    state.videoCompat.progressStage = "upload";
    renderVideoCompatPopup();
  }

  async function transcodeVideoApi(file, onProgress) {
    return new Promise((resolve, reject) => {
      const form = new FormData();
      form.append("video", file, file?.name || "input.avi");

      const xhr = new XMLHttpRequest();
      xhr.open("POST", "/api/transcode_video", true);
      xhr.responseType = "blob";

      let transcodePulse = null;
      const startPulse = () => {
        if (transcodePulse) return;
        transcodePulse = setInterval(() => {
          if (typeof onProgress === "function") onProgress("transcode");
        }, 350);
      };
      const stopPulse = () => {
        if (!transcodePulse) return;
        clearInterval(transcodePulse);
        transcodePulse = null;
      };

      xhr.upload.onprogress = (e) => {
        if (!onProgress) return;
        if (e.lengthComputable && e.total > 0) {
          onProgress("upload", 2 + Math.round((e.loaded / e.total) * 33));
        } else {
          onProgress("upload", 8);
        }
      };
      xhr.upload.onload = () => {
        if (onProgress) onProgress("transcode", 38);
        startPulse();
      };

      xhr.onprogress = (e) => {
        stopPulse();
        if (!onProgress) return;
        if (e.lengthComputable && e.total > 0) {
          onProgress("download", 90 + Math.round((e.loaded / e.total) * 9));
        } else {
          onProgress("download", 95);
        }
      };

      xhr.onerror = () => {
        stopPulse();
        reject(new Error("network error"));
      };
      xhr.onabort = () => {
        stopPulse();
        reject(new Error("request aborted"));
      };

      xhr.onload = () => {
        stopPulse();
        const contentType = String(xhr.getResponseHeader("Content-Type") || "").toLowerCase();
        const isJson = contentType.includes("application/json");
        if (xhr.status < 200 || xhr.status >= 300 || isJson) {
          const blob = xhr.response;
          if (blob) {
            blob.text().then((text) => {
              let msg = `HTTP ${xhr.status}`;
              try {
                const payload = JSON.parse(text);
                if (payload?.error) {
                  msg = payload.detail ? `${payload.error} ${payload.detail}` : payload.error;
                }
              } catch {
                if (text) msg = text;
              }
              reject(new Error(msg));
            }).catch(() => reject(new Error(`HTTP ${xhr.status}`)));
            return;
          }
          reject(new Error(`HTTP ${xhr.status}`));
          return;
        }

        if (onProgress) onProgress("done", 100);
        const outBlob = xhr.response;
        if (!(outBlob && outBlob.size > 0)) {
          reject(new Error("transcoded video is empty"));
          return;
        }
        const outName = xhr.getResponseHeader("X-Transcoded-Filename")
          || `${String(file?.name || "video").replace(/\.[^/.]+$/, "")}_h264.mp4`;
        resolve(new File([outBlob], outName, { type: "video/mp4" }));
      };

      xhr.send(form);
      if (onProgress) onProgress("upload", 1);
    });
  }

  async function runAutoVideoTranscode() {
    const src = state.media?.file;
    if (!(state.media?.type === "video" && src)) {
      addLog("warn", state.lang === "zh" ? "请先上传一个 AVI 视频文件。" : "Please upload an AVI video first.");
      return;
    }
    if (state.videoCompat?.transcodeBusy) return;

    state.videoCompat.transcodeBusy = true;
    state.videoCompat.progress = 1;
    state.videoCompat.progressStage = "upload";
    renderVideoCompatPopup();
    addLog("info", t("video_transcode_start"));
    const t0 = performance.now();
    try {
      const converted = await transcodeVideoApi(src, (stage, percent) => setVideoCompatProgress(stage, percent));
      const costMs = Math.round(performance.now() - t0);
      addLog("success", t("video_transcode_done", converted.name, costMs));
      hideVideoCompatPopup();
      loadVideo(converted);
    } catch (err) {
      const msg = err?.message || "transcode failed";
      addLog("error", t("video_transcode_failed", msg));
      if (String(msg).toLowerCase().includes("ffmpeg")) {
        addLog("warn", t("video_transcode_install_ffmpeg"));
      }
      state.videoCompat.transcodeBusy = false;
      renderVideoCompatPopup();
    }
  }

  async function copyVideoCompatCommand() {
    const cmd = String(state.videoCompat?.cmd || "").trim();
    if (!cmd) return;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(cmd);
      } else {
        const ta = document.createElement("textarea");
        ta.value = cmd;
        ta.setAttribute("readonly", "readonly");
        ta.style.position = "fixed";
        ta.style.left = "-10000px";
        ta.style.top = "-10000px";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      addLog("success", t("video_popup_copied"));
    } catch {
      addLog("warn", t("video_popup_copy_fail"));
    }
  }

  function setActiveTab(tabName) {
    const target = tabName === "compare" || tabName === "system" ? tabName : "workbench";
    refs.navTabs.forEach((x) => x.classList.toggle("active", x.dataset.tab === target));
    refs.tabPanels.forEach((p) => p.classList.toggle("active", p.dataset.tabPanel === target));
    const isCompare = target === "compare";
    setCompareAutoRefresh(isCompare);
    if (isCompare) animateCompareChart();
  }

  function paramsToPreset(p) {
    if (toNumber(p.conf, 0.25) <= 0.18 || toNumber(p.imgsz, 640) >= 960) return "small";
    if (toNumber(p.conf, 0.25) >= 0.33) return "fast";
    if (toNumber(p.iou, 0.45) >= 0.52) return "accurate";
    return "balanced";
  }

  function applyParamPack(pack, withLog = false) {
    if (!pack) return;
    const conf = clamp(toNumber(pack.conf, 0.25), 0.01, 0.99);
    const iou = clamp(toNumber(pack.iou, 0.45), 0.1, 0.95);
    const imgsz = Math.round(clamp(toNumber(pack.imgsz, 640), 320, 1920) / 32) * 32;
    const maxDet = Math.round(clamp(toNumber(pack.maxDet, 100), 1, 1000));

    refs.confSlider.value = conf.toFixed(2);
    refs.iouSlider.value = iou.toFixed(2);
    refs.confValue.textContent = conf.toFixed(2);
    refs.iouValue.textContent = iou.toFixed(2);
    refs.imgszInput.value = String(imgsz);
    refs.maxDetInput.value = String(maxDet);

    const preset = paramsToPreset({ conf, iou, imgsz });
    refs.presetBtns.forEach((b) => b.classList.toggle("active", b.dataset.preset === preset));
    if (withLog) addLog("info", t("preset_applied", preset));
  }

  function smartTagText(tag) {
    const map = {
      low_light: state.lang === "zh" ? "低照度" : "low-light",
      low_contrast: state.lang === "zh" ? "低对比度" : "low-contrast",
      complex_bg: state.lang === "zh" ? "背景复杂" : "complex background",
      high_res: state.lang === "zh" ? "高分辨率场景" : "high-resolution scene",
      video_stream: state.lang === "zh" ? "视频流场景" : "video stream scene",
      benchmark: state.lang === "zh" ? "全模型回填推荐" : "all-model benchmark recommendation",
    };
    return map[tag] || tag;
  }

  function renderSmartSuggestion() {
    if (!refs.smartSuggestText) return;
    const s = state.smartSuggest;
    if (!s) {
      refs.smartSuggestText.textContent = t("smart_wait");
      if (refs.btnApplySuggest) refs.btnApplySuggest.disabled = true;
      if (refs.btnDualCheck) refs.btnDualCheck.classList.remove("warn");
      return;
    }

    const note = Array.isArray(s.tags) && s.tags.length ? s.tags.map((x) => smartTagText(x)).join(" / ") : "";
    const modelName = s.recommendedModel || refs.modelSelect.value || state.selectedModel || "--";
    refs.smartSuggestText.textContent = s.source === "benchmark"
      ? t("smart_hint_benchmark", modelName, toNumber(s.conf, 0.25), toNumber(s.iou, 0.45), toNumber(s.imgsz, 640), toNumber(s.maxDet, 100))
      : t("smart_hint_upload", modelName, toNumber(s.conf, 0.25), toNumber(s.iou, 0.45), toNumber(s.imgsz, 640), toNumber(s.maxDet, 100), note);
    if (s.unstable) {
      refs.smartSuggestText.textContent += ` | ${t("smart_unstable_tip")}`;
    }
    refs.smartSuggestText.title = refs.smartSuggestText.textContent;

    if (refs.btnApplySuggest) refs.btnApplySuggest.disabled = false;
    if (refs.btnDualCheck) refs.btnDualCheck.classList.toggle("warn", Boolean(s.unstable) && !(state.benchmarkBusy || state.inferInFlight));
  }

  function renderDetectMode() {
    const mode = String(state.detectMode || "robust");
    const key = mode === "full" ? "detect_mode_full" : mode === "fast" ? "detect_mode_fast" : "detect_mode_robust";
    const hintKey = mode === "full" ? "detect_mode_hint_full" : mode === "fast" ? "detect_mode_hint_fast" : "detect_mode_hint_robust";

    refs.detectModeBtns.forEach((btn) => {
      const active = btn.dataset.mode === mode;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    if (refs.detectModeHint) refs.detectModeHint.textContent = t(hintKey);

    if (refs.autoDualCheck) {
      const allowAuto = mode === "robust";
      refs.autoDualCheck.disabled = !allowAuto;
      refs.autoDualCheck.checked = allowAuto ? Boolean(state.autoDualCheck) : false;
    }

    if (refs.btnStart) refs.btnStart.title = `${t("start_detect")} | ${t(key)}`;
  }

  function applyDetectMode(mode, withLog = true) {
    const next = mode === "fast" || mode === "full" ? mode : "robust";
    state.detectMode = next;

    if (next === "robust") {
      state.autoDualCheck = true;
    } else {
      state.autoDualCheck = false;
      state.autoDualPending = false;
    }

    renderDetectMode();
    if (withLog) addLog("info", t("detect_mode_applied", t(`detect_mode_${next}`)));
  }

  function pickPreferredVideoModel() {
    const usable = state.backend.models.filter((x) => x.exists);
    for (const name of VIDEO_SAFE_MODEL_ORDER) {
      if (usable.some((x) => x.name === name)) return name;
    }
    return usable[0]?.name || state.selectedModel || DEFAULT_DISPLAY_MODEL;
  }

  function applyVideoSafeDefaults(withLog = true) {
    const preferredModel = pickPreferredVideoModel();
    state.selectedModel = preferredModel;
    if (refs.modelSelect) refs.modelSelect.value = preferredModel;
    if (refs.headerModel) refs.headerModel.textContent = preferredModel || "--";

    if (refs.weightPolicySelect) refs.weightPolicySelect.value = "auto_model";
    applyParamPack(VIDEO_SAFE_PARAM_PACK, false);
    refs.tileSizeInput.value = "0";
    refs.tileOverlapInput.value = "0.25";
    refs.frameIntervalInput.value = "1000";
    refs.minAreaInput.value = "0";
    refs.classFilterSelect.value = "all";

    applyDetectMode("robust", false);
    state.autoDualCheck = false;
    state.autoDualPending = false;
    state.autoDualRunning = false;
    state.autoDualCooldownUntil = 0;

    renderDetectMode();
    refreshWeightHint();
    refreshModelHint();
    showModelScenario();
    renderSmartSuggestion();

    if (withLog) {
      addLog(
        "info",
        state.lang === "zh"
          ? `视频检测默认已切换为稳健方案：${preferredModel} | conf=0.42 iou=0.45 imgsz=768 | 已关闭自动双重检测`
          : `Video-safe defaults applied: ${preferredModel} | conf=0.42 iou=0.45 imgsz=768 | auto dual-check disabled`
      );
    }
  }

  function evaluateUnstable(raw, latencyMs) {
    const dets = Array.isArray(raw) ? raw : [];
    if (!dets.length) return false;
    const confs = dets.map((d) => clamp(toNumber(d.conf, 0), 0, 1));
    const avg = confs.reduce((s, x) => s + x, 0) / confs.length;
    const lowRatio = confs.filter((x) => x < 0.35).length / confs.length;
    const clsKinds = new Set(dets.map((d) => String(d.cls || "unknown"))).size;
    if (dets.length === 1) {
      const only = dets[0] || {};
      const conf = clamp(toNumber(only.conf, 0), 0, 1);
      const area = Math.max(0, toNumber(only.x2, 0) - toNumber(only.x1, 0))
        * Math.max(0, toNumber(only.y2, 0) - toNumber(only.y1, 0));
      return conf < 0.65 || area < 4000;
    }
    return (avg < 0.58 && dets.length >= 2) || lowRatio > 0.5 || (dets.length >= 10 && avg < 0.62) || (clsKinds >= 4 && avg < 0.55) || (toNumber(latencyMs, 0) > 220 && avg < 0.6);
  }

  function recommendParamsFromRuntime(bestRow) {
    const c = toNumber(bestRow?.rtCount, 0);
    const q = toNumber(bestRow?.rtConf, 0.55);
    let conf = clamp(0.28 + Math.max(0, q - 0.50) * 0.30, 0.22, 0.50);
    if (c >= 8) conf = clamp(conf + 0.03, 0.22, 0.50);
    if (c <= 1) conf = clamp(conf + 0.05, 0.22, 0.50);
    const iou = c >= 6 ? 0.5 : 0.45;
    const imgsz = c <= 2 ? 896 : c >= 10 ? 640 : 768;
    const maxDet = c >= 10 ? 80 : 100;
    return { conf, iou, imgsz, maxDet, tags: ["benchmark"] };
  }

  function deriveUploadSuggestion(stats, kind) {
    const s = stats || {};
    let conf = 0.30;
    let iou = 0.45;
    let imgsz = 768;
    let maxDet = 100;
    const tags = [];

    if (toNumber(s.mean, 120) < 85) {
      conf -= 0.03;
      imgsz = 896;
      tags.push("low_light");
    }
    if (toNumber(s.std, 45) < 30) {
      conf -= 0.02;
      imgsz = Math.max(imgsz, 896);
      tags.push("low_contrast");
    }
    if (toNumber(s.edgeDensity, 0.14) > 0.18) {
      conf += 0.05;
      iou = 0.5;
      tags.push("complex_bg");
    }
    if (toNumber(s.width, 0) >= 1600 || toNumber(s.height, 0) >= 900) {
      imgsz = Math.max(imgsz, 768);
      tags.push("high_res");
    }
    if (kind === "video" || kind === "webcam") {
      iou = 0.45;
      conf = Math.max(conf, 0.42);
      imgsz = Math.max(imgsz, 768);
      maxDet = 100;
      tags.push("video_stream");
    }

    conf = clamp(conf, 0.20, 0.50);
    return { conf, iou, imgsz, maxDet, tags, source: "upload", unstable: false };
  }

  function readImageStats(blob) {
    return new Promise((resolve, reject) => {
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {
        try {
          const sw = img.naturalWidth || img.width;
          const sh = img.naturalHeight || img.height;
          const scale = Math.min(1, 360 / Math.max(sw, sh));
          const w = Math.max(32, Math.round(sw * scale));
          const h = Math.max(32, Math.round(sh * scale));
          const c = document.createElement("canvas");
          c.width = w;
          c.height = h;
          const ctx = c.getContext("2d", { willReadFrequently: true });
          if (!ctx) throw new Error("canvas context unavailable");
          ctx.drawImage(img, 0, 0, w, h);
          const data = ctx.getImageData(0, 0, w, h).data;
          const lum = new Float32Array(w * h);

          let sum = 0;
          for (let i = 0; i < w * h; i += 1) {
            const o = i * 4;
            const y = data[o] * 0.299 + data[o + 1] * 0.587 + data[o + 2] * 0.114;
            lum[i] = y;
            sum += y;
          }
          const mean = sum / (w * h);

          let varSum = 0;
          let edge = 0;
          for (let y = 0; y < h - 1; y += 1) {
            for (let x = 0; x < w - 1; x += 1) {
              const i = y * w + x;
              const a = lum[i];
              const b = lum[i + 1];
              const d = lum[i + w];
              varSum += (a - mean) * (a - mean);
              if (Math.abs(a - b) + Math.abs(a - d) > 40) edge += 1;
            }
          }
          const std = Math.sqrt(varSum / Math.max(1, w * h - 1));
          const edgeDensity = edge / Math.max(1, (w - 1) * (h - 1));
          resolve({ width: sw, height: sh, mean, std, edgeDensity });
        } catch (err) {
          reject(err);
        } finally {
          URL.revokeObjectURL(url);
        }
      };
      img.onerror = () => {
        URL.revokeObjectURL(url);
        reject(new Error("image decode failed"));
      };
      img.src = url;
    });
  }

  async function updateSmartSuggestionFromBlob(blob, kind) {
    try {
      const stats = await readImageStats(blob);
      state.smartSuggest = {
        ...deriveUploadSuggestion(stats, kind),
        recommendedModel: refs.modelSelect.value || state.selectedModel || "--",
      };
      state.unstableWarned = false;
      renderSmartSuggestion();
    } catch {
      // Keep UI usable even if heuristic analysis fails.
    }
  }

  function setCompareProgress(i, total, model) {
    if (!refs.compareProgressBar || !refs.compareProgressText) return;
    const safeTotal = Math.max(0, toNumber(total, 0));
    const safeI = Math.max(0, toNumber(i, 0));
    const pct = safeTotal > 0 ? Math.max(0, Math.min(100, Math.round((safeI / safeTotal) * 100))) : 0;
    refs.compareProgressBar.style.width = `${pct}%`;
    refs.compareProgressText.textContent = safeTotal > 0
      ? `${safeI}/${safeTotal} · ${pct}%${model ? ` · ${model}` : ""}`
      : "--";
  }

  function renderCompareRunSignal() {
    if (!refs.compareLiveDot) return;
    refs.compareLiveDot.classList.remove("idle", "running", "done", "bad");

    if (state.benchmarkBusy) {
      refs.compareLiveDot.classList.add("running");
      setCompareProgress(state.benchmarkProgress?.i, state.benchmarkProgress?.total, state.benchmarkProgress?.model || "");
      return;
    }

    if (state.streamTimer) {
      refs.compareLiveDot.classList.add("running");
      setCompareProgress(0, 0, "");
      if (refs.compareProgressText) {
        refs.compareProgressText.textContent = t(
          "exp_stream_running",
          Math.max(0, toNumber(state.streamFrameCount, 0)),
          Math.max(0, toNumber(state.streamIntervalMs, 0))
        );
      }
      return;
    }

    if (state.inferInFlight) {
      refs.compareLiveDot.classList.add("running");
      setCompareProgress(0, 0, "");
      if (refs.compareProgressText) refs.compareProgressText.textContent = t("exp_single_running");
      return;
    }

    if (state.compareRunError) {
      refs.compareLiveDot.classList.add("bad");
      setCompareProgress(0, 0, "");
      if (refs.compareProgressText) refs.compareProgressText.textContent = state.compareRunError;
      return;
    }

    if (Object.keys(state.runtimeBench || {}).length) {
      refs.compareLiveDot.classList.add("done");
      setCompareProgress(1, 1, "");
      return;
    }

    refs.compareLiveDot.classList.add("idle");
    setCompareProgress(0, 0, "");
  }

  function refreshCompareRuntimeState() {
    const busy = state.benchmarkBusy || state.inferInFlight;
    const benchmarkOnlyBusy = state.benchmarkBusy;
    if (refs.btnCompareBenchmark) {
      refs.btnCompareBenchmark.disabled = benchmarkOnlyBusy;
      refs.btnCompareBenchmark.classList.toggle("running", busy);
    }
    if (refs.btnDualCheck) {
      refs.btnDualCheck.disabled = benchmarkOnlyBusy;
      refs.btnDualCheck.classList.toggle("running", busy);
    }
    if (refs.detectModeBtns.length) {
      refs.detectModeBtns.forEach((btn) => {
        btn.disabled = busy;
      });
    }
    if (refs.autoDualCheck) {
      refs.autoDualCheck.disabled = busy || state.detectMode !== "robust";
    }

    if (state.benchmarkBusy) {
      const statusText = t("exp_running", toNumber(state.benchmarkProgress?.i, 0), toNumber(state.benchmarkProgress?.total, 0), state.benchmarkProgress?.model || "--");
      setBenchmarkStatus(statusText, "running");
      setDualCheckStatus(statusText, "running");
    } else if (state.streamTimer) {
      const statusText = t(
        "exp_stream_running",
        Math.max(0, toNumber(state.streamFrameCount, 0)),
        Math.max(0, toNumber(state.streamIntervalMs, 0))
      );
      setBenchmarkStatus(statusText, "running");
      setDualCheckStatus(statusText, "running");
    } else if (state.inferInFlight) {
      const statusText = t("exp_single_running");
      setBenchmarkStatus(statusText, "running");
      setDualCheckStatus(statusText, "running");
    } else if (state.compareRunError) {
      setBenchmarkStatus(state.compareRunError, "bad");
      setDualCheckStatus(state.compareRunError, "bad");
    } else if (Object.keys(state.runtimeBench || {}).length) {
      const statusText = t("exp_done", Object.keys(state.runtimeBench || {}).length);
      setBenchmarkStatus(statusText, "done");
      setDualCheckStatus(statusText, "done");
    } else {
      setBenchmarkStatus(t("exp_idle"), "idle");
      setDualCheckStatus(t("dualcheck_idle"), "idle");
    }
    renderCompareRunSignal();
    renderSmartSuggestion();
  }

  function refreshCompareTopHint() {
    if (!refs.compareTopHint) return;
    refs.compareTopHint.textContent = t("exp_topn_hint", state.chartTopN);
  }

  function addLog(level, message) {
    state.logs.push({ time: ts(), level: String(level || "info"), message: String(message) });
    if (state.logs.length > 300) state.logs.splice(0, state.logs.length - 300);
    if ((level === "warn" || level === "error") && state.runtimeCollapsed && refs.runtimeLogPanel && refs.btnLogToggle) {
      state.runtimeCollapsed = false;
      refs.runtimeLogPanel.classList.remove("collapsed");
      refs.btnLogToggle.textContent = t("collapse");
    }
    renderLogs();
    renderSystemStats();
  }

  function renderLogs() {
    const run = state.logs.slice(-120).reverse();
    refs.runtimeLogCount.textContent = t("runtime_count", run.length);
    refs.runtimeLogList.innerHTML = run.length
      ? run.map((x) => `<li class="log-item ${x.level}"><span class="time">${esc(x.time)}</span><span class="level">${esc(x.level.toUpperCase())}</span><span>${esc(x.message)}</span></li>`).join("")
      : `<li class="log-empty">${t("no_log")}</li>`;

    const full = state.logs.filter((x) => state.logFilter === "all" || x.level === state.logFilter).slice().reverse();
    refs.systemLogList.innerHTML = full.length
      ? full.map((x) => `<li class="log-item ${x.level}"><span class="time">${esc(x.time)}</span><span class="level">${esc(x.level.toUpperCase())}</span><span>${esc(x.message)}</span></li>`).join("")
      : `<li class="log-empty">${t("no_log")}</li>`;
  }

  function renderSystemStats() {
    refs.sysWarnCount.textContent = String(state.logs.filter((x) => x.level === "warn").length);
    refs.sysErrorCount.textContent = String(state.logs.filter((x) => x.level === "error").length);
    refs.sysBackendStat.textContent = state.backend.ok ? "ONLINE" : "OFFLINE";
    refs.sysLatestWeights.textContent = fmtPath(state.backend.latestBest) || "--";
    refs.sysModelCount.textContent = String(state.backend.models.length || 0);
  }

  function syncStepFlow() {
    const hasInput = (state.sourceMode === "webcam" && state.media.type === "webcam") || Boolean(state.media.file);
    const hasModel = Boolean(refs.modelSelect.value || state.selectedModel);
    const steps = [hasInput, hasModel, true, Boolean(state.lastResult)];
    refs.stepItems.forEach((el, i) => {
      el.classList.toggle("done", steps[i]);
      el.classList.toggle("active", !steps[i] && (i === 0 || steps[i - 1]));
    });
  }

  function setSourceMode(mode) {
    state.sourceMode = mode;
    refs.btnInputImage.classList.toggle("active", mode === "image");
    refs.btnInputVideo.classList.toggle("active", mode === "video");
    refs.btnInputWebcam.classList.toggle("active", mode === "webcam");
    refs.sourceBadge.textContent = t(`source_${mode}`);
    syncStepFlow();
  }

  function applyStaticI18n() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      if (el.id === "compareBenchmarkStatus" || el.id === "smartSuggestText") return;
      const key = el.getAttribute("data-i18n");
      if (!key) return;
      const value = t(key);
      if (typeof value === "string") {
        el.textContent = value;
      }
    });
    refs.langBtn.textContent = state.lang === "zh" ? "EN" : "中文";
    refs.btnLogToggle.textContent = state.runtimeCollapsed ? t("expand") : t("collapse");
    if (refs.detectBadge.classList.contains("warn")) refs.detectBadge.textContent = t("working");
    else if (refs.detectBadge.classList.contains("bad")) refs.detectBadge.textContent = t("stopped");
    else refs.detectBadge.textContent = t("ready");
    refs.modeBadge.textContent = state.streamTimer ? t("mode_running") : t("mode_idle");
    refs.sourceBadge.textContent = t(`source_${state.sourceMode}`);
    if (refs.autoDualCheck) refs.autoDualCheck.checked = Boolean(state.autoDualCheck);
    if (refs.compareTopN) refs.compareTopN.value = String(state.chartTopN);
    refreshCompareTopHint();
    renderDetectMode();
    renderSmartSuggestion();
    refreshCompareRuntimeState();
    renderVideoCompatPopup();
  }

  function showModelScenario() {
    const item = state.backend.models.find((x) => x.name === (refs.modelSelect.value || state.selectedModel));
    if (!item) return (refs.modelScenarioBubble.hidden = true);
    refs.modelScenarioTitle.textContent = item.name;
    const sc = state.lang === "zh" ? item.scenario_zh : item.scenario_en;
    const detail = [sc || "", item.exists ? "available" : "missing", `mAP50=${toNumber(item.mAP50, NaN).toFixed(4)}`, `mAP50-95=${toNumber(item.mAP50_95, NaN).toFixed(4)}`, item.notes || ""].filter(Boolean).join("\n");
    refs.modelScenarioText.innerHTML = esc(detail).replaceAll("\n", "<br>");
    refs.modelScenarioBubble.hidden = false;
  }

  function refreshWeightHint() {
    const p = refs.weightPolicySelect.value;
    if (p === "auto_model") {
      refs.weightHint.textContent = t("policy_auto");
      if (state.backend.forcedWeights) {
        refs.weightHint.textContent += ` | forced=${fmtPath(state.backend.forcedWeights)}`;
      }
    }
    else if (p === "latest") refs.weightHint.textContent = `${t("policy_latest")}：${fmtPath(state.backend.latestBest) || "--"}`;
    else refs.weightHint.textContent = `${t("policy_custom")}：${fmtPath(refs.customWeightsInput.value.trim())}`;
  }

  function refreshModelHint() {
    const cur = state.backend.models.find((x) => x.name === state.selectedModel);
    refs.modelHint.textContent = cur
      ? `mAP50=${toNumber(cur.mAP50, NaN).toFixed(4)}  mAP50-95=${toNumber(cur.mAP50_95, NaN).toFixed(4)}`
      : "";
  }

  function renderModelOptions() {
    refs.modelSelect.innerHTML = "";
    const usable = state.backend.models.filter((x) => x.exists);
    const models = usable.length ? usable : state.backend.models;
    refs.modelCountHint.textContent = t("model_count_hint", state.backend.models.length, usable.length, Math.max(0, state.backend.models.length - usable.length));
    if (!models.length) {
      refs.modelSelect.innerHTML = `<option value="">--</option>`;
      state.selectedModel = "";
      return;
    }
    models.forEach((m) => {
      const o = document.createElement("option");
      o.value = m.name;
      o.textContent = `${m.name} [${m.exists ? "OK" : "MISS"}]`;
      refs.modelSelect.appendChild(o);
    });
    const preferred = models.find((x) => x.name === DEFAULT_DISPLAY_MODEL) || models[0];
    state.selectedModel = models.find((x) => x.name === state.selectedModel)?.name || preferred.name;
    refs.modelSelect.value = state.selectedModel;
    refs.headerModel.textContent = state.selectedModel || "--";
    refreshModelHint();
    showModelScenario();
    syncStepFlow();
  }

  function selectBaselineRow(rows) {
    const names = ["yolov8n_base3", "yolov8n_base2", "yolov8n_base"];
    for (const n of names) {
      const hit = rows.find((r) => r.model === n);
      if (hit) return hit;
    }
    return rows[0] || null;
  }

  function selectRuntimeBestRow(rows) {
    return rows
      .filter((r) => Number.isFinite(r.rtScore))
      .sort((a, b) => toNumber(b.rtScore, -1) - toNumber(a.rtScore, -1) || toNumber(b.rtConf, -1) - toNumber(a.rtConf, -1) || toNumber(a.rtLatency, 1e9) - toNumber(b.rtLatency, 1e9))[0] || null;
  }

  function renderCompareSummary(rows, baseline) {
    const best50 = rows.reduce((a, b) => (toNumber(b.map50, -1) > toNumber(a?.map50, -1) ? b : a), null);
    const best95 = rows.reduce((a, b) => (toNumber(b.map95, -1) > toNumber(a?.map95, -1) ? b : a), null);
    const runtimeBest = selectRuntimeBestRow(rows);
    const recommended = rows
      .slice()
      .sort((a, b) => (toNumber(b.map95, -1) * 0.65 + toNumber(b.map50, -1) * 0.35) - (toNumber(a.map95, -1) * 0.65 + toNumber(a.map50, -1) * 0.35))[0] || null;

    refs.cmpBest50Model.textContent = best50 ? best50.model : "--";
    refs.cmpBest50Value.textContent = best50 && Number.isFinite(best50.map50) ? `mAP50=${best50.map50.toFixed(4)}` : "--";
    refs.cmpBest95Model.textContent = best95 ? best95.model : "--";
    refs.cmpBest95Value.textContent = best95 && Number.isFinite(best95.map95) ? `mAP50-95=${best95.map95.toFixed(4)}` : "--";

    if (!recommended && !runtimeBest) {
      refs.cmpRecoModel.textContent = "--";
      refs.cmpRecoText.textContent = "--";
      return;
    }
    if (runtimeBest) {
      refs.cmpRecoModel.textContent = runtimeBest.model;
      refs.cmpRecoText.textContent = t("exp_runtime_best", toNumber(runtimeBest.rtScore, 0), toNumber(runtimeBest.rtCount, 0), Math.round(toNumber(runtimeBest.rtLatency, 0)));
      return;
    }
    refs.cmpRecoModel.textContent = recommended.model;
    const d = baseline && Number.isFinite(recommended?.delta95) ? recommended.delta95 : NaN;
    const text = Number.isFinite(d)
      ? (state.lang === "zh" ? `相对基线 Δ95=${d >= 0 ? "+" : ""}${d.toFixed(4)}` : `Delta95=${d >= 0 ? "+" : ""}${d.toFixed(4)}`)
      : (state.lang === "zh" ? "综合分数最高" : "Best weighted score");
    refs.cmpRecoText.textContent = text;
  }

  function updateCompareRows() {
    const bench = state.runtimeBench || {};
    state.compareRows = state.backend.models
      .map((m) => ({
        model: m.name,
        tag: m.tier || "custom",
        precision: toNumber(m.precision, NaN),
        recall: toNumber(m.recall, NaN),
        map50: toNumber(m.mAP50, NaN),
        map95: toNumber(m.mAP50_95, NaN),
        timeSec: toNumber(m.time_seconds, NaN),
        remark: m.notes || "",
        rtCount: toNumber(bench[m.name]?.count, NaN),
        rtConf: toNumber(bench[m.name]?.avgConf, NaN),
        rtLatency: toNumber(bench[m.name]?.latency, NaN),
        rtScore: toNumber(bench[m.name]?.score, NaN),
        rtError: String(bench[m.name]?.error || ""),
      }))
      .filter((r) => Number.isFinite(r.map50) || Number.isFinite(r.map95) || Number.isFinite(r.rtScore))
      .sort((a, b) => {
        const ar = Number.isFinite(a.rtScore);
        const br = Number.isFinite(b.rtScore);
        if (ar && br) {
          return toNumber(b.rtScore, -1) - toNumber(a.rtScore, -1)
            || toNumber(b.rtConf, -1) - toNumber(a.rtConf, -1)
            || toNumber(a.rtLatency, 1e9) - toNumber(b.rtLatency, 1e9);
        }
        if (ar !== br) return br ? 1 : -1;
        return toNumber(b.map95, -1) - toNumber(a.map95, -1) || toNumber(b.map50, -1) - toNumber(a.map50, -1);
      });

    const baseline = selectBaselineRow(state.compareRows);
    const baseline95 = baseline && Number.isFinite(baseline.map95) ? baseline.map95 : NaN;
    state.compareRows.forEach((r) => {
      r.delta95 = Number.isFinite(r.map95) && Number.isFinite(baseline95) ? r.map95 - baseline95 : NaN;
    });

    const best95Model = rowsBest95(state.compareRows);
    const runtimeBestModel = selectRuntimeBestRow(state.compareRows)?.model || "";
    refs.compareTableBody.innerHTML = state.compareRows.length
      ? state.compareRows
        .map((r) => {
          const rowClass = [
            r.model === best95Model ? "row-best" : "",
            baseline && r.model === baseline.model ? "row-baseline" : "",
            runtimeBestModel && r.model === runtimeBestModel ? "row-runtime" : "",
            r.model.includes("varifocal") ? "row-negative" : "",
          ].filter(Boolean).join(" ");
          const delta = Number.isFinite(r.delta95) ? `${r.delta95 >= 0 ? "+" : ""}${r.delta95.toFixed(4)}` : "--";
          const rtCount = Number.isFinite(r.rtCount) ? String(Math.round(r.rtCount)) : (r.rtError ? "ERR" : "--");
          const rtConf = Number.isFinite(r.rtConf) ? r.rtConf.toFixed(3) : "--";
          const rtLatency = Number.isFinite(r.rtLatency) ? Math.round(r.rtLatency).toString() : "--";
          const rtScore = Number.isFinite(r.rtScore) ? r.rtScore.toFixed(3) : "--";
          const remark = r.rtError ? `${r.remark ? `${r.remark} | ` : ""}${r.rtError}` : r.remark;
          return `<tr class="${rowClass}"><td>${esc(r.model)}</td><td>${esc(r.tag)}</td><td>${Number.isFinite(r.precision) ? r.precision.toFixed(4) : "--"}</td><td>${Number.isFinite(r.recall) ? r.recall.toFixed(4) : "--"}</td><td>${Number.isFinite(r.map50) ? r.map50.toFixed(4) : "--"}</td><td>${Number.isFinite(r.map95) ? r.map95.toFixed(4) : "--"}</td><td>${Number.isFinite(r.timeSec) ? r.timeSec.toFixed(1) : "--"}</td><td>${delta}</td><td>${rtCount}</td><td>${rtConf}</td><td>${rtLatency}</td><td>${rtScore}</td><td>${esc(remark)}</td></tr>`;
        })
        .join("")
      : `<tr><td colspan="13" style="text-align:center;">--</td></tr>`;

    renderCompareSummary(state.compareRows, baseline);
    if (refs.tabPanels.find((p) => p.dataset.tabPanel === "compare")?.classList.contains("active")) {
      animateCompareChart();
    }
  }

  function rowsBest95(rows) {
    return rows
      .filter((r) => Number.isFinite(r.map95))
      .sort((a, b) => toNumber(b.map95, -1) - toNumber(a.map95, -1))[0]?.model || "";
  }

  function drawCompareChart(progress = 1) {
    const c = refs.compareCanvas;
    if (!c) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const w = c.clientWidth || 1200;
    const h = c.clientHeight || 300;
    c.width = w;
    c.height = h;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "rgba(4,24,40,0.95)";
    ctx.fillRect(0, 0, w, h);
    const rows = state.compareRows.slice(0, Math.max(1, state.chartTopN));
    if (!rows.length) return;
    const runtimeMode = rows.some((r) => Number.isFinite(r.rtScore));
    const barAreaH = h - 74;
    const step = (w - 110) / rows.length;
    ctx.fillStyle = "rgba(120,176,214,0.65)";
    ctx.font = "12px Rajdhani, sans-serif";
    ctx.fillText(runtimeMode ? "RuntimeScore" : "mAP50", 18, 20);
    ctx.fillStyle = "#33d5ff";
    ctx.fillRect(66, 12, 14, 8);
    ctx.fillStyle = "rgba(120,176,214,0.65)";
    ctx.fillText(runtimeMode ? "AvgConf" : "mAP50-95", 92, 20);
    ctx.fillStyle = "#35e9a0";
    ctx.fillRect(166, 12, 14, 8);

    rows.forEach((r, i) => {
      const x = 60 + i * step;
      const m50 = runtimeMode ? (Number.isFinite(r.rtScore) ? r.rtScore : 0) : (Number.isFinite(r.map50) ? r.map50 : 0);
      const m95 = runtimeMode ? (Number.isFinite(r.rtConf) ? r.rtConf : 0) : (Number.isFinite(r.map95) ? r.map95 : 0);
      const h50 = m50 * barAreaH * progress;
      const h95 = m95 * barAreaH * progress;
      ctx.fillStyle = "#33d5ff";
      ctx.fillRect(x, h - 38 - h50, 10, h50);
      ctx.fillStyle = "#35e9a0";
      ctx.fillRect(x + 14, h - 38 - h95, 10, h95);
      ctx.fillStyle = "#86afd0";
      ctx.font = "11px Rajdhani, sans-serif";
      const label = r.model.replace("yolov8n_", "").replace("yolov5s_", "").slice(0, 14);
      ctx.fillText(label, x - 6, h - 20);
    });
  }

  function animateCompareChart() {
    if (state.compareAnimFrame) {
      cancelAnimationFrame(state.compareAnimFrame);
      state.compareAnimFrame = null;
    }
    const t0 = performance.now();
    const dur = 520;
    const loop = (now) => {
      const k = Math.max(0, Math.min(1, (now - t0) / dur));
      const ease = 1 - Math.pow(1 - k, 3);
      drawCompareChart(ease);
      if (k < 1) {
        state.compareAnimFrame = requestAnimationFrame(loop);
      } else {
        state.compareAnimFrame = null;
      }
    };
    state.compareAnimFrame = requestAnimationFrame(loop);
  }

  function setCompareAutoRefresh(enabled) {
    if (state.compareRefreshTimer) {
      clearInterval(state.compareRefreshTimer);
      state.compareRefreshTimer = null;
    }
    if (!enabled) return;
    state.compareRefreshTimer = setInterval(() => {
      if (state.benchmarkBusy) return;
      fetchHealth(true).catch(() => {});
    }, 10000);
  }

  async function fetchHealth(silent) {
    try {
      const resp = await fetch("/api/health", { cache: "no-store" });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const payload = await resp.json();
      state.backend.ok = Boolean(payload.ok);
      state.backend.inferAvailable = Boolean(payload.infer_available);
      state.backend.latestBest = payload.latest_best || "";
      state.backend.forcedWeights = payload.forced_weights || "";
      state.backend.models = Array.isArray(payload.models) ? payload.models : [];
      refs.backendBadge.className = state.backend.ok ? "ok" : "bad";
      refs.backendBadge.textContent = state.backend.ok ? "ONLINE" : "OFFLINE";
      renderModelOptions();
      refreshWeightHint();
      renderSystemStats();
      updateCompareRows();
      if (!silent) addLog("success", t("backend_refresh_ok"));
    } catch (err) {
      state.backend = { ok: false, inferAvailable: false, latestBest: "", forcedWeights: "", models: [] };
      refs.backendBadge.className = "bad";
      refs.backendBadge.textContent = "OFFLINE";
      renderModelOptions();
      refreshWeightHint();
      renderSystemStats();
      updateCompareRows();
      if (!silent) addLog("error", `${t("backend_refresh_fail")} (${err.message})`);
    }
  }

  function clearOverlay() {
    refs.overlayLayer.innerHTML = "";
  }

  function renderVerdict(count, avg, latency) {
    if (count <= 0) {
      refs.resultVerdictTag.className = "verdict-tag neutral";
      refs.resultVerdictTag.textContent = t("verdict_empty");
      refs.resultVerdictText.textContent = t("verdict_desc_empty");
      return;
    }
    let tag = "verdict_review";
    let desc = "verdict_desc_review";
    let cls = "warn";
    if (avg >= 0.75 && latency <= 140) {
      tag = "verdict_stable";
      desc = "verdict_desc_stable";
      cls = "good";
    } else if (avg >= 0.62) {
      tag = "verdict_usable";
      desc = "verdict_desc_usable";
      cls = "warn";
    } else if (avg < 0.48) {
      tag = "verdict_risk";
      desc = "verdict_desc_risk";
      cls = "bad";
    }
    refs.resultVerdictTag.className = `verdict-tag ${cls}`;
    refs.resultVerdictTag.textContent = t(tag);
    refs.resultVerdictText.textContent = t(desc);
  }

  function renderResultStats(dets, latencyMs) {
    const count = dets.length;
    const avg = count ? dets.reduce((s, d) => s + toNumber(d.conf, 0), 0) / count : 0;
    const latency = toNumber(latencyMs, 0);
    refs.resultCount.textContent = String(count);
    refs.resultAvgConf.textContent = avg.toFixed(2);
    refs.resultLatency.textContent = latencyMs != null ? String(latency) : "--";
    refs.resultCountStatus.textContent = count ? t("kpi_targets_good") : t("kpi_targets_empty");
    refs.resultAvgConfStatus.textContent = avg >= 0.75 ? t("kpi_conf_good") : avg >= 0.6 ? t("kpi_conf_mid") : t("kpi_conf_low");
    refs.resultLatencyStatus.textContent = latency <= 120 ? t("kpi_latency_fast") : latency <= 240 ? t("kpi_latency_ok") : t("kpi_latency_slow");
    renderVerdict(count, avg, latency);

    if (!count) {
      refs.classCountList.innerHTML = `<li>${t("class_empty")}</li>`;
      refs.resultTableBody.innerHTML = "";
      return;
    }

    const cnt = new Map();
    dets.forEach((d) => cnt.set(String(d.cls || "unknown"), (cnt.get(String(d.cls || "unknown")) || 0) + 1));
    const arr = Array.from(cnt.entries()).sort((a, b) => b[1] - a[1]);
    const max = arr[0][1];
    refs.classCountList.innerHTML = arr.map(([k, v]) => `<li><div class="class-line"><span>${esc(k)}</span><b>${v}</b></div><div class="class-bar"><i style="width:${Math.max(8, Math.round((v / max) * 100))}%"></i></div></li>`).join("");
    refs.resultTableBody.innerHTML = dets.map((d) => `<tr><td>${esc(String(d.cls))}</td><td>${toNumber(d.conf, 0).toFixed(3)}</td><td>[${d.x1.toFixed(0)}, ${d.y1.toFixed(0)}, ${d.x2.toFixed(0)}, ${d.y2.toFixed(0)}]</td></tr>`).join("");
  }

  function applyClassFilter(list) {
    const c = refs.classFilterSelect.value || "all";
    const minArea = Math.max(0, toNumber(refs.minAreaInput.value, 0));
    return list.filter((d) => (c === "all" || String(d.cls).toLowerCase() === c.toLowerCase()) && Math.max(0, d.x2 - d.x1) * Math.max(0, d.y2 - d.y1) >= minArea);
  }

  function boxIou(a, b) {
    const x1 = Math.max(toNumber(a?.x1, 0), toNumber(b?.x1, 0));
    const y1 = Math.max(toNumber(a?.y1, 0), toNumber(b?.y1, 0));
    const x2 = Math.min(toNumber(a?.x2, 0), toNumber(b?.x2, 0));
    const y2 = Math.min(toNumber(a?.y2, 0), toNumber(b?.y2, 0));
    const w = Math.max(0, x2 - x1);
    const h = Math.max(0, y2 - y1);
    const inter = w * h;
    if (!(inter > 0)) return 0;
    const areaA = Math.max(0, toNumber(a?.x2, 0) - toNumber(a?.x1, 0)) * Math.max(0, toNumber(a?.y2, 0) - toNumber(a?.y1, 0));
    const areaB = Math.max(0, toNumber(b?.x2, 0) - toNumber(b?.x1, 0)) * Math.max(0, toNumber(b?.y2, 0) - toNumber(b?.y1, 0));
    const union = areaA + areaB - inter;
    if (!(union > 0)) return 0;
    return inter / union;
  }

  function applyTemporalStability(rawDetections) {
    const current = Array.isArray(rawDetections) ? rawDetections : [];
    const isStreamLike = Boolean(state.streamTimer) && (state.sourceMode === "video" || state.sourceMode === "webcam");
    const antiFpOn = state.detectMode !== "fast";
    if (!isStreamLike || !antiFpOn) {
      state.streamPrevDetections = current.slice(0, 240);
      return current;
    }

    const prev = Array.isArray(state.streamPrevDetections) ? state.streamPrevDetections : [];
    if (!prev.length || state.streamFrameCount <= 2) {
      state.streamPrevDetections = current.slice(0, 240);
      return current;
    }

    const stable = current.filter((d) => {
      const conf = toNumber(d?.conf, 0);
      if (conf >= 0.45) return true;
      for (let i = 0; i < prev.length; i += 1) {
        const p = prev[i];
        if (String(p?.cls || "") !== String(d?.cls || "")) continue;
        if (toNumber(p?.conf, 0) < 0.15) continue;
        if (boxIou(d, p) >= 0.2) return true;
      }
      return false;
    });

    const removed = Math.max(0, current.length - stable.length);
    const now = Date.now();
    if (removed > 0 && now - toNumber(state.streamLastTemporalLogAt, 0) >= 2600) {
      addLog("info", t("stream_temporal_prune", removed));
      state.streamLastTemporalLogAt = now;
    }

    state.streamPrevDetections = current.slice(0, 240);
    return stable;
  }

  function displayRectForContain(mw, mh, sw, sh) {
    if (!(mw > 0 && mh > 0 && sw > 0 && sh > 0)) return { x: 0, y: 0, w: sw, h: sh };
    const mr = mw / mh;
    const sr = sw / sh;
    if (mr > sr) return { x: 0, y: (sh - sw / mr) / 2, w: sw, h: sw / mr };
    return { x: (sw - sh * mr) / 2, y: 0, w: sh * mr, h: sh };
  }

  function renderOverlay(dets, ow, oh) {
    clearOverlay();
    if (!dets.length) return;
    const sr = refs.previewStage.getBoundingClientRect();
    const dr = displayRectForContain(ow, oh, sr.width, sr.height);
    const sx = dr.w / ow;
    const sy = dr.h / oh;
    dets.forEach((d) => {
      const cls = String(d.cls || "unknown");
      const color = CLASS_COLORS[cls] || "#00d8ff";
      const box = document.createElement("div");
      box.className = "det-box";
      box.style.left = `${dr.x + d.x1 * sx}px`;
      box.style.top = `${dr.y + d.y1 * sy}px`;
      box.style.width = `${Math.max(0, (d.x2 - d.x1) * sx)}px`;
      box.style.height = `${Math.max(0, (d.y2 - d.y1) * sy)}px`;
      box.style.borderColor = color;
      const label = document.createElement("span");
      label.className = "det-label";
      label.style.background = color;
      label.textContent = `${cls} ${(toNumber(d.conf, 0) * 100).toFixed(1)}%`;
      box.appendChild(label);
      refs.overlayLayer.appendChild(box);
    });
  }

  function revokeObjectUrl() {
    if (!state.objectUrl) return;
    URL.revokeObjectURL(state.objectUrl);
    state.objectUrl = "";
  }

  function stopWebcam() {
    if (!state.webcamStream) return;
    state.webcamStream.getTracks().forEach((t) => t.stop());
    state.webcamStream = null;
    refs.previewVideo.srcObject = null;
  }

  function stopStream() {
    if (state.streamTimer) clearInterval(state.streamTimer);
    state.streamTimer = null;
    state.streamLoopBusy = false;
    state.streamFrameCount = 0;
    state.streamIntervalMs = 0;
    state.streamLastWarnAt = 0;
    state.streamLastInferLogAt = 0;
    state.streamPrevDetections = [];
    state.streamLastTemporalLogAt = 0;
    state.inferInFlight = false;
    setDetectBadge("ready");
    refs.modeBadge.textContent = t("mode_idle");
    refs.btnStart.disabled = false;
    refreshCompareRuntimeState();
  }

  function clearMedia() {
    stopStream();
    stopWebcam();
    revokeObjectUrl();
    hideVideoCompatPopup();
    refs.previewImage.src = "";
    refs.previewImage.style.display = "none";
    refs.previewVideo.pause();
    refs.previewVideo.removeAttribute("src");
    refs.previewVideo.style.display = "none";
    state.media = { type: "", file: null };
    state.compareRunError = "";
    state.smartSuggest = null;
    state.unstableWarned = false;
    refs.emptyState.style.display = "grid";
    clearOverlay();
    syncStepFlow();
    refreshCompareRuntimeState();
  }

  function fileExt(name) {
    const n = String(name || "");
    const i = n.lastIndexOf(".");
    if (i < 0) return "";
    return n.slice(i).toLowerCase();
  }

  function isVideoFile(file) {
    if (!file) return false;
    const mime = String(file.type || "").toLowerCase();
    if (mime.startsWith("video/")) return true;
    const ext = fileExt(file.name);
    return [".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"].includes(ext);
  }

  function isAviFile(file) {
    if (!file) return false;
    const ext = fileExt(file.name);
    const mime = String(file.type || "").toLowerCase();
    return ext === ".avi" || mime.includes("x-msvideo") || mime.includes("video/avi") || mime.includes("msvideo");
  }

  function isImageFile(file) {
    if (!file) return false;
    const mime = String(file.type || "").toLowerCase();
    if (mime.startsWith("image/")) return true;
    const ext = fileExt(file.name);
    return [".jpg", ".jpeg", ".png", ".bmp", ".webp"].includes(ext);
  }

  function loadImage(file) {
    clearMedia();
    setSourceMode("image");
    state.media = { type: "image", file };
    state.objectUrl = URL.createObjectURL(file);
    refs.previewImage.src = state.objectUrl;
    refs.previewImage.style.display = "block";
    refs.emptyState.style.display = "none";
    addLog("info", `Image loaded: ${file.name}`);
    updateSmartSuggestionFromBlob(file, "image");
  }

  function loadVideo(file) {
    if (!isVideoFile(file)) {
      addLog("warn", "请选择有效的视频文件。");
      return;
    }
    clearMedia();
    setSourceMode("video");
    applyVideoSafeDefaults(false);
    state.media = { type: "video", file };
    state.objectUrl = URL.createObjectURL(file);
    refs.previewVideo.srcObject = null;
    refs.previewVideo.src = state.objectUrl;
    refs.previewVideo.style.display = "block";
    refs.previewVideo.muted = true;
    refs.previewVideo.loop = true;
    refs.previewVideo.controls = true;
    refs.previewVideo.load();
    refs.previewVideo.play().catch(() => {});
    refs.emptyState.style.display = "none";
    addLog("info", `Video loaded: ${file.name} (${file.type || fileExt(file.name) || "unknown"})`);
    addLog(
      "info",
      state.lang === "zh"
        ? `当前视频检测使用 ${state.selectedModel}，并已关闭自动双重检测。`
        : `Using ${state.selectedModel} for video with auto dual-check disabled.`
    );
    if (isAviFile(file)) {
      showVideoCompatPopup(file, "video_popup_desc_avi");
      addLog("warn", t("video_avi_hint"));
      addLog("info", t("video_avi_ffmpeg"));
    }
    waitForVideoReady(4000)
      .then(() => videoFrameBlob(refs.previewVideo))
      .then((b) => updateSmartSuggestionFromBlob(b, "video"))
      .catch(() => {});
  }

  function waitForVideoReady(timeoutMs = 8000) {
    return new Promise((resolve, reject) => {
      const video = refs.previewVideo;
      if (video.readyState >= 2 && video.videoWidth > 0 && video.videoHeight > 0) {
        resolve();
        return;
      }

      let done = false;
      const cleanup = () => {
        video.removeEventListener("loadeddata", onReady);
        video.removeEventListener("canplay", onReady);
        video.removeEventListener("error", onError);
        clearTimeout(timer);
      };
      const finish = (fn) => {
        if (done) return;
        done = true;
        cleanup();
        fn();
      };
      const onReady = () => {
        if (video.readyState >= 2 && video.videoWidth > 0 && video.videoHeight > 0) {
          finish(resolve);
        }
      };
      const onError = () => {
        const aviLike = isAviFile(state.media?.file);
        if (aviLike) showVideoCompatPopup(state.media?.file, "video_popup_desc_decode_fail");
        finish(() =>
          reject(
            new Error(t(aviLike ? "video_decode_fail_avi" : "video_decode_fail"))
          )
        );
      };
      const timer = setTimeout(() => {
        const aviLike = isAviFile(state.media?.file);
        if (aviLike) showVideoCompatPopup(state.media?.file, "video_popup_desc_timeout");
        finish(() => reject(new Error(t(aviLike ? "video_load_timeout_avi" : "video_load_timeout"))));
      }, timeoutMs);

      video.addEventListener("loadeddata", onReady);
      video.addEventListener("canplay", onReady);
      video.addEventListener("error", onError);
    });
  }

  async function openWebcam() {
    clearMedia();
    setSourceMode("webcam");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      state.webcamStream = stream;
      state.media = { type: "webcam", file: null };
      refs.previewVideo.srcObject = stream;
      refs.previewVideo.style.display = "block";
      await refs.previewVideo.play();
      refs.emptyState.style.display = "none";
      addLog("success", "Webcam opened.");
      videoFrameBlob(refs.previewVideo)
        .then((b) => updateSmartSuggestionFromBlob(b, "webcam"))
        .catch(() => {});
    } catch (err) {
      addLog("error", `${t("infer_fail", err.message)}`);
      clearMedia();
    }
  }

  function videoFrameBlob(video, options = {}) {
    return new Promise((resolve, reject) => {
      if (!(video.videoWidth > 0 && video.videoHeight > 0)) return reject(new Error("Video frame not ready"));
      const mimeType = String(options.mimeType || "image/jpeg");
      const qualityRaw = options.quality;
      const quality = Number.isFinite(qualityRaw)
        ? Math.max(0, Math.min(1, Number(qualityRaw)))
        : (mimeType === "image/jpeg" ? 0.96 : undefined);
      refs.frameCanvas.width = video.videoWidth;
      refs.frameCanvas.height = video.videoHeight;
      refs.frameCanvas.getContext("2d").drawImage(video, 0, 0, video.videoWidth, video.videoHeight);
      refs.frameCanvas.toBlob(
        (b) => (b ? resolve(b) : reject(new Error("toBlob failed"))),
        mimeType,
        quality
      );
    });
  }

  function resolveWeightsOverride() {
    if (refs.weightPolicySelect.value === "latest") return state.backend.latestBest || "";
    if (refs.weightPolicySelect.value === "custom") return refs.customWeightsInput.value.trim();
    return "";
  }

  async function inferApi(blob, filename, modelName) {
    const form = new FormData();
    form.append("image", blob, filename || "frame.jpg");
    form.append("model", modelName || refs.modelSelect.value || state.selectedModel || DEFAULT_DISPLAY_MODEL);
    form.append("conf", refs.confSlider.value);
    form.append("iou", refs.iouSlider.value);
    form.append("max_det", refs.maxDetInput.value || "100");
    form.append("imgsz", refs.imgszInput.value || "640");
    form.append("tile_size", refs.tileSizeInput.value || "0");
    form.append("tile_overlap", refs.tileOverlapInput.value || "0.25");
    form.append("min_area", String(Math.max(0, toNumber(refs.minAreaInput.value, 0))));
    form.append("source_mode", state.sourceMode || "image");
    form.append("detect_mode", state.detectMode || "robust");
    form.append("anti_fp", state.detectMode === "fast" ? "0" : "1");
    const w = resolveWeightsOverride();
    if (w) form.append("weights_override", w);

    const resp = await fetch("/api/infer", { method: "POST", body: form });
    const payload = await resp.json();
    if (!resp.ok || !payload.ok) throw new Error(payload.error || `HTTP ${resp.status}`);
    return payload;
  }

  async function captureCurrentInputBlob() {
    if (state.sourceMode === "image") {
      if (state.media.type === "image" && state.media.file) {
        return { blob: state.media.file, filename: state.media.file.name || "image.jpg" };
      }
      throw new Error(t("benchmark_need_input"));
    }
    if (state.sourceMode === "video") {
      if (state.media.type !== "video") throw new Error(t("benchmark_need_input"));
      await waitForVideoReady(8000);
      if (refs.previewVideo.paused) await refs.previewVideo.play();
      const blob = await videoFrameBlob(refs.previewVideo);
      return { blob, filename: "video_frame.jpg" };
    }
    if (state.sourceMode === "webcam") {
      if (state.media.type !== "webcam") await openWebcam();
      if (state.media.type !== "webcam") throw new Error(t("benchmark_need_input"));
      const blob = await videoFrameBlob(refs.previewVideo);
      return { blob, filename: "webcam_frame.jpg" };
    }
    throw new Error(t("benchmark_need_input"));
  }

  function runtimeScore(count, avgConf, latencyMs) {
    if (!(count > 0) || !Number.isFinite(avgConf)) return 0;
    const nCount = Math.min(1, count / 8);
    const nLatency = Math.max(0, Math.min(1, 1 - (latencyMs || 0) / 1600));
    return avgConf * 0.72 + nCount * 0.18 + nLatency * 0.1;
  }

  async function triggerAutoDualCheck() {
    if (!state.autoDualPending) return;
    if (state.autoDualRunning || state.benchmarkBusy || state.inferInFlight || state.streamTimer) return;
    if (Date.now() < toNumber(state.autoDualCooldownUntil, 0)) return;

    state.autoDualPending = false;
    state.autoDualRunning = true;
    state.autoDualCooldownUntil = Date.now() + 45000;

    try {
      await runAllModelsBenchmark({ fromAuto: true });
    } catch (err) {
      state.compareRunError = err.message || "auto dual-check failed";
      refreshCompareRuntimeState();
      addLog("error", err.message || "auto dual-check failed");
    } finally {
      state.autoDualRunning = false;
      refreshCompareRuntimeState();
    }
  }

  async function runInfer(blob, filename, modelNameOverride = "") {
    if (!state.backend.inferAvailable) return addLog("warn", t("infer_disabled"));
    if (state.benchmarkBusy) return addLog("warn", t("benchmark_busy"));
    if (state.inferInFlight) return;

    state.inferInFlight = true;
    state.compareRunError = "";
    refs.btnStart.disabled = true;
    setDetectBadge("working");
    refs.modeBadge.textContent = t("mode_running");
    refreshCompareRuntimeState();

    try {
      const inStream = Boolean(state.streamTimer);
      const payload = await inferApi(
        blob,
        filename,
        modelNameOverride || refs.modelSelect.value || state.selectedModel || DEFAULT_DISPLAY_MODEL
      );
      const rawServer = Array.isArray(payload.detections) ? payload.detections : [];
      const raw = applyTemporalStability(rawServer);
      const dets = applyClassFilter(raw);
      const ow = toNumber(payload.orig_w, 0);
      const oh = toNumber(payload.orig_h, 0);
      const latency = toNumber(payload.latency_ms, 0);
      state.lastResult = { payload, rawDetections: raw, rawDetectionsServer: rawServer, detections: dets, origW: ow, origH: oh };

      renderOverlay(dets, ow, oh);
      renderResultStats(dets, latency);
      const now = Date.now();
      const shouldLogInfer = !inStream || (now - toNumber(state.streamLastInferLogAt, 0) >= 2200);
      if (shouldLogInfer) {
        addLog("success", t("infer_ok", dets.length, latency));
        if (!dets.length) addLog("warn", t("infer_zero_tip"));
        const pf = payload?.post_filter || {};
        const removed = Math.max(0, toNumber(pf.removed, 0));
        if (removed > 0) {
          const info = `anti-fp filter: removed=${removed}, conf_floor=${toNumber(pf.conf_floor, 0).toFixed(2)}, min_area=${Math.max(0, toNumber(pf.min_area_used, 0))}`;
          addLog("info", info);
        }
        state.streamLastInferLogAt = now;
      }
      if (!inStream && payload.weights_used) addLog("info", `weights_used: ${payload.weights_used}`);
      if (!inStream && payload.used_fallback) addLog("warn", "Using fallback weights.");

      if (!state.smartSuggest) {
        state.smartSuggest = {
          source: "upload",
          recommendedModel: refs.modelSelect.value || state.selectedModel || "--",
          conf: toNumber(refs.confSlider.value, 0.25),
          iou: toNumber(refs.iouSlider.value, 0.45),
          imgsz: toNumber(refs.imgszInput.value, 640),
          maxDet: toNumber(refs.maxDetInput.value, 100),
          tags: [],
          unstable: false,
        };
      }
      const unstable = evaluateUnstable(raw, latency);
      if (state.smartSuggest) {
        state.smartSuggest.unstable = unstable;
      }
      if (unstable && !state.unstableWarned && !state.streamTimer) {
        addLog("warn", t("smart_unstable_tip"));
        state.unstableWarned = true;
      }
      if (
        unstable &&
        state.detectMode === "robust" &&
        state.autoDualCheck &&
        !state.streamTimer &&
        !state.autoDualRunning &&
        Date.now() >= toNumber(state.autoDualCooldownUntil, 0)
      ) {
        state.autoDualPending = true;
        addLog("info", t("smart_auto_trigger"));
      }
      if (!unstable) {
        state.unstableWarned = false;
        state.autoDualPending = false;
      }
      state.compareRunError = "";
      syncStepFlow();
    } catch (err) {
      state.compareRunError = err.message || "inference failed";
      addLog("error", t("infer_fail", err.message));
      setDetectBadge("stopped");
      refs.modeBadge.textContent = t("mode_stopped");
    } finally {
      state.inferInFlight = false;
      if (!state.streamTimer) {
        setDetectBadge("ready");
        refs.modeBadge.textContent = t("mode_idle");
      }
      refs.btnStart.disabled = Boolean(state.streamTimer) || state.benchmarkBusy;
      refreshCompareRuntimeState();
      if (state.autoDualPending) {
        triggerAutoDualCheck().catch(() => {});
      }
    }
  }

  async function runAllModelsBenchmark(options = {}) {
    const fromAuto = Boolean(options && options.fromAuto);
    const fromForced = Boolean(options && options.fromForced);
    const showCompareTab = Boolean(options && options.showCompareTab);
    if (showCompareTab && !fromAuto) {
      setActiveTab("compare");
    }
    setBenchmarkStatus(t("benchmark_preparing"), "running");
    setDualCheckStatus(t("benchmark_preparing"), "running");

    if (!state.backend.inferAvailable) {
      const msg = t("infer_disabled");
      state.compareRunError = msg;
      refreshCompareRuntimeState();
      addLog("warn", msg);
      return;
    }

    // If stream detection is running, pause it first so benchmark can take over.
    if (state.streamTimer) {
      stopStream();
      addLog("info", state.lang === "zh" ? "已暂停流式检测，开始全模型实测。" : "Streaming paused. Starting all-model benchmark.");
    }

    // Wait briefly for an in-flight infer request to finish.
    if (state.inferInFlight) {
      for (let i = 0; i < 30 && state.inferInFlight; i += 1) {
        await new Promise((resolve) => setTimeout(resolve, 100));
      }
    }

    if (state.inferInFlight || state.benchmarkBusy) {
      const msg = t("benchmark_busy");
      state.compareRunError = msg;
      refreshCompareRuntimeState();
      addLog("warn", msg);
      return;
    }
    const models = state.backend.models.filter((m) => m.exists);
    if (!models.length) {
      const msg = t("backend_refresh_fail");
      state.compareRunError = msg;
      refreshCompareRuntimeState();
      addLog("warn", msg);
      return;
    }

    let sample = null;
    try {
      sample = await captureCurrentInputBlob();
    } catch (err) {
      const msg = err.message || t("benchmark_need_input");
      state.compareRunError = msg;
      refreshCompareRuntimeState();
      addLog("warn", msg);
      return;
    }

    state.benchmarkBusy = true;
    state.compareRunError = "";
    state.benchmarkProgress = { i: 0, total: models.length, model: "--" };
    if (refs.btnCompareBenchmark) {
      refs.btnCompareBenchmark.disabled = true;
      refs.btnCompareBenchmark.classList.add("running");
    }
    refs.btnStart.disabled = true;
    refreshCompareRuntimeState();
    addLog("info", fromForced ? t("detect_mode_full_start") : fromAuto ? t("smart_auto_started") : t("dualcheck_start"));

    let best = null;
    try {
      const runtime = {};
      for (let i = 0; i < models.length; i += 1) {
        const m = models[i];
        state.benchmarkProgress = { i: i + 1, total: models.length, model: m.name };
        refreshCompareRuntimeState();
        try {
          const payload = await inferApi(sample.blob, sample.filename, m.name);
          const raw = Array.isArray(payload.detections) ? payload.detections : [];
          const count = raw.length;
          const avgConf = count ? raw.reduce((s, d) => s + toNumber(d.conf, 0), 0) / count : 0;
          const latency = toNumber(payload.latency_ms, NaN);
          const score = runtimeScore(count, avgConf, latency);
          runtime[m.name] = { count, avgConf, latency, score, error: "" };
        } catch (err) {
          runtime[m.name] = { count: NaN, avgConf: NaN, latency: NaN, score: NaN, error: err.message || "unknown" };
          addLog("warn", t("benchmark_one_fail", m.name, err.message || "unknown"));
        }
        state.runtimeBench = { ...runtime };
        updateCompareRows();
        refreshCompareRuntimeState();
      }

      state.runtimeBench = { ...runtime };
      updateCompareRows();
      refreshCompareRuntimeState();
      addLog("success", t("exp_done", models.length));

      best = selectRuntimeBestRow(state.compareRows);
      if (!(best && toNumber(best.rtCount, 0) > 0)) {
        best = state.compareRows
          .filter((r) => Number.isFinite(r.map95))
          .sort((a, b) => toNumber(b.map95, -1) - toNumber(a.map95, -1))[0] || null;
      }
    } finally {
      state.benchmarkBusy = false;
      state.benchmarkProgress = { i: 0, total: 0, model: "--" };
      if (refs.btnCompareBenchmark) {
        refs.btnCompareBenchmark.disabled = false;
        refs.btnCompareBenchmark.classList.remove("running");
      }
      refs.btnStart.disabled = Boolean(state.streamTimer);
      refreshCompareRuntimeState();
    }

    if (!best) return;
    const recoParams = recommendParamsFromRuntime(best);
    applyParamPack(recoParams, false);
    state.smartSuggest = {
      ...recoParams,
      source: "benchmark",
      recommendedModel: best.model,
      unstable: false,
    };
    state.selectedModel = best.model;
    if (refs.modelSelect) refs.modelSelect.value = best.model;
    if (refs.headerModel) refs.headerModel.textContent = best.model;
    refreshModelHint();
    showModelScenario();
    setBenchmarkStatus(`${t("exp_done", models.length)} | ${t("exp_choose", best.model)}`, "done");
    renderCompareRunSignal();
    renderSmartSuggestion();
    addLog("success", t("exp_choose", best.model));
    addLog("success", t("dualcheck_done"));
    await runInfer(sample.blob, sample.filename, best.model);
  }

  async function startDetect() {
    if (state.benchmarkBusy) return addLog("warn", t("benchmark_busy"));
    if (state.detectMode === "full") {
      return runAllModelsBenchmark({ fromForced: true, showCompareTab: false });
    }
    if (state.sourceMode === "image") {
      if (!(state.media.type === "image" && state.media.file)) return addLog("warn", "请先上传图片");
      return runInfer(state.media.file, state.media.file.name || "image.jpg");
    }
    if (state.sourceMode === "webcam" && state.media.type !== "webcam") {
      await openWebcam();
      if (state.media.type !== "webcam") return;
    }
    if (state.sourceMode === "video" && state.media.type !== "video") return addLog("warn", "请先上传视频");
    if (state.sourceMode === "video") {
      try {
        await waitForVideoReady(8000);
        if (refs.previewVideo.paused) {
          await refs.previewVideo.play();
        }
      } catch (err) {
        addLog("error", err.message);
        return;
      }
    }

    stopStream();
    const interval = Math.max(200, Math.min(5000, toNumber(refs.frameIntervalInput.value, 900)));
    state.streamFrameCount = 0;
    state.streamIntervalMs = interval;
    state.streamLoopBusy = false;
    state.streamLastWarnAt = 0;
    state.streamTimer = setInterval(async () => {
      if (state.streamLoopBusy || state.benchmarkBusy || state.inferInFlight) return;
      if (refs.previewVideo.readyState < 2) return;
      state.streamLoopBusy = true;
      try {
        const blob = await videoFrameBlob(refs.previewVideo, { mimeType: "image/jpeg", quality: 0.96 });
        state.streamFrameCount += 1;
        refreshCompareRuntimeState();
        await runInfer(blob, `${state.sourceMode}_frame.jpg`);
      } catch (err) {
        const now = Date.now();
        if (now - toNumber(state.streamLastWarnAt, 0) >= 2400) {
          addLog("warn", t("stream_frame_retry", err?.message || "frame not ready"));
          state.streamLastWarnAt = now;
        }
      } finally {
        state.streamLoopBusy = false;
        refreshCompareRuntimeState();
      }
    }, interval);

    refs.btnStart.disabled = true;
    setDetectBadge("working");
    refs.modeBadge.textContent = t("mode_running");
    addLog("info", t("stream_started"));
  }

  function stopDetect() {
    if (!state.streamTimer) return;
    stopStream();
    addLog("info", t("stream_stopped"));
  }

  function rerenderFromLast() {
    if (!state.lastResult) return;
    const dets = applyClassFilter(state.lastResult.rawDetections || []);
    state.lastResult.detections = dets;
    renderOverlay(dets, state.lastResult.origW, state.lastResult.origH);
    renderResultStats(dets, toNumber(state.lastResult.payload?.latency_ms, 0));
  }

  function saveCurrentResult() {
    if (!state.lastResult) return addLog("warn", "当前无结果可保存");
    const actualModel = String(state.lastResult?.payload?.model_name || refs.modelSelect.value || state.selectedModel || DEFAULT_DISPLAY_MODEL);
    const data = {
      created_at: new Date().toISOString(),
      model: actualModel,
      source_mode: state.sourceMode,
      controls: {
        conf: toNumber(refs.confSlider.value), iou: toNumber(refs.iouSlider.value), imgsz: toNumber(refs.imgszInput.value), max_det: toNumber(refs.maxDetInput.value),
        tile_size: toNumber(refs.tileSizeInput.value), tile_overlap: toNumber(refs.tileOverlapInput.value), class_filter: refs.classFilterSelect.value,
      },
      backend_payload: state.lastResult.payload,
      detections_after_filter: state.lastResult.detections,
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `detect_result_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
    addLog("success", "结果已导出");
  }

  function applyPreset(name) {
    const p = PRESET[name];
    if (!p) return;
    refs.confSlider.value = String(p.conf);
    refs.iouSlider.value = String(p.iou);
    refs.imgszInput.value = String(p.imgsz);
    refs.maxDetInput.value = String(p.max_det);
    refs.tileSizeInput.value = String(p.tile);
    refs.tileOverlapInput.value = String(p.overlap);
    refs.frameIntervalInput.value = String(p.frame);
    refs.confValue.textContent = Number(refs.confSlider.value).toFixed(2);
    refs.iouValue.textContent = Number(refs.iouSlider.value).toFixed(2);
    refs.presetBtns.forEach((b) => b.classList.toggle("active", b.dataset.preset === name));
    addLog("info", t("preset_applied", name));
  }

  function bindEvents() {
    refs.navTabs.forEach((b) => b.addEventListener("click", () => setActiveTab(b.dataset.tab)));

    refs.langBtn.addEventListener("click", () => {
      state.lang = state.lang === "zh" ? "en" : "zh";
      applyStaticI18n();
      renderLogs();
      rerenderFromLast();
      showModelScenario();
      updateCompareRows();
      if (refs.tabPanels.find((p) => p.dataset.tabPanel === "compare")?.classList.contains("active")) animateCompareChart();
    });

    refs.btnInputImage.addEventListener("click", () => setSourceMode("image"));
    refs.btnInputVideo.addEventListener("click", () => setSourceMode("video"));
    refs.btnInputWebcam.addEventListener("click", () => openWebcam().catch(() => {}));

    refs.btnUpload.addEventListener("click", () => (state.sourceMode === "video" ? refs.videoInput.click() : refs.imageInput.click()));
    refs.imageInput.addEventListener("change", () => {
      const f = refs.imageInput.files && refs.imageInput.files[0];
      if (f) loadImage(f);
      refs.imageInput.value = "";
    });
    refs.videoInput.addEventListener("change", () => {
      const f = refs.videoInput.files && refs.videoInput.files[0];
      if (f) loadVideo(f);
      refs.videoInput.value = "";
    });

    refs.previewStage.addEventListener("dragover", (e) => e.preventDefault());
    refs.previewStage.addEventListener("drop", (e) => {
      e.preventDefault();
      const f = e.dataTransfer.files && e.dataTransfer.files[0];
      if (!f) return;
      if (isImageFile(f)) loadImage(f);
      else if (isVideoFile(f)) loadVideo(f);
      else addLog("warn", `不支持的文件类型: ${f.name}`);
    });

    refs.btnStart.addEventListener("click", () => startDetect().catch((err) => addLog("error", err.message)));
    refs.btnStop.addEventListener("click", stopDetect);
    refs.btnClear.addEventListener("click", () => {
      clearMedia();
      refs.resultVerdictTag.className = "verdict-tag neutral";
      refs.resultVerdictTag.textContent = t("verdict_wait");
      refs.resultVerdictText.textContent = t("verdict_desc_wait");
      refs.resultCount.textContent = "0";
      refs.resultAvgConf.textContent = "0.00";
      refs.resultLatency.textContent = "--";
      refs.classCountList.innerHTML = `<li>${t("class_empty")}</li>`;
      refs.resultTableBody.innerHTML = "";
      state.lastResult = null;
      addLog("info", "Workspace cleared");
      syncStepFlow();
    });
    refs.btnSave.addEventListener("click", saveCurrentResult);

    refs.btnReloadBackend.addEventListener("click", () => fetchHealth(false));
    if (refs.detectModeBtns.length) {
      refs.detectModeBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          const nextMode = btn.dataset.mode || "robust";
          applyDetectMode(nextMode, true);
          if (nextMode === "full") {
            runAllModelsBenchmark({ fromForced: true, showCompareTab: false }).catch((err) => {
              state.benchmarkBusy = false;
              state.benchmarkProgress = { i: 0, total: 0, model: "--" };
              state.compareRunError = err.message || "benchmark failed";
              refreshCompareRuntimeState();
              addLog("error", err.message || "benchmark failed");
            });
          }
        });
      });
    }
    if (refs.autoDualCheck) {
      refs.autoDualCheck.addEventListener("change", () => {
        if (state.detectMode !== "robust") return;
        state.autoDualCheck = Boolean(refs.autoDualCheck.checked);
        if (!state.autoDualCheck) state.autoDualPending = false;
        addLog("info", t(state.autoDualCheck ? "smart_auto_on" : "smart_auto_off"));
      });
    }
    if (refs.btnApplySuggest) {
      refs.btnApplySuggest.addEventListener("click", () => {
        if (!state.smartSuggest) return;
        applyParamPack(state.smartSuggest, false);
        addLog("info", t("smart_apply"));
      });
    }
    if (refs.btnDualCheck) {
      refs.btnDualCheck.addEventListener("click", () => {
        runAllModelsBenchmark().catch((err) => {
          state.benchmarkBusy = false;
          state.benchmarkProgress = { i: 0, total: 0, model: "--" };
          state.compareRunError = err.message || "benchmark failed";
          refreshCompareRuntimeState();
          addLog("error", err.message || "benchmark failed");
        });
      });
    }
    if (refs.compareTopN) {
      refs.compareTopN.addEventListener("change", () => {
        const v = Math.max(1, Math.min(64, toNumber(refs.compareTopN.value, 8)));
        state.chartTopN = v;
        refreshCompareTopHint();
        if (refs.tabPanels.find((p) => p.dataset.tabPanel === "compare")?.classList.contains("active")) {
          animateCompareChart();
        } else {
          drawCompareChart(1);
        }
      });
    }
    if (refs.btnCompareBenchmark) {
      refs.btnCompareBenchmark.addEventListener("click", () => {
        runAllModelsBenchmark({ showCompareTab: true }).catch((err) => {
          state.benchmarkBusy = false;
          state.benchmarkProgress = { i: 0, total: 0, model: "--" };
          state.compareRunError = err.message || "benchmark failed";
          if (refs.btnCompareBenchmark) {
            refs.btnCompareBenchmark.disabled = false;
            refs.btnCompareBenchmark.classList.remove("running");
          }
          refs.btnStart.disabled = Boolean(state.streamTimer);
          setBenchmarkStatus(err.message || "benchmark failed", "bad");
          refreshCompareRuntimeState();
          addLog("error", err.message || "benchmark failed");
        });
      });
    }
    refs.modelSelect.addEventListener("change", () => {
      state.selectedModel = refs.modelSelect.value;
      refs.headerModel.textContent = state.selectedModel || "--";
      refreshModelHint();
      showModelScenario();
      syncStepFlow();
    });
    refs.modelSelect.addEventListener("mouseenter", showModelScenario);
    refs.modelSelect.addEventListener("mousemove", showModelScenario);
    refs.modelSelect.addEventListener("mouseleave", () => (refs.modelScenarioBubble.hidden = true));

    refs.weightPolicySelect.addEventListener("change", refreshWeightHint);
    refs.customWeightsInput.addEventListener("input", refreshWeightHint);

    refs.confSlider.addEventListener("input", () => (refs.confValue.textContent = Number(refs.confSlider.value).toFixed(2)));
    refs.iouSlider.addEventListener("input", () => (refs.iouValue.textContent = Number(refs.iouSlider.value).toFixed(2)));
    refs.presetBtns.forEach((b) => b.addEventListener("click", () => applyPreset(b.dataset.preset || "balanced")));

    refs.classFilterSelect.addEventListener("change", rerenderFromLast);
    refs.minAreaInput.addEventListener("input", rerenderFromLast);

    refs.btnLogToggle.addEventListener("click", () => {
      state.runtimeCollapsed = !state.runtimeCollapsed;
      refs.runtimeLogPanel.classList.toggle("collapsed", state.runtimeCollapsed);
      refs.btnLogToggle.textContent = state.runtimeCollapsed ? t("expand") : t("collapse");
    });

    refs.btnLogDownload.addEventListener("click", () => {
      const txt = state.logs.map((x) => `[${x.time}] [${x.level.toUpperCase()}] ${x.message}`).join("\n");
      const url = URL.createObjectURL(new Blob([txt], { type: "text/plain;charset=utf-8" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "runtime_log.txt";
      a.click();
      URL.revokeObjectURL(url);
    });

    refs.btnLogClear.addEventListener("click", () => {
      state.logs = [];
      renderLogs();
      renderSystemStats();
    });

    if (refs.btnVideoCompatClose) {
      refs.btnVideoCompatClose.addEventListener("click", hideVideoCompatPopup);
    }
    if (refs.btnVideoCompatCopy) {
      refs.btnVideoCompatCopy.addEventListener("click", () => {
        copyVideoCompatCommand().catch(() => {});
      });
    }
    if (refs.btnVideoCompatTranscode) {
      refs.btnVideoCompatTranscode.addEventListener("click", () => {
        runAutoVideoTranscode().catch(() => {});
      });
    }

    refs.filterBtns.forEach((b) => b.addEventListener("click", () => {
      state.logFilter = b.dataset.logFilter || "all";
      refs.filterBtns.forEach((x) => x.classList.toggle("active", x === b));
      renderLogs();
    }));

    window.addEventListener("resize", () => {
      if (refs.tabPanels.find((p) => p.dataset.tabPanel === "compare")?.classList.contains("active")) drawCompareChart(1);
      rerenderFromLast();
    });

    window.addEventListener("beforeunload", () => {
      setCompareAutoRefresh(false);
      if (state.compareAnimFrame) cancelAnimationFrame(state.compareAnimFrame);
      state.compareAnimFrame = null;
    });
  }

  async function init() {
    setSourceMode("image");
    refs.confValue.textContent = Number(refs.confSlider.value).toFixed(2);
    refs.iouValue.textContent = Number(refs.iouSlider.value).toFixed(2);
    refs.runtimeLogPanel.classList.toggle("collapsed", state.runtimeCollapsed);
    refs.resultVerdictTag.className = "verdict-tag neutral";
    refs.resultVerdictTag.textContent = t("verdict_wait");
    refs.resultVerdictText.textContent = t("verdict_desc_wait");
    refs.classCountList.innerHTML = `<li>${t("class_empty")}</li>`;
    applyDetectMode(state.detectMode || "robust", false);
    applyStaticI18n();
    setActiveTab("workbench");
    setBenchmarkStatus(t("exp_idle"), "idle");
    setDualCheckStatus(t("dualcheck_idle"), "idle");
    bindEvents();
    renderLogs();
    renderSystemStats();
    addLog("info", "UI initialized.");
    await fetchHealth(true);
    addLog("success", "System ready.");
    syncStepFlow();
  }

  init().catch((err) => addLog("error", `Init failed: ${err.message}`));
})();
