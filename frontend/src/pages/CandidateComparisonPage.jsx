import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertCircle,
  Download,
  GitCompare,
  Info,
  Loader2,
  Trophy,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";

export default function CandidateComparisonPage() {
  const [resumes, setResumes] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState("");
  const [selectedResumeIds, setSelectedResumeIds] = useState([]);
  const [title, setTitle] = useState("");
  const [comparison, setComparison] = useState(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.listResumes(), api.listJobs(), api.listComparisons()])
      .then(([rList, jList, cList]) => {
        setResumes(rList);
        setJobs(jList);
        if (jList.length > 0) setSelectedJobId(String(jList[0].id));
        if (rList.length >= 2) {
          setSelectedResumeIds(rList.slice(0, Math.min(4, rList.length)).map((r) => r.id));
        }
        if (cList.length > 0) setComparison(cList[0]);
      })
      .catch((err) => setError(err.message || "Failed to load candidates."));
  }, []);

  const toggleResume = (id) => {
    setSelectedResumeIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const handleCompare = async (e) => {
    e.preventDefault();
    setError("");
    if (!selectedJobId || selectedResumeIds.length < 2) {
      setError("Select a job description and at least 2 resumes to compare.");
      return;
    }
    setRunning(true);
    try {
      const created = await api.createComparison({
        title: title.trim() || undefined,
        job_description_id: Number(selectedJobId),
        resume_ids: selectedResumeIds,
      });
      setComparison(created);
    } catch (err) {
      setError(err.message || "Candidate comparison failed.");
    } finally {
      setRunning(false);
    }
  };

  const chartData =
    comparison?.ranked_candidates.map((c) => ({
      name: (c.candidate_name || c.filename).slice(0, 18),
      overall: c.overall_score,
      skills: c.skill_overlap_score,
      semantic: c.semantic_score,
    })) || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Candidate Comparison</h1>
          <p className="text-sm text-slate-400 mt-1">
            Rank multiple candidates against the same job description and export side-by-side CSV
            summaries.
          </p>
        </div>
        {comparison && (
          <button
            type="button"
            onClick={() => api.downloadComparisonCsv(comparison.id)}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-navy-900 hover:border-indigo-500 px-4 py-2 text-xs font-medium text-white"
          >
            <Download className="h-4 w-4 text-indigo-400" />
            <span>Export Comparison CSV</span>
          </button>
        )}
      </div>

      {error && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleCompare} className="card-surface rounded-xl p-5 space-y-4">
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              Target Job Description
            </label>
            <select
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            >
              <option value="">Select job description...</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} {j.company ? `— ${j.company}` : ""}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              Comparison Label <span className="text-slate-500">(optional)</span>
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Q4 Backend Shortlist"
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>
        </div>

        <div>
          <div className="text-xs font-medium text-slate-300 mb-2">
            Select Candidates ({selectedResumeIds.length} selected, min 2)
          </div>
          {resumes.length === 0 ? (
            <div className="text-xs text-slate-500">
              Upload at least 2 resumes in Resume Analyzer first.
            </div>
          ) : (
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
              {resumes.map((r) => {
                const checked = selectedResumeIds.includes(r.id);
                return (
                  <label
                    key={r.id}
                    className={`cursor-pointer rounded-lg border p-3 flex items-center gap-3 transition-colors ${
                      checked
                        ? "border-indigo-500/60 bg-indigo-500/10"
                        : "border-slate-800 bg-navy-950/60 hover:border-slate-700"
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleResume(r.id)}
                      className="accent-indigo-500 h-4 w-4"
                    />
                    <div className="min-w-0">
                      <div className="text-sm font-medium text-white truncate">
                        {r.candidate_name || r.filename}
                      </div>
                      <div className="text-[11px] text-slate-400 truncate">{r.filename}</div>
                    </div>
                  </label>
                );
              })}
            </div>
          )}
        </div>

        <button
          type="submit"
          disabled={running || selectedResumeIds.length < 2 || !selectedJobId}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 py-2.5 text-sm font-semibold text-white"
        >
          {running ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Comparing candidates...</span>
            </>
          ) : (
            <>
              <GitCompare className="h-4 w-4" />
              <span>Compare &amp; Rank Candidates</span>
            </>
          )}
        </button>
      </form>

      {comparison && (
        <div className="space-y-6">
          <div className="flex items-start gap-2.5 rounded-xl border border-indigo-500/25 bg-indigo-500/10 p-3.5 text-xs text-indigo-100">
            <Info className="h-4 w-4 shrink-0 mt-0.5 text-indigo-300" />
            <span>{comparison.decision_support_notice}</span>
          </div>

          {/* Comparison Chart */}
          <div className="card-surface rounded-xl p-5">
            <h2 className="text-sm font-semibold text-white mb-4">
              {comparison.title} — Score Comparison
            </h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                  <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0b1224",
                      border: "1px solid #334155",
                      borderRadius: "8px",
                      color: "#f8fafc",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  <Bar dataKey="overall" name="Overall %" fill="#10b981" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="skills" name="Skill Coverage %" fill="#6366f1" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="semantic" name="Semantic %" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Ranked Table */}
          <div className="card-surface rounded-xl overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-navy-950/90 text-xs uppercase text-slate-400 border-b border-slate-800">
                  <tr>
                    <th className="px-4 py-3">Rank</th>
                    <th className="px-4 py-3">Candidate</th>
                    <th className="px-4 py-3">Overall</th>
                    <th className="px-4 py-3">Skills</th>
                    <th className="px-4 py-3">Semantic</th>
                    <th className="px-4 py-3">Experience</th>
                    <th className="px-4 py-3">Missing Required</th>
                    <th className="px-4 py-3">Inspect</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {comparison.ranked_candidates.map((c) => (
                    <tr key={c.resume_id} className="hover:bg-slate-800/30">
                      <td className="px-4 py-3 font-semibold text-white">
                        <span className="inline-flex items-center gap-1.5">
                          {c.rank === 1 && <Trophy className="h-4 w-4 text-amber-400" />}
                          #{c.rank}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-white">
                          {c.candidate_name || "Unavailable"}
                        </div>
                        <div className="text-xs text-slate-400">{c.filename}</div>
                      </td>
                      <td className="px-4 py-3 font-bold text-emerald-400">
                        {c.overall_score.toFixed(1)}%
                      </td>
                      <td className="px-4 py-3 text-slate-200">
                        {c.skill_overlap_score.toFixed(1)}%
                      </td>
                      <td className="px-4 py-3 text-slate-200">
                        {c.semantic_score.toFixed(1)}%
                      </td>
                      <td className="px-4 py-3 text-slate-300">
                        {c.experience_years !== null ? `${c.experience_years} yrs` : "N/A"}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-wrap gap-1 max-w-xs">
                          {c.missing_required_skills.length > 0 ? (
                            c.missing_required_skills.slice(0, 4).map((s) => (
                              <span
                                key={s}
                                className="px-1.5 py-0.5 rounded bg-rose-500/15 text-[11px] text-rose-200"
                              >
                                {s}
                              </span>
                            ))
                          ) : (
                            <span className="text-xs text-emerald-400">None</span>
                          )}
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <Link
                          to={`/match?analysisId=${c.analysis_id}`}
                          className="text-xs font-medium text-indigo-400 hover:text-indigo-300"
                        >
                          View Details
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
