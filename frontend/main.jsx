import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { interval } from "./clock.cjs";

function App() {
  const [schedule, setSchedule] = useState(null);
  const [review, setReview] = useState(null);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  async function load() {
    const res = await fetch("/schedule/");
    if (!res.ok) throw Error();
    setSchedule(await res.json());
  }
  useEffect(() => { load().catch(() => setNotice("Could not load schedule. Reload to retry.")); }, []);

  async function submit(event) {
    event.preventDefault();
    const body = new FormData(event.currentTarget);
    const csrf = document.cookie.split("; ").find(s => s.startsWith("csrftoken="));
    setBusy(true);
    setNotice("");
    try {
      const res = await fetch("/book/", {
        method: "POST", body, headers: { "X-CSRFToken": csrf?.split("=")[1] || "" }
      });
      const result = await res.json();
      if (result.error) {
        setReview(null);
        setNotice(result.error);
        await load();
      } else if (result.saved) {
        setReview(null);
        await load();
        setNotice("Duty scheduled locally. No email sent.");
      } else setReview(result);
    } catch {
      setNotice("Could not verify the result. Reload to check the schedule.");
    } finally { setBusy(false); }
  }

  if (!schedule) return <p>{notice || "Loading…"}</p>;
  const { people, rows, day } = schedule;
  const fields = review?.fields;
  return <>
    <header><b>◉</b> Photography Committee Management System <span>Local demo</span></header>
    <main>
      <small>CREW PLANNER &nbsp; / &nbsp; ASIA · COLOMBO</small>
      <h1>Photography duties</h1>
      {notice && <p role="status">{notice}</p>}
      <div className="layout">
        <section>
          <form hidden={!!review} onSubmit={submit}>
            <h2>New assignment</h2>
            <label>Event<input name="title" defaultValue="Studio workshop" required maxLength={60}/></label>
            <label>Date<input name="day" type="date" defaultValue={day} required/></label>
            <div className="times">
              {[["report","08:30"],["start","09:00"],["end","11:00"]].map(([name,time]) =>
                <label key={name}>{name}<input name={name} type="time" defaultValue={time} required/></label>)}
            </div>
            <fieldset><legend>Confirmed photographers</legend>
              {Object.entries(people).map(([id,name]) =>
                <label key={id}><input type="checkbox" name="crew" value={id}/>{name}</label>)}
            </fieldset>
            <button disabled={busy}>Review assignment →</button>
          </form>
          {review && <form onSubmit={submit}>
            <small>CHECK BEFORE SAVING</small>
            <h2>{fields.title}</h2>
            <p>{fields.day} · {interval(fields.report, fields.end)}<br/>Event starts at {fields.start.slice(0,5)}</p>
            <h3>Crew · {fields.crew.length}</h3>
            <p>{fields.crew.map(id => people[id]).join(", ")}</p>
            <h3>Simulated recipients · {review.guests.length}</h3>
            <p>{review.guests.join(" · ")}</p>
            <input type="hidden" name="token" value={review.token}/>
            <label><input type="checkbox" name="confirm" value="yes" required/>I checked the times and recipients.</label>
            <button disabled={busy}>Confirm simulation</button>
            <button type="button" disabled={busy} onClick={() => setReview(null)}>Back to edit</button>
          </form>}
        </section>
        <aside>
          <section>
            <h2>Schedule · {rows.length}</h2>
            {!rows.length && <p>No duties yet. Select Aya and Leo to try the workshop example.</p>}
            {rows.map((row,i) => <article key={i}>
              <small>{row.day} &nbsp; {interval(row.report,row.end)}</small>
              <h3>{row.title}</h3>{row.crew.map(id => people[id]).join(", ")}
            </article>)}
          </section>
          <section className="tip"><small>TRY A CONFLICT</small>
            <p>After booking the workshop, keep the same crew. Set report to 10:45, start to 11:00 and end to 12:00. Why does it overlap?</p>
            <strong>Coverage starts at report time.</strong>
          </section>
          <p>Fictional crew · Four leadership contacts · No emails sent</p>
        </aside>
      </div>
    </main>
  </>;
}
createRoot(document.getElementById("root")).render(<App/>);
