const { contextBridge } = require("electron");

function argValue(prefix) {
  const found = process.argv.find((arg) => arg.startsWith(prefix));
  return found ? found.slice(prefix.length) : "";
}

const root = argValue("--lecai-root=") || process.env.LECAI_AGENT_ROOT || "";
const webuiUrl = argValue("--lecai-webui-url=") || process.env.LECAI_WEBUI_URL || "http://127.0.0.1:8765";
const assetBaseUrl = argValue("--lecai-asset-base-url=");
const backendToken = argValue("--lecai-backend-token=") || process.env.LECAI_WEBUI_TOKEN || "";

contextBridge.exposeInMainWorld("lecaiPet", {
  root,
  webuiUrl,
  assetBaseUrl,
  backendToken,
});
