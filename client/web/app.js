"use strict";

const GLYPH = { 1: "X", 2: "O" };

/* Lines for an n x n board where k in a row wins -- the same rule the engine
   on the host uses, so the two agree about who has won. */
function buildLines(n, k) {
  const out = [];
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      if (c + k <= n) out.push([...Array(k)].map((_, i) => r * n + c + i));
      if (r + k <= n) out.push([...Array(k)].map((_, i) => (r + i) * n + c));
      if (r + k <= n && c + k <= n) out.push([...Array(k)].map((_, i) => (r + i) * n + c + i));
      if (r + k <= n && c - k + 1 >= 0) out.push([...Array(k)].map((_, i) => (r + i) * n + c - i));
    }
  }
  return out;
}
let LINES = buildLines(3, 3);

const state = {
  n: 3, k: 3, size: 9,
  board: new Array(9).fill(0),
  human: 1,
  difficulty: "hard",
  reveal: true,
  busy: false,
  over: false,
  score: { win: 0, draw: 0, loss: 0 },
  aiMoves: 0, aiBlunders: 0, rtts: [],
};

const $ = (id) => document.getElementById(id);
const boardEl = $("board"), statusEl = $("status"), logEl = $("movelog");

/* ------------------------------------------------------------ rules */
function winnerOf(b) {
  for (const L of LINES) {
    const v = b[L[0]];
    if (v && L.every((c) => b[c] === v)) return { w: v, line: L };
  }
  if (!b.includes(0)) return { w: 0, line: null };
  return null;
}

async function showBoardModel(n, k) {
  if (n === 3) {
    if (window.__ping) {
      const m = window.__ping.model;
      $("m-arch").textContent = (m.sizes || []).join("\u2013");
      $("m-params").textContent = (m.parameters || 0).toLocaleString();
      $("m-pos").textContent = (m.positions || 0).toLocaleString() + " states";
      $("m-acc").textContent = (100 * (m.accuracy || 0)).toFixed(1) + "%";
    }
    return;
  }
  try {
    const r = await api("/api/nmove", { n, k, board: "0".repeat(n * n) });
    $("m-arch").textContent = (3 * n * n) + "\u2013256\u2013256\u2013" + (n * n);
    $("m-params").textContent = "~" + Math.round(
      (3 * n * n * 256 + 256 * 256 + 256 * n * n) / 1000) + "k";
    $("m-pos").textContent = "sampled positions";
    $("m-acc").textContent = r.heldout_top1 != null
      ? (100 * r.heldout_top1).toFixed(1) + "% held out" : "\u2014";
  } catch (e) { /* board not trained yet */ }
}

function setBoardSize(n, k) {
  state.n = n; state.k = k; state.size = n * n;
  LINES = buildLines(n, k);
  state.board = new Array(state.size).fill(0);
  state.over = false; state.busy = false;
  battle.stop = true;
  $("analysis").hidden = true;
  $("analyse").disabled = n !== 3;
  document.body.classList.toggle("bigboard", n > 3);
  // An unpruned search of an open board this size does not finish, so the
  // option is withdrawn rather than left to spin.
  const mm = [...$("algos").children].find((b) => b.dataset.a === "minimax");
  if (mm) {
    mm.disabled = n > 3;
    mm.title = n > 3 ? "Unpruned minimax cannot finish on a board this size" : "";
    if (n > 3 && mm.classList.contains("on")) {
      const fallback = [...$("algos").children].find(
        (b) => b.dataset.a === "alphabeta" && !b.dataset.d);
      if (fallback) fallback.click();
    }
  }
  // "Proven unbeatable" is a 3x3 claim only. Saying it over a 6x6 board,
  // where the model loses most games, would be a lie on screen.
  const hn = $("hard-note");
  if (hn) {
    hn.textContent = n === 3
      ? "proven unbeatable \u2014 play for a draw"
      : (n === 4 ? "draws every game \u2014 4\u00d74 is a drawn game"
                 : "beatable \u2014 a deep search still outplays it here");
  }
  drawBoard();
  if (typeof resetTally === "function") resetTally();
  showBoardModel(n, k);
  setStatus(n === 3 ? "Your move."
    : `${n}x${n}, ${k} in a row. Run a battle, or play it yourself.`);
}
const boardStr = (b) => b.join("");
const aiPlayer = () => (state.human === 1 ? 2 : 1);

