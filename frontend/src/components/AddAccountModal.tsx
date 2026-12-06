"use client";

import React, { useEffect, useState } from "react";
import { Info, Upload, X, ShieldCheck, ExternalLink } from "lucide-react";
import { CatalogResponse, api } from "@/lib/api";
import { IsraelFlag, JerusalemPin, PalestineFlag } from "./FlagBadge";

interface AddAccountModalProps {
  open: boolean;
  catalog: CatalogResponse | null;
  onClose: () => void;
  onCreated: () => void;
}

export function AddAccountModal({ open, catalog, onClose, onCreated }: AddAccountModalProps) {
  const [fullName, setFullName] = useState("");
  const [nationalId, setNationalId] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [originCountry, setOriginCountry] = useState("east_jerusalem");
  const [providerId, setProviderId] = useState("myvisit");
  const [center, setCenter] = useState("");
  const [category, setCategory] = useState("");
  const [cookiesRaw, setCookiesRaw] = useState("");
  const [pollInterval, setPollInterval] = useState(30);
  const [rotateInterval, setRotateInterval] = useState(15);
  const [startImmediately, setStartImmediately] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const originSpec = catalog?.origin_countries.find((c) => c.id === originCountry);
  const availableProviders = originSpec?.providers || ["myvisit"];
  const providerSpec = catalog?.providers[providerId];

  useEffect(() => {
    if (!catalog || !originSpec) return;
    const nextProvider = originSpec.providers.includes(providerId)
      ? providerId
      : originSpec.providers[0];
    setProviderId(nextProvider);
  }, [originCountry, catalog]);

  useEffect(() => {
    if (!providerSpec) return;
    if (!providerSpec.centers.includes(center)) {
      setCenter(providerSpec.centers[0] || "");
    }
    if (!providerSpec.categories.includes(category)) {
      setCategory(providerSpec.categories[0] || "");
    }
  }, [providerId, catalog]);

  if (!open || !catalog) return null;

  const handleFileRead = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    setCookiesRaw(text);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.createAccount({
        full_name: fullName,
        national_id: nationalId,
        phone,
        email,
        origin_country: originCountry,
        provider: providerId,
        center,
        category,
        cookies_raw: cookiesRaw,
        poll_interval_seconds: pollInterval,
        rotate_interval_minutes: rotateInterval,
        monitor_enabled: startImmediately,
      });
      setFullName("");
      setNationalId("");
      setPhone("");
      setEmail("");
      setCookiesRaw("");
      onCreated();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "فشل إضافة الحساب");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-sm p-4">
      <div className="w-full max-w-2xl max-h-[92vh] overflow-y-auto rounded-2xl bg-white shadow-2xl border border-slate-200">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-100 bg-white/95 backdrop-blur px-6 py-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900">إضافة حساب جديد</h2>
            <p className="text-xs text-slate-500">
              يتم تخصيص IP إسرائيلي 🇮🇱 فريد تلقائياً لكل حساب مضاف
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          {error && (
            <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-rose-700">
              {error}
            </div>
          )}

          {/* Basic Info */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                الاسم الكامل *
              </label>
              <input
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="مثال: أحمد منصور"
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                رقم الهوية / الجواز *
              </label>
              <input
                required
                value={nationalId}
                onChange={(e) => setNationalId(e.target.value)}
                placeholder="مثال: 401234567"
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                رقم الهاتف
              </label>
              <input
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="05x-xxxxxxx"
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                البريد الإلكتروني
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@example.com"
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              />
            </div>
          </div>

          {/* Origin Country */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2">
              بلد المنشأ (Origin Country) *
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              {catalog.origin_countries.map((country) => {
                const active = originCountry === country.id;
                return (
                  <button
                    type="button"
                    key={country.id}
                    onClick={() => setOriginCountry(country.id)}
                    className={`flex items-center justify-between rounded-xl border px-3.5 py-2.5 text-right transition-all ${
                      active
                        ? "border-indigo-600 bg-indigo-50/80 ring-2 ring-indigo-600/15 text-indigo-900"
                        : "border-slate-200 bg-white hover:border-slate-300 text-slate-700"
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      {country.id === "east_jerusalem" && <JerusalemPin className="w-4 h-4" />}
                      {country.id === "palestine" && <PalestineFlag className="w-5 h-3.5" />}
                      {country.id === "israel" && <IsraelFlag className="w-5 h-3.5" />}
                      <div>
                        <div className="text-xs font-bold">{country.name}</div>
                        <div className="text-[11px] text-slate-500">{country.name_ar}</div>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Booking Provider & Destination */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                المزود (Booking Provider) *
              </label>
              <select
                value={providerId}
                onChange={(e) => setProviderId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm font-medium focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              >
                {availableProviders.map((pid) => (
                  <option key={pid} value={pid}>
                    {catalog.providers[pid]?.name || pid} ({pid})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                الوجهة (Destination Country)
              </label>
              <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-100/70 px-3.5 py-2.5 text-sm text-slate-700">
                <span className="flex items-center gap-2 font-medium">
                  <IsraelFlag className="w-5 h-3.5" />
                  {originSpec?.destination_country || "Israel"}
                </span>
                {providerSpec && (
                  <a
                    href={providerSpec.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-xs text-indigo-600 hover:underline"
                  >
                    الرابط
                    <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
            </div>
          </div>

          {/* Auto-displayed Notes */}
          {(originSpec?.notes || providerSpec?.notes) && (
            <div className="rounded-xl border border-indigo-200 bg-indigo-50/70 p-3.5 text-xs text-indigo-900 space-y-1">
              <div className="flex items-center gap-1.5 font-bold text-indigo-700">
                <Info className="w-4 h-4 shrink-0" />
                ملاحظة إرشادية تلقائية (Notes)
              </div>
              {originSpec?.notes && <p className="leading-relaxed">{originSpec.notes}</p>}
              {providerSpec?.notes && <p className="leading-relaxed text-indigo-800/90">{providerSpec.notes}</p>}
            </div>
          )}

          {/* Visa Center & Category */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                المركز (Visa Center) *
              </label>
              <select
                value={center}
                onChange={(e) => setCenter(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              >
                {providerSpec?.centers.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                الفئة (Visa Category) *
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/15"
              >
                {providerSpec?.categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Almunasseq Android Cookie Upload */}
          {providerId === "almunasseq" && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4 space-y-2.5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-bold text-emerald-800">
                  <ShieldCheck className="w-4 h-4" />
                  رفع كوكيز تطبيق المنسق (Android App Cookies)
                </div>
                <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg bg-white px-2.5 py-1.5 text-xs font-semibold text-emerald-700 border border-emerald-200 hover:bg-emerald-50 shadow-sm">
                  <Upload className="w-3.5 h-3.5" />
                  اختر ملف (JSON / TXT / HAR)
                  <input
                    type="file"
                    accept=".json,.txt,.har"
                    onChange={handleFileRead}
                    className="hidden"
                  />
                </label>
              </div>
              <textarea
                rows={3}
                value={cookiesRaw}
                onChange={(e) => setCookiesRaw(e.target.value)}
                placeholder="الصق هنا كوكيز تطبيق المنسق (JSON أو Netscape أو HAR أو sid=...; tok=...)"
                className="w-full rounded-xl border border-emerald-200 bg-white px-3 py-2 text-xs font-mono focus:border-emerald-500 focus:outline-none"
                dir="ltr"
              />
            </div>
          )}

          {/* Monitoring & IP Rotation Settings */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 items-center pt-1">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                فحص كل (ثانية)
              </label>
              <input
                type="number"
                min={5}
                max={3600}
                value={pollInterval}
                onChange={(e) => setPollInterval(Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                تغيير الـ IP كل (دقيقة)
              </label>
              <input
                type="number"
                min={1}
                max={1440}
                value={rotateInterval}
                onChange={(e) => setRotateInterval(Number(e.target.value))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-sm"
              />
            </div>
            <label className="flex items-center gap-2.5 pt-5 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={startImmediately}
                onChange={(e) => setStartImmediately(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span className="text-xs font-semibold text-slate-700">
                تشغيل الفحص والحجز فوراً
              </span>
            </label>
          </div>

          <div className="flex items-center justify-end gap-3 border-t border-slate-100 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              إلغاء
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-xl bg-indigo-600 px-5 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
            >
              {submitting ? "جاري الحفظ..." : "إضافة الحساب وتخصيص IP 🇮🇱"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
