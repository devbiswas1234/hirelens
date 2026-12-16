import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  CheckCircle2,
  FileCheck2,
  FileSpreadsheet,
  GitCompare,
  Layers,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const CAPABILITIES = [
  {
    icon: FileCheck2,
    title: "Structured PDF & DOCX Parsing",
    body: "Extracts contact details, education, work history, projects, certifications, and categorized skills using PyMuPDF, python-docx, NLTK, and spaCy without inventing missing data.",
  },
  {
    icon: Layers,
    title: "Hybrid NLP & Semantic Scoring",
    body: "Combines Sentence Transformer embeddings (all-MiniLM-L6-v2), TF-IDF cosine similarity, skill overlap, experience duration, and education tiering with configurable weights.",
  },
  {
    icon: GitCompare,
    title: "Multi-Candidate Comparison",
    body: "Evaluates multiple resumes against a single job description side by side, surfacing skill gaps and rank order strictly as transparent decision support.",
  },
  {
    icon: FileSpreadsheet,
    title: "Exportable PDF & CSV Reports",
    body: "Download formatted PDF match reports, ranked candidate comparison CSVs, and categorized skill summaries with one click.",
  },
];

export default function LandingPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-[#060b18] text-slate-100">
      {/* Top Bar */}
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#060b18]/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-gradient-to-br from-indigo-500 to-sky-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <Sparkles className="h-5 w-5 text-white" />
            </div>
            <span className="text-lg font-semibold tracking-tight text-white">HireLens</span>
          </Link>
          <div className="flex items-center gap-3">
            {user ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition-colors"
              >
                <span>Open Dashboard</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/auth"
                  className="text-sm font-medium text-slate-300 hover:text-white px-3 py-2 transition-colors"
                >
                  Sign in
                </Link>
                <Link
                  to="/auth?mode=register"
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white transition-colors"
                >
                  <span>Create Account</span>
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="hero-grid border-b border-slate-800/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="lg:col-span-6 space-y-6"
          >
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
              <span>5-signal NLP &amp; Sentence Transformer matching engine</span>
            </div>

            <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-white leading-[1.12]">
              AI Resume Intelligence &amp; Job Matching Platform
            </h1>

            <p className="text-base sm:text-lg text-slate-300 leading-relaxed max-w-xl">
              Parse PDF and DOCX resumes, extract verified skills and experience, run explainable
              semantic and TF-IDF matching against job descriptions, and rank candidates with
              downloadable reports.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <Link
                to={user ? "/resumes" : "/auth?mode=register"}
                className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/25 transition-all active:scale-[0.99]"
              >
                <span>Start Analyzing Resumes</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to={user ? "/compare" : "/auth"}
                className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-navy-900/80 hover:border-slate-500 px-5 py-3 text-sm font-medium text-slate-200 transition-colors"
              >
                <span>Compare Candidates</span>
              </Link>
            </div>

            <div className="grid grid-cols-3 gap-4 pt-4 border-t border-slate-800/80 max-w-lg">
              <div>
                <div className="text-xl font-bold text-white">PDF / DOCX</div>
                <div className="text-xs text-slate-400">Validated extraction</div>
              </div>
              <div>
                <div className="text-xl font-bold text-white">384-dim</div>
                <div className="text-xs text-slate-400">SBERT embeddings</div>
              </div>
              <div>
                <div className="text-xl font-bold text-white">PDF &amp; CSV</div>
                <div className="text-xs text-slate-400">One-click exports</div>
              </div>
            </div>
          </motion.div>

          {/* Real Product UI Preview Frame */}
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="lg:col-span-6"
          >
            <div className="glass-panel rounded-2xl p-6 shadow-2xl shadow-indigo-950/50 space-y-5">
              <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                <div>
                  <div className="text-xs font-mono uppercase tracking-wider text-indigo-300">
                    Explainable Match Output
                  </div>
                  <div className="text-base font-semibold text-white mt-0.5">
                    Senior AI / Backend Engineer
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-emerald-400">84.6%</div>
                  <div className="text-[11px] text-slate-400">Composite Match</div>
                </div>
              </div>

              <div className="space-y-3">
                {[
                  { label: "Skill Overlap (35% weight)", val: 88, color: "bg-emerald-500" },
                  { label: "Semantic Similarity · SBERT (30%)", val: 82, color: "bg-indigo-500" },
                  { label: "TF-IDF Cosine Similarity (15%)", val: 76, color: "bg-sky-500" },
                  { label: "Experience & Education Alignment (20%)", val: 90, color: "bg-teal-400" },
                ].map((bar) => (
                  <div key={bar.label} className="space-y-1.5">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-300">{bar.label}</span>
                      <span className="font-mono text-slate-200">{bar.val}%</span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${bar.color}`}
                        style={{ width: `${bar.val}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="grid sm:grid-cols-2 gap-3 pt-2">
                <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/20 p-3">
                  <div className="text-xs font-medium text-emerald-300 mb-2 flex items-center gap-1.5">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Matched Skills</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {["Python", "FastAPI", "PostgreSQL", "PyTorch", "NLP", "Docker"].map((s) => (
                      <span
                        key={s}
                        className="px-2 py-0.5 rounded bg-emerald-500/15 text-[11px] text-emerald-200"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="rounded-xl bg-amber-500/10 border border-amber-500/20 p-3">
                  <div className="text-xs font-medium text-amber-300 mb-2 flex items-center gap-1.5">
                    <ShieldCheck className="h-3.5 w-3.5" />
                    <span>Missing Required Skills</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {["Kubernetes", "Terraform"].map((s) => (
                      <span
                        key={s}
                        className="px-2 py-0.5 rounded bg-amber-500/15 text-[11px] text-amber-200"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="max-w-2xl mb-12">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">
            Built for transparent recruitment evaluation
          </h2>
          <p className="text-slate-400 mt-3 text-base">
            Every score links directly back to parsed skills, shared domain terms, and document
            evidence—never opaque black-box ratings.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          {CAPABILITIES.map(({ icon: Icon, title, body }) => (
            <div
              key={title}
              className="card-surface rounded-xl p-6 hover:-translate-y-0.5 transition-transform"
            >
              <div className="h-10 w-10 rounded-lg bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center mb-4">
                <Icon className="h-5 w-5 text-indigo-400" />
              </div>
              <h3 className="text-lg font-semibold text-white">{title}</h3>
              <p className="text-sm text-slate-400 mt-2 leading-relaxed">{body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Methodology Banner */}
      <section className="border-t border-slate-800/80 bg-[#080f20]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-8">
          <div className="max-w-2xl space-y-2">
            <div className="flex items-center gap-2 text-indigo-400 text-sm font-medium">
              <BarChart3 className="h-4 w-4" />
              <span>Decision-Support Architecture</span>
            </div>
            <h2 className="text-2xl font-bold text-white">
              Configurable weights with clear ATS distinction
            </h2>
            <p className="text-sm text-slate-400 leading-relaxed">
              HireLens reports a composite NLP alignment score derived from your chosen weights
              across skill overlap, semantic embeddings, TF-IDF cosine similarity, experience, and
              education. Results support human review and never automate hiring decisions.
            </p>
          </div>
          <Link
            to={user ? "/dashboard" : "/auth?mode=register"}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 px-5 py-3 text-sm font-semibold text-white shrink-0 transition-colors"
          >
            <span>Launch Workspace</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      <footer className="border-t border-slate-800/70 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <span>HireLens — AI Resume Intelligence Platform</span>
          <span>FastAPI · PostgreSQL · spaCy · NLTK · Sentence Transformers · React</span>
        </div>
      </footer>
    </div>
  );
}
