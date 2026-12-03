"use strict";

const $ = id => document.getElementById(id);
const solutionSelect = $("solution");
const scoreRows = [
  ["Nisjet rastësore", "initial"],
  ["Random Search", "random"],
  ["Hill Climbing", "hill"],
  ["Kufiri optimal", "bound"],
];
let experimentConfig;
let currentResult;
let solutions = [];
let positions = [];
let originalEdges = new Set();
let playback;
let step = 0;
let replayRequest = 0;
let traceIndex = -1;
let traceTimer = null;

async function post(route, payload) {
  const response = await fetch(route, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function layoutGraph(nodes, edges) {
  const result = [[360, 94], [122, 53], [138, 133], [598, 53], [582, 133]];
  const children = Array.from({length: nodes}, () => []);
  for (const [parent, child] of edges) {
    if (child >= 5) children[parent].push(child);
  }
  const levels = [];
  function visit(node, depth) {
    (levels[depth] ??= []).push(node);
    for (const child of children[node]) visit(child, depth + 1);
  }
  for (const child of children[0]) visit(child, 0);
  levels.forEach((level, depth) => level.forEach((node, index) => {
    result[node] = [52 + 616 * (index + 1) / (level.length + 1), 197 + depth * 57];
  }));
  return result;
}

function paintGraph() {
  const {order, frames, t} = playback;
  const frame = frames[step];
  const previousEdges = new Set(frames[Math.max(0, step - 1)].edges.map(String));
  const graph = $("graph");
  const active = order.slice(step);
  const nextNode = active[0];
  const radius = order.length > 18 ? 12 : 17;
  const height = Math.max(178, ...positions.map(([, y]) => y + 27));
  graph.setAttribute("viewBox", `0 12 720 ${height - 12}`);
  graph.style.setProperty("--label-size", order.length > 18 ? "15px" : "19px");
  graph.setAttribute("aria-label", active.length
    ? `Nyjet e mbetura ${active.join(", ")}. Lidhjet ${frame.edges.map(pair => pair.join("–")).join(", ") || "asnjë"}.`
    : "Të gjitha nyjet janë eliminuar.");

  const lines = frame.edges.map(([from, to]) => {
    const [x1, y1] = positions[from];
    const [x2, y2] = positions[to];
    const key = String([from, to]);
    const style = originalEdges.has(key) ? "" : previousEdges.has(key) ? "fill" : "fill added";
    return `<line class="edge ${style}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"></line>`;
  });
  const vertices = active.map(node => {
    const [x, y] = positions[node];
    return `<g class="${node === nextNode ? "upnext" : ""}"><circle cx="${x}" cy="${y}" r="${radius}"></circle><text x="${x}" y="${y}">${node}</text></g>`;
  });
  graph.innerHTML = [...lines, ...vertices].join("");
  $("order").innerHTML = order.map((node, index) => {
    const classes = [index < step ? "removed" : "", index === step ? "upnext" : "",
      index + 1 === t ? "cut" : ""].join(" ");
    return `<span class="${classes}">${node}</span>`;
  }).join("");

  $("back").disabled = step === 0;
  $("next").disabled = nextNode === undefined;
  $("next").textContent = nextNode === undefined ? "Përfundoi" : `Hiq ${nextNode}`;
  $("step-count").textContent = `Hapi ${step} / ${order.length} · t = ${t}`;
  const messages = [];
  if (step > 0) {
    const added = frame.edges.filter(edge => !previousEdges.has(String(edge)));
    messages.push(`U hoq ${frame.node} me ${frame.degree} fqinjë.`);
    if (added.length) messages.push(`U shtuan lidhjet ${added.map(edge => edge.join("–")).join(", ")}.`);
  }
  if (step < t) {
    messages.push(`Torsoja formohet pas ${t} heqjeve.`);
  } else if (step === t) {
    messages.push(`Kjo është torsoja me ${active.length} nyje. Hapat e radhës matin gjerësinë.`);
  } else {
    const width = Math.max(...frames.slice(t + 1, step + 1).map(item => item.degree));
    messages.push(`Gjerësia ${active.length ? "deri tani" : "përfundimtare"} është ${width}.`);
  }
  $("step-note").textContent = messages.join(" ");
}

async function showOrder(order, t, source) {
  const request = ++replayRequest;
  $("source").textContent = source;
  $("back").disabled = $("next").disabled = true;
  $("step-note").textContent = "Duke ngarkuar renditjen…";
  try {
    const {nodes, seed} = experimentConfig;
    const frames = await post("/api/replay", {nodes, seed, order});
    if (request !== replayRequest) return;
    playback = {order, t, frames};
    step = 0;
    paintGraph();
  } catch (error) {
    if (request === replayRequest) $("step-note").textContent = error.message;
  }
}

function selectSolution() {
  const solution = solutions[Number(solutionSelect.value)];
  if (!solution) return;
  stopTrace();
  traceIndex = -1;
  $("trace-current").hidden = true;
  updateTraceControls();
  showOrder(solution.order, solution.t, solution.source);
}

function updateTraceControls() {
  const length = currentResult?.trace.length ?? 0;
  $("trace-back").disabled = traceIndex <= 0;
  $("trace-next").disabled = traceIndex + 1 >= length;
  $("trace-play").disabled = length === 0;
  $("trace-play").textContent = traceTimer === null ? "Luaj gjurmën" : "Pauzë";
  $("trace").querySelectorAll(".trace-link").forEach(button => {
    const selected = Number(button.dataset.index) === traceIndex;
    button.setAttribute("aria-pressed", String(selected));
    button.closest("tr").classList.toggle("selected", selected);
  });
}

function stopTrace() {
  clearInterval(traceTimer);
  traceTimer = null;
  updateTraceControls();
}

function showTrial(index) {
  const trial = currentResult?.trace[index];
  if (!trial) return;
  traceIndex = index;
  solutionSelect.selectedIndex = -1;
  const current = $("trace-current");
  const title = index === 0 ? "Nisja e parë" : `Prova ${index} · ${trial.swap.join(" ↔ ")}`;
  if (index === 0) {
    current.textContent = `Nisja e parë me renditje të rastësishme · HV ${trial.score}.`;
  } else {
    current.textContent = `Prova ${index} · ndërrimi ${trial.swap.join(" ↔ ")} · HV ${trial.previous} → ${trial.score} · ${trial.accepted ? "u pranua" : "u refuzua"}.`;
  }
  current.hidden = false;
  updateTraceControls();
  const row = $("trace").querySelector("tr.selected");
  const scroller = row.closest(".trace-scroll");
  const viewport = scroller.getBoundingClientRect();
  const bounds = row.getBoundingClientRect();
  if (bounds.bottom > viewport.bottom || bounds.top < viewport.top) {
    scroller.scrollTop += bounds.top - viewport.top - scroller.querySelector("thead").offsetHeight;
  }
  showOrder(trial.order, 2, title);
}

function renderResult(result, config) {
  const {nodes, starts} = config;
  currentResult = result;
  positions = layoutGraph(nodes, result.edges);
  originalEdges = new Set(result.edges.map(String));
  $("scores").innerHTML = scoreRows.map(([label, key]) => {
    const value = result[key].score ?? result[key];
    return `<div class="score ${key}"><span>${label}</span><div class="track" aria-hidden="true"><i style="width:${100 * value / result.bound}%"></i></div><strong>${value}</strong></div>`;
  }).join("");
  $("budget").hidden = false;
  $("exact-front").textContent = `Fronti optimal (nyje, gjerësi) · ${result.exact.map(([t, width]) => `(${nodes - t}, ${width})`).join(", ")}.`;
  $("budget").textContent = `${starts} nisje të përbashkëta · ${result.budget} vlerësime për algoritëm · ${result.accepted} ndërrime të pranuara · Hill Climbing ${result.hill.score === result.bound ? "arriti kufirin" : `mbeti ${result.bound - result.hill.score} HV nën kufi`}.`;
  $("status").textContent = "Eksperimenti përfundoi";

  solutions = [];
  solutionSelect.replaceChildren();
  for (const [source, group] of [["Hill Climbing", result.hill], ["Random Search", result.random]]) {
    const options = document.createElement("optgroup");
    options.label = source;
    for (const solution of group.front) {
      const option = new Option(`${nodes - solution.t} nyje · gjerësi ${solution.width} · t = ${solution.t}`, solutions.length);
      options.append(option);
      solutions.push({...solution, source});
    }
    solutionSelect.append(options);
  }
  const preferred = solutions.findIndex(solution => solution.source === "Hill Climbing" && solution.t === 2);
  solutionSelect.value = String(Math.max(0, preferred));
  solutionSelect.disabled = false;
  selectSolution();

  $("trace").innerHTML = result.trace.map((entry, index) => {
    const move = index === 0 ? "Nisja" : entry.swap.join(" ↔ ");
    const score = index === 0 ? entry.score : `${entry.previous} → ${entry.score}`;
    const decision = index === 0 ? "Fillimi" : entry.accepted ? "U pranua" : "U refuzua";
    return `<tr><td><button type="button" class="trace-link" data-index="${index}" aria-label="Shiko provën ${index}" aria-pressed="false">${index}</button></td><td>${move}</td><td>${score}</td><td>${decision}</td></tr>`;
  }).join("");
  $("trace-note").textContent = result.steps > 100
    ? "Shfaqen 100 provat e para. Kliko numrin e provës për të parë renditjen në graf."
    : "Kliko numrin e provës për të parë renditjen në graf.";
  updateTraceControls();
}

async function run(event) {
  event?.preventDefault();
  const form = $("experiment");
  if (!form.reportValidity() || $("run").disabled) return;
  stopTrace();
  ++replayRequest;
  $("run").disabled = true;
  $("run-error").textContent = "";
  $("status").textContent = "Duke llogaritur…";
  try {
    const config = Object.fromEntries(["nodes", "seed", "starts", "steps"].map(id => [id, $(id).valueAsNumber]));
    const result = await post("/api/run", config);
    experimentConfig = config;
    renderResult(result, config);
  } catch (error) {
    $("status").textContent = "Eksperimenti dështoi";
    $("run-error").textContent = error.message;
  } finally {
    $("run").disabled = false;
  }
}

$("experiment").addEventListener("submit", run);
document.querySelectorAll("[data-size]").forEach(button => button.addEventListener("click", () => {
  $("nodes").value = button.dataset.size;
  $("experiment").requestSubmit();
}));
solutionSelect.addEventListener("change", selectSolution);
$("back").addEventListener("click", () => { step -= 1; paintGraph(); });
$("next").addEventListener("click", () => { step += 1; paintGraph(); });
$("trace").addEventListener("click", event => {
  const button = event.target.closest(".trace-link");
  if (!button) return;
  stopTrace();
  showTrial(Number(button.dataset.index));
});
$("trace-back").addEventListener("click", () => { stopTrace(); showTrial(traceIndex - 1); });
$("trace-next").addEventListener("click", () => { stopTrace(); showTrial(traceIndex + 1); });
$("trace-play").addEventListener("click", () => {
  if (traceTimer !== null) {
    stopTrace();
    return;
  }
  const last = currentResult.trace.length - 1;
  if (traceIndex < 0 || traceIndex === last) showTrial(0);
  if (last === 0) return;
  traceTimer = setInterval(() => {
    showTrial(traceIndex + 1);
    if (traceIndex === last) stopTrace();
  }, 850);
  updateTraceControls();
});

run();
