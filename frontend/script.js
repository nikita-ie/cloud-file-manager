// Change this if your backend runs somewhere else
const API_URL = "http://127.0.0.1:8000";

const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const fileList = document.getElementById("fileList");
const emptyState = document.getElementById("emptyState");
const message = document.getElementById("message");

function showMessage(text, type) {
  message.textContent = text;
  message.className = "message " + (type || "");
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
  return (bytes / (1024 * 1024)).toFixed(1) + " MB";
}

function formatDate(iso) {
  return new Date(iso).toLocaleString();
}

async function loadFiles() {
  try {
    const res = await fetch(`${API_URL}/files`);
    if (!res.ok) throw new Error("Could not load files");
    const data = await res.json();
    renderFiles(data.files);
  } catch (err) {
    showMessage(err.message, "error");
  }
}

function renderFiles(files) {
  fileList.innerHTML = "";
  emptyState.hidden = files.length > 0;

  files.forEach((file) => {
    const row = document.createElement("tr");

    const nameCell = document.createElement("td");
    nameCell.className = "name";
    nameCell.textContent = file.name; // textContent avoids HTML injection

    const sizeCell = document.createElement("td");
    sizeCell.textContent = formatSize(file.size);

    const dateCell = document.createElement("td");
    dateCell.textContent = formatDate(file.last_modified);

    const actionCell = document.createElement("td");
    actionCell.className = "actions";

    const downloadBtn = document.createElement("button");
    downloadBtn.textContent = "Download";
    downloadBtn.addEventListener("click", () => downloadFile(file.name));

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.className = "danger";
    deleteBtn.addEventListener("click", () => deleteFile(file.name));

    actionCell.append(downloadBtn, deleteBtn);
    row.append(nameCell, sizeCell, dateCell, actionCell);
    fileList.appendChild(row);
  });
}

async function uploadFile() {
  const file = fileInput.files[0];
  if (!file) {
    showMessage("Please choose a file first.", "error");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  uploadBtn.disabled = true;
  showMessage("Uploading...", "");

  try {
    const res = await fetch(`${API_URL}/upload`, { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");

    showMessage(`${data.message}: ${data.name}`, "success");
    fileInput.value = "";
    loadFiles();
  } catch (err) {
    showMessage(err.message, "error");
  } finally {
    uploadBtn.disabled = false;
  }
}

async function downloadFile(name) {
  try {
    const res = await fetch(`${API_URL}/download/${encodeURIComponent(name)}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Download failed");
    window.location.href = data.url; // pre-signed S3 URL
  } catch (err) {
    showMessage(err.message, "error");
  }
}

async function deleteFile(name) {
  if (!confirm(`Delete "${name}"?`)) return;
  try {
    const res = await fetch(`${API_URL}/files/${encodeURIComponent(name)}`, {
      method: "DELETE",
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Delete failed");
    showMessage(`Deleted ${name}`, "success");
    loadFiles();
  } catch (err) {
    showMessage(err.message, "error");
  }
}

uploadBtn.addEventListener("click", uploadFile);
loadFiles();