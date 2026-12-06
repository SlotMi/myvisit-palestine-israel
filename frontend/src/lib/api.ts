export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";

export interface ProviderSpec {
  id: string;
  name: string;
  url: string;
  requires_cookies: boolean;
  centers: string[];
  categories: string[];
  notes: string;
}

export interface OriginCountrySpec {
  id: string;
  name: string;
  name_ar: string;
  flag: string;
  destination_country: string;
  providers: string[];
  notes: string;
}

export interface CatalogResponse {
  origin_countries: OriginCountrySpec[];
  providers: Record<string, ProviderSpec>;
}

export interface Account {
  id: number;
  full_name: string;
  national_id: string;
  phone: string;
  email: string;
  origin_country: string;
  provider: string;
  destination_country: string;
  center: string;
  category: string;
  notes: string;
  cookie_format: string;
  cookie_count: number;
  has_cookies: boolean;
  session_status: string;
  assigned_ip: string;
  ip_country_code: string;
  ip_city: string;
  rotate_interval_minutes: number;
  last_ip_rotated_at: string | null;
  monitor_enabled: boolean;
  monitor_status: string;
  poll_interval_seconds: number;
  target_date_from: string;
  target_date_to: string;
  last_checked_at: string | null;
  booked_slot_info: string;
  created_at: string;
}

export interface ProxyIP {
  id: number;
  label: string;
  ip_address: string;
  country_code: string;
  city: string;
  protocol: string;
  is_active: boolean;
  assigned_account_id: number | null;
  created_at: string;
}

export interface BookingLog {
  id: number;
  account_id: number | null;
  account_name: string;
  provider: string;
  level: string;
  message: string;
  ip_used: string;
  created_at: string;
}

export interface AppSettings {
  has_telegram_token: boolean;
  telegram_chat_id: string;
  auto_rotate_ips: boolean;
  default_rotate_minutes: number;
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...init?.headers,
    },
  });
  if (!res.ok) {
    let msg = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      msg = data.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  getCatalog: () => apiFetch<CatalogResponse>("/catalog"),
  listAccounts: () => apiFetch<Account[]>("/accounts"),
  createAccount: (payload: Record<string, unknown>) =>
    apiFetch<Account>("/accounts", { method: "POST", body: JSON.stringify(payload) }),
  deleteAccount: (id: number) =>
    apiFetch<void>(`/accounts/${id}`, { method: "DELETE" }),
  uploadCookiesText: (id: number, raw_content: string) =>
    apiFetch(`/accounts/${id}/cookies`, {
      method: "POST",
      body: JSON.stringify({ raw_content }),
    }),
  uploadCookiesFile: (id: number, file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return apiFetch(`/accounts/${id}/cookies/file`, { method: "POST", body: fd });
  },
  testSession: (id: number) =>
    apiFetch<{ valid: boolean; status: string; message: string }>(
      `/accounts/${id}/test-session`,
      { method: "POST" }
    ),
  rotateIp: (id: number) =>
    apiFetch<{ assigned_ip: string; ip_city: string }>(`/accounts/${id}/rotate-ip`, {
      method: "POST",
    }),
  startMonitor: (id: number) =>
    apiFetch(`/accounts/${id}/monitor/start`, { method: "POST" }),
  stopMonitor: (id: number) =>
    apiFetch(`/accounts/${id}/monitor/stop`, { method: "POST" }),
  checkNow: (id: number) =>
    apiFetch(`/accounts/${id}/monitor/check-now`, { method: "POST" }),
  listProxies: () => apiFetch<ProxyIP[]>("/proxies"),
  createProxy: (payload: Record<string, unknown>) =>
    apiFetch<ProxyIP>("/proxies", { method: "POST", body: JSON.stringify(payload) }),
  deleteProxy: (id: number) =>
    apiFetch<void>(`/proxies/${id}`, { method: "DELETE" }),
  listLogs: () => apiFetch<BookingLog[]>("/logs"),
  getSettings: () => apiFetch<AppSettings>("/settings"),
  updateSettings: (payload: Record<string, unknown>) =>
    apiFetch("/settings", { method: "PUT", body: JSON.stringify(payload) }),
};
