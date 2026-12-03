#!/usr/bin/env python3
"""Emit the deck as one self-contained, animated HTML presentation.

Single file: the font and the screenshot are inlined, so it runs from a USB
stick with no server. Click or arrow keys to advance. Press P for a presenter
window that only you see — notes, timer, and a preview of the next slide.
"""
import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))

# Which deck to emit. Default keeps the original behaviour.
DECK_MODULE = sys.argv[1] if len(sys.argv) > 1 else "pitch_deck"
D = __import__(DECK_MODULE)

STEM = getattr(D, "PRESENT_STEM", "AlbinRushiti_TicTacToeAI")
TITLE = getattr(D, "PRESENT_TITLE", "Tic-Tac-Toe AI")
# Each deck gets its own localStorage channel, so two decks open at once do
# not drive each other's notes window.
KEY = getattr(D, "PRESENT_KEY", "ttt")
OUT = os.path.join(HERE, os.pardir, "docs", "slides", STEM + "_Presentation.html")


def b64(path, mime):
    with open(path, "rb") as fh:
        return "data:%s;base64,%s" % (mime, base64.b64encode(fh.read()).decode())


RUNTIME_CSS = """
/* ---------------------------------------------- stage, fixed 1920x1080 */
html, body { height:100%; overflow:hidden; background:#1a1a1a; }
#stage { position:absolute; top:50%; left:50%; width:1920px; height:1080px;
  transform-origin:50% 50%; }
section.slide { position:absolute; inset:0; display:none; page-break-after:auto; }
section.slide.is-active { display:block; }

#progress { position:fixed; top:0; left:0; height:5px; background:var(--accent);
  z-index:50; width:0; transition:width .35s cubic-bezier(.2,.8,.2,1); }
#hint { position:fixed; right:16px; bottom:14px; z-index:50;
  font-family:"JetBrainsMono Nerd Font","JetBrains Mono",monospace; font-size:12px;
  letter-spacing:.1em; text-transform:uppercase; color:#8A8A85; opacity:.0;
  transition:opacity .3s; pointer-events:none; }
body.show-hint #hint { opacity:.85; }

/* ------------------------------------------------------------ animation */
/* The resting state is always visible. Reveals only apply while the slide
   carries .revealing, which JS removes on a timer -- so if the animation
   clock never advances (print, background tab, headless), nothing is lost. */
@keyframes panelIn { from { opacity:0; transform:translateY(26px); clip-path:inset(0 0 100% 0); }
                     to   { opacity:1; transform:none;             clip-path:inset(0 0 0 0); } }
.slide.is-active.revealing .card { animation:panelIn .44s cubic-bezier(.16,.84,.3,1) both;
  animation-delay:calc(var(--i, 0) * 55ms); }
@keyframes sweep { from { background-size:0% 100%; } to { background-size:100% 100%; } }
.slide.is-active.revealing mark {
  background:linear-gradient(var(--accent),var(--accent)) left center / 0% 100% no-repeat;
  animation:sweep .5s cubic-bezier(.2,.8,.2,1) both;
  animation-delay:calc(var(--i, 0) * 55ms + .34s); }
.slide.is-active.revealing .card.lemon mark {
  background-image:linear-gradient(var(--ink),var(--ink)); }
@keyframes barGrow { from { transform:scaleX(0); } to { transform:scaleX(1); } }
.slide.is-active.revealing .bar { transform-origin:left center;
  animation:barGrow .5s cubic-bezier(.2,.8,.2,1) both;
  animation-delay:calc(var(--i, 0) * 55ms + var(--bi, 0) * 60ms + .2s); }
@keyframes rowIn { from { opacity:0; transform:translateX(-14px); } to { opacity:1; transform:none; } }
.slide.is-active.revealing tr { animation:rowIn .34s ease-out both;
  animation-delay:calc(var(--i, 0) * 55ms + var(--ri, 0) * 45ms + .12s); }
@media (prefers-reduced-motion: reduce) {
  .slide.is-active.revealing .card, .slide.is-active.revealing mark,
  .slide.is-active.revealing .bar, .slide.is-active.revealing tr { animation:none !important; }
  .slide.is-active.revealing mark { background:var(--accent); }
}

/* ------------------------------------- classifier flow, staged reveal */
/* Each stage keys off --p (its index) so the data visibly moves left to
   right: board -> features -> network -> probabilities. Resting state is
   the finished diagram, so the PDF and a stalled clock both look right. */
@keyframes popIn { from { opacity:0; transform:scale(.72); } to { opacity:1; transform:none; } }
.slide.is-active.revealing .mini-board div {
  animation:popIn .3s cubic-bezier(.2,1.3,.4,1) both;
  animation-delay:calc(.35s + var(--p) * 45ms); }

@keyframes featIn { from { opacity:0; transform:translateY(-8px); } to { opacity:1; transform:none; } }
.slide.is-active.revealing .feat i {
  animation:featIn .26s ease-out both; animation-delay:calc(.95s + var(--p) * 18ms); }
@keyframes litUp { 0% { background:rgba(245,244,239,.16); }
                   45% { background:#fff; } 100% { background:var(--accent); } }
.slide.is-active.revealing .feat i.on {
  animation:featIn .26s ease-out both, litUp .5s ease-out both;
  animation-delay:calc(.95s + var(--p) * 18ms), calc(1.0s + var(--p) * 18ms); }

@keyframes drawLine { from { stroke-dashoffset:var(--len); } to { stroke-dashoffset:0; } }
.slide.is-active.revealing .net line {
  --len:420; stroke-dasharray:var(--len); animation:drawLine .5s ease-out both;
  animation-delay:calc(1.55s + var(--e) * 9ms); }
.slide.is-active.revealing .net circle {
  animation:popIn .26s cubic-bezier(.2,1.3,.4,1) both;
  animation-delay:calc(1.5s + var(--p) * 22ms); }
@keyframes firePulse { 0%,100% { r:6; } 50% { r:11; } }
.slide.is-active.revealing .net circle.acc {
  animation:popIn .26s cubic-bezier(.2,1.3,.4,1) both, firePulse .55s ease-in-out 2;
  animation-delay:calc(1.5s + var(--p) * 22ms), 2.35s; }

@keyframes barOut { from { width:0; } to { width:var(--w); } }
.slide.is-active.revealing .outs .obar {
  animation:barOut .46s cubic-bezier(.2,.8,.2,1) both;
  animation-delay:calc(2.3s + var(--p) * 55ms); }
@keyframes valIn { from { opacity:0; } to { opacity:1; } }
.slide.is-active.revealing .outs .ov {
  animation:valIn .3s ease-out both; animation-delay:calc(2.45s + var(--p) * 55ms); }
@keyframes winFlash { 0%,100% { transform:none; } 40% { transform:scale(1.06); } }
.slide.is-active.revealing .outs .orow.win {
  animation:winFlash .5s ease-in-out both; animation-delay:3.0s;
  transform-origin:left center; }

/* ------------------------------------------------- speed comparison bars */
.slide.is-active.revealing .race .rfill {
  animation:barOut .85s cubic-bezier(.16,.9,.3,1) both; }
.slide.is-active.revealing .race .rrow:nth-child(1) .rfill { animation-delay:.5s; }
.slide.is-active.revealing .race .rrow:nth-child(2) .rfill { animation-delay:1.0s; }
.slide.is-active.revealing .race .rrow:nth-child(3) .rfill { animation-delay:1.5s; }
@media (prefers-reduced-motion: reduce) {
  .slide.is-active.revealing .mini-board div,
  .slide.is-active.revealing .feat i,
  .slide.is-active.revealing .net line,
  .slide.is-active.revealing .net circle,
  .slide.is-active.revealing .outs .obar,
  .slide.is-active.revealing .outs .ov,
  .slide.is-active.revealing .outs .orow.win,
  .slide.is-active.revealing .race .rfill { animation:none !important; }
}

.no-anim * { animation:none !important; transition:none !important; }
@media print {
  @page { size:1920px 1080px; margin:0; }
  html, body { overflow:visible; background:#fff; }
  #progress, #hint { display:none; }
  #stage { position:static; transform:none !important; width:auto; height:auto; }
  section.slide { display:block !important; position:relative; width:1920px; height:1080px;
    page-break-after:always; break-after:page; }
  section.slide .card { animation:none !important; }
}
"""

