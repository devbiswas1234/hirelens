import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertCircle,
  Download,
  ExternalLink,
  Search,
  Trash2,
} from "lucide-react";
import { api } from "../api/client";

export default function AnalysisHistoryPage() {
  const [analyses, setAnalyses] = useState([]);
  const [comparisons, setComparisons] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadAll = async () => {
    try {
      const [aList, cList] = await Promise.all([api.listAnalyses(), api.listComparisons()]);
      setAnalyses(aList);
      setComparisons(cList);
    } catch (err) {
      setError(err.message || "Failed to load history.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleDelete = async (id) => {
    try {
      await api.deleteAnalysis(id);
      setAnalyses((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setError(err.message || "Failed to delete analysis.");
    }
  };

  const filtered = analyses.filter((a) => {
    const q = query.toLowerCase();
    return (
      (a.candidate_name || "").toLowerCase().includes(q) ||
      (a.resume_filename || "").toLowerCase().includes(q) ||
      (a.job_title || "").toLowerCase().includes(q)
    );
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Analysis History</h1>
          <p className="text-sm text-slate-400 mt-1">
            Review previous candidate match evaluations, export reports, or reopen details.
          </p>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter by candidate or job..."
            className="w-full rounded-lg border border-slate-700 bg-navy-900 pl-9 pr-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
          />
        </div>
      </div>

      {error && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      <div className="card-surface rounded-xl overflow-hidden">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">Loading history...</div>
        ) : filtered.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-400">
            No matching analyses found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-navy-950/90 text-xs uppercase text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="px-4 py-3">Candidate / Resume</th>
                  <th className="px-4 py-3">Target Job</th>
                  <th className="px-4 py-3">Overall</th>
                  <th className="px-4 py-3">Skills</th>
                  <th className="px-4 py-3">Semantic</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {filtered.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-800/30">
                    <td className="px-4 py-3">
                      <div className="font-medium text-white">
                        {a.candidate_name || "Unavailable"}
                      </div>
                      <div className="text-xs text-slate-400">{a.resume_filename}</div>
                    </td>
                    <td className="px-4 py-3 text-slate-200">{a.job_title}</td>
                    <td className="px-4 py-3 font-bold text-indigo-300">
                      {a.overall_score.toFixed(1)}%
                    </td>
                    <td className="px-4 py-3 text-slate-300">
                      {a.skill_overlap_score.toFixed(1)}%
                    </td>
                    <td className="px-4 py-3 text-slate-300">{a.semantic_score.toFixed(1)}%</td>
                    <td className="px-4 py-3 text-xs text-slate-400">
                      {new Date(a.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-2">
                        <Link
                          to={`/match?analysisId=${a.id}`}
                          className="p-1.5 rounded hover:bg-slate-800 text-indigo-400"
                          title="Open analysis"
                        >
                          <ExternalLink className="h-4 w-4" />
                        </Link>
                        <button
                          type="button"
                          onClick={() => api.downloadAnalysisPdf(a.id)}
                          className="p-1.5 rounded hover:bg-slate-800 text-slate-300"
                          title="Download PDF"
                        >
                          <Download className="h-4 w-4" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(a.id)}
                          className="p-1.5 rounded hover:bg-slate-800 text-slate-500 hover:text-rose-400"
                          title="Delete analysis"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {comparisons.length > 0 && (
        <div className="card-surface rounded-xl p-5 space-y-3">
          <h2 className="text-sm font-semibold text-white">Saved Candidate Comparisons</h2>
          <div className="grid sm:grid-cols-2 gap-3">
            {comparisons.map((c) => (
              <div
                key={c.id}
                className="rounded-lg border border-slate-800 bg-navy-950/60 p-4 flex items-center justify-between gap-3"
              >
                <div className="min-w-0">
                  <div className="text-sm font-medium text-white truncate">{c.title}</div>
                  <div className="text-xs text-slate-400">
                    {c.ranked_candidates.length} candidates ·{" "}
                    {new Date(c.created_at).toLocaleDateString()}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => api.downloadComparisonCsv(c.id)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-200 hover:border-indigo-500 shrink-0"
                >
                  <Download className="h-3.5 w-3.5" />
                  <span>CSV</span>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
