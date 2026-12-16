import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Download,
  Info,
  Loader2,
  ScanSearch,
  Sliders,
  Sparkles,
  XCircle,
} from "lucide-react";
import { api } from "../api/client";
import ScoreGauge from "../components/ScoreGauge";
import { useAuth } from "../context/AuthContext";

const WEIGHT_LABELS = {
  skill_overlap: "Skill Overlap",
  semantic_similarity: "Semantic Similarity (SBERT)",
  tfidf_cosine: "TF-IDF Cosine",
  experience: "Experience Alignment",
  education: "Education Alignment",
};

export default function MatchResultsPage() {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const initialAnalysisId = searchParams.get("analysisId");
  const initialJobId = searchParams.get("jobId");

  const [resumes, setResumes] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState("");
  const [selectedJobId, setSelectedJobId] = useState(initialJobId || "");
  const [weights, setWeights] = useState(
    user?.default_weights || {
      skill_overlap: 0.35,
      semantic_similarity: 0.3,
      tfidf_cosine: 0.15,
      experience: 0.12,
      education: 0.08,
    }
  );
  const [showWeights, setShowWeights] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [running, setRunning] = useState(false);
  const [loadingInit, setLoadingInit] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function init() {
      try {
        const [rList, jList, aList] = await Promise.all([
          api.listResumes(),
          api.listJobs(),
          api.listAnalyses(),
        ]);
        setResumes(rList);
        setJobs(jList);

        if (initialAnalysisId) {
          const found = await api.getAnalysis(initialAnalysisId);
          setAnalysis(found);
          setSelectedResumeId(String(found.resume_id));
          setSelectedJobId(String(found.job_description_id));
        } else {
          if (rList.length > 0) setSelectedResumeId(String(rList[0].id));
          if (!initialJobId && jList.length > 0) setSelectedJobId(String(jList[0].id));
          if (aList.length > 0) setAnalysis(aList[0]);
        }
      } catch (err) {
        setError(err.message || "Failed to load matching workspace.");
      } finally {
        setLoadingInit(false);
      }
    }
    init();
  }, [initialAnalysisId, initialJobId]);

  const handleRunMatch = async (e) => {
    e.preventDefault();
    if (!selectedResumeId || !selectedJobId) {
      setError("Select both a resume and a job description.");
      return;
    }
    setError("");
    setRunning(true);
    try {
      const result = await api.runAnalysis({
        resume_id: Number(selectedResumeId),
        job_description_id: Number(selectedJobId),
        weights,
      });
      setAnalysis(result);
    } catch (err) {
      setError(err.message || "Match analysis failed.");
    } finally {
      setRunning(false);
    }
  };

  const totalWeight = Object.values(weights).reduce((acc, v) => acc + Number(v || 0), 0);

  if (loadingInit) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-400 text-sm">
        Loading matching workspace...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Match Results</h1>
          <p className="text-sm text-slate-400 mt-1">
            Run hybrid NLP matching and inspect missing skills, semantic alignment, and actionable
            recommendations.
          </p>
        </div>
        {analysis && (
          <button
            type="button"
            onClick={() => api.downloadAnalysisPdf(analysis.id)}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-navy-900 hover:border-indigo-500 px-4 py-2 text-xs font-medium text-white"
          >
            <Download className="h-4 w-4 text-indigo-400" />
            <span>Download PDF Report</span>
          </button>
        )}
      </div>

      {error && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Match Runner Form */}
      <form onSubmit={handleRunMatch} className="card-surface rounded-xl p-5 space-y-4">
        <div className="grid md:grid-cols-12 gap-4 items-end">
          <div className="md:col-span-5">
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Resume</label>
            <select
              value={selectedResumeId}
              onChange={(e) => setSelectedResumeId(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            >
              <option value="">Select a resume...</option>
              {resumes.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.candidate_name ? `${r.candidate_name} (${r.filename})` : r.filename}
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-4">
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              Job Description
            </label>
            <select
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            >
              <option value="">Select a job description...</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} {j.company ? `— ${j.company}` : ""}
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-3 flex gap-2">
            <button
              type="button"
              onClick={() => setShowWeights((v) => !v)}
              className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-slate-700 bg-navy-950 hover:border-slate-500 px-3 py-2.5 text-xs font-medium text-slate-200"
            >
              <Sliders className="h-4 w-4" />
              <span>Weights</span>
            </button>
            <button
              type="submit"
              disabled={running || !selectedResumeId || !selectedJobId}
              className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-4 py-2.5 text-sm font-semibold text-white"
            >
              {running ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  <span>Scoring...</span>
                </>
              ) : (
                <>
                  <ScanSearch className="h-4 w-4" />
                  <span>Run Match</span>
                </>
              )}
            </button>
          </div>
        </div>

        {showWeights && (
          <div className="pt-4 border-t border-slate-800 space-y-3">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-slate-300">
                Configurable Scoring Weights (auto-normalized on calculation)
              </span>
              <span className="font-mono text-indigo-300">
                Sum: {(totalWeight * 100).toFixed(0)}%
              </span>
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-3">
              {Object.entries(WEIGHT_LABELS).map(([key, label]) => (
                <div key={key} className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                  <div className="flex justify-between text-xs mb-1.5">
                    <span className="text-slate-300">{label}</span>
                    <span className="font-mono text-white">
                      {totalWeight > 0
                        ? Math.round((weights[key] / totalWeight) * 100)
                        : 0}
                      %
                    </span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.02"
                    value={weights[key] ?? 0}
                    onChange={(e) =>
                      setWeights({ ...weights, [key]: parseFloat(e.target.value) })
                    }
                    className="w-full accent-indigo-500"
                  />
                </div>
              ))}
            </div>
          </div>
        )}
      </form>

      {!analysis ? (
        <div className="card-surface rounded-xl p-10 text-center text-sm text-slate-400">
          Select a resume and job description above, then click Run Match to compute explainable
          NLP scores.
        </div>
      ) : (
        <div className="space-y-6">
          {/* Disclaimer */}
          <div className="flex items-start gap-2.5 rounded-xl border border-indigo-500/25 bg-indigo-500/10 p-3.5 text-xs text-indigo-100">
            <Info className="h-4 w-4 shrink-0 mt-0.5 text-indigo-300" />
            <span>{analysis.score_disclaimer}</span>
          </div>

          {/* Top Score Overview */}
          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-4 card-surface rounded-xl p-6 flex flex-col items-center justify-center">
              <ScoreGauge score={analysis.overall_score} label="Overall Match" />
              <div className="mt-4 text-center">
                <div className="text-sm font-semibold text-white">
                  {analysis.candidate_name || analysis.resume_filename}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">vs. {analysis.job_title}</div>
              </div>
            </div>

            <div className="lg:col-span-8 card-surface rounded-xl p-6 space-y-4">
              <h2 className="text-sm font-semibold text-white">
                Explainable Component Breakdown
              </h2>
              <div className="space-y-3.5">
                {[
                  {
                    label: "Skill Overlap",
                    score: analysis.skill_overlap_score,
                    weight: analysis.weights_used.skill_overlap,
                    color: "bg-emerald-500",
                    note: analysis.score_explanation?.components?.skill_overlap?.detail,
                  },
                  {
                    label: "Semantic Similarity (Sentence Transformers)",
                    score: analysis.semantic_score,
                    weight: analysis.weights_used.semantic_similarity,
                    color: "bg-indigo-500",
                    note: `Model: ${analysis.score_explanation?.components?.semantic_similarity?.model || "SBERT"}`,
                  },
                  {
                    label: "TF-IDF Cosine Similarity",
                    score: analysis.tfidf_score,
                    weight: analysis.weights_used.tfidf_cosine,
                    color: "bg-sky-500",
                    note:
                      analysis.score_explanation?.components?.tfidf_cosine?.top_shared_terms
                        ?.length > 0
                        ? `Top shared terms: ${analysis.score_explanation.components.tfidf_cosine.top_shared_terms.join(", ")}`
                        : "Lexical n-gram overlap",
                  },
                  {
                    label: "Experience Alignment",
                    score: analysis.experience_score,
                    weight: analysis.weights_used.experience,
                    color: "bg-teal-400",
                    note: analysis.score_explanation?.components?.experience?.detail,
                  },
                  {
                    label: "Education Alignment",
                    score: analysis.education_score,
                    weight: analysis.weights_used.education,
                    color: "bg-cyan-400",
                    note: analysis.score_explanation?.components?.education?.detail,
                  },
                ].map((item) => (
                  <div key={item.label} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-slate-200">
                        {item.label}{" "}
                        <span className="text-slate-500">
                          ({Math.round((item.weight || 0) * 100)}% weight)
                        </span>
                      </span>
                      <span className="font-mono font-semibold text-white">
                        {item.score.toFixed(1)}%
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${item.color}`}
                        style={{ width: `${Math.min(100, item.score)}%` }}
                      />
                    </div>
                    {item.note && <div className="text-[11px] text-slate-400">{item.note}</div>}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Skills Matrix */}
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="card-surface rounded-xl p-4 space-y-2.5">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-emerald-300">
                <CheckCircle2 className="h-4 w-4" />
                <span>Matched Skills ({analysis.matched_skills.length})</span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {analysis.matched_skills.length > 0 ? (
                  analysis.matched_skills.map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded bg-emerald-500/15 border border-emerald-500/25 text-xs text-emerald-200"
                    >
                      {s}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">No direct overlaps</span>
                )}
              </div>
            </div>

            <div className="card-surface rounded-xl p-4 space-y-2.5">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-rose-300">
                <XCircle className="h-4 w-4" />
                <span>Missing Required ({analysis.missing_required_skills.length})</span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {analysis.missing_required_skills.length > 0 ? (
                  analysis.missing_required_skills.map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded bg-rose-500/15 border border-rose-500/25 text-xs text-rose-200"
                    >
                      {s}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">All required skills covered</span>
                )}
              </div>
            </div>

            <div className="card-surface rounded-xl p-4 space-y-2.5">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-amber-300">
                <AlertCircle className="h-4 w-4" />
                <span>Missing Preferred ({analysis.missing_preferred_skills.length})</span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {analysis.missing_preferred_skills.length > 0 ? (
                  analysis.missing_preferred_skills.map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded bg-amber-500/15 border border-amber-500/25 text-xs text-amber-200"
                    >
                      {s}
                    </span>
                  ))
                ) : (
                  <span className="text-xs text-slate-500">No missing preferred skills</span>
                )}
              </div>
            </div>

            <div className="card-surface rounded-xl p-4 space-y-2.5">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-sky-300">
                <BookOpen className="h-4 w-4" />
                <span>Recommended Learning Areas</span>
              </div>
              <ul className="space-y-1 text-xs text-slate-300">
                {analysis.recommended_learning_areas.length > 0 ? (
                  analysis.recommended_learning_areas.map((area) => (
                    <li key={area}>• {area}</li>
                  ))
                ) : (
                  <li className="text-slate-500">No skill gaps flagged</li>
                )}
              </ul>
            </div>
          </div>

          {/* Actionable Recommendations */}
          <div className="card-surface rounded-xl p-6 space-y-4">
            <h2 className="text-base font-semibold text-white flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-indigo-400" />
              <span>AI Resume Improvement Recommendations</span>
            </h2>
            <div className="grid md:grid-cols-2 gap-4">
              {analysis.recommendations.map((rec, idx) => {
                const badgeTone =
                  rec.priority === "high"
                    ? "bg-rose-500/15 text-rose-300 border-rose-500/30"
                    : rec.priority === "medium"
                      ? "bg-amber-500/15 text-amber-300 border-amber-500/30"
                      : "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
                return (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-800 bg-navy-950/70 p-4 space-y-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-medium text-indigo-300">{rec.category}</span>
                      <span
                        className={`px-2 py-0.5 rounded-full border text-[10px] font-semibold uppercase ${badgeTone}`}
                      >
                        {rec.priority}
                      </span>
                    </div>
                    <h3 className="text-sm font-semibold text-white">{rec.title}</h3>
                    <p className="text-xs text-slate-300 leading-relaxed">{rec.detail}</p>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
