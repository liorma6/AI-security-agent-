"use strict";
const byId = (id) => document.getElementById(id);
const form = byId("analysis-form"), subject = byId("subject"), body = byId("body");
const model = byId("model"), result = byId("result"), analyze = byId("analyze");
const controls = [subject, body, model, analyze, byId("clear"), byId("example")];
const idle = '<div class="result"><span class="eyebrow">READY WHEN YOU ARE</span><h2>Every message deserves<br>a closer look.</h2><p>Choose a model and analyze your example. Its prediction, decision threshold and supporting evidence will appear here.</p><p class="muted">The first analysis can take longer while the model loads.</p></div>';
let available = false;
result.innerHTML = idle;
function notice(title, message) {
  result.replaceChildren();
  const box = document.createElement("div"); box.className = "result notice";
  const heading = document.createElement("h2"); heading.textContent = title;
  const text = document.createElement("p"); text.textContent = message;
  box.append(heading, text); result.append(box);
}
function count() {
  const n = Array.from(subject.value).length + Array.from(body.value).length + (subject.value ? 2 : 0);
  byId("counter").textContent = `${n.toLocaleString()} / 20,000 characters`;
  byId("counter").classList.toggle("over", n > 20000);
  return n;
}
function resetResult() { result.innerHTML = idle; count(); }
subject.addEventListener("input", resetResult); body.addEventListener("input", resetResult);
model.addEventListener("change", resetResult);
byId("clear").addEventListener("click", () => {subject.value = ""; body.value = ""; resetResult(); body.focus();});
byId("example").addEventListener("click", () => {
  subject.value = "Project meeting tomorrow";
  body.value = "Hello team, our project meeting is tomorrow at 10:00 in the classroom. Please bring your draft notes so we can review the presentation together. Thank you.";
  resetResult();
});
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (count() > 20000) { notice("Check your input", "Subject and body must fit within 20,000 characters, including the two-character separator."); return; }
  controls.forEach(x => x.disabled = true);
  notice("Analyzing your message...", "The first request may take longer while the selected model loads.");
  try {
    const response = await fetch("/api/analyze", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({subject: subject.value, body: body.value, model: model.value}),
      cache: "no-store", signal: AbortSignal.timeout(125000)
    });
    const data = await response.json();
    if (typeof data.html === "string") result.innerHTML = data.html; // Same-origin, server-escaped markup.
    else notice(response.status === 429 ? "Please try again shortly" : "Analysis unavailable", data.message || "Please try again.");
  } catch (_) { notice("Could not finish the analysis", "The server may be starting or unavailable. Try again shortly."); }
  finally { controls.forEach(x => x.disabled = false); analyze.disabled = !available; }
});
async function initialize() {
  try {
    const response = await fetch("/api/models", {cache: "no-store"});
    if (!response.ok) throw new Error("models_unavailable");
    const data = await response.json(); model.replaceChildren();
    for (const entry of data.models) { const option = document.createElement("option"); option.value = entry.id; option.textContent = entry.name; model.append(option); }
    model.value = data.default; available = true; model.disabled = false; analyze.disabled = false;
  } catch (_) { notice("Demo is starting", "Refresh this page shortly to load the model choices."); }
}
count(); initialize();
