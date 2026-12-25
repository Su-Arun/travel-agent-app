export type Stay = {
  hotel_id: string; hotel_name: string; website: string | null; currency: string;
  average_nightly_minor: number; total_minor: number; availability_as_of: string;
  room_name: string; city?: string; distance_m?: number; check_in?: string; check_out?: string;
};
export type Place = { place_id: string; name: string; rating: number | null; maps_url: string | null };
export type SearchResult = {
  outcome: string;
  city_choices: { city_id: string; name: string; region: string; country: string }[];
  matches: Stay[]; above_budget: Stay[]; nearby: Stay[]; other_dates: Stay[];
  places: { status: string; items: Place[] };
};

export type Unit = "mi" | "km";

// Miles for the few places that use them on roads, kilometres elsewhere; the traveller can switch.
export function defaultUnit(): Unit {
  const saved = localStorage.getItem("unit");
  if (saved === "mi" || saved === "km") return saved;
  const region = new Intl.Locale(navigator.language).maximize().region ?? "";
  return ["US", "GB", "LR", "MM"].includes(region) ? "mi" : "km";
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail ?? "error");
  return response.json();
}

export const search = (params: Record<string, string>) =>
  request<SearchResult>(
    // Empty fields are left out, so optional ones stay unset.
    `/api/stays/search?${new URLSearchParams(Object.entries(params).filter(([, v]) => v !== ""))}`);

export const sendMessage = (chatId: string, text: string, unit: Unit) =>
  request<{ text: string; cards: SearchResult[] }>(`/api/chats/${chatId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, unit }),
  });
