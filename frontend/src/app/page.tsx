"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  Plus,
  Users,
  Activity,
  CheckCircle2,
  Globe,
  Terminal,
  Settings,
  RefreshCw,
  Trash2,
} from "lucide-react";
import {
  API_BASE,
  Account,
  BookingLog,
  CatalogResponse,
  ProxyIP,
  api,
} from "@/lib/api";
import { AccountsTable } from "@/components/AccountsTable";
import { AddAccountModal } from "@/components/AddAccountModal";
import { CookieUploadModal } from "@/components/CookieUploadModal";
import { IsraelFlag } from "@/components/FlagBadge";

type TabKey = "accounts" | "proxies" | "logs" | "settings";

export default function DashboardPage() {
  const [tab, setTab] = useState<TabKey>("accounts");
  const [catalog, setCatalog] = useState<CatalogResponse | null>(null);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [proxies, setProxies] = useState<ProxyIP[]>([]);
  const [logs, setLogs] = useState<BookingLog[]>([]);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [cookieAccount, setCookieAccount] = useState<Account | null>(null);
  const [toast, setToast] = useState<string>("");

  // Proxy form
  const [newProxyLabel, setNewProxyLabel] = useState("");
  const [newProxyIp, setNewProxyIp] = useState("");
  const [newProxyCity, setNewProxyCity] = useState("Tel Aviv");
  const [newProxyUrl, setNewProxyUrl] = useState("");

  // Settings form
  const [tgToken, setTgToken] = useState("");
  const [tgChatId, setTgChatId] = useState("");
  const [hasTgToken, setHasTgToken] = useState(false);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(""), 3500);
  };

  const refreshAll = useCallback(async () => {
    try {
      const [cat, accs, prx, lgs, stg] = await Promise.all([
        api.getCatalog(),
        api.listAccounts(),
        api.listProxies(),
        api.listLogs(),
        api.getSettings(),
      ]);
      setCatalog(cat);
      setAccounts(accs);
      setProxies(prx);
      setLogs(lgs);
      setTgChatId(stg.telegram_chat_id || "");
      setHasTgToken(stg.has_telegram_token);
    } catch {
      // backend starting up
    }
  }, []);

  useEffect(() => {
    refreshAll();
    const timer = setInterval(refreshAll, 8000);

    // Live SSE log stream
    const ev = new EventSource(`${API_BASE}/logs/stream`);
    ev.onmessage = (msg) => {
      try {
        const entry = JSON.parse(msg.data) as BookingLog;
        setLogs((prev) => [entry, ...prev.slice(0, 99)]);
      } catch {
        // ignore keepalive
      }
    };

    return () => {
      clearInterval(timer);
      ev.close();
    };
  }, [refreshAll]);

  const withBusy = async (id: number, fn: () => Promise<unknown>, successText?: string) => {
    setBusyId(id);
    try {
      await fn();
      await refreshAll();
      if (successText) showToast(successText);
    } catch (err) {
      showToast(err instanceof Error ? err.message : "حدث خطأ");
    } finally {
      setBusyId(null);
    }
  };

  const activeMonitors = accounts.filter((a) => a.monitor_status === "running").length;
  const bookedCount = accounts.filter((a) => a.monitor_status === "booked").length;
  const uniqueIps = new Set(accounts.map((a) => a.assigned_ip).filter(Boolean)).size;

  const handleAddProxy = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createProxy({
        label: newProxyLabel || "Israel Proxy",
        ip_address: newProxyIp,
        city: newProxyCity,
        protocol: "http",
        proxy_url: newProxyUrl,
      });
      setNewProxyLabel("");
      setNewProxyIp("");
      setNewProxyUrl("");
      await refreshAll();
      showToast("تمت إضافة البروكسي الإسرائيلي بنجاح 🇮🇱");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "تعذر إضافة البروكسي");
    }
  };

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.updateSettings({
        telegram_bot_token: tgToken,
        telegram_chat_id: tgChatId,
        auto_rotate_ips: true,
        default_rotate_minutes: 15,
      });
      setTgToken("");
      await refreshAll();
      showToast("تم حفظ إعدادات Telegram بنجاح");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "تعذر حفظ الإعدادات");
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 sm:px-6 py-3.5">
          <div className="flex items-center gap-3">
            <img
              src="/logo.png"
              alt="PermitFlow Logo"
              className="h-10 w-10 object-contain drop-shadow-sm"
            />
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-lg font-extrabold tracking-tight text-slate-900">
                  PermitFlow
                </h1>
                <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-[11px] font-bold text-indigo-700 ring-1 ring-indigo-200">
                  MyVisit &amp; المنسق
                </span>
              </div>
              <p className="text-xs text-slate-500">
                منصة المواعيد الإدارية وتصاريح العبور — بفحص وحجز أوتوماتيك
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              onClick={refreshAll}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              تحديث
            </button>
            <button
              onClick={() => setShowAddModal(true)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white shadow-sm hover:bg-indigo-700 transition"
            >
              <Plus className="w-4 h-4" />
              إضافة حساب جديد
            </button>
          </div>
        </div>
      </header>

      {/* Toast Notification */}
      {toast && (
        <div className="fixed bottom-5 left-5 z-50 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-semibold text-white shadow-lg">
          {toast}
        </div>
      )}

      <main className="mx-auto max-w-7xl px-4 sm:px-6 py-6 space-y-6">
        {/* KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">إجمالي الحسابات</span>
              <div className="rounded-xl bg-indigo-50 p-2 text-indigo-600">
                <Users className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 text-2xl font-extrabold text-slate-900">{accounts.length}</div>
          </div>

          <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">حسابات قيد الفحص الآن</span>
              <div className="rounded-xl bg-emerald-50 p-2 text-emerald-600">
                <Activity className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 text-2xl font-extrabold text-emerald-600">{activeMonitors}</div>
          </div>

          <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">مواعيد / تصاريح محجوزة</span>
              <div className="rounded-xl bg-violet-50 p-2 text-violet-600">
                <CheckCircle2 className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 text-2xl font-extrabold text-slate-900">{bookedCount}</div>
          </div>

          <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">IPs إسرائيلية فريدة نشطة</span>
              <div className="rounded-xl bg-sky-50 p-2 text-sky-600">
                <IsraelFlag className="w-5 h-3.5" />
              </div>
            </div>
            <div className="mt-2 text-2xl font-extrabold text-sky-700">{uniqueIps}</div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3">
          {[
            { id: "accounts", label: "الحسابات والمراقبة", icon: Users },
            { id: "proxies", label: "مجمع الـ IP الإسرائيلي 🇮🇱", icon: Globe },
            { id: "logs", label: "السجلات المباشرة (Live Logs)", icon: Terminal },
            { id: "settings", label: "الإعدادات و Telegram", icon: Settings },
          ].map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id as TabKey)}
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition ${
                  active
                    ? "bg-indigo-600 text-white shadow-sm"
                    : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-50"
                }`}
              >
                <Icon className="w-4 h-4" />
                {item.label}
              </button>
            );
          })}
        </div>

        {/* Tab Contents */}
        {tab === "accounts" && (
          <AccountsTable
            accounts={accounts}
            busyId={busyId}
            onStart={(id) => withBusy(id, () => api.startMonitor(id), "تم تشغيل الفحص التلقائي")}
            onStop={(id) => withBusy(id, () => api.stopMonitor(id), "تم إيقاف الفحص")}
            onCheckNow={(id) => withBusy(id, () => api.checkNow(id), "تم تنفيذ فحص فوري")}
            onRotateIp={(id) =>
              withBusy(id, () => api.rotateIp(id), "تم تغيير الـ IP الإسرائيلي بنجاح 🇮🇱")
            }
            onOpenCookies={(acc) => setCookieAccount(acc)}
            onTestSession={(id) =>
              withBusy(id, async () => {
                const res = await api.testSession(id);
                showToast(res.message);
              })
            }
            onDelete={(id) => withBusy(id, () => api.deleteAccount(id), "تم حذف الحساب")}
          />
        )}

        {tab === "proxies" && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <form
              onSubmit={handleAddProxy}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 h-fit"
            >
              <div className="flex items-center gap-2">
                <IsraelFlag className="w-5 h-3.5" />
                <h3 className="text-sm font-bold text-slate-900">إضافة IP / بروكسي إسرائيلي</h3>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">الاسم</label>
                <input
                  value={newProxyLabel}
                  onChange={(e) => setNewProxyLabel(e.target.value)}
                  placeholder="Bezeq IL Residential"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">عنوان الـ IP *</label>
                <input
                  required
                  value={newProxyIp}
                  onChange={(e) => setNewProxyIp(e.target.value)}
                  placeholder="185.107.56.99"
                  dir="ltr"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-mono"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">المدينة</label>
                <input
                  value={newProxyCity}
                  onChange={(e) => setNewProxyCity(e.target.value)}
                  placeholder="Tel Aviv"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  رابط البروكسي (اختياري)
                </label>
                <input
                  value={newProxyUrl}
                  onChange={(e) => setNewProxyUrl(e.target.value)}
                  placeholder="http://user:pass@il-proxy:8080"
                  dir="ltr"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-mono"
                />
              </div>
              <button
                type="submit"
                className="w-full rounded-xl bg-indigo-600 py-2.5 text-xs font-bold text-white hover:bg-indigo-700"
              >
                إضافة إلى المجمع الإسرائيلي
              </button>
            </form>

            <div className="lg:col-span-2 rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
              <table className="w-full text-right text-xs">
                <thead className="bg-slate-50 border-b border-slate-100 text-slate-500">
                  <tr>
                    <th className="px-4 py-3">العلم والـ IP</th>
                    <th className="px-4 py-3">المدينة / المزود</th>
                    <th className="px-4 py-3">الحالة</th>
                    <th className="px-4 py-3 text-center">حذف</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {proxies.map((p) => (
                    <tr key={p.id} className="hover:bg-slate-50/70">
                      <td className="px-4 py-3">
                        <div className="inline-flex items-center gap-2 font-mono font-bold text-slate-900">
                          <IsraelFlag className="w-5 h-3.5" />
                          <span dir="ltr">{p.ip_address}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-slate-600">
                        {p.city} — {p.label}
                      </td>
                      <td className="px-4 py-3">
                        {p.assigned_account_id ? (
                          <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700">
                            مخصص للحساب #{p.assigned_account_id}
                          </span>
                        ) : (
                          <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700">
                            متاح للتخصيص
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <button
                          onClick={async () => {
                            await api.deleteProxy(p.id);
                            refreshAll();
                          }}
                          className="rounded-lg p-1 text-rose-500 hover:bg-rose-50"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === "logs" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h3 className="text-sm font-bold text-slate-900">سجل العمليات المباشر</h3>
            <div className="max-h-[460px] overflow-y-auto divide-y divide-slate-100">
              {logs.length === 0 ? (
                <p className="py-8 text-center text-xs text-slate-400">لا توجد سجلات حتى الآن.</p>
              ) : (
                logs.map((log) => (
                  <div key={log.id} className="py-2.5 flex items-center justify-between gap-4 text-xs">
                    <div className="flex items-center gap-2.5">
                      <span
                        className={`h-2 w-2 rounded-full shrink-0 ${
                          log.level === "success"
                            ? "bg-emerald-500"
                            : log.level === "error"
                            ? "bg-rose-500"
                            : log.level === "warning"
                            ? "bg-amber-500"
                            : "bg-indigo-500"
                        }`}
                      />
                      <span className="font-bold text-slate-800">{log.account_name}</span>
                      <span className="text-slate-600">{log.message}</span>
                    </div>
                    <div className="flex items-center gap-2 shrink-0 text-[11px] text-slate-400">
                      {log.ip_used && (
                        <span className="inline-flex items-center gap-1 font-mono bg-slate-100 px-2 py-0.5 rounded text-slate-600">
                          🇮🇱 {log.ip_used}
                        </span>
                      )}
                      <span dir="ltr">
                        {new Date(log.created_at).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {tab === "settings" && (
          <form
            onSubmit={handleSaveSettings}
            className="max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4"
          >
            <h3 className="text-sm font-bold text-slate-900">إعدادات تنبيهات Telegram</h3>
            <p className="text-xs text-slate-500">
              عند توفر موعد أو إتمام حجز أوتوماتيك، يرسل النظام تنبيهاً فورياً على Telegram.
            </p>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Telegram Bot Token {hasTgToken && "(محفوظ حالياً)"}
              </label>
              <input
                type="password"
                value={tgToken}
                onChange={(e) => setTgToken(e.target.value)}
                placeholder="123456789:AAH..."
                dir="ltr"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-mono"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Telegram Chat ID
              </label>
              <input
                value={tgChatId}
                onChange={(e) => setTgChatId(e.target.value)}
                placeholder="-1001234567890"
                dir="ltr"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-mono"
              />
            </div>
            <button
              type="submit"
              className="rounded-xl bg-indigo-600 px-5 py-2 text-xs font-bold text-white hover:bg-indigo-700"
            >
              حفظ الإعدادات
            </button>
          </form>
        )}
      </main>

      <AddAccountModal
        open={showAddModal}
        catalog={catalog}
        onClose={() => setShowAddModal(false)}
        onCreated={() => {
          refreshAll();
          showToast("تمت إضافة الحساب وتخصيص IP إسرائيلي فريد 🇮🇱");
        }}
      />

      <CookieUploadModal
        account={cookieAccount}
        onClose={() => setCookieAccount(null)}
        onUpdated={refreshAll}
      />
    </div>
  );
}