/* Say plainly which mark and which colour belongs to whom, and highlight
   whoever is to move. Without this the two sides are easy to confuse once
   the board gets big. */
function renderPlayers() {
  const you = $("p-you"), ai = $("p-ai");
  if (!you || !ai) return;
  const hg = GLYPH[state.human], ag = GLYPH[aiPlayer()];
  you.innerHTML = `<i class="chip ${hg.toLowerCase()}">${hg}</i><b>You</b>`;
  ai.innerHTML = `<i class="chip ${ag.toLowerCase()}">${ag}</i><b>Model</b>`;
  const turn = state.over || battle.running ? 0 : turnOf(state.board);
  you.closest(".side").classList.toggle("turn", turn === state.human);
  ai.closest(".side").classList.toggle("turn", turn === aiPlayer());
}

/* Only one of the two scoreboards is ever on screen: YOU vs MODEL while you
   play, CLASSIFIER vs the algorithm while they battle. */
function showBar(battling) {
  const hb = $("humanbar"), vb = $("versus");
  if (hb) hb.hidden = !!battling;
  if (vb) vb.hidden = !battling;
}
const turnOf = (b) => (b.filter((v) => v !== 0).length % 2 === 0 ? 1 : 2);
const isBig = () => state.n > 3;

/* ------------------------------------------------------------ render */
function drawBoard(opts = {}) {
  const { probs = null, probBoard = null, chosen = -1, blunder = false, line = null } = opts;
  boardEl.innerHTML = "";
  boardEl.style.setProperty("--n", state.n);
  boardEl.style.gridTemplateColumns = "repeat(" + state.n + ", var(--cell))";
  boardEl.dataset.n = state.n;
  for (let i = 0; i < state.size; i++) {
    const v = state.board[i];
    const cell = document.createElement("button");
    cell.className = "cell" + (v ? " taken " + GLYPH[v].toLowerCase() : "");
    if (line && line.includes(i)) cell.classList.add("winline");
    if (i === chosen) { cell.classList.add("chosen"); if (blunder) cell.classList.add("blunder"); }
    if (v) {
      var g = document.createElement("span");
      g.className = "g";
      g.textContent = GLYPH[v];
      cell.appendChild(g);
    }
    cell.disabled = !!v || state.over || state.busy;

    const src = probBoard || state.board;
    if (probs && state.reveal && src[i] === 0) {
      const p = probs[i];
      const fill = document.createElement("div");
      fill.className = "fill";
      fill.style.height = Math.max(2, Math.round(p * 100)) + "%";
      const pct = document.createElement("div");
      pct.className = "pct";
      pct.textContent = (p * 100).toFixed(1) + "%";
      if (p < 0.1) cell.classList.add("dim");
      cell.append(fill, pct);
    }
    cell.addEventListener("click", () => humanMove(i));
    boardEl.appendChild(cell);
  }
  $("turnlabel").textContent = "you are " + GLYPH[state.human];
  renderPlayers();
}

function setStatus(text, kind) {
  statusEl.textContent = text;
  statusEl.className = "status" + (kind ? " " + kind : "");
}

/* On boards larger than 3x3 the oracle is not consulted for every move -- it
   would cost more than the move itself -- so such moves are marked unchecked
   rather than claimed optimal. */
function verdictOf(r) {
  if (r.was_optimal === undefined) return { cls: "", tag: "unchecked" };
  return r.was_optimal ? { cls: "", tag: "optimal" } : { cls: "blunder", tag: "blunder" };
}

