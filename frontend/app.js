// When served directly by FastAPI (port 8000), use relative API paths.
// When opened as a static file or via Live Server, point to the FastAPI server.
const API_BASE =
  window.location.protocol.startsWith("http") && window.location.port === "8000"
    ? ""
    : "http://localhost:8000";

const form = document.getElementById("id-form");
const dropzone = document.getElementById("dropzone");
const photoInput = document.getElementById("photo-input");
const dropzonePlaceholder = document.getElementById("dropzone-placeholder");
const filePreview = document.getElementById("file-preview");
const thumbImg = document.getElementById("thumb-img");
const fileNameEl = document.getElementById("file-name");
const fileSizeEl = document.getElementById("file-size");
const removePhotoBtn = document.getElementById("remove-photo-btn");

const nameInput = document.getElementById("employee-name");
const roleInput = document.getElementById("employee-role");
const idInput = document.getElementById("employee-id");
const generateIdBtn = document.getElementById("generate-id-btn");
const resetBtn = document.getElementById("reset-btn");
const submitBtn = document.getElementById("submit-btn");
const errorBox = document.getElementById("error-box");

const statusBadge = document.getElementById("server-status");
const statusLabel = document.getElementById("status-label");

const templateImg = document.getElementById("template-img");
const draftPhoto = document.getElementById("draft-photo");
const draftPhotoEmpty = document.getElementById("draft-photo-empty");
const draftName = document.getElementById("draft-name");
const draftRole = document.getElementById("draft-role");
const draftId = document.getElementById("draft-id");

const draftCard = document.getElementById("draft-card");
const resultCard = document.getElementById("result-card");
const generatedImg = document.getElementById("generated-img");
const loadingOverlay = document.getElementById("loading-overlay");

const showDraftBtn = document.getElementById("show-draft-btn");
const showResultBtn = document.getElementById("show-result-btn");
const previewTitle = document.getElementById("preview-title");
const previewSubtitle = document.getElementById("preview-subtitle");

const resultActions = document.getElementById("result-actions");
const downloadBtn = document.getElementById("download-btn");
const openTabLink = document.getElementById("open-tab-link");

const recentGrid = document.getElementById("recent-grid");
const refreshCardsBtn = document.getElementById("refresh-cards-btn");

let selectedFile = null;
let generatedCardUrl = "";
let generatedFilename = "id_card.jpg";

// Convert text to Title Case to match backend formatting
function toTitleCase(text) {
  return text
    .trim()
    .replace(/\s+/g, " ")
    .toLowerCase()
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

// Check if FastAPI backend is reachable
async function checkServerStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    if (res.ok) {
      statusBadge.className = "status-badge online";
      statusLabel.textContent = "Backend Connected";
      return true;
    }
  } catch (err) {
    // Server not running or unreachable
  }

  statusBadge.className = "status-badge offline";
  statusLabel.textContent = "Backend Offline";
  return false;
}

// Load template background for the live draft preview
function loadTemplateImage() {
  templateImg.src = `${API_BASE}/assets/Template.jpg`;
  templateImg.onerror = () => {
    // Fallback when opening index.html directly from disk
    templateImg.src = "../assets/Template.jpg";
  };
}

// Scale text down slightly for longer names/roles so it stays inside its column
function fitPreviewText(element, maxPx, minPx, widthRatio) {
  const maxWidth = draftCard.clientWidth * widthRatio;
  if (!maxWidth) return;

  let size = maxPx;
  element.style.fontSize = `${size}px`;
  while (element.scrollWidth > maxWidth && size > minPx) {
    size -= 0.5;
    element.style.fontSize = `${size}px`;
  }
}

function updateLivePreview() {
  draftName.textContent = nameInput.value.trim()
    ? toTitleCase(nameInput.value)
    : "Employee Name";

  draftRole.textContent = roleInput.value.trim()
    ? toTitleCase(roleInput.value)
    : "Role / Designation";

  draftId.textContent = idInput.value.trim()
    ? idInput.value.trim().toUpperCase()
    : "WH0000000";

  fitPreviewText(draftName, 17, 11, 0.375);
  fitPreviewText(draftRole, 13.5, 9.5, 0.375);
  fitPreviewText(draftId, 10.5, 8, 0.24);
}

function switchView(view) {
  if (view === "result" && generatedCardUrl) {
    draftCard.classList.add("hidden");
    resultCard.classList.remove("hidden");
    resultActions.classList.remove("hidden");

    showResultBtn.classList.add("active");
    showDraftBtn.classList.remove("active");
    previewTitle.textContent = "Generated ID Card";
    previewSubtitle.textContent = "Ready to download";
  } else {
    resultCard.classList.add("hidden");
    resultActions.classList.add("hidden");
    draftCard.classList.remove("hidden");

    showDraftBtn.classList.add("active");
    showResultBtn.classList.remove("active");
    previewTitle.textContent = "Live Draft Preview";
    previewSubtitle.textContent = "Updates as you type before generating";
  }
}

function handleFileSelect(file) {
  hideError();
  if (!file) return;

  if (!file.type.startsWith("image/")) {
    showError("Please select a valid image file (JPG, PNG, or WEBP).");
    return;
  }

  selectedFile = file;
  const reader = new FileReader();

  reader.onload = (e) => {
    const dataUrl = e.target.result;
    thumbImg.src = dataUrl;
    draftPhoto.src = dataUrl;

    draftPhoto.classList.remove("hidden");
    draftPhotoEmpty.classList.add("hidden");
    dropzonePlaceholder.classList.add("hidden");
    filePreview.classList.remove("hidden");
  };

  reader.readAsDataURL(file);

  fileNameEl.textContent = file.name;
  fileSizeEl.textContent = `${(file.size / 1024).toFixed(1)} KB`;
  switchView("draft");
}

