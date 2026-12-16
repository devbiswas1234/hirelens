const API_BASE = import.meta.env.VITE_API_URL || "";

function getToken() {
  return localStorage.getItem("hirelens_token");
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail) && data.detail.length > 0) {
        message = data.detail.map((e) => e.msg || String(e)).join("; ");
      }
    } catch {
      // ignore non-JSON error body
    }
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }

  if (res.status === 204) {
    return null;
  }
  return res.json();
}

async function downloadFile(path, filename) {
  const token = getToken();
  const res = await fetch(`${API_BASE}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`Download failed (${res.status})`);
  }
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.URL.revokeObjectURL(url);
}

export const api = {
  // Auth
  register: (payload) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  getMe: () => request("/api/auth/me"),
  updateMe: (payload) =>
    request("/api/auth/me", { method: "PUT", body: JSON.stringify(payload) }),
  changePassword: (payload) =>
    request("/api/auth/change-password", { method: "POST", body: JSON.stringify(payload) }),

  // Resumes
  uploadResume: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return request("/api/resumes/upload", { method: "POST", body: formData });
  },
  listResumes: () => request("/api/resumes"),
  getResume: (id) => request(`/api/resumes/${id}`),
  deleteResume: (id) => request(`/api/resumes/${id}`, { method: "DELETE" }),

  // Jobs
  analyzeJob: (payload) =>
    request("/api/jobs/analyze", { method: "POST", body: JSON.stringify(payload) }),
  listJobs: () => request("/api/jobs"),
  getJob: (id) => request(`/api/jobs/${id}`),
  deleteJob: (id) => request(`/api/jobs/${id}`, { method: "DELETE" }),

  // Analyses
  runAnalysis: (payload) =>
    request("/api/analyses/run", { method: "POST", body: JSON.stringify(payload) }),
  listAnalyses: () => request("/api/analyses"),
  getAnalysis: (id) => request(`/api/analyses/${id}`),
  deleteAnalysis: (id) => request(`/api/analyses/${id}`, { method: "DELETE" }),

  // Comparisons
  createComparison: (payload) =>
    request("/api/comparisons", { method: "POST", body: JSON.stringify(payload) }),
  listComparisons: () => request("/api/comparisons"),
  getComparison: (id) => request(`/api/comparisons/${id}`),

  // Analytics
  getDashboardAnalytics: () => request("/api/analytics/dashboard"),

  // Exports
  downloadAnalysisPdf: (analysisId) =>
    downloadFile(`/api/reports/analysis/${analysisId}/pdf`, `hirelens_analysis_${analysisId}.pdf`),
  downloadComparisonCsv: (comparisonId) =>
    downloadFile(`/api/reports/comparison/${comparisonId}/csv`, `hirelens_comparison_${comparisonId}.csv`),
  downloadSkillSummaryCsv: (resumeId) =>
    downloadFile(`/api/reports/resume/${resumeId}/skills.csv`, `hirelens_skills_resume_${resumeId}.csv`),
};