function logMove(r) {
  if (logEl.querySelector(".empty")) logEl.innerHTML = "";
  const li = document.createElement("li");
  // A larger board answers without an oracle, so optimal_moves, difficulty
  // and temperature are simply absent there. Read nothing that may not exist.
  const v = verdictOf(r);
  if (v.cls) li.classList.add(v.cls);
  if (v.tag === "unchecked") li.classList.add("unchecked");
  const which = r.difficulty || `${state.n}x${state.n} model`;
  const bits = [];
  if (r.confidence != null) bits.push(`p = ${(r.confidence * 100).toFixed(1)}%`);
  if (r.temperature != null) bits.push(`T = ${r.temperature.toFixed(2)}`);
  if (r.was_optimal === false && Array.isArray(r.optimal_moves)) {
    bits.push("best was " + r.optimal_moves.map((m) => m + 1).join(", "));
  }
  li.innerHTML =
    `<div class="hd"><span>cell ${r.move + 1} &middot; ${which}</span>` +
    `<span class="tag">${v.tag}</span></div>` +
    (bits.length ? `<div class="meta">${bits.join(" &middot; ")}</div>` : "") +
    `<div class="meta">${(r.infer_ms || 0).toFixed(3)} ms inference` +
    ` &middot; ${r._rtt_ms} ms over ssh</div>`;
  logEl.prepend(li);
}

function refreshScore() {
  $("s-win").textContent = state.score.win;
  $("s-draw").textContent = state.score.draw;
  $("s-loss").textContent = state.score.loss;
  const med = state.rtts.length ? [...state.rtts].sort((a, b) => a - b)[Math.floor(state.rtts.length / 2)] : 0;
  $("s-extra").textContent = state.aiMoves
    ? `${state.aiMoves} model moves this session, ${state.aiBlunders} not optimal, median ${Math.round(med)} ms round trip`
    : "—";
}

/* --------------------------------------------------------------- api */
async function api(path, body) {
  const opt = body
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
    : {};
  const t0 = performance.now();
  const res = await fetch(path, opt);
  const json = await res.json();
  json._rtt_ms = Math.round(performance.now() - t0);
  if (!res.ok || json.ok === false) throw new Error(json.error || "request failed");
  return json;
}

/* --------------------------------------------------------------- game */
function finish(result) {
  state.over = true;
  state.score[result]++;
  refreshScore();
}

function checkEnd(line) {
  const end = winnerOf(state.board);
  if (!end) return false;
  if (end.w === 0) { setStatus("Draw. On hard that is the best result available.", "tie"); finish("draw"); }
  else if (end.w === state.human) { setStatus("You win.", "good"); finish("win"); }
  else { setStatus("The model wins.", "bad"); finish("loss"); }
  drawBoard({ line: end.line });
  return true;
}

async function humanMove(i) {
  if (battle.running) return;
  if (state.busy || state.over || state.board[i] !== 0) return;
  if (turnOf(state.board) !== state.human) return;
  state.board[i] = state.human;
  $("analysis").hidden = true;
  drawBoard();
  if (checkEnd()) return;
  await modelMove();
}

async function modelMove() {
  state.busy = true;
  thinking(true);
  const before = [...state.board];
  try {
    const r = isBig()
      ? await api("/api/nmove", { n: state.n, k: state.k, board: boardStr(state.board) })
      : await api("/api/move", { board: boardStr(state.board), difficulty: state.difficulty });
    state.board[r.move] = aiPlayer();
    state.aiMoves++;
    if (r.was_optimal === false) state.aiBlunders++;
    state.rtts.push(r._rtt_ms);
    $("m-rtt").textContent = r._rtt_ms + " ms";
    logMove(r);
    refreshScore();
    state.busy = false;
    thinking(false);
    drawBoard({ probs: r.probs, probBoard: before, chosen: r.move, blunder: !r.was_optimal });
    if (!checkEnd()) {
      setStatus(`Model played ${r.move + 1} with ${(r.confidence * 100).toFixed(1)}% confidence. Your move.`);
    }
  } catch (err) {
    state.busy = false;
    thinking(false);
    setStatus("Model unreachable: " + err.message, "bad");
    drawBoard();
  }
}

/* The move is computed on the Mac mini and arrives over one SSH pipe, so
   there is a real wait to show. The elapsed time is counted up live rather
   than guessed at, and cleared the moment the move lands. */
let thinkTimer = null;
function thinking(on) {
  document.body.classList.toggle("thinking", on);
  clearInterval(thinkTimer);
  if (!on) { statusEl.classList.remove("thinking"); return; }
  const t0 = performance.now();
  const paint = () => {
    const ms = Math.round(performance.now() - t0);
    statusEl.className = "status thinking";
    statusEl.innerHTML = `Model is thinking <span class="dots"><i></i><i></i><i></i></span>`
      + ` <span style="opacity:.6;font-weight:400">${ms} ms</span>`;
  };
  paint();
  thinkTimer = setInterval(paint, 50);
}