function clearSelectedFile() {
  selectedFile = null;
  photoInput.value = "";
  thumbImg.src = "";
  draftPhoto.src = "";

  draftPhoto.classList.add("hidden");
  draftPhotoEmpty.classList.remove("hidden");
  filePreview.classList.add("hidden");
  dropzonePlaceholder.classList.remove("hidden");
}

// Submit form data to FastAPI POST /api/upload
async function handleGenerateSubmit(event) {
  event.preventDefault();
  hideError();

  if (!selectedFile) {
    showError("Please upload a portrait photo before generating.");
    return;
  }

  const employeeName = nameInput.value.trim();
  const role = roleInput.value.trim();
  const employeeId = idInput.value.trim().toUpperCase();

  if (!employeeName || !role) {
    showError("Please enter both full name and role.");
    return;
  }

  const formData = new FormData();
  formData.append("photo", selectedFile);
  formData.append("employee_name", employeeName);
  formData.append("role", role);
  if (employeeId) {
    formData.append("employee_id", employeeId);
  }

  submitBtn.disabled = true;
  submitBtn.textContent = "Generating...";
  loadingOverlay.classList.remove("hidden");

  try {
    const response = await fetch(`${API_BASE}/api/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      showError(data.detail || "Failed to generate ID card.");
      return;
    }

    const imagePath = data.id_card_url;
    generatedCardUrl = `${API_BASE}${imagePath}?t=${Date.now()}`;
    generatedFilename = imagePath.split("/").pop() || "id_card.jpg";

    generatedImg.src = generatedCardUrl;
    openTabLink.href = generatedCardUrl;
    showResultBtn.disabled = false;
    switchView("result");

    // Refresh recent cards list from backend
    loadRecentCards();
  } catch (err) {
    showError("Could not connect to the backend. Make sure FastAPI is running on port 8000.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Generate ID Card";
    loadingOverlay.classList.add("hidden");
  }
}

// Download generated JPEG cleanly
async function downloadGeneratedCard() {
  if (!generatedCardUrl) return;

  try {
    const response = await fetch(generatedCardUrl);
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = generatedFilename;
    document.body.appendChild(link);
    link.click();
    link.remove();

    URL.revokeObjectURL(url);
  } catch (err) {
    window.open(generatedCardUrl, "_blank");
  }
}

// Load previously generated cards from GET /api/cards
async function loadRecentCards() {
  try {
    const response = await fetch(`${API_BASE}/api/cards`);
    if (!response.ok) return;

    const data = await response.json();
    const cards = data.cards || [];

    if (cards.length === 0) {
      recentGrid.innerHTML = '<p class="empty-msg">No ID cards generated yet.</p>';
      return;
    }

    recentGrid.innerHTML = "";
    cards.forEach((card) => {
      const cardUrl = `${API_BASE}${card.url}`;
      const label = card.filename.replace(/_id_card\.(jpg|jpeg|png)$/i, "").replace(/_/g, " ");

      const item = document.createElement("a");
      item.className = "recent-item";
      item.href = cardUrl;
      item.target = "_blank";
      item.rel = "noopener";

      const img = document.createElement("img");
      img.src = cardUrl;
      img.alt = label;
      img.loading = "lazy";

      const title = document.createElement("p");
      title.textContent = label;

      item.appendChild(img);
      item.appendChild(title);
      recentGrid.appendChild(item);
    });
  } catch (err) {
    recentGrid.innerHTML = '<p class="empty-msg">Start the FastAPI backend to view saved cards.</p>';
  }
}

// Event Listeners
dropzone.addEventListener("click", (e) => {
  if (e.target !== removePhotoBtn) {
    photoInput.click();
  }
});

photoInput.addEventListener("change", () => {
  if (photoInput.files.length > 0) {
    handleFileSelect(photoInput.files[0]);
  }
});

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files.length > 0) {
    handleFileSelect(e.dataTransfer.files[0]);
  }
});

removePhotoBtn.addEventListener("click", clearSelectedFile);

nameInput.addEventListener("input", updateLivePreview);
roleInput.addEventListener("input", updateLivePreview);
idInput.addEventListener("input", updateLivePreview);

generateIdBtn.addEventListener("click", () => {
  const digits = Math.floor(10000000 + Math.random() * 90000000);
  idInput.value = `WH${digits}`;
  updateLivePreview();
});

resetBtn.addEventListener("click", () => {
  form.reset();
  clearSelectedFile();
  hideError();
  generatedCardUrl = "";
  showResultBtn.disabled = true;
  switchView("draft");
  updateLivePreview();
});

form.addEventListener("submit", handleGenerateSubmit);
showDraftBtn.addEventListener("click", () => switchView("draft"));
showResultBtn.addEventListener("click", () => switchView("result"));
downloadBtn.addEventListener("click", downloadGeneratedCard);
refreshCardsBtn.addEventListener("click", loadRecentCards);
window.addEventListener("resize", updateLivePreview);

// Initialize page
loadTemplateImage();
updateLivePreview();
checkServerStatus();
loadRecentCards();
