import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface LengthRow { regret: number; partial_return: number; ties: number }
interface MdpRow { seed: number; lengths: Record<"3" | "10", LengthRow>; d: number }
interface Summary { mean_d: number; ci95: [number, number]; n_mdps: number }

const PREFS_KEY = "study-039-prefs";
const SAVED_SEED = 4;
const PAIRS = 30;
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number) => (Math.abs(x) < 5e-4 ? "0.000" : x.toFixed(3));


function svgEl(name: string, attrs: Record<string, string | number>): SVGElement {
  const el = document.createElementNS(SVG, name);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  return el;
}

// Tie rows: the number of tied pairs is stored per length, not which pairs tied, so cells are hatched from the left.
function tieRows(row: MdpRow, idPrefix: string): HTMLElement {
  const cell = 14, gap = 3, left = 96, w = left + PAIRS * (cell + gap);
  const svg = svgEl("svg", { viewBox: `0 0 ${w} 64`, role: "img", class: "tie-rows" }) as SVGSVGElement;
  const pat = svgEl("pattern", { id: `${idPrefix}-hatch`, width: 4, height: 4, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
  pat.appendChild(svgEl("rect", { width: 2, height: 4, class: "hatch-ink" }));
  const defs = svgEl("defs", {});
  defs.appendChild(pat);
  svg.appendChild(defs);
  (["3", "10"] as const).forEach((L, r) => {
    const y = 8 + r * 28;
    const label = svgEl("text", { x: 0, y: y + 11, class: "tie-label" });
    label.textContent = `length ${L}`;
    svg.appendChild(label);
    for (let i = 0; i < PAIRS; i++) {
      const tied = i < row.lengths[L].ties;
      svg.appendChild(svgEl("rect", { x: left + i * (cell + gap), y, width: cell, height: cell, class: tied ? "cell tied" : "cell", fill: tied ? `url(#${idPrefix}-hatch)` : "none" }));
    }
  });
  const t = row.lengths;
  svg.setAttribute("aria-label", `Gridworld ${row.seed}: ${t["3"].ties} of ${PAIRS} pairs tied on partial return at length 3, ${t["10"].ties} of ${PAIRS} at length 10`);
  const figure = document.createElement("div");
  figure.className = "tie-figure";
  const counts = document.createElement("dl");
  counts.className = "phone-tie-counts";
  counts.setAttribute("aria-label", "Tied pairs by segment length");
  for (const length of ["3", "10"] as const) {
    const item = document.createElement("div");
    const label = document.createElement("dt");
    const value = document.createElement("dd");
    label.textContent = `Length ${length}`;
    value.textContent = `${t[length].ties} of ${PAIRS} tied`;
    item.append(label, value);
    counts.append(item);
  }
  figure.append(svg, counts);
  return figure;
}

function sheet(target: HTMLElement, row: MdpRow, role: string): void {
  target.replaceChildren();
  const h = document.createElement("h3");
  h.textContent = `${role}: gridworld ${row.seed}`;
  const table = document.createElement("table");
  table.innerHTML = `<caption>Normalized return, clipped to the range from -1 to 1, at 30 noiseless preferences</caption>
    <thead><tr><th scope="col">Segment length</th><th scope="col">Regret</th><th scope="col">Partial return</th><th scope="col">Gap</th><th scope="col">Ties of 30</th></tr></thead>`;
  const body = document.createElement("tbody");
  for (const L of ["3", "10"] as const) {
    const v = row.lengths[L];
    const tr = document.createElement("tr");
    tr.innerHTML = `<th scope="row">${L}</th><td>${fmt(v.regret)}</td><td>${fmt(v.partial_return)}</td><td>${fmt(v.regret - v.partial_return)}</td><td>${v.ties}</td>`;
    body.appendChild(tr);
  }
  table.appendChild(body);
  const wrap = document.createElement("div");
  wrap.className = "scroll-region";
  wrap.setAttribute("role", "region");
  wrap.setAttribute("aria-label", `Evidence table for gridworld ${row.seed}`);
  wrap.tabIndex = 0;
  wrap.appendChild(table);
  const d = document.createElement("p");
  d.className = "d-line";
  d.textContent = `D = gap at length 3 minus gap at length 10 = ${fmt(row.d)}`;
  target.append(h, tieRows(row, `${role.toLowerCase()}-${row.seed}`), wrap, d);
}

function strip(data: StudyData, rows: MdpRow[], chosen: number): void {
  const s = data.summary as Summary;
  const svg = $<SVGSVGElement>("#strip");
  svg.replaceChildren();
  const x0 = 40, x1 = 700, lo = -2, hi = 2.5, base = 170;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  svg.appendChild(svgEl("line", { x1: x0, x2: x1, y1: base + 8, y2: base + 8, class: "axis" }));
  for (const t of [-2, -1, 0, 1, 2]) {
    svg.appendChild(svgEl("line", { x1: x(t), x2: x(t), y1: base + 8, y2: base + 13, class: "axis" }));
    const lab = svgEl("text", { x: x(t), y: base + 30, class: "tick", "text-anchor": "middle" });
    lab.textContent = String(t);
    svg.appendChild(lab);
  }
  svg.appendChild(svgEl("line", { x1: x(0), x2: x(0), y1: 2, y2: base + 8, class: "zero" }));
  const stacks = new Map<number, number>();
  for (const r of rows) {
    const bin = Math.round(x(r.d) / 6);
    const k = stacks.get(bin) ?? 0;
    stacks.set(bin, k + 1);
    const cy = base - k * 4.5;
    const dot = svgEl("circle", { cx: bin * 6, cy, r: 2.2, class: r.seed === chosen ? "dot chosen" : "dot" });
    svg.appendChild(dot);
  }
  const [a, b] = s.ci95;
  const cy = base + 52;
  svg.appendChild(svgEl("line", { x1: x(a), x2: x(b), y1: cy, y2: cy, class: "ci" }));
  for (const e of [a, b]) svg.appendChild(svgEl("line", { x1: x(e), x2: x(e), y1: cy - 5, y2: cy + 5, class: "ci" }));
  svg.appendChild(svgEl("line", { x1: x(s.mean_d), x2: x(s.mean_d), y1: cy - 8, y2: cy + 8, class: "mean" }));
  const ciLab = svgEl("text", { x: x(b) + 8, y: cy + 4, class: "tick" });
  ciLab.textContent = "mean D and 95% interval";
  svg.appendChild(ciLab);
  $("#strip-desc").textContent = `Each dot is one of ${s.n_mdps} gridworlds; dots with the same value stack upward, and most sit at zero, where the two lengths gave the same gap. The bracket under the axis is the bootstrap 95% interval of mean D, and the tall tick on it is the mean. The chosen gridworld, ${chosen}, is the violet dot.`;
}

function render(data: StudyData): void {
  const rows = data.mdps as MdpRow[];
  const bySeed = new Map(rows.map((r) => [r.seed, r]));

  const ev = $("#evidence");
  ev.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    li.textContent = `${c.id} (${(c as { label?: string }).label ?? ""}): ${c.text}`;
    return li;
  }));

  const saved = bySeed.get(SAVED_SEED)!;
  $("#saved-rows").replaceChildren(tieRows(saved, "saved"));
  const s3 = saved.lengths["3"], s10 = saved.lengths["10"];
  $("#saved-cap").textContent = `Saved example, gridworld ${SAVED_SEED}: hatched cells are segment pairs that tied on partial return (${s3.ties} of ${PAIRS} at length 3, ${s10.ties} of ${PAIRS} at length 10). Regret reached ${fmt(s3.regret)} normalized return at both lengths; partial return reached ${fmt(s3.partial_return)} and ${fmt(s10.partial_return)}.`;

  const seedSel = $<HTMLSelectElement>("#seed");
  const cmpSel = $<HTMLSelectElement>("#compare");
  const options = (sel: HTMLSelectElement) => sel.replaceChildren(...rows.map((r) => {
    const o = document.createElement("option");
    o.value = String(r.seed);
    o.textContent = `${r.seed} (D ${fmt(r.d)})`;
    return o;
  }));
  options(seedSel);
  options(cmpSel);

  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: 0 });
  const valid = (n: unknown, fallback: number) => (typeof n === "number" && bySeed.has(n) ? n : fallback);
  let seed = valid(prefs.seed, SAVED_SEED);
  let compare = valid(prefs.compare, 0);
  if (compare === seed) compare = rows.find((row) => row.seed !== seed)!.seed;

  const update = () => {
    seedSel.value = String(seed);
    for (const option of cmpSel.options) option.disabled = Number(option.value) === seed;
    cmpSel.value = String(compare);
    sheet($("#sheet-a"), bySeed.get(seed)!, "Chosen");
    sheet($("#sheet-b"), bySeed.get(compare)!, "Compared");
    strip(data, rows, seed);
    writePrefs(PREFS_KEY, { seed, compare });
  };
  const chooseSeed = (next: number) => {
    if (next === compare) compare = seed;
    seed = next;
    update();
  };
  seedSel.addEventListener("change", () => chooseSeed(Number(seedSel.value)));
  cmpSel.addEventListener("change", () => { compare = Number(cmpSel.value); update(); });
  $("#open-saved").addEventListener("click", () => {
    chooseSeed(SAVED_SEED);
    $("#bench-h").scrollIntoView();
    seedSel.focus();
  });

  const play = $<HTMLButtonElement>("#play");
  const pause = $<HTMLButtonElement>("#pause");
  const playState = $("#playstate");
  const playback = new Playback(rows.length, 400, (i) => chooseSeed(rows[i].seed), (st) => { playState.textContent = st; });
  if (reducedMotion.matches) {
    play.hidden = true;
    pause.hidden = true;
    playState.hidden = true;
  }
  play.addEventListener("click", () => playback.play());
  pause.addEventListener("click", () => playback.pause());

  $("#export").addEventListener("click", () => {
    const s = data.summary as Summary;
    downloadJson(`study-039-gridworlds-${seed}-${compare}.json`, {
      cases: [bySeed.get(seed), bySeed.get(compare)],
      primary: { mean_d: s.mean_d, ci95: s.ci95, n_mdps: s.n_mdps },
    }, data, ["C1", "C2", "C4", "C5"]);
  });

  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.mdps) || !data.summary) throw new Error("unexpected data shape");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