async function newGame() {
  showBar(battle.running);
  state.board = new Array(state.size).fill(0);
  state.over = false;
  state.busy = false;
  $("analysis").hidden = true;
  drawBoard();
  setStatus(state.human === 1 ? "Your move." : "The model opens.");
  if (turnOf(state.board) !== state.human) await modelMove();
}

/* ----------------------------------------------------------- analysis */
async function analyse() {
  if (state.over) return setStatus("Game over — start a new game to analyse.", "tie");
  if (turnOf(state.board) !== state.human) return;
  try {
    const r = await api("/api/analyze", { board: boardStr(state.board) });
    const cells = Object.keys(r.minimax_scores).map(Number).sort((a, b) => a - b);
    let html = "<tr><th>cell</th><th>minimax</th><th>easy</th><th>medium</th><th>hard</th></tr>";
    for (const c of cells) {
      const best = r.optimal_moves.includes(c);
      const bars = ["easy", "medium", "hard"].map((d, k) => {
        const p = r.views[d][c];
        return `<td>${(p * 100).toFixed(1)}%<br><i class="mini m${k + 1}" style="width:${Math.round(p * 46)}px"></i></td>`;
      }).join("");
      html += `<tr class="${best ? "best" : ""}"><td class="cell-id">${c + 1}</td>` +
              `<td>${r.minimax_scores[c] > 0 ? "+" : ""}${r.minimax_scores[c]}</td>${bars}</tr>`;
    }
    $("atable").innerHTML = html;
    $("analysis").hidden = false;
    setStatus(`Optimal here: ${r.optimal_moves.map((m) => m + 1).join(", ")}. Your move.`);
  } catch (err) {
    setStatus("Analysis failed: " + err.message, "bad");
  }
}

/* -------------------------------------------------------------- setup */
$("diffs").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-d]");
  if (!btn) return;
  state.difficulty = btn.dataset.d;
  [...$("diffs").children].forEach((b) => b.classList.toggle("on", b === btn));
});
$("sides").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-s]");
  if (!btn) return;
  state.human = Number(btn.dataset.s);
  [...$("sides").children].forEach((b) => b.classList.toggle("on", b === btn));
  newGame();
});
document.addEventListener("keydown", (e) => {
  if (e.target.matches("input, textarea")) return;
  if (battle.running && e.key !== "Escape") return;
  if (e.key === "Escape") { battle.stop = true; return; }
  if (e.key >= "1" && e.key <= "9") { humanMove(Number(e.key) - 1); return; }
  if (e.key.toLowerCase() === "n") newGame();
  if (e.key.toLowerCase() === "a") analyse();
});
$("reveal").addEventListener("change", (e) => { state.reveal = e.target.checked; });
$("newgame").addEventListener("click", () => { battle.stop = true; newGame(); });
$("analyse").addEventListener("click", analyse);

/* A position can be restored from the URL: ?board=120000000&analyse=1
   Used for reproducible screenshots and for sharing a position. */
// ?battle=alphabeta&depth=2&rounds=3 starts a battle on load, so a link can
// demonstrate the comparison without anyone touching the controls.
function autoBattleFromUrl() {
  const q = new URLSearchParams(location.search);
  const algo = q.get("battle");
  if (!algo || !["random", "alphabeta", "minimax"].includes(algo)) return false;
  const bn = parseInt(q.get("n") || "3", 10);
  const bk = parseInt(q.get("k") || (bn === 3 ? "3" : "4"), 10);
  if (bn !== state.n) {
    const sb = [...$("sizes").children].find((x) => +x.dataset.n === bn);
    if (sb) sb.click(); else setBoardSize(bn, bk);
  }
  const depth = q.get("depth") || "";
  const btn = [...$("algos").children].find(
    (b) => b.dataset.a === algo && (b.dataset.d || "") === depth);
  if (btn) btn.click();
  else { battle.algo = algo; battle.depth = depth; }
  const rounds = Math.max(1, Math.min(20, parseInt(q.get("rounds") || "1", 10)));
  setTimeout(() => runBattles(rounds), 300);
  return true;
}

