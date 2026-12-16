import React, { useState } from "react";
import { AlertCircle, CheckCircle2, KeyRound, Loader2, Save, User } from "lucide-react";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

const WEIGHT_FIELDS = [
  { key: "skill_overlap", label: "Skill Overlap" },
  { key: "semantic_similarity", label: "Semantic Similarity (SBERT)" },
  { key: "tfidf_cosine", label: "TF-IDF Cosine Similarity" },
  { key: "experience", label: "Experience Alignment" },
  { key: "education", label: "Education Alignment" },
];

export default function ProfileSettingsPage() {
  const { user, setUser } = useAuth();
  const [profileForm, setProfileForm] = useState({
    full_name: user?.full_name || "",
    organization: user?.organization || "",
    role_title: user?.role_title || "",
  });
  const [weights, setWeights] = useState(
    user?.default_weights || {
      skill_overlap: 0.35,
      semantic_similarity: 0.3,
      tfidf_cosine: 0.15,
      experience: 0.12,
      education: 0.08,
    }
  );
  const [pwForm, setPwForm] = useState({ current_password: "", new_password: "" });
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPw, setSavingPw] = useState(false);
  const [feedback, setFeedback] = useState({ type: "", message: "" });

  const totalWeight = Object.values(weights).reduce((a, b) => a + Number(b || 0), 0);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setFeedback({ type: "", message: "" });
    setSavingProfile(true);
    try {
      const updated = await api.updateMe({
        ...profileForm,
        default_weights: weights,
      });
      setUser(updated);
      setWeights(updated.default_weights);
      setFeedback({ type: "success", message: "Profile and default matching weights saved." });
    } catch (err) {
      setFeedback({ type: "error", message: err.message || "Failed to update settings." });
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setFeedback({ type: "", message: "" });
    setSavingPw(true);
    try {
      await api.changePassword(pwForm);
      setPwForm({ current_password: "", new_password: "" });
      setFeedback({ type: "success", message: "Password updated successfully." });
    } catch (err) {
      setFeedback({ type: "error", message: err.message || "Password change failed." });
    } finally {
      setSavingPw(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight">Profile &amp; Settings</h1>
        <p className="text-sm text-slate-400 mt-1">
          Manage your account details, default matching engine weights, and security credentials.
        </p>
      </div>

      {feedback.message && (
        <div
          className={`flex items-start gap-2.5 rounded-xl border p-3.5 text-sm ${
            feedback.type === "success"
              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-200"
              : "border-rose-500/30 bg-rose-500/10 text-rose-200"
          }`}
        >
          {feedback.type === "success" ? (
            <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5 text-emerald-400" />
          ) : (
            <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-400" />
          )}
          <span>{feedback.message}</span>
        </div>
      )}

      <form onSubmit={handleSaveProfile} className="card-surface rounded-xl p-6 space-y-6">
        <div className="flex items-center gap-2 text-base font-semibold text-white">
          <User className="h-4 w-4 text-indigo-400" />
          <span>Account Information</span>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Full Name</label>
            <input
              type="text"
              required
              minLength={2}
              value={profileForm.full_name}
              onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Email</label>
            <input
              type="email"
              disabled
              value={user?.email || ""}
              className="w-full rounded-lg border border-slate-800 bg-navy-950/50 px-3.5 py-2.5 text-sm text-slate-500 cursor-not-allowed"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Organization</label>
            <input
              type="text"
              value={profileForm.organization}
              onChange={(e) => setProfileForm({ ...profileForm, organization: e.target.value })}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Role Title</label>
            <input
              type="text"
              value={profileForm.role_title}
              onChange={(e) => setProfileForm({ ...profileForm, role_title: e.target.value })}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            />
          </div>
        </div>

        <div className="pt-4 border-t border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">Default Matching Weights</h2>
            <span className="text-xs font-mono text-indigo-300">
              Normalized to 100% on save
            </span>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {WEIGHT_FIELDS.map(({ key, label }) => (
              <div key={key} className="rounded-lg bg-navy-950/70 border border-slate-800 p-3">
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="text-slate-300">{label}</span>
                  <span className="font-mono text-white">
                    {totalWeight > 0 ? Math.round((weights[key] / totalWeight) * 100) : 0}%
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

        <button
          type="submit"
          disabled={savingProfile}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-60 px-5 py-2.5 text-sm font-semibold text-white"
        >
          {savingProfile ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
          <span>Save Profile &amp; Weights</span>
        </button>
      </form>

      <form onSubmit={handleChangePassword} className="card-surface rounded-xl p-6 space-y-4">
        <div className="flex items-center gap-2 text-base font-semibold text-white">
          <KeyRound className="h-4 w-4 text-indigo-400" />
          <span>Update Password</span>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              Current Password
            </label>
            <input
              type="password"
              required
              value={pwForm.current_password}
              onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">
              New Password (min 8 chars)
            </label>
            <input
              type="password"
              required
              minLength={8}
              value={pwForm.new_password}
              onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
              className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={savingPw}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-navy-950 hover:border-indigo-500 px-4 py-2 text-sm font-medium text-white"
        >
          {savingPw && <Loader2 className="h-4 w-4 animate-spin" />}
          <span>Change Password</span>
        </button>
      </form>
    </div>
  );
}
