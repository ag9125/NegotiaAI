export const API_BASE = "http://localhost:8000";
export const WS_BASE = "ws://localhost:8000";

export async function uploadContract(file) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: fd,
  });
  if (!res.ok) throw new Error("Upload failed");
  return res.json();
}