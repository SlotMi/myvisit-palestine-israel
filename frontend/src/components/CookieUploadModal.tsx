"use client";

import React, { useState } from "react";
import { Upload, X, CheckCircle2 } from "lucide-react";
import { Account, api } from "@/lib/api";

interface CookieUploadModalProps {
  account: Account | null;
  onClose: () => void;
  onUpdated: () => void;
}

export function CookieUploadModal({ account, onClose, onUpdated }: CookieUploadModalProps) {
  const [rawContent, setRawContent] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  if (!account) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccessMsg("");
    setLoading(true);
    try {
      if (selectedFile) {
        await api.uploadCookiesFile(account.id, selectedFile);
      } else {
        await api.uploadCookiesText(account.id, rawContent);
      }
      setSuccessMsg("تم رفع وتشفير كوكيز المنسق بنجاح!");
      onUpdated();
      setTimeout(() => {
        setRawContent("");
        setSelectedFile(null);
        setSuccessMsg("");
        onClose();
      }, 800);
    } catch (err) {
      setError(err instanceof Error ? err.message : "فشل رفع الكوكيز");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm p-4">
      <div className="w-full max-w-lg rounded-2xl bg-white shadow-2xl border border-slate-200 p-6 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              رفع كوكيز تطبيق المنسق (Android)
            </h3>
            <p className="text-xs text-slate-500">
              الحساب: {account.full_name} ({account.national_id})
            </p>
          </div>
          <button onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100">
            <X className="w-5 h-5" />
          </button>
        </div>

        {error && (
          <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs text-rose-700">
            {error}
          </div>
        )}
        {successMsg && (
          <div className="flex items-center gap-2 rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-xs text-emerald-700">
            <CheckCircle2 className="w-4 h-4" />
            {successMsg}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-emerald-200 bg-emerald-50/40 p-5 cursor-pointer hover:bg-emerald-50/70 transition">
            <Upload className="w-6 h-6 text-emerald-600 mb-1.5" />
            <span className="text-xs font-semibold text-emerald-800">
              {selectedFile ? selectedFile.name : "اضغط لاختيار ملف الكوكيز (.json / .txt / .har)"}
            </span>
            <input
              type="file"
              accept=".json,.txt,.har"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              className="hidden"
            />
          </label>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              أو الصق الكوكيز مباشرة
            </label>
            <textarea
              rows={4}
              value={rawContent}
              onChange={(e) => {
                setRawContent(e.target.value);
                if (e.target.value) setSelectedFile(null);
              }}
              placeholder='[{"name":"SESSION","value":"..."}] أو sid=123; tok=456'
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-mono focus:border-indigo-500 focus:bg-white focus:outline-none"
              dir="ltr"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              إلغاء
            </button>
            <button
              type="submit"
              disabled={loading || (!selectedFile && !rawContent.trim())}
              className="rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              {loading ? "جاري الرفع..." : "حفظ وتشفير الكوكيز"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
