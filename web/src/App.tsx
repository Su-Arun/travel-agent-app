import { type FormEvent, useState } from "react";
import { defaultUnit, search, sendMessage, type SearchResult, type Unit } from "./api";
import Results from "./Results";

const chatId = crypto.randomUUID();
type Turn = { from: "You" | "Travel Agent"; text: string; cards: SearchResult[] };

export default function App() {
  const [result, setResult] = useState<SearchResult>();
  const [turns, setTurns] = useState<Turn[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [unit, setUnit] = useState<Unit>(defaultUnit);

  async function run(event: FormEvent<HTMLFormElement>, action: (data: Record<string, string>) => Promise<void>) {
    event.preventDefault();
    const data: Record<string, string> = {};
    new FormData(event.currentTarget).forEach((value, key) => { data[key] = String(value); });
    setBusy(true);
    setError("");
    try {
      await action(data);
    } catch (e) {
      setError(`Something went wrong (${(e as Error).message}).`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Travel Agent</h1>
      <p>Hotel search and recommendations. Travel Agent does not take bookings.</p>
      <label>Distances
        <select value={unit} onChange={(e) => {
          localStorage.setItem("unit", e.target.value);
          setUnit(e.target.value as Unit);
        }}>
          <option value="mi">Miles</option>
          <option value="km">Kilometres</option>
        </select>
      </label>

      <form onSubmit={(e) => run(e, async (d) => setResult(await search(d)))}>
        <label>City <input name="city" required minLength={2} /></label>
        <label>Check in <input name="check_in" type="date" required /></label>
        <label>Check out <input name="check_out" type="date" required /></label>
        <label>Guests <input name="guests" type="number" min={1} max={20} defaultValue={2} required /></label>
        <label>Bedrooms
          <select name="bedrooms" defaultValue="2">
            <option value="0">Studio</option>
            {[1, 2, 3, 4].map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
        </label>
        <label>Unit type
          <select name="lockoff">
            <option value="">Either</option>
            <option value="false">Single unit</option>
            <option value="true">Lock-off</option>
          </select>
        </label>
        <button disabled={busy}>Find a stay</button>
      </form>
      {result?.city_choices.map((c) => <p key={c.city_id}>Did you mean {c.name}, {c.region}, {c.country}?</p>)}
      {result && <Results data={result} unit={unit} />}

      <h2>Ask Travel Agent</h2>
      <div aria-live="polite">
        {turns.map((t, i) => (
          <div key={i}>
            <p><strong>{t.from}:</strong> {t.text}</p>
            {t.cards.map((c, j) => <Results key={j} data={c} unit={unit} />)}
          </div>
        ))}
      </div>
      <form onSubmit={(e) => {
        const form = e.currentTarget;
        run(e, async ({ message }) => {
          const reply = await sendMessage(chatId, message, unit);
          setTurns((t) => [...t, { from: "You", text: message, cards: [] }, { from: "Travel Agent", ...reply }]);
          form.reset();
        });
      }}>
        <label>Message <input name="message" required maxLength={2000} /></label>
        <button disabled={busy}>Send</button>
      </form>
      {error && <p role="alert">{error}</p>}
    </main>
  );
}