function restoreFromUrl() {
  const q = new URLSearchParams(location.search);
  const b = q.get("board");
  if (!b || !/^[012]{9}$/.test(b)) return false;
  state.board = b.split("").map(Number);
  const xs = state.board.filter((v) => v === 1).length;
  const os = state.board.filter((v) => v === 2).length;
  state.human = xs > os ? 2 : 1;
  const d = q.get("difficulty");
  if (d && ["easy", "medium", "hard"].includes(d)) {
    state.difficulty = d;
    [...$("diffs").children].forEach((x) => x.classList.toggle("on", x.dataset.d === d));
  }
  [...$("sides").children].forEach((x) => x.classList.toggle("on", Number(x.dataset.s) === state.human));
  return true;
}


/* ------------------------------------------------------------- battles
   The classifier plays a search algorithm, one move at a time, so the cost
   of each method is visible as it happens rather than only in a table. */
const battle = {
  running: false, stop: false, algo: "alphabeta", depth: "", player: "net",
  gameNo: 0, pairSeed: 1,
  tally: { win: 0, draw: 0, loss: 0 }, capped: false,
  net: { ms: 0, moves: 0, nodes: 0 }, alg: { ms: 0, nodes: 0, moves: 0 },
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function playerLabel() {
  return "Classifier";
}

function algoLabel() {
  if (battle.algo === "random") return "Random";
  if (battle.algo === "minimax") return "Plain minimax";
  return battle.depth ? "Alpha-beta d" + battle.depth : "Alpha-beta, no limit";
}

function renderVersus() {
  $("vs-algo").textContent = algoLabel();
  $("vs-w").textContent = battle.tally.win;
  $("vs-l").textContent = battle.tally.loss;
  $("vs-d").textContent = battle.tally.draw;
  $("vs-d2").textContent = battle.tally.draw;
  $("vs-us").textContent = playerLabel();
  $("vs-nn").textContent = battle.net.nodes.toLocaleString();
  $("vs-an").textContent = battle.alg.nodes.toLocaleString();
  $("vs-nt").textContent = battle.net.ms.toFixed(1) + " ms";
  $("vs-at").textContent = battle.alg.ms.toFixed(1) + " ms";
  const np = battle.net.moves ? battle.net.ms / battle.net.moves : 0;
  const ap = battle.alg.moves ? battle.alg.ms / battle.alg.moves : 0;
  $("vs-np").textContent = battle.net.moves ? np.toFixed(3) + " ms" : "\u2014";
  $("vs-ap").textContent = battle.alg.moves ? ap.toFixed(3) + " ms" : "\u2014";
  if (np > 0 && ap > 0) {
    const f = ap / np;
    $("vs-fx").textContent = f >= 1.5
      ? "classifier is " + f.toFixed(f < 10 ? 1 : 0) + "x cheaper per move"
      : "even on time here \u2014 a pruned search is cheap on a small board; "
        + "the gap opens as the grid grows";
  } else {
    $("vs-fx").textContent = "\u2014";
  }
}

function logBattleMove(side, r) {
  if (logEl.querySelector(".empty")) logEl.innerHTML = "";
  const li = document.createElement("li");
  const isNet = side === "net";
  const v = verdictOf(r);
  li.classList.add(isNet ? "net" : "alg");
  if (v.cls) li.classList.add(v.cls);
  if (v.tag === "unchecked") li.classList.add("unchecked");
  const nodes = ((isNet ? (r.nodes || 0) : r.nodes)).toLocaleString() + " nodes";
  const ms = isNet ? r.infer_ms.toFixed(3) : r.search_ms.toFixed(2);
  li.innerHTML =
    `<div class="hd"><span>cell ${r.move + 1} &middot; ${isNet ? playerLabel() : algoLabel()}</span>` +
    `<span class="tag">${v.tag}</span></div>` +
    `<div class="meta">${nodes} &middot; ${ms} ms</div>`;
  logEl.prepend(li);
  while (logEl.children.length > 40) logEl.lastChild.remove();
}

async function battleMove(netSide) {
  const before = [...state.board];
  const turn = turnOf(state.board);
  const bs = boardStr(state.board);
  if (turn === netSide) {
    const r = isBig()
      ? await api("/api/nmove", { n: state.n, k: state.k, board: bs })
      : await api("/api/move", { board: bs, difficulty: state.difficulty });
    state.board[r.move] = turn;
    battle.net.ms += r.infer_ms;
    battle.net.nodes += r.nodes || 0;
    battle.net.moves++;
    logBattleMove("net", r);
    drawBoard({ probs: r.probs, probBoard: before, chosen: r.move,
                blunder: r.was_optimal === false });
    setStatus(`${playerLabel()} played ${r.move + 1} in ${r.infer_ms.toFixed(3)} ms`
      + (r.nodes ? `, ${r.nodes} nodes.` : ", no search."));
  } else {
    const tStart = Date.now();
    setStatus(algoLabel() + " is searching\u2026");
    const tick = setInterval(() => {
      const s = ((Date.now() - tStart) / 1000).toFixed(1);
      setStatus(`${algoLabel()} is searching\u2026 ${s}s`);
    }, 200);
    const r = isBig()
      ? await api("/api/nsearch", { n: state.n, k: state.k, board: bs,
                                    algo: battle.algo, depth: battle.depth })
      : await api("/api/search", { board: bs, algo: battle.algo, depth: battle.depth });
    clearInterval(tick);
    state.board[r.move] = turn;
    battle.alg.ms += r.search_ms;
    battle.alg.nodes += r.nodes;
    if (r.capped) battle.capped = true;
    battle.alg.moves++;
    logBattleMove("alg", r);
    drawBoard({ chosen: r.move, blunder: r.was_optimal === false });
    setStatus(`${algoLabel()} played ${r.move + 1} after ${r.nodes.toLocaleString()} nodes `
              + `in ${r.search_ms.toFixed(2)} ms.`
              + (r.capped ? ` Hit its ${r.node_cap.toLocaleString()}-node ceiling.` : ""));
  }
  renderVersus();
}

/* Both players are deterministic, so from an empty board every game is the
   same game: "battle 10" would replay one script five times and read 0-10 or
   10-0. Each PAIR of games therefore starts from a shared random opening with
   the sides swapped, which is how the evaluation harness on the host measures
   it too -- neither side can win on the luck of the draw. */
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function openingBoard(plies) {
  const rnd = mulberry32(battle.pairSeed);
  const b = new Array(state.size).fill(0);
  let turn = 1;
  for (let i = 0; i < plies; i++) {
    const empty = [];
    for (let c = 0; c < state.size; c++) if (b[c] === 0) empty.push(c);
    if (!empty.length) break;
    b[empty[Math.floor(rnd() * empty.length)]] = turn;
    turn = turn === 1 ? 2 : 1;
  }
  return b;
}

async function runBattle(netSide) {
  if (battle.gameNo % 2 === 0) battle.pairSeed = (Math.random() * 1e9) | 0;
  battle.gameNo++;
  state.board = openingBoard(state.n > 3 ? 2 : 1);
  state.over = false;
  state.human = netSide;          // so the board labels the classifier's side
  $("analysis").hidden = true;
  drawBoard();
  while (!battle.stop) {
    const end = winnerOf(state.board);
    if (end) {
      if (end.w === 0) { battle.tally.draw++; setStatus("Draw.", "tie"); }
      else if (end.w === netSide) { battle.tally.win++; setStatus("Classifier wins.", "good"); }
      else { battle.tally.loss++; setStatus(algoLabel() + " wins.", "bad"); }
      drawBoard({ line: end.line });
      renderVersus();
      return;
    }
    await battleMove(netSide);
    await sleep(380);
  }
}

function resetTally() {
  battle.tally = { win: 0, draw: 0, loss: 0 };
  battle.net = { ms: 0, moves: 0, nodes: 0 };
  battle.alg = { ms: 0, nodes: 0, moves: 0 };
  battle.capped = false;
  renderVersus();
}

async function runBattles(n) {
  showBar(true);
  if (battle.running) return;
  resetTally();                 // each run is its own set, not a running total
  battle.running = true;
  battle.stop = false;
  document.body.classList.add("battling");
  for (let i = 0; i < n && !battle.stop; i++) {
    await runBattle(i % 2 === 0 ? 1 : 2);
    if (i < n - 1 && !battle.stop) await sleep(700);
  }
  battle.running = false;
  document.body.classList.remove("battling");
  if (battle.stop) setStatus("Battle stopped.");
}

function renderSizes(boards) {
  const el = $("sizes");
  el.innerHTML = "";
  // default to the largest board the host has a trained model for
  const biggest = boards.reduce((a2, b) => (b.n > a2.n ? b : a2), boards[0]);
  boards.forEach((b) => {
    const btn = document.createElement("button");
    btn.dataset.n = b.n;
    btn.dataset.k = b.k;
    btn.innerHTML = `${b.n}&times;${b.n}<span>${b.k} in a row</span>`;
    if (b.n === biggest.n) btn.classList.add("on");
    btn.addEventListener("click", () => {
      if (battle.running) return;
      [...el.children].forEach((x) => x.classList.toggle("on", x === btn));
      setBoardSize(b.n, b.k);
    });
    el.appendChild(btn);
  });
  if (biggest.n !== state.n) setBoardSize(biggest.n, biggest.k);
}

$("algos").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-a]");
  if (!btn || battle.running) return;
  battle.algo = btn.dataset.a;
  battle.depth = btn.dataset.d || "";
  [...$("algos").children].forEach((b) => b.classList.toggle("on", b === btn));
  resetTally();
});
/* Run the classifier against every opponent in turn and tabulate the lot:
   who wins, what it cost, and whether a search hit its ceiling. */
