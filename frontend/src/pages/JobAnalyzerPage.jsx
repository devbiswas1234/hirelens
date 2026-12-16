import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertCircle,
  Briefcase,
  CheckCircle2,
  Clock,
  GraduationCap,
  Loader2,
  ScanSearch,
  Trash2,
} from "lucide-react";
import { api } from "../api/client";

export default function JobAnalyzerPage() {
  const [jobs, setJobs] = useState([]);
  const [selectedJob, setSelectedJob] = useState(null);
  const [form, setForm] = useState({ title: "", company: "", raw_text: "" });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const loadJobs = async (selectId = null) => {
    try {
      const list = await api.listJobs();
      setJobs(list);
      const target = list.find((j) => j.id === selectId) || list[0] || null;
      setSelectedJob(target);
    } catch (err) {
      setError(err.message || "Failed to load job descriptions.");
    }
  };

  useEffect(() => {
    loadJobs();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const created = await api.analyzeJob({
        title: form.title,
        company: form.company || undefined,
        raw_text: form.raw_text,
      });
      setForm({ title: "", company: "", raw_text: "" });
      await loadJobs(created.id);
    } catch (err) {
      setError(err.message || "Failed to analyze job description.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    setError("");
    try {
      await api.deleteJob(id);
      await loadJobs();
    } catch (err) {
      setError(err.message || "Failed to delete job description.");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight">Job Description Analyzer</h1>
        <p className="text-sm text-slate-400 mt-1">
          Extract required vs preferred skills, experience thresholds, education expectations, and
          technical vs non-technical requirements.
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Form */}
        <form onSubmit={handleSubmit} className="lg:col-span-6 card-surface rounded-xl p-6 space-y-4">
          <h2 className="text-base font-semibold text-white">Analyze New Job Description</h2>

          <div className="grid sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Job Title</label>
              <input
                type="text"
                required
                minLength={2}
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                placeholder="Senior AI Engineer"
                className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Company <span className="text-slate-500">(optional)</span>
              </label>
              <input
                type="text"
                value={form.company}
                onChange={(e) => setForm({ ...form, company: e.target.value })}
                placeholder="Acme Systems"
                className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              Job Description Text
            </label>
            <textarea
              required
              minLength={30}
              rows={11}
              value={form.raw_text}
              onChange={(e) => setForm({ ...form, raw_text: e.target.value })}
              placeholder="Paste the full job posting including responsibilities, required qualifications, preferred skills, and education..."
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-60 px-4 py-2.5 text-sm font-semibold text-white transition-colors"
          >
            {submitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Analyzing requirements...</span>
              </>
            ) : (
              <>
                <Briefcase className="h-4 w-4" />
                <span>Analyze &amp; Save Job Description</span>
              </>
            )}
          </button>
        </form>

        {/* Saved Jobs & Extracted Breakdown */}
        <div className="lg:col-span-6 space-y-4">
          <div className="card-surface rounded-xl p-5">
            <h2 className="text-sm font-semibold text-white mb-3">
              Saved Job Descriptions ({jobs.length})
            </h2>
            {jobs.length === 0 ? (
              <div className="text-xs text-slate-500 py-6 text-center">
                No job descriptions analyzed yet.
              </div>
            ) : (
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
                {jobs.map((job) => (
                  <div
                    key={job.id}
                    onClick={() => setSelectedJob(job)}
                    className={`cursor-pointer rounded-lg border p-3 flex items-center justify-between gap-3 transition-colors ${
                      selectedJob?.id === job.id
                        ? "border-indigo-500/50 bg-indigo-500/10"
                        : "border-slate-800 bg-navy-950/60 hover:border-slate-700"
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-medium text-white truncate">{job.title}</div>
                      <div className="text-xs text-slate-400 truncate">
                        {job.company || "Company not specified"} · {job.required_skills.length} required skills
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(job.id);
                      }}
                      className="p-1.5 text-slate-500 hover:text-rose-400"
                      aria-label={`Delete ${job.title}`}
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {selectedJob && (
            <div className="card-surface rounded-xl p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="text-base font-bold text-white">{selectedJob.title}</h3>
                  <div className="text-xs text-slate-400">
                    {selectedJob.company || "Unspecified company"}
                  </div>
                </div>
                <Link
                  to={`/match?jobId=${selectedJob.id}`}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-3 py-1.5 text-xs font-medium text-white"
                >
                  <ScanSearch className="h-3.5 w-3.5" />
                  <span>Match Resumes</span>
                </Link>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="rounded-lg bg-navy-950/60 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Clock className="h-3.5 w-3.5" />
                    <span>Min Experience</span>
                  </div>
                  <div className="text-sm font-semibold text-white mt-1">
                    {selectedJob.min_experience_years !== null
                      ? `${selectedJob.min_experience_years}+ years`
                      : "Not specified"}
                  </div>
                </div>
                <div className="rounded-lg bg-navy-950/60 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <GraduationCap className="h-3.5 w-3.5" />
                    <span>Education Mentions</span>
                  </div>
                  <div className="text-sm font-semibold text-white mt-1">
                    {selectedJob.education_requirements.length || "None specified"}
                  </div>
                </div>
              </div>

              <div>
                <div className="text-xs font-medium text-emerald-300 mb-2 flex items-center gap-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  <span>Required Skills ({selectedJob.required_skills.length})</span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {selectedJob.required_skills.length > 0 ? (
                    selectedJob.required_skills.map((s) => (
                      <span
                        key={s}
                        className="px-2 py-0.5 rounded bg-indigo-500/15 border border-indigo-500/30 text-xs text-indigo-100"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">None detected</span>
                  )}
                </div>
              </div>

              <div>
                <div className="text-xs font-medium text-sky-300 mb-2">
                  Preferred Skills ({selectedJob.preferred_skills.length})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {selectedJob.preferred_skills.length > 0 ? (
                    selectedJob.preferred_skills.map((s) => (
                      <span
                        key={s}
                        className="px-2 py-0.5 rounded bg-sky-500/15 border border-sky-500/30 text-xs text-sky-100"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">None detected</span>
                  )}
                </div>
              </div>

              <div className="grid sm:grid-cols-2 gap-3 pt-1">
                <div className="rounded-lg bg-navy-950/60 border border-slate-800 p-3">
                  <div className="text-[11px] font-medium text-slate-400 mb-1.5">
                    Technical Requirements
                  </div>
                  <div className="text-xs text-slate-200">
                    {selectedJob.technical_requirements.join(", ") || "None extracted"}
                  </div>
                </div>
                <div className="rounded-lg bg-navy-950/60 border border-slate-800 p-3">
                  <div className="text-[11px] font-medium text-slate-400 mb-1.5">
                    Non-Technical / Soft Requirements
                  </div>
                  <div className="text-xs text-slate-200">
                    {selectedJob.non_technical_requirements.join(", ") || "None extracted"}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
