const apiBaseUrl = window.APP_CONFIG.API_BASE_URL.replace(/\/$/, "");

const healthBadge = document.getElementById("healthBadge");
const apiBase = document.getElementById("apiBase");
const assetList = document.getElementById("assetList");
const assetForm = document.getElementById("assetForm");
const uploadForm = document.getElementById("uploadForm");
const refreshButton = document.getElementById("refreshButton");

apiBase.textContent = apiBaseUrl;

async function request(path, options = {}) {
  const response = await fetch(`${apiBaseUrl}${path}`, options);
  if (response.status === 204) return null;
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload?.error?.message || "Request failed");
  }
  return payload.data;
}

async function checkHealth() {
  try {
    const data = await request("/health");
    healthBadge.textContent = data.status.toUpperCase();
  } catch (_error) {
    healthBadge.textContent = "API DOWN";
  }
}

function renderAssets(assets) {
  assetList.innerHTML = "";
  if (!assets.length) {
    assetList.innerHTML = "<p>No assets yet.</p>";
    return;
  }

  for (const asset of assets) {
    const element = document.createElement("article");
    element.className = "asset";
    element.innerHTML = `
      <strong>${asset.title}</strong>
      <p>${asset.description || "No description"}</p>
      <p>Type: ${asset.media_type} | Visibility: ${asset.visibility}</p>
      <p>ID: ${asset.id}</p>
      <p>${asset.blob_url ? `<a href="${asset.blob_url}" target="_blank" rel="noreferrer">Open media</a>` : "No media uploaded yet."}</p>
    `;
    assetList.appendChild(element);
  }
}

async function loadAssets() {
  const assets = await request("/api/assets");
  renderAssets(assets);
}

assetForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(assetForm);
  const payload = {
    title: formData.get("title"),
    description: formData.get("description"),
    media_type: formData.get("media_type"),
    visibility: formData.get("visibility"),
    tags: String(formData.get("tags") || "")
      .split(",")
      .map((tag) => tag.trim())
      .filter(Boolean)
  };

  const asset = await request("/api/assets", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  uploadForm.assetId.value = asset.id;
  assetForm.reset();
  await loadAssets();
});

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(uploadForm);
  const assetId = formData.get("assetId");
  const file = uploadForm.file.files[0];
  const body = new FormData();
  body.append("file", file);
  await request(`/api/assets/${assetId}/upload`, { method: "POST", body });
  uploadForm.reset();
  await loadAssets();
});

refreshButton.addEventListener("click", loadAssets);

checkHealth();
loadAssets();