const GAUNTLET = [
  { algo: "random", depth: "", label: "Random" },
  { algo: "alphabeta", depth: "2", label: "Alpha-beta d2" },
  { algo: "alphabeta", depth: "4", label: "Alpha-beta d4" },
  { algo: "alphabeta", depth: "", label: "Alpha-beta, no limit" },
  { algo: "minimax", depth: "", label: "Plain minimax" },
];

function gauntletRows(rows) {
  const t = $("g-table");
  // Who is winning has to be readable at a glance, so each opponent is one
  // row with a verdict word, a win/draw/loss bar, and the cost underneath.
  let html = "";
  for (const r of rows) {
    const played = r.w + r.d + r.l;
    let verdict = "not played", vcls = "pending";
    if (r.done || played) {
      if (r.w > r.l) { verdict = "winning"; vcls = "win"; }
      else if (r.l > r.w) { verdict = "losing"; vcls = "loss"; }
      else if (played) { verdict = r.d === played ? "all drawn" : "level"; vcls = "draw"; }
    }
    const pc = (v) => (played ? (100 * v / played).toFixed(0) : 0);
    html += `<div class="grow-row ${r.done || played ? "" : "pending"}">` +
      `<div class="gr-head"><span class="gr-name">${r.label}</span>` +
      `<span class="gr-verdict ${vcls}">${verdict}</span></div>` +
      `<div class="gr-bar">` +
        `<i class="w" style="width:${pc(r.w)}%"></i>` +
        `<i class="d" style="width:${pc(r.d)}%"></i>` +
        `<i class="l" style="width:${pc(r.l)}%"></i></div>` +
      `<div class="gr-foot"><span><b>${r.w}</b> won &middot; <b>${r.d}</b> drawn ` +
        `&middot; <b>${r.l}</b> lost</span>` +
      `<span class="dim">${r.nodes.toLocaleString()}${r.capped ? "*" : ""} nodes &middot; ` +
        `${r.perMove === null ? "\u2014" : r.perMove.toFixed(2) + " ms"}/move</span></div></div>`;
  }
  t.innerHTML = html;
  $("gauntlet").hidden = false;
}

