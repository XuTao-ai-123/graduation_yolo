const navButtons = document.querySelectorAll(".nav-link, [data-target].primary-button, [data-target].secondary-button, [data-target].ghost-button");
const panels = document.querySelectorAll(".panel");

const modelData = {
  base: {
    label: "YOLOv8n Base",
    latency: "28 ms",
    instances: "3",
    topClass: "boat",
    theme: "base-theme",
    detections: [
      { cls: "ship", score: "0.94", detail: "左上主航道", badge: "ship-badge" },
      { cls: "boat", score: "0.96", detail: "右上小型船只", badge: "boat-badge" },
      { cls: "dock", score: "0.90", detail: "右下岸边设施", badge: "dock-badge" },
    ],
    boxes: [
      { label: "ship 0.94", classes: "box ship top-left" },
      { label: "boat 0.96", classes: "box boat upper-right" },
      { label: "dock 0.90", classes: "box dock lower-right" },
    ],
  },
  eca: {
    label: "YOLOv8n + ECA",
    latency: "31 ms",
    instances: "4",
    topClass: "ship",
    theme: "eca-theme",
    detections: [
      { cls: "ship", score: "0.92", detail: "主航道中型船舶", badge: "ship-badge" },
      { cls: "boat", score: "0.95", detail: "右上小型船只", badge: "boat-badge" },
      { cls: "dock", score: "0.89", detail: "右侧码头结构", badge: "dock-badge" },
      { cls: "person", score: "0.87", detail: "码头边缘人员", badge: "ship-badge" },
    ],
    boxes: [
      { label: "ship 0.92", classes: "box ship top-left" },
      { label: "boat 0.95", classes: "box boat upper-right" },
      { label: "dock 0.89", classes: "box dock lower-right" },
      { label: "person 0.87", classes: "box ship", style: "top:54%; left:46%; min-width:110px;" },
    ],
  },
};

const modelGrid = document.getElementById("model-grid");
const activeModelLabel = document.getElementById("active-model-label");
const latencyValue = document.getElementById("latency-value");
const instanceValue = document.getElementById("instance-value");
const topClassValue = document.getElementById("top-class-value");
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
const runButton = document.getElementById("run-detect");

let currentModel = "base";

function showPanel(target) {
  panels.forEach((panel) => {
    panel.classList.toggle("is-visible", panel.id === target);
  });
  document.querySelectorAll(".nav-link").forEach((button) => {
    button.classList.toggle("is-active", button.dataset.target === target);
  });
}

function renderModel(modelKey) {
  const data = modelData[modelKey];
  if (!data) {
    return;
  }

  currentModel = modelKey;
  document.querySelectorAll(".model-chip").forEach((chip) => {
    chip.classList.toggle("is-selected", chip.dataset.model === modelKey);
  });

  activeModelLabel.textContent = `当前模型：${data.label}`;
  latencyValue.textContent = data.latency;
  instanceValue.textContent = data.instances;
  topClassValue.textContent = data.topClass;

  resultStage.innerHTML = `<div class="scene-overlay ${data.theme}"></div>`;
  data.boxes.forEach((box) => {
    const node = document.createElement("div");
    node.className = box.classes;
    node.textContent = box.label;
    if (box.style) {
      node.style.cssText = box.style;
    }
    resultStage.appendChild(node);
  });

  detectionList.innerHTML = "";
  data.detections.forEach((item) => {
    const row = document.createElement("div");
    row.className = "detection-item";
    row.innerHTML = `
      <span class="badge ${item.badge}">${item.cls}</span>
      <strong>${item.score}</strong>
      <span>${item.detail}</span>
    `;
    detectionList.appendChild(row);
  });
}

function startMockDetection() {
  runButton.disabled = true;
  runButton.textContent = "检测中...";
  runStatus.textContent = "模型推理中";
  statusPill.classList.add("is-running");

  window.setTimeout(() => {
    renderModel(currentModel);
    runStatus.textContent = `检测完成 · ${modelData[currentModel].label}`;
    runButton.disabled = false;
    runButton.textContent = "重新检测";
  }, 1100);
}

navButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const { target } = button.dataset;
    if (target) {
      showPanel(target);
    }
  });
});

modelGrid?.addEventListener("click", (event) => {
  const chip = event.target.closest(".model-chip");
  if (!chip || chip.classList.contains("is-disabled")) {
    return;
  }
  renderModel(chip.dataset.model);
});

fileInput?.addEventListener("change", () => {
  const file = fileInput.files?.[0];
  fileLabel.textContent = file ? file.name : "上传图片或视频";
});

confSlider?.addEventListener("input", () => {
  confValue.textContent = Number(confSlider.value).toFixed(2);
});

iouSlider?.addEventListener("input", () => {
  iouValue.textContent = Number(iouSlider.value).toFixed(2);
});

runButton?.addEventListener("click", startMockDetection);

renderModel(currentModel);
showPanel("home");
