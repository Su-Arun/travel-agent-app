import type { SearchResult, Stay, Unit } from "./api";

const money = (minor: number, currency: string) =>
  new Intl.NumberFormat("en", { style: "currency", currency }).format(minor / 100);
const distance = (metres: number, unit: Unit) =>
  `${(metres / (unit === "mi" ? 1609.344 : 1000)).toFixed(1)} ${unit}`;
const safe = (url: string | null) => (url && /^https?:\/\//.test(url) ? url : undefined);

function Group({ title, stays, unit }: { title: string; stays: Stay[]; unit: Unit }) {
  if (!stays.length) return null;
  return (
    <section>
      <h3>{title}</h3>
      <ul>
        {stays.map((s) => (
          <li key={s.hotel_id + (s.check_in ?? "")}>
            <strong>{s.hotel_name}</strong>
            {` · ${s.room_name}`}
            {s.distance_m != null && ` · ${s.city}, ${distance(s.distance_m, unit)} away`}
            {s.check_in && ` · ${s.check_in} to ${s.check_out}`}
            {` · ${money(s.average_nightly_minor, s.currency)} a night`}
            <small> Updated {new Date(s.availability_as_of).toLocaleString()}. Confirm with the hotel.</small>
            {safe(s.website) && <a href={safe(s.website)} target="_blank" rel="noreferrer"> Hotel website</a>}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Results({ data, unit }: { data: SearchResult; unit: Unit }) {
  return (
    <>
      {data.outcome === "nothing_found" && <p>Nothing found. Try other dates, budget or city.</p>}
      <Group unit={unit} title="Available in our data" stays={data.matches} />
      <Group unit={unit} title="Above your budget" stays={data.above_budget} />
      <Group unit={unit} title="Nearby" stays={data.nearby} />
      <Group unit={unit} title="Other dates" stays={data.other_dates} />
      {data.places.items.length > 0 && (
        <section>
          <h3>More places (Google Maps)</h3>
          <p>Recommendations only. Availability is not known.</p>
          <ul>
            {data.places.items.map((p) => (
              <li key={p.place_id}>
                {p.name}
                {p.rating != null && ` · ${p.rating} stars`}
                {safe(p.maps_url) && <a href={safe(p.maps_url)} target="_blank" rel="noreferrer"> Open on Google Maps</a>}
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