async function runGauntlet(roundsEach) {
  if (battle.running) return;
  const opponents = GAUNTLET.filter(
    (o) => !(o.algo === "minimax" && state.n > 3) &&
           !(o.depth && +o.depth > state.size));
  const rows = opponents.map((o) => ({
    label: o.label, w: 0, d: 0, l: 0, nodes: 0, perMove: null,
    capped: false, done: false,
  }));
  showBar(true);
  gauntletRows(rows);
  $("g-note").textContent =
    `${playerLabel()} vs ${opponents.length} opponents, ${roundsEach} game(s) each, `
    + `on ${state.n}\u00d7${state.n}.`
    + (state.n > 4 ? " The unbounded search takes about a second per move, so the"
                   + " last rows fill in slowly." : "");
  battle.running = true;
  battle.stop = false;
  document.body.classList.add("battling");
  for (let i = 0; i < opponents.length && !battle.stop; i++) {
    const o = opponents[i];
    battle.algo = o.algo;
    battle.depth = o.depth;
    battle.tally = { win: 0, draw: 0, loss: 0 };
    battle.net = { ms: 0, moves: 0, nodes: 0 };
    battle.alg = { ms: 0, nodes: 0, moves: 0 };
    battle.capped = false;
    [...$("algos").children].forEach((b) => b.classList.toggle(
      "on", b.dataset.a === o.algo && (b.dataset.d || "") === o.depth));
    for (let r = 0; r < roundsEach && !battle.stop; r++) {
      await runBattle(r % 2 === 0 ? 1 : 2);
      await sleep(260);
    }
    rows[i].w = battle.tally.win;
    rows[i].d = battle.tally.draw;
    rows[i].l = battle.tally.loss;
    rows[i].nodes = battle.alg.nodes;
    rows[i].perMove = battle.alg.moves ? battle.alg.ms / battle.alg.moves : null;
    rows[i].capped = battle.capped;
    rows[i].done = true;
    gauntletRows(rows);
  }
  battle.running = false;
  document.body.classList.remove("battling");
  const anyCapped = rows.some((r) => r.capped);
  $("g-note").textContent =
    `${playerLabel()} vs ${opponents.length} opponents on ${state.n}x${state.n}, ${roundsEach} game(s) each.`
    + (anyCapped ? " * hit its ceiling: an aborted exhaustive search returns a"
        + " guess from wherever it stopped, so it can play worse than a clean"
        + " shallow search." : "")
    + (state.n > 3 ? " Unpruned minimax is omitted: it cannot finish here." : "");
  setStatus("Gauntlet finished.");
}