PRESENTER_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#141414;color:#F5F4EF;
  font-family:"JetBrainsMono Nerd Font","JetBrains Mono",ui-monospace,monospace;}
.top{display:flex;align-items:center;gap:18px;padding:14px 20px;border-bottom:1px solid #2e2e2e;}
.top .num{font-size:30px;font-weight:700;letter-spacing:.04em}
.top .timer{font-size:30px;font-weight:700;margin-left:auto;font-variant-numeric:tabular-nums}
.top .timer.run{color:#E6FF3D}
.top .est{font-size:12px;letter-spacing:.1em;color:#8A8A85;text-transform:uppercase}
.wrap{display:grid;grid-template-columns:1fr 400px;gap:18px;padding:18px 20px;}
.notes h2{font-family:Arial,Helvetica,sans-serif;font-size:15px;letter-spacing:.14em;
  text-transform:uppercase;color:#8A8A85;margin:0 0 10px;font-weight:400}
.notes .say{font-family:Arial,Helvetica,sans-serif;font-size:25px;line-height:1.45;}
.notes .meta{margin-top:18px;padding:12px 14px;border-left:3px solid #E6FF3D;background:#1d1d1a;
  font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.45;color:#d8d8d0}
.badge{display:inline-block;background:#E6FF3D;color:#0A0A0A;padding:3px 9px;font-size:11px;
  letter-spacing:.1em;text-transform:uppercase;font-weight:700;margin-left:10px}
.side .lab{font-size:11px;letter-spacing:.14em;color:#8A8A85;text-transform:uppercase;margin-bottom:8px}
.mini{width:400px;height:225px;overflow:hidden;position:relative;background:#ECECE8;margin-bottom:18px}
.mini .inner{width:1920px;height:1080px;transform:scale(.2083);transform-origin:0 0;position:absolute;top:0;left:0}
.nextt{font-family:Arial,Helvetica,sans-serif;font-size:17px;line-height:1.4;color:#b9b9b2}
.keys{padding:12px 20px;border-top:1px solid #2e2e2e;font-size:12px;letter-spacing:.08em;
  color:#8A8A85;text-transform:uppercase}
.keys b{color:#E6FF3D;font-weight:400}
"""

RUNTIME_JS = """
(function () {
  var NOTES = __NOTES__;
  var slides = [].slice.call(document.querySelectorAll("section.slide"));
  var n = slides.length, cur = 0, pres = null, t0 = null, paused = 0;
  var hintTimer = null, revealTimer = null;

  // stagger indices, once
  slides.forEach(function (s) {
    [].slice.call(s.querySelectorAll(".card")).forEach(function (c, i) {
      c.style.setProperty("--i", i);
    });
    [].slice.call(s.querySelectorAll(".bar")).forEach(function (b, i) {
      b.style.setProperty("--bi", i);
    });
    [].slice.call(s.querySelectorAll("tr")).forEach(function (r, i) {
      r.style.setProperty("--ri", i);
    });
    [].slice.call(s.querySelectorAll("mark")).forEach(function (m) {
      var c = m.closest(".card");
      if (c) m.style.setProperty("--i", c.style.getPropertyValue("--i") || 0);
    });
  });

  function fit() {
    var k = Math.min(innerWidth / 1920, innerHeight / 1080);
    document.getElementById("stage").style.transform =
      "translate(-50%,-50%) scale(" + k + ")";
  }
  addEventListener("resize", fit); fit();

  function countUp(el) {
    var raw = el.getAttribute("data-val") || el.textContent;
    el.setAttribute("data-val", raw);
    var m = raw.match(/^([^0-9]*)([0-9][0-9,]*)(\\.[0-9]+)?(.*)$/);
    if (!m) return;
    var pre = m[1], intPart = m[2].replace(/,/g, ""), dec = m[3] || "", post = m[4];
    var target = parseFloat(intPart + dec), places = dec ? dec.length - 1 : 0;
    var grouped = m[2].indexOf(",") >= 0, dur = 620, start = null;
    function fmt(v) {
      var s = v.toFixed(places);
      if (grouped) {
        var p = s.split("."); 
        p[0] = p[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, ",");
        s = p.join(".");
      }
      return pre + s + post;
    }
    function step(ts) {
      if (start === null) start = ts;
      var p = Math.min(1, (ts - start) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(target * e);
      if (p < 1) requestAnimationFrame(step); else el.textContent = raw;
    }
    el.textContent = fmt(0);
    requestAnimationFrame(step);
    // rAF is throttled in background tabs; guarantee the final value anyway
    setTimeout(function () { el.textContent = raw; }, dur + 260);
  }

  function show(i, replay) {
    i = Math.max(0, Math.min(n - 1, i));
    if (i === cur && !replay) return;
    slides[cur].classList.remove("is-active");
    cur = i;
    var s = slides[cur];
    s.classList.add("is-active");
    // restart the reveal; the timer below guarantees the resting state
    s.classList.remove("revealing");
    void s.offsetWidth;
    s.classList.add("revealing");
    clearTimeout(revealTimer);
    var cards = s.querySelectorAll(".card").length;
    var span = parseInt(s.dataset.seq, 10) || (55 * cards + 900);
    revealTimer = setTimeout(function () {
      s.classList.remove("revealing");
    }, span);
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      [].slice.call(s.querySelectorAll(".stat")).forEach(function (el) {
        var card = el.closest(".card");
        var ord = card ? (parseInt(card.style.getPropertyValue("--i"), 10) || 0) : 0;
        setTimeout(function () { countUp(el); }, 180 + 55 * ord);
      });
    }
    document.getElementById("progress").style.width =
      ((cur + 1) / n * 100) + "%";
    if (t0 === null && cur > 0) t0 = Date.now();
    renderPresenter();
    publish();
  }

  // Broadcast the current slide so a separate notes window can follow along.
  // localStorage is shared by every file:// page, so this works with no
  // server, no pop-up permission and across two displays.
  function publish() {
    try {
      localStorage.setItem(__KEY__ + "-state", JSON.stringify({
        i: cur, n: n, at: Date.now()
      }));
    } catch (e) {}
  }
  setInterval(publish, 500);

  // Accept next/prev/goto from the notes window.
  var lastCmd = "";
  setInterval(function () {
    var raw;
    try { raw = localStorage.getItem(__KEY__ + "-cmd"); } catch (e) { return; }
    if (!raw || raw === lastCmd) return;
    lastCmd = raw;
    var c;
    try { c = JSON.parse(raw); } catch (e) { return; }
    if (c.c === "next") next();
    else if (c.c === "prev") prev();
    else if (c.c === "goto") show(c.i);
  }, 150);

  function next() { show(cur + 1); }
  function prev() { show(cur - 1); }

  function flashHint() {
    document.body.classList.add("show-hint");
    clearTimeout(hintTimer);
    hintTimer = setTimeout(function () {
      document.body.classList.remove("show-hint");
    }, 2600);
  }

  // ------------------------------------------------------------ presenter
  function openPresenter() {
    if (pres && !pres.closed) { pres.focus(); return; }
    pres = open("", "ttt-presenter", "width=1180,height=760");
    if (!pres) {
      document.getElementById("hint").textContent =
        "allow pop-ups for this page, then press P again";
      flashHint();
      return;
    }
    var d = pres.document;
    d.open();
    d.write("<!doctype html><html><head><meta charset='utf-8'>" +
      "<title>Presenter \\u2014 " + __TITLE__ + "</title><style>" +
      document.getElementById("deck-css").textContent +
      "</style><style>" + __PRES_CSS__ + "</style></head><body>" +
      "<div class='top'><span class='num' id='p-num'></span>" +
      "<span class='est' id='p-est'></span>" +
      "<span class='timer' id='p-timer'>00:00</span></div>" +
      "<div class='wrap'><div class='notes'>" +
      "<h2 id='p-title'></h2><div class='say' id='p-say'></div>" +
      "<div id='p-meta'></div></div>" +
      "<div class='side'><div class='lab'>Next slide</div>" +
      "<div class='mini'><div class='inner no-anim' id='p-mini'></div></div>" +
      "<div class='lab'>Then say</div><div class='nextt' id='p-next'></div>" +
      "</div></div><div class='keys'>" +
      "<b>\\u2190 \\u2192</b> move &nbsp; <b>T</b> timer &nbsp; <b>R</b> reset" +
      " &nbsp; <b>F</b> fullscreen on the other window</div></body></html>");
    d.close();
    d.addEventListener("keydown", onKey);
    renderPresenter();
  }

  function renderPresenter() {
    if (!pres || pres.closed) return;
    var d = pres.document, nt = NOTES[cur] || {};
    var set = function (id, html) { var e = d.getElementById(id); if (e) e.innerHTML = html; };
    set("p-num", String(cur + 1).padStart(2, "0") + " / " + String(n).padStart(2, "0"));
    set("p-est", (nt.time ? nt.time + " planned" : "") +
        (nt.fast ? "<span class='badge'>60s path</span>" : ""));
    set("p-title", nt.t || "");
    set("p-say", nt.say || "");
    set("p-meta", nt.meta ? "<div class='meta'>" + nt.meta + "</div>" : "");
    var nx = NOTES[cur + 1];
    set("p-next", nx ? ("<b>" + (nx.t || "") + "</b> &mdash; " + (nx.say || "")
                        .slice(0, 160) + "\\u2026") : "End of deck.");
    var mini = d.getElementById("p-mini");
    if (mini) {
      mini.innerHTML = "";
      if (slides[cur + 1]) {
        var clone = d.importNode(slides[cur + 1], true);
        clone.classList.remove("is-active");
        clone.style.display = "block";
        mini.appendChild(clone);
      }
    }
  }

  setInterval(function () {
    if (!pres || pres.closed) return;
    var e = pres.document.getElementById("p-timer");
    if (!e) return;
    var ms = t0 === null ? 0 : (paused || Date.now()) - t0;
    var s = Math.floor(ms / 1000);
    e.textContent = String(Math.floor(s / 60)).padStart(2, "0") + ":" +
                    String(s % 60).padStart(2, "0");
    e.className = "timer" + (t0 !== null && !paused ? " run" : "");
  }, 250);

  // ----------------------------------------------------------------- input
  function onKey(e) {
    var k = e.key;
    if (k === "ArrowRight" || k === " " || k === "PageDown" || k === "ArrowDown") { next(); e.preventDefault(); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "ArrowUp") { prev(); e.preventDefault(); }
    else if (k === "Home") show(0);
    else if (k === "End") show(n - 1);
    else if (k === "p" || k === "P") openPresenter();
    else if (k === "f" || k === "F") {
      if (document.fullscreenElement) document.exitFullscreen();
      else document.documentElement.requestFullscreen();
    }
    else if (k === "t" || k === "T") {
      if (t0 === null) t0 = Date.now();
      else if (paused) { t0 += Date.now() - paused; paused = 0; }
      else paused = Date.now();
    }
    else if (k === "r" || k === "R") { t0 = null; paused = 0; }
    else if (k >= "1" && k <= "9") show(parseInt(k, 10) - 1);
    else if (k === "Escape") { if (pres && !pres.closed) pres.close(); }
  }
  addEventListener("keydown", onKey);

  addEventListener("click", function (e) {
    if (e.target.closest("a")) return;
    (e.clientX < innerWidth * 0.18 ? prev : next)();
  });
  addEventListener("contextmenu", function (e) { e.preventDefault(); prev(); });
  addEventListener("mousemove", flashHint);
  var tx = null;
  addEventListener("touchstart", function (e) { tx = e.changedTouches[0].clientX; });
  addEventListener("touchend", function (e) {
    if (tx === null) return;
    var dx = e.changedTouches[0].clientX - tx;
    if (Math.abs(dx) > 42) (dx < 0 ? next : prev)();
    tx = null;
  });

  show(0, true);
  flashHint();
  setTimeout(flashHint, 2400);
  setTimeout(flashHint, 5200);
})();
"""



NOTES_PAGE_CSS = """
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:#141414;color:#F5F4EF;font-family:Arial,Helvetica,sans-serif;
  display:flex;flex-direction:column;}
.mono{font-family:"JetBrainsMono Nerd Font","JetBrains Mono",ui-monospace,monospace}
header{display:flex;align-items:center;gap:20px;padding:16px 26px;border-bottom:1px solid #2f2f2f;flex:none}
header .num{font-size:34px;font-weight:700;letter-spacing:.04em}
header .est{font-size:12px;letter-spacing:.12em;color:#8A8A85;text-transform:uppercase}
header .link{margin-left:auto;font-size:11px;letter-spacing:.12em;color:#8A8A85;text-transform:uppercase}
header .link.live{color:#E6FF3D}
header .timer{font-size:34px;font-weight:700;font-variant-numeric:tabular-nums;margin-left:20px}
header .timer.run{color:#E6FF3D}
main{flex:1;overflow:auto;padding:26px 30px}
h2{font-size:14px;letter-spacing:.16em;text-transform:uppercase;color:#8A8A85;margin:0 0 14px;font-weight:400}
.say{font-size:30px;line-height:1.46;max-width:30em}
.meta{margin-top:24px;padding:14px 18px;border-left:4px solid #E6FF3D;background:#1d1d19;
  font-size:18px;line-height:1.5;color:#dcdcd4;max-width:40em}
.badge{display:inline-block;background:#E6FF3D;color:#0A0A0A;padding:3px 10px;font-size:11px;
  letter-spacing:.1em;text-transform:uppercase;font-weight:700;margin-left:12px}
.next{border-top:1px solid #2f2f2f;padding:18px 30px;flex:none;color:#9a9a93;font-size:17px;line-height:1.45}
.next b{color:#F5F4EF}
footer{padding:12px 30px;border-top:1px solid #2f2f2f;flex:none;font-size:11.5px;letter-spacing:.09em;
  color:#8A8A85;text-transform:uppercase}
footer b{color:#E6FF3D;font-weight:400}
.warn{margin:26px 30px;padding:16px 20px;border:1.5px solid #E6FF3D;color:#E6FF3D;font-size:16px}
"""

NOTES_PAGE_JS = """
(function () {
  var NOTES = __NOTES__, last = -1, lastSeen = 0, t0 = null, paused = 0;
  var $ = function (id) { return document.getElementById(id); };
  var pad = function (v) { return String(v).padStart(2, "0"); };

  function render(i, n) {
    var nt = NOTES[i] || {};
    $("num").textContent = pad(i + 1) + " / " + pad(n || NOTES.length);
    $("est").innerHTML = (nt.time ? nt.time + " planned" : "") +
      (nt.fast ? "<span class='badge'>60s path</span>" : "");
    $("title").textContent = nt.t || "";
    $("say").textContent = nt.say || "";
    $("meta").innerHTML = nt.meta ? "<div class='meta'>" + nt.meta + "</div>" : "";
    var nx = NOTES[i + 1];
    $("next").innerHTML = nx
      ? "<b>Next &mdash; " + nx.t + ".</b> " + nx.say
      : "<b>End of deck.</b> Stop talking and take questions.";
  }

  function poll() {
    var raw = null;
    try { raw = localStorage.getItem(__KEY__ + "-state"); } catch (e) {}
    if (!raw) return;
    var st;
    try { st = JSON.parse(raw); } catch (e) { return; }
    var live = Date.now() - st.at < 2500;
    $("link").textContent = live ? "following the deck" : "deck not open";
    $("link").className = "link" + (live ? " live" : "");
    if (st.i !== last) {
      last = st.i;
      render(st.i, st.n);
      if (t0 === null && st.i > 0) t0 = Date.now();
    }
  }
  render(0, NOTES.length);
  setInterval(poll, 180);
  poll();

  function send(c, i) {
    try {
      localStorage.setItem(__KEY__ + "-cmd", JSON.stringify({ c: c, i: i, id: Math.random() }));
    } catch (e) {}
  }

  addEventListener("keydown", function (e) {
    var k = e.key;
    if (k === "ArrowRight" || k === " " || k === "PageDown") { send("next"); e.preventDefault(); }
    else if (k === "ArrowLeft" || k === "PageUp") { send("prev"); e.preventDefault(); }
    else if (k === "Home") send("goto", 0);
    else if (k >= "1" && k <= "9") send("goto", parseInt(k, 10) - 1);
    else if (k === "t" || k === "T") {
      if (t0 === null) t0 = Date.now();
      else if (paused) { t0 += Date.now() - paused; paused = 0; }
      else paused = Date.now();
    }
    else if (k === "r" || k === "R") { t0 = null; paused = 0; }
  });

  setInterval(function () {
    var ms = t0 === null ? 0 : (paused || Date.now()) - t0;
    var s = Math.floor(ms / 1000);
    var e = $("timer");
    e.textContent = pad(Math.floor(s / 60)) + ":" + pad(s % 60);
    e.className = "timer" + (t0 !== null && !paused ? " run" : "");
  }, 250);
})();
"""


def build_notes_page(nnotes):
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Speaker notes \u2014 %s</title>"
        "<style>%s</style></head><body>"
        "<header><span class='num mono' id='num'>01 / %02d</span>"
        "<span class='est mono' id='est'></span>"
        "<span class='link mono' id='link'>waiting for the deck</span>"
        "<span class='timer mono' id='timer'>00:00</span></header>"
        "<main><h2 id='title'></h2><div class='say' id='say'></div>"
        "<div id='meta'></div></main>"
        "<div class='next' id='next'></div>"
        "<footer><b>\u2190 \u2192</b> change slide &nbsp;&middot;&nbsp; <b>T</b> start / pause timer"
        " &nbsp;&middot;&nbsp; <b>R</b> reset &nbsp;&middot;&nbsp; keep this window on your own screen"
        "</footer><script>%s</script></body></html>"
        % (TITLE, NOTES_PAGE_CSS, len(D.SLIDES),
           NOTES_PAGE_JS.replace("__NOTES__", json.dumps(nnotes))
                        .replace("__KEY__", json.dumps(KEY)))
    ).replace("\u2190", "\u2190")


def main():
    font = b64(os.path.join(HERE, os.pardir, "docs", "fonts", "SpaceGrotesk-latin.woff2"), "font/woff2")
    # Only pay for the screenshot if a slide actually shows it.
    uses_shot = any('src="../figures/02_hard_probs.png"' in s["panels"] for s in D.SLIDES)
    shot = b64(os.path.join(HERE, os.pardir, "docs", "figures", "02_hard_probs.png"), "image/png") if uses_shot else ""

    css = D.CSS
    # inline the font, drop the latin-ext face (not needed for this copy)
    css = css.replace("url(../fonts/SpaceGrotesk-latin.woff2)", "url(%s)" % font)
    i = css.find('@font-face { font-family: "Space Grotesk"; font-style: normal; font-weight: 300 700;\n  src: url(../fonts/SpaceGrotesk-latin-ext.woff2)')
    if i >= 0:
        j = css.find("}", css.find("unicode-range", i)) + 1
        css = css[:i] + css[j:]
    # screen deck: no page breaks, dark surround
    css = css.replace("@page { size: 1920px 1080px; margin: 0; }", "")

    body = []
    nnotes = []
    for idx, s in enumerate(D.SLIDES, 1):
        panels = s["panels"].replace('src="../figures/02_hard_probs.png"', 'src="%s"' % shot)
        pg = '<div class="pagenum %s">%02d / %02d</div>' % (s["page"], idx, len(D.SLIDES))
        seq = ' data-seq="%d"' % s["seq"] if s.get("seq") else ""
        body.append('<section class="slide"%s><div class="frame">%s</div>%s</section>'
                    % (seq, panels, pg))
        nnotes.append(s["notes"])

    js = (RUNTIME_JS
          .replace("__NOTES__", json.dumps(nnotes))
          .replace("__PRES_CSS__", json.dumps(PRESENTER_CSS))
          .replace("__KEY__", json.dumps(KEY))
          .replace("__TITLE__", json.dumps(TITLE)))

    html = (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>%s</title>"
        "<style id='deck-css'>%s%s</style></head><body>"
        "<div id='progress'></div><div id='stage'>%s</div>"
        "<div id='hint'>click or \\u2192 to advance &middot; <b>P = speaker notes window</b> &middot; F = fullscreen</div>"
        "<script>%s</script></body></html>"
        % (TITLE, css, RUNTIME_CSS, "".join(body), js)
    ).replace("\\u2192", "\u2192").replace("\\u2026", "\u2026")

    with open(OUT, "w") as fh:
        fh.write(html)

    notes_out = os.path.join(HERE, os.pardir, "docs", "slides", STEM + "_Notes.html")
    with open(notes_out, "w") as fh:
        fh.write(build_notes_page(nnotes))

    print("  %s" % OUT)
    print("  %d slides, %.0f KB, self-contained" % (len(D.SLIDES), os.path.getsize(OUT) / 1024))
    print("  %s" % notes_out)
    print("  notes window, %.0f KB, follows the deck via shared browser storage"
          % (os.path.getsize(notes_out) / 1024))


if __name__ == "__main__":
    main()
