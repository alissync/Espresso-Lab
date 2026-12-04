"""Animated cutaway of the HX espresso machine.

Builds a JSON payload from a simulation result and renders
components/machine_cute.html (SVG + JavaScript) inside the Streamlit page.
Playback runs entirely in the browser, so it is smooth and does not
re-run the Python script.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import streamlit as st

import hx_model as hx

_DIR = Path(__file__).parent / "components"

# Boiler sits at x 110..710, y 150..400 in the 1200 x 640 drawing.
_BX, _BY, _SX, _SY = 110.0, 150.0, 600.0 / 320.0, 250.0 / 200.0


def _map(pts: np.ndarray) -> np.ndarray:
    """Map the original 640 x 410 cutaway coordinates into the new drawing."""
    out = np.empty_like(pts, dtype=float)
    out[:, 0] = _BX + (pts[:, 0] - 70) * _SX
    out[:, 1] = _BY + (pts[:, 1] - 80) * _SY
    return out


def _mround(x: float) -> int:
    return int(math.floor(x + 0.5))


def tube_points(R: hx.Result) -> np.ndarray:
    """Path of the HX tube (port of hxPoints in hx_app.m), in drawing coordinates."""
    p, g, y = R.p, R.g, 212.0
    if p["geo"] == "helix":
        n = max(3, min(14, _mround(g["L"] / (math.pi * g["coil"]))))
        A = min(52, 14 + g["coil"] * 1000 * 0.45)
        s = np.linspace(0, 1, n * 24 + 1)
        x = 95 + 270 * s + A * 0.18 * np.cos(2 * np.pi * n * s) - A * 0.18
        mid = np.column_stack([x, y + A * np.sin(2 * np.pi * n * s)])
        pts = np.vstack([[40, y], [95, y], mid, [365, y], [400, y]])
    elif p["geo"] == "serp":
        n = max(1, min(6, _mround(g["L"] / (0.88 * g["Lb"]))))
        lst = [[40, 252]]
        for i in range(n):
            yy = 252 - i * 14
            lst += [[95, yy], [365, yy]] if i % 2 == 0 else [[365, yy], [95, yy]]
            if i < n - 1:
                lst.append([lst[-1][0], yy - 14])
        lst.append([400, lst[-1][1]])
        pts = np.array(lst, float)
    else:
        pts = np.array([[40, y], [400, y]], float)
    return _map(pts)


def _chunks(pts: np.ndarray, n: int) -> list[np.ndarray]:
    """Split a polyline into n pieces of equal length."""
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))])
    T = d[-1]

    def at(s):
        i = min(max(int(np.searchsorted(d, s)), 1), len(d) - 1)
        f = (s - d[i - 1]) / max(d[i] - d[i - 1], 1e-12)
        return pts[i - 1] + f * (pts[i] - pts[i - 1])

    out = []
    for j in range(n):
        a, b = T * j / n, T * (j + 1) / n
        inside = (d > a) & (d < b)
        out.append(np.vstack([at(a), pts[inside], at(b)]))
    return out


def _r(a, nd=2):
    return np.round(np.asarray(a, float), nd).tolist()


def _standby(R: hx.Result) -> list:
    """Eco standby windows in the session: before the morning rush, and after the last shot."""
    if not R.p.get("eco"):
        return []
    out = [list(R.standby)] if R.standby else []
    out.append([float(R.at[-1]) + hx.SHOT + 50 + 120, hx.TEND])
    return out


def _tin(p: dict) -> float:
    """Water temperature entering the HX during a shot (heat recovery warms it)."""
    if p["rec"] == "drain":
        return hx.TC + p["eps"] * 0.5 * (85 - hx.TC)
    return hx.TC


def _shot_stats(R: hx.Result) -> list:
    return [dict(mean=round(s.mean, 2), swing=round(s.swing, 2), start=round(s.start, 2), bar=round(s.bar, 2)) for s in R.shots]


def _events(R: hx.Result) -> list:
    out = []
    for e in R.events:
        o = dict(e["order"])
        out.append(dict(order=o, hw=list(e["hw"]) if e["hw"] else None, steam=[float(x) for x in e["steam"]] if e["steam"] else None,
                        wait=float(e["wait"] or 0), milkT=None if e["milkT"] is None else round(float(e["milkT"]), 1)))
    return out


def payload(R: hx.Result) -> dict:
    p, rec = R.p, R.rec
    pts = tube_points(R)
    segs = _chunks(pts, hx.NSEG)
    fins = []
    if p["geo"] == "fin":
        y = pts[0, 1]
        for x in np.arange(166, 655, 13):
            k = min(hx.NSEG - 1, int((x - 166) / (655 - 166) * hx.NSEG))
            fins.append([round(float(x), 1), round(float(y), 1), k])
    brew = np.where(np.isnan(rec["brew"]), -1, rec["brew"])
    G = hx.goals(R)
    return dict(
        t=_r(rec["t"], 1), Tb=_r(rec["Tb"]), Tg=_r(rec["Tg"]), hx=_r(rec["hx"]), Tbb=_r(rec["Tbb"]),
        brew=_r(brew), Qh=_r(rec["Qh"], 0), Qhb=_r(rec["Qhb"], 0), Qt=_r(rec["Qt"], 0), E=_r(rec["E"] / 3.6e6, 4),
        Ploss=_r(rec["Ploss"], 0), Pcof=_r(rec["Pcof"], 0), Pst=_r(rec["Pst"], 0), Qhx=_r(rec["Qhx"], 0), Pb=_r(rec["Pb"], 2), Phw=_r(rec["Phw"], 0),
        Ein=_r(rec["E"] / 1e3, 1), Eloss=_r(rec["Eloss"] / 1e3, 1), Ecof=_r(rec["Ecof"] / 1e3, 1), Est=_r(rec["Est"] / 1e3, 1),
        standby=_standby(R), flush=[[float(a) + hx.SHOT + 2, float(a) + hx.SHOT + 6] for a in R.at] if p.get("clean") else [],
        tin=_tin(p),
        seg=np.round(rec["seg"], 1).tolist(),
        at=[float(a) for a in R.at], shot=hx.SHOT, ready=R.ready, tend=hx.TEND,
        tube=_r(pts, 1), segs=[_r(s, 1) for s in segs], fins=fins,
        p=dict(geo=p["geo"], mat=p["mat"], bm=p["bm"], ins=p["ins"], it=p["it"], ctrl=p["ctrl"],
               gic=p["gic"], trim=bool(p["trim"]), rec=p["rec"], steam=bool(p["steam"]),
               d=p["d"], P=p["P"], pt=p["pt"], ts=p["ts"], tt=p["tt"], eco=bool(p.get("eco")),
               eco_drop=p.get("eco_drop", 20), screen=bool(p.get("screen")), clean=bool(p.get("clean")), bv=p["bv"], gm=p["gm"],
               arch=p.get("arch", "hx"), tb=p.get("tb", 95.0), bb_v=p.get("bb_v", 0.75), bb_P=p.get("bb_P", 1000),
               pump=p.get("pump", "vibe"), opv=p.get("opv", 12.0)),
        fault=p.get("fault") or {},
        events=_events(R), orders=R.orders or [], shotStats=_shot_stats(R),
        goals=[dict(ok=bool(g["ok"]), value=g["value"]) for g in G],
        drinks=hx.DRINKS, milks=hx.MILKS,
    )


# Two-way bridge: the game runs in an iframe inside a Streamlit component, so clicks in the
# game (swap a part, new orders, inspect a part) can come back to Python.
_BRIDGE_JS = """
export default function(c) {
  const { parentElement, data, setTriggerValue } = c;
  const H = (window.__espressoH = window.__espressoH || {});
  // parentElement can be a shadow root (no style), so everything goes in our own box
  let box = parentElement.querySelector('div.espresso-box');
  if (!box) { box = document.createElement('div'); box.className = 'espresso-box'; box.style.position = 'relative'; parentElement.appendChild(box); }
  let fr = box.querySelector('iframe.live');
  if (!fr || fr.dataset.h !== data.h) {
    const old = fr;
    const h0 = H[data.k] || data.h0 || 900;
    // keep the space (and the old picture) while the new machine loads, so the page doesn't jump
    box.style.minHeight = h0 + 'px';
    fr = document.createElement('iframe'); fr.className = 'live'; fr.dataset.h = data.h;
    fr.style.cssText = 'width:100%;border:0;display:block;height:' + h0 + 'px' + (old ? ';position:absolute;top:0;left:0;opacity:0' : '');
    fr.setAttribute('title', data.title || 'Espresso machine');
    fr.srcdoc = data.html;
    fr.addEventListener('load', () => {
      if (typeof window.__espressoSplit === 'number') fr.contentWindow.postMessage({ kind: 'setSplit', v: window.__espressoSplit }, '*');
      setTimeout(() => {
        if (old) { old.remove(); fr.style.position = ''; fr.style.opacity = 1; }
        box.style.minHeight = '';
        if (window.__espressoSwapped) { window.__espressoSwapped = false; fr.scrollIntoView({ block: 'start', behavior: 'smooth' }); }
      }, 250);
    });
    box.appendChild(fr);
  }
  const on = (e) => { if (e.source !== fr.contentWindow) return; const m = e.data || {};
    if (m.kind === 'h' && m.h > 50) { fr.style.height = (m.h + 8) + 'px'; H[data.k] = m.h + 8; }
    else if (m.kind === 'split') window.__espressoSplit = m.v;
    else if (m.kind === 'ev') { if (m.ev && m.ev.type === 'swap') window.__espressoSwapped = true; setTriggerValue('event', m.ev); } };
  window.addEventListener('message', on);
  return () => window.removeEventListener('message', on);
}
"""
_bridge = None


def _get_bridge():
    global _bridge
    if _bridge is None:
        _bridge = st.components.v2.component("espresso_lab_game", js=_BRIDGE_JS)
    return _bridge


def build_html(R: hx.Result, mode: str = "free", start_t: float | None = None, swap: dict | None = None,
               match: dict | None = None, hide_charts: bool = False, autostart: bool = False, readings: dict | None = None) -> str:
    data = payload(R)
    data.update(mode=mode, swap=swap or {}, match=match, hideCharts=hide_charts, autostart=autostart, readings=readings or {},
                start=float(R.at[0] + 12 if start_t is None else start_t))
    head = (_DIR / "cafe_head.html").read_text(encoding="utf-8")
    js = "".join((_DIR / f"cafe_{c}.js").read_text(encoding="utf-8") for c in "abcdefg")
    js = js.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":"), default=float))
    return head + "<script>\n" + js + "\n</script>\n</body>\n</html>"


def render(R: hx.Result, key: str, mode: str = "free", on_event=None, height0: int = 1100, **kw):
    """Draw the game window. on_event(ev) is called with whatever the game sends back."""
    import hashlib
    html = build_html(R, mode=mode, **kw)
    h = hashlib.md5(html.encode()).hexdigest()
    cb_key = f"{key}__ev"

    def _cb():
        v = st.session_state.get(key)
        ev = getattr(v, "event", None) if v is not None else None
        if ev is None and isinstance(v, dict):
            ev = v.get("event")
        if ev and on_event:
            on_event(ev)

    return _get_bridge()(data={"html": html, "h": h, "h0": height0, "k": key}, key=key, on_event_change=_cb)