if ($("players")) $("players").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-p]");
  if (!btn || battle.running) return;
  battle.player = btn.dataset.p;
  [...$("players").children].forEach((b) => b.classList.toggle("on", b === btn));
  resetTally();
});
$("battleall").addEventListener("click", () => runGauntlet(2));
$("battle1").addEventListener("click", () => runBattles(1));
$("battle10").addEventListener("click", () => runBattles(10));
$("battlestop").addEventListener("click", () => { battle.stop = true; });

(async function boot() {
  logEl.innerHTML = '<li class="empty">No model moves yet.</li>';
  const restored = restoreFromUrl();
  drawBoard();
  if (!restored) setTimeout(autoBattleFromUrl, 50);
  refreshScore();
  try {
    const p = await api("/api/ping");
    window.__ping = p;
    $("dot").className = "dot up";
    $("hostname").textContent = p.host;
    $("m-arch").textContent = (p.model.sizes || []).join("–");
    $("m-params").textContent = (p.model.parameters || 0).toLocaleString();
    $("m-pos").textContent = (p.model.positions || 0).toLocaleString() + " states";
    $("m-acc").textContent = (100 * (p.model.accuracy || 0)).toFixed(1) + "%";
    $("f-target").textContent = p.host_target;
    renderSizes(p.boards && p.boards.length
      ? p.boards : [{ n: 3, k: 3, cells: 9 }]);
    setStatus("Your move.");
    if (restored) {
      const q = new URLSearchParams(location.search);
      if (q.get("probs") === "1") {
        const r = isBig()
      ? await api("/api/nmove", { n: state.n, k: state.k, board: boardStr(state.board) })
      : await api("/api/move", { board: boardStr(state.board), difficulty: state.difficulty });
        const before = [...state.board];
        state.board[r.move] = turnOf(before);
        state.aiMoves++;
        if (r.was_optimal === false) state.aiBlunders++;
        state.rtts.push(r._rtt_ms);
        $("m-rtt").textContent = r._rtt_ms + " ms";
        logMove(r);
        refreshScore();
        drawBoard({ probs: r.probs, probBoard: before, chosen: r.move, blunder: !r.was_optimal });
        setStatus(`Model played ${r.move + 1} with ${(r.confidence * 100).toFixed(1)}% confidence. Your move.`);
      }
      if (q.get("analyse") === "1") await analyse();
    }
    autoBattleFromUrl();
  } catch (err) {
    $("dot").className = "dot down";
    $("hostname").textContent = "model unreachable";
    setStatus("Could not reach the model: " + err.message, "bad");
  }
})();
