const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  let body;
  try {
    body = await response.json();
  } catch {
    throw new Error("The server returned an unreadable response.");
  }

  if (!response.ok || !body.ok) {
    throw new Error(body.error?.message || "The request could not be completed.");
  }
  return body.data;
}

export const analyzeText = (kind, text) =>
  request(`/api/analyze/${kind}`, {
    method: "POST",
    body: JSON.stringify({ text }),
  });

export const analyzeUrl = (text) =>
  request("/api/analyze/url", {
    method: "POST",
    body: JSON.stringify({ text }),
  });

export const getMetrics = () => request("/api/metrics");
export const getModelCard = () => request("/api/model-card");
