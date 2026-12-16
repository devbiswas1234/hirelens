import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowUpRight,
  Briefcase,
  FileText,
  ScanSearch,
  TrendingUp,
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

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getDashboardAnalytics()
      .then(setData)
      .catch((err) => setError(err.message || "Failed to load analytics."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-400 text-sm">
        Loading recruitment analytics...
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-rose-200 text-sm">
        {error}
      </div>
    );
  }

  const statCards = [
    {
      label: "Total Resumes Analyzed",
      value: data.total_resumes,
      icon: FileText,
      accent: "text-sky-400 bg-sky-500/15 border-sky-500/30",
    },
    {
      label: "Average Match Score",
      value: `${data.average_match_score}%`,
      icon: TrendingUp,
      accent: "text-emerald-400 bg-emerald-500/15 border-emerald-500/30",
    },
    {
      label: "Active Job Descriptions",
      value: data.total_jobs,
      icon: Briefcase,
      accent: "text-indigo-400 bg-indigo-500/15 border-indigo-500/30",
    },
    {
      label: "Match Runs Completed",
      value: data.total_analyses,
      icon: Activity,
      accent: "text-amber-400 bg-amber-500/15 border-amber-500/30",
    },
  ];

  const isEmpty = data.total_resumes === 0 && data.total_analyses === 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Analytics Dashboard</h1>
          <p className="text-sm text-slate-400 mt-1">
            Live NLP metrics across uploaded resumes, job targets, and match runs.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/resumes"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-navy-900 hover:border-slate-500 px-3.5 py-2 text-xs font-medium text-slate-200"
          >
            <span>Upload Resume</span>
            <ArrowUpRight className="h-3.5 w-3.5" />
          </Link>
          <Link
            to="/match"
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-3.5 py-2 text-xs font-medium text-white"
          >
            <ScanSearch className="h-3.5 w-3.5" />
            <span>Run Match Analysis</span>
          </Link>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map(({ label, value, icon: Icon, accent }) => (
          <div key={label} className="card-surface rounded-xl p-5 flex items-center justify-between">
            <div>
              <div className="text-xs font-medium text-slate-400">{label}</div>
              <div className="text-2xl font-bold text-white mt-1">{value}</div>
            </div>
            <div className={`h-10 w-10 rounded-lg border flex items-center justify-center ${accent}`}>
              <Icon className="h-5 w-5" />
            </div>
          </div>
        ))}
      </div>

      {isEmpty ? (
        <div className="card-surface rounded-xl p-8 text-center space-y-3">
          <h2 className="text-lg font-semibold text-white">No analyses recorded yet</h2>
          <p className="text-sm text-slate-400 max-w-lg mx-auto">
            Upload a PDF or DOCX resume and add a job description to compute skill extraction,
            semantic similarity, and analytics charts.
          </p>
          <div className="pt-2 flex justify-center gap-3">
            <Link
              to="/resumes"
              className="rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white"
            >
              Upload First Resume
            </Link>
            <Link
              to="/jobs"
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm font-medium text-slate-200 hover:border-slate-500"
            >
              Analyze Job Description
            </Link>
          </div>
        </div>
      ) : (
        <>
          <div className="grid lg:grid-cols-2 gap-6">
            {/* Most Frequently Identified Skills */}
            <div className="card-surface rounded-xl p-5">
              <h2 className="text-sm font-semibold text-white mb-4">
                Most Frequently Identified Skills
              </h2>
              {data.top_identified_skills.length > 0 ? (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={data.top_identified_skills}
                      layout="vertical"
                      margin={{ top: 4, right: 16, left: 24, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                      <XAxis type="number" allowDecimals={false} stroke="#94a3b8" fontSize={12} />
                      <YAxis
                        type="category"
                        dataKey="skill"
                        width={110}
                        stroke="#cbd5e1"
                        fontSize={12}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#0b1224",
                          border: "1px solid #334155",
                          borderRadius: "8px",
                          color: "#f8fafc",
                        }}
                      />
                      <Bar dataKey="count" name="Resumes" fill="#6366f1" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-64 flex items-center justify-center text-xs text-slate-500">
                  Upload resumes to populate skill frequencies.
                </div>
              )}
            </div>

            {/* Skill Gap Distribution */}
            <div className="card-surface rounded-xl p-5">
              <h2 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-amber-400" />
                <span>Skill Gap Distribution (Missing Required Skills)</span>
              </h2>
              {data.top_skill_gaps.length > 0 ? (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={data.top_skill_gaps}
                      layout="vertical"
                      margin={{ top: 4, right: 16, left: 24, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                      <XAxis type="number" allowDecimals={false} stroke="#94a3b8" fontSize={12} />
                      <YAxis
                        type="category"
                        dataKey="skill"
                        width={110}
                        stroke="#cbd5e1"
                        fontSize={12}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#0b1224",
                          border: "1px solid #334155",
                          borderRadius: "8px",
                          color: "#f8fafc",
                        }}
                      />
                      <Bar dataKey="count" name="Missing Count" fill="#f59e0b" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-64 flex items-center justify-center text-xs text-slate-500">
                  Run match analyses to visualize skill gaps.
                </div>
              )}
            </div>
          </div>

          <div className="grid lg:grid-cols-12 gap-6">
            {/* Candidate Comparison Chart */}
            <div className="lg:col-span-7 card-surface rounded-xl p-5">
              <h2 className="text-sm font-semibold text-white mb-4">
                Recent Candidate Match Comparison
              </h2>
              {data.candidate_comparison_chart.length > 0 ? (
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.candidate_comparison_chart}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                      <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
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
                      <Bar dataKey="skills" name="Skill Overlap %" fill="#6366f1" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="semantic" name="Semantic %" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-72 flex items-center justify-center text-xs text-slate-500">
                  No match comparisons recorded yet.
                </div>
              )}
            </div>

            {/* Recent Analysis History */}
            <div className="lg:col-span-5 card-surface rounded-xl p-5">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold text-white">Recent Analysis History</h2>
                <Link to="/history" className="text-xs text-indigo-400 hover:text-indigo-300">
                  View all
                </Link>
              </div>
              {data.recent_analyses.length > 0 ? (
                <div className="space-y-2.5">
                  {data.recent_analyses.map((item) => (
                    <Link
                      key={item.id}
                      to={`/match?analysisId=${item.id}`}
                      className="block rounded-lg border border-slate-800 bg-navy-950/70 hover:border-indigo-500/40 px-3.5 py-2.5 transition-colors"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="min-w-0">
                          <div className="text-sm font-medium text-white truncate">
                            {item.candidate_name}
                          </div>
                          <div className="text-xs text-slate-400 truncate">{item.job_title}</div>
                        </div>
                        <span className="text-sm font-bold text-indigo-300 shrink-0">
                          {item.overall_score.toFixed(1)}%
                        </span>
                      </div>
                    </Link>
                  ))}
                </div>
              ) : (
                <div className="text-xs text-slate-500 py-12 text-center">
                  No recent analyses yet.
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
