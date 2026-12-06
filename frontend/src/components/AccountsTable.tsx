"use client";

import React from "react";
import {
  Play,
  Square,
  RefreshCw,
  Upload,
  Trash2,
  Zap,
  ShieldCheck,
  AlertCircle,
} from "lucide-react";
import { Account } from "@/lib/api";
import { IsraelFlag, OriginBadge } from "./FlagBadge";

interface AccountsTableProps {
  accounts: Account[];
  busyId: number | null;
  onStart: (id: number) => void;
  onStop: (id: number) => void;
  onCheckNow: (id: number) => void;
  onRotateIp: (id: number) => void;
  onOpenCookies: (account: Account) => void;
  onTestSession: (id: number) => void;
  onDelete: (id: number) => void;
}

export function AccountsTable({
  accounts,
  busyId,
  onStart,
  onStop,
  onCheckNow,
  onRotateIp,
  onOpenCookies,
  onTestSession,
  onDelete,
}: AccountsTableProps) {
  if (accounts.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
        <p className="text-sm font-semibold text-slate-700">لا توجد حسابات مضافة بعد</p>
        <p className="mt-1 text-xs text-slate-500">
          اضغط على &quot;إضافة حساب جديد&quot; لبدء مراقبة مواعيد MyVisit أو تصاريح المنسق مع تخصيص IP إسرائيلي فريد لكل حساب.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
      <table className="w-full text-right border-collapse">
        <thead>
          <tr className="border-b border-slate-100 bg-slate-50/80 text-[11px] font-bold uppercase tracking-wide text-slate-500">
            <th className="px-4 py-3.5">الحساب والهوية</th>
            <th className="px-4 py-3.5">بلد المنشأ والمزود</th>
            <th className="px-4 py-3.5">المركز والفئة</th>
            <th className="px-4 py-3.5">IP إسرائيلي فريد 🇮🇱</th>
            <th className="px-4 py-3.5">الجلسة / الكوكيز</th>
            <th className="px-4 py-3.5">حالة المراقبة</th>
            <th className="px-4 py-3.5 text-center">التحكم</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 text-xs">
          {accounts.map((acc) => {
            const isRunning = acc.monitor_status === "running";
            const isBooked = acc.monitor_status === "booked";
            const isBusy = busyId === acc.id;

            return (
              <tr key={acc.id} className="hover:bg-slate-50/70 transition-colors">
                {/* Account Name & ID */}
                <td className="px-4 py-3.5">
                  <div className="font-bold text-slate-900 text-sm">{acc.full_name}</div>
                  <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                    ID: {acc.national_id}
                  </div>
                </td>

                {/* Origin & Provider */}
                <td className="px-4 py-3.5 space-y-1.5">
                  <div>
                    <OriginBadge origin={acc.origin_country} />
                  </div>
                  <div className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                    {acc.provider === "myvisit" ? "MyVisit (PIA)" : "COGAT / Almunasseq"}
                  </div>
                </td>

                {/* Center & Category */}
                <td className="px-4 py-3.5">
                  <div className="font-semibold text-slate-800">{acc.center}</div>
                  <div className="mt-0.5 text-[11px] text-slate-500">{acc.category}</div>
                </td>

                {/* Unique Israeli IP with Flag + Rotate */}
                <td className="px-4 py-3.5">
                  <div className="inline-flex items-center gap-2 rounded-xl border border-sky-200 bg-sky-50/70 px-2.5 py-1.5">
                    <IsraelFlag className="w-5 h-3.5" />
                    <div dir="ltr" className="text-left">
                      <div className="font-mono font-bold text-slate-900 text-xs">
                        {acc.assigned_ip || "Assigning..."}
                      </div>
                      <div className="text-[10px] text-sky-700">{acc.ip_city || "Israel"}</div>
                    </div>
                    <button
                      onClick={() => onRotateIp(acc.id)}
                      disabled={isBusy}
                      title="تغيير الـ IP الإسرائيلي الآن"
                      className="mr-1 rounded-lg p-1 text-sky-700 hover:bg-sky-100 transition disabled:opacity-40"
                    >
                      <RefreshCw className={`w-3.5 h-3.5 ${isBusy ? "animate-spin" : ""}`} />
                    </button>
                  </div>
                </td>

                {/* Cookies / Session */}
                <td className="px-4 py-3.5">
                  <div className="flex flex-col gap-1.5">
                    {acc.session_status === "valid" ? (
                      <span className="inline-flex w-fit items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700 ring-1 ring-emerald-200">
                        <ShieldCheck className="w-3.5 h-3.5" />
                        {acc.provider === "almunasseq"
                          ? `نشطة (${acc.cookie_count} كوكيز)`
                          : "جاهز (MyVisit)"}
                      </span>
                    ) : (
                      <span className="inline-flex w-fit items-center gap-1 rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-700 ring-1 ring-amber-200">
                        <AlertCircle className="w-3.5 h-3.5" />
                        {acc.provider === "almunasseq" ? "بانتظار الكوكيز" : "تحتاج فحص"}
                      </span>
                    )}

                    <div className="flex items-center gap-1.5">
                      {acc.provider === "almunasseq" && (
                        <button
                          onClick={() => onOpenCookies(acc)}
                          className="inline-flex items-center gap-1 rounded-lg border border-emerald-200 bg-white px-2 py-1 text-[11px] font-semibold text-emerald-700 hover:bg-emerald-50"
                        >
                          <Upload className="w-3 h-3" />
                          رفع كوكيز
                        </button>
                      )}
                      <button
                        onClick={() => onTestSession(acc.id)}
                        disabled={isBusy}
                        className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-[11px] font-medium text-slate-600 hover:bg-slate-50"
                      >
                        فحص
                      </button>
                    </div>
                  </div>
                </td>

                {/* Monitor Status */}
                <td className="px-4 py-3.5">
                  {isRunning && (
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-2.5 py-1 text-[11px] font-bold text-indigo-700 ring-1 ring-indigo-200">
                      <span className="h-2 w-2 rounded-full bg-indigo-600 animate-ping" />
                      يفحص كل {acc.poll_interval_seconds}ث
                    </span>
                  )}
                  {isBooked && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-1 text-[11px] font-bold text-emerald-800">
                      تم الحجز: {acc.booked_slot_info}
                    </span>
                  )}
                  {!isRunning && !isBooked && (
                    <span className="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-1 text-[11px] font-semibold text-slate-600">
                      متوقف ({acc.monitor_status})
                    </span>
                  )}
                </td>

                {/* Actions */}
                <td className="px-4 py-3.5">
                  <div className="flex items-center justify-center gap-1.5">
                    {isRunning ? (
                      <button
                        onClick={() => onStop(acc.id)}
                        disabled={isBusy}
                        title="إيقاف الفحص"
                        className="inline-flex items-center gap-1 rounded-xl bg-amber-50 px-2.5 py-1.5 text-[11px] font-semibold text-amber-700 border border-amber-200 hover:bg-amber-100"
                      >
                        <Square className="w-3.5 h-3.5" />
                        إيقاف
                      </button>
                    ) : (
                      <button
                        onClick={() => onStart(acc.id)}
                        disabled={isBusy}
                        title="تشغيل الفحص والحجز التلقائي"
                        className="inline-flex items-center gap-1 rounded-xl bg-indigo-600 px-2.5 py-1.5 text-[11px] font-semibold text-white hover:bg-indigo-700 shadow-sm"
                      >
                        <Play className="w-3.5 h-3.5" />
                        تشغيل
                      </button>
                    )}

                    <button
                      onClick={() => onCheckNow(acc.id)}
                      disabled={isBusy}
                      title="فحص فوري الآن"
                      className="rounded-xl border border-slate-200 bg-white p-1.5 text-slate-600 hover:bg-slate-100"
                    >
                      <Zap className="w-3.5 h-3.5 text-indigo-600" />
                    </button>

                    <button
                      onClick={() => onDelete(acc.id)}
                      disabled={isBusy}
                      title="حذف الحساب"
                      className="rounded-xl border border-rose-200 bg-white p-1.5 text-rose-600 hover:bg-rose-50"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
