import React, { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  Award,
  Briefcase,
  Download,
  FileText,
  FolderGit2,
  GraduationCap,
  Loader2,
  Mail,
  Phone,
  Trash2,
  UploadCloud,
  User,
} from "lucide-react";
import { api } from "../api/client";

const FIELD_LABELS = {
  candidate_name: "Candidate Name",
  email: "Email Address",
  phone: "Phone Number",
  education: "Education",
  experience: "Work Experience",
  experience_years: "Years of Experience",
  technical_skills: "Technical Skills",
  soft_skills: "Soft Skills",
  projects: "Projects",
  certifications: "Certifications",
};

export default function ResumeAnalyzerPage() {
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [loadingList, setLoadingList] = useState(true);
  const [error, setError] = useState("");
  const fileInputRef = useRef(null);

  const loadResumes = async (selectId = null) => {
    try {
      const list = await api.listResumes();
      setResumes(list);
      const targetId = selectId || (list[0]?.id ?? null);
      if (targetId) {
        const detail = await api.getResume(targetId);
        setSelectedResume(detail);
      } else {
        setSelectedResume(null);
      }
    } catch (err) {
      setError(err.message || "Could not load resumes.");
    } finally {
      setLoadingList(false);
    }
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const handleUploadFile = async (file) => {
    if (!file) return;
    setError("");
    const ext = file.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx"].includes(ext)) {
      setError("Unsupported file type. Please upload a .pdf or .docx resume.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("File exceeds the 10 MB upload limit.");
      return;
    }

    setUploading(true);
    try {
      const created = await api.uploadResume(file);
      await loadResumes(created.id);
    } catch (err) {
      setError(err.message || "Resume upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id) => {
    setError("");
    try {
      await api.deleteResume(id);
      await loadResumes();
    } catch (err) {
      setError(err.message || "Failed to delete resume.");
    }
  };

  const handleSelectResume = async (id) => {
    setError("");
    try {
      const detail = await api.getResume(id);
      setSelectedResume(detail);
    } catch (err) {
      setError(err.message || "Could not load resume details.");
    }
  };

  const profile = selectedResume?.profile;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight">Resume Analyzer</h1>
        <p className="text-sm text-slate-400 mt-1">
          Upload PDF or DOCX resumes to extract verified contact details, skills, education,
          experience, and projects.
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Drag and Drop Uploader */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          const file = e.dataTransfer.files?.[0];
          handleUploadFile(file);
        }}
        onClick={() => fileInputRef.current?.click()}
        className={`cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition-colors ${
          dragging
            ? "border-indigo-400 bg-indigo-500/10"
            : "border-slate-700 bg-navy-900/50 hover:border-indigo-500/60"
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx"
          className="hidden"
          onChange={(e) => {
            handleUploadFile(e.target.files?.[0]);
            e.target.value = "";
          }}
        />
        <div className="mx-auto h-12 w-12 rounded-xl bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center mb-3">
          {uploading ? (
            <Loader2 className="h-6 w-6 text-indigo-400 animate-spin" />
          ) : (
            <UploadCloud className="h-6 w-6 text-indigo-400" />
          )}
        </div>
        <div className="text-sm font-medium text-white">
          {uploading
            ? "Extracting text and NLP entities..."
            : "Drop a PDF or DOCX resume here, or click to browse"}
        </div>
        <div className="text-xs text-slate-400 mt-1">Maximum file size: 10 MB</div>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Uploaded Resumes List */}
        <div className="lg:col-span-4 card-surface rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">Uploaded Resumes ({resumes.length})</h2>
          </div>

          {loadingList ? (
            <div className="text-xs text-slate-400 py-8 text-center">Loading resumes...</div>
          ) : resumes.length === 0 ? (
            <div className="text-xs text-slate-500 py-8 text-center">
              No resumes uploaded yet.
            </div>
          ) : (
            <div className="space-y-2 max-h-[540px] overflow-y-auto pr-1">
              {resumes.map((r) => {
                const active = selectedResume?.id === r.id;
                return (
                  <div
                    key={r.id}
                    onClick={() => handleSelectResume(r.id)}
                    className={`cursor-pointer rounded-lg border p-3 transition-colors ${
                      active
                        ? "border-indigo-500/50 bg-indigo-500/10"
                        : "border-slate-800 bg-navy-950/60 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <div className="text-sm font-medium text-white truncate">
                          {r.candidate_name || r.filename}
                        </div>
                        <div className="text-xs text-slate-400 truncate">{r.filename}</div>
                        <div className="text-[11px] text-slate-500 mt-1">
                          {r.technical_skills_count} tech · {r.soft_skills_count} soft skills
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(r.id);
                        }}
                        className="p-1.5 text-slate-500 hover:text-rose-400 rounded"
                        aria-label={`Delete ${r.filename}`}
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Extracted Profile Details */}
        <div className="lg:col-span-8 space-y-4">
          {!selectedResume || !profile ? (
            <div className="card-surface rounded-xl p-10 text-center text-sm text-slate-400">
              Select or upload a resume to inspect extracted candidate information.
            </div>
          ) : (
            <div className="card-surface rounded-xl p-6 space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
                <div>
                  <h2 className="text-lg font-bold text-white">
                    {profile.candidate_name || "Candidate Name Unavailable"}
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    File: {selectedResume.filename} ({selectedResume.file_type.toUpperCase()})
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => api.downloadSkillSummaryCsv(selectedResume.id)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-navy-950 hover:border-indigo-500 px-3 py-2 text-xs font-medium text-slate-200"
                >
                  <Download className="h-3.5 w-3.5" />
                  <span>Export Skill Summary CSV</span>
                </button>
              </div>

              {/* Contact & Experience Meta */}
              <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
                <div className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <User className="h-3.5 w-3.5" />
                    <span>Name</span>
                  </div>
                  <div className="text-sm font-medium text-white mt-1 truncate">
                    {profile.candidate_name || <span className="text-slate-500 italic">Unavailable</span>}
                  </div>
                </div>

                <div className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Mail className="h-3.5 w-3.5" />
                    <span>Email</span>
                  </div>
                  <div className="text-sm font-medium text-white mt-1 truncate">
                    {profile.email || <span className="text-slate-500 italic">Unavailable</span>}
                  </div>
                </div>

                <div className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Phone className="h-3.5 w-3.5" />
                    <span>Phone</span>
                  </div>
                  <div className="text-sm font-medium text-white mt-1 truncate">
                    {profile.phone || <span className="text-slate-500 italic">Unavailable</span>}
                  </div>
                </div>

                <div className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Briefcase className="h-3.5 w-3.5" />
                    <span>Parsed Experience</span>
                  </div>
                  <div className="text-sm font-medium text-white mt-1">
                    {profile.experience_years !== null && profile.experience_years !== undefined ? (
                      `${profile.experience_years} years`
                    ) : (
                      <span className="text-slate-500 italic">Unavailable</span>
                    )}
                  </div>
                </div>
              </div>

              {profile.unavailable_fields?.length > 0 && (
                <div className="rounded-lg border border-slate-700/80 bg-slate-900/50 px-3.5 py-2.5 text-xs text-slate-300">
                  <span className="font-medium text-slate-200">Fields not found in document: </span>
                  {profile.unavailable_fields.map((f) => FIELD_LABELS[f] || f).join(", ")}.
                </div>
              )}

              {/* Categorized Skills */}
              <div className="space-y-3">
                <h3 className="text-sm font-semibold text-white">Extracted Skills by Category</h3>
                {Object.keys(profile.categorized_skills || {}).length > 0 ? (
                  <div className="grid sm:grid-cols-2 gap-3">
                    {Object.entries(profile.categorized_skills).map(([cat, list]) => (
                      <div
                        key={cat}
                        className="rounded-lg border border-slate-800 bg-navy-950/60 p-3"
                      >
                        <div className="text-xs font-medium text-indigo-300 mb-2">{cat}</div>
                        <div className="flex flex-wrap gap-1.5">
                          {list.map((skill) => (
                            <span
                              key={skill}
                              className="px-2 py-0.5 rounded bg-indigo-500/15 border border-indigo-500/25 text-xs text-indigo-100"
                            >
                              {skill}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-xs text-slate-500 italic">No taxonomy skills detected.</div>
                )}
              </div>

              {/* Education */}
              <div className="space-y-2">
                <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                  <GraduationCap className="h-4 w-4 text-indigo-400" />
                  <span>Education</span>
                </h3>
                {profile.education?.length > 0 ? (
                  <ul className="space-y-1.5 text-xs text-slate-300">
                    {profile.education.map((edu, i) => (
                      <li key={i} className="rounded-lg bg-navy-950/60 border border-slate-800 px-3 py-2">
                        {edu.degree}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-xs text-slate-500 italic">Education details unavailable.</p>
                )}
              </div>

              {/* Work Experience */}
              <div className="space-y-2">
                <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                  <Briefcase className="h-4 w-4 text-indigo-400" />
                  <span>Work Experience</span>
                </h3>
                {profile.experience?.length > 0 ? (
                  <div className="space-y-2">
                    {profile.experience.map((exp, i) => (
                      <div key={i} className="rounded-lg bg-navy-950/60 border border-slate-800 p-3">
                        <div className="text-xs font-semibold text-slate-100">{exp.headline}</div>
                        {exp.highlights?.length > 0 && (
                          <ul className="mt-1.5 space-y-1 list-disc list-inside text-xs text-slate-400">
                            {exp.highlights.slice(0, 4).map((h, idx) => (
                              <li key={idx}>{h}</li>
                            ))}
                          </ul>
                        )}
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic">Work experience section unavailable.</p>
                )}
              </div>

              {/* Projects & Certifications */}
              <div className="grid sm:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                    <FolderGit2 className="h-4 w-4 text-indigo-400" />
                    <span>Projects</span>
                  </h3>
                  {profile.projects?.length > 0 ? (
                    <ul className="space-y-1.5 text-xs text-slate-300">
                      {profile.projects.map((p, i) => (
                        <li
                          key={i}
                          className="rounded-lg bg-navy-950/60 border border-slate-800 px-3 py-2"
                        >
                          {p}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No projects section found.</p>
                  )}
                </div>

                <div className="space-y-2">
                  <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                    <Award className="h-4 w-4 text-indigo-400" />
                    <span>Certifications</span>
                  </h3>
                  {profile.certifications?.length > 0 ? (
                    <ul className="space-y-1.5 text-xs text-slate-300">
                      {profile.certifications.map((c, i) => (
                        <li
                          key={i}
                          className="rounded-lg bg-navy-950/60 border border-slate-800 px-3 py-2"
                        >
                          {c}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No certifications detected.</p>
                  )}
                </div>
              </div>

              {/* Raw Extracted Text Preview */}
              <details className="rounded-lg border border-slate-800 bg-navy-950/60 p-3">
                <summary className="cursor-pointer text-xs font-medium text-slate-300 flex items-center gap-2">
                  <FileText className="h-3.5 w-3.5 text-slate-400" />
                  <span>View Raw Extracted Document Text</span>
                </summary>
                <pre className="mt-3 text-xs text-slate-400 whitespace-pre-wrap font-mono max-h-60 overflow-y-auto">
                  {selectedResume.raw_text}
                </pre>
              </details>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
