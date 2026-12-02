"""Main-menu artwork: the outside of a brand-new café on opening morning (SVG + CSS)."""

STORY = "A new coffee shop in town needs your help to build the perfect espresso machine!"

_OUT = "#4a2c2a"


def _awning(x0, x1, y, h=58, w=50):
    parts = []
    n = int((x1 - x0) // w)
    for i in range(n):
        x = x0 + i * w
        c = "#ff8fa3" if i % 2 == 0 else "#fff6ee"
        parts.append(f'<path d="M{x} {y} H{x + w} V{y + h} A{w / 2} 18 0 0 1 {x} {y + h} Z" fill="{c}" stroke="{_OUT}" stroke-width="4" stroke-linejoin="round"/>')
    return "".join(parts)


def _bulbs(x0, x1, y):
    out = [f'<path d="M{x0} {y} Q{(x0 + x1) / 2} {y + 30} {x1} {y}" fill="none" stroke="{_OUT}" stroke-width="2.5"/>']
    cols = ["#ffd86b", "#ff9fb8", "#7fe0c8", "#9fd8ff"]
    for i in range(13):
        t = i / 12
        x = x0 + (x1 - x0) * t
        yy = y + 30 * 4 * t * (1 - t) * 0.5 * 2
        out.append(f'<circle cx="{x:.1f}" cy="{yy + 6:.1f}" r="7" fill="{cols[i % 4]}" stroke="{_OUT}" stroke-width="2.5" '
                   f'class="m-tw" style="animation-delay:{-i * 0.37:.2f}s"/>')
    return "".join(out)


def scene_html(state: str = "closed") -> str:
    """state: "closed" (menu), "opening" (sign flips to OPEN after Play), or "open" (café already opened)."""
    O = _OUT
    opening = state == "opening"
    is_open = state == "open"
    closed_cls = "m-flip-out" if opening else ""
    open_cls = "m-flip-in" if opening else ""
    closed_show = "" if (state == "closed" or opening) else ' style="display:none"'
    open_show = "" if (is_open or opening) else ' style="display:none"'
    sleep_cls = "m-fade-out" if opening else ""
    awake_cls = "m-fade-in" if opening else ""
    sleep_show = "" if (state == "closed" or opening) else ' style="display:none"'
    awake_show = "" if (is_open or opening) else ' style="display:none"'
    party_show = "" if opening else ' style="display:none"'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&display=swap" rel="stylesheet">
<style>
body{{margin:0;padding:2px 4px 10px;background:transparent}}
.m-wrap{{position:relative;border:4px solid {O};border-radius:28px;overflow:hidden;box-shadow:0 7px 0 {O};background:#bfe6ff}}
.m-wrap svg{{display:block;width:100%;height:auto}}
.m-over{{position:absolute;left:0;right:0;top:3%;display:flex;flex-direction:column;align-items:center;gap:1.2vw;padding:0 4%;text-align:center}}
.m-title{{font:700 clamp(38px,6.4vw,84px)/1 Fredoka,"Trebuchet MS",sans-serif;color:#fff;letter-spacing:1px;
  text-shadow:-4px -4px 0 {O},4px -4px 0 {O},-4px 4px 0 {O},4px 4px 0 {O},0 -4px 0 {O},0 4px 0 {O},-4px 0 0 {O},4px 0 0 {O},0 10px 0 {O}}}
.m-story{{background:#fff;border:3.5px solid {O};border-radius:22px;box-shadow:0 5px 0 {O};
  padding:clamp(8px,1.2vw,14px) clamp(14px,2vw,26px);font:600 clamp(15px,1.75vw,22px)/1.3 Fredoka,"Trebuchet MS",sans-serif;color:{O};max-width:780px;position:relative}}
.m-story:after{{content:"";position:absolute;left:50%;bottom:-16px;width:22px;height:22px;background:#fff;border-right:3.5px solid {O};border-bottom:3.5px solid {O};transform:translateX(-50%) rotate(45deg)}}
@keyframes m-drift{{from{{transform:translateX(-160px)}}to{{transform:translateX(1360px)}}}}
@keyframes m-tw{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
@keyframes m-bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
@keyframes m-puff{{0%{{transform:translate(0,0) scale(.5);opacity:0}}25%{{opacity:1}}100%{{transform:translate(10px,-46px) scale(1.4);opacity:0}}}}
.m-cloud{{animation:m-drift linear infinite}}
.m-tw{{animation:m-tw 1.8s ease-in-out infinite}}
.m-bob{{animation:m-bob 3s ease-in-out infinite;transform-box:fill-box}}
.m-puff{{animation:m-puff 2s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes m-out{{0%,35%{{transform:scaleX(1)}}55%,100%{{transform:scaleX(0)}}}}
@keyframes m-in{{0%,55%{{transform:scaleX(0) rotate(0)}}72%{{transform:scaleX(1) rotate(-8deg)}}84%{{transform:scaleX(1) rotate(5deg)}}100%{{transform:scaleX(1) rotate(0)}}}}
@keyframes m-fo{{0%,55%{{opacity:1}}70%,100%{{opacity:0}}}}
@keyframes m-fi{{0%,55%{{opacity:0}}75%,100%{{opacity:1}}}}
@keyframes m-pop{{0%,60%{{transform:scale(0);opacity:0}}75%{{opacity:1}}100%{{transform:scale(1.25);opacity:0}}}}
.m-flip-out{{animation:m-out 1.6s ease-in-out forwards;transform-box:fill-box;transform-origin:center}}
.m-flip-in{{animation:m-in 1.6s ease-out forwards;transform-box:fill-box;transform-origin:50% 0}}
.m-fade-out{{animation:m-fo 1.6s ease forwards}}
.m-fade-in{{animation:m-fi 1.6s ease forwards}}
.m-party{{animation:m-pop 1.9s ease-out forwards;transform-box:fill-box;transform-origin:center}}
@media (prefers-reduced-motion:reduce){{.m-cloud,.m-tw,.m-bob,.m-puff{{animation:none}}}}
</style></head><body>
<div class="m-wrap">
<svg viewBox="0 0 1200 840" role="img" aria-label="A brand-new café on opening morning">
  <defs>
    <linearGradient id="m-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9dcff"/><stop offset=".55" stop-color="#d9efff"/><stop offset="1" stop-color="#ffe9d6"/></linearGradient>
    <linearGradient id="m-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8f1ff"/><stop offset="1" stop-color="#a9d8f5"/></linearGradient>
    <pattern id="m-brick" width="56" height="28" patternUnits="userSpaceOnUse"><rect width="56" height="28" fill="#ffd9e0"/>
      <path d="M0 14 H56 M28 0 V14 M0 14 V28 M56 14 V28" stroke="#ffc2cf" stroke-width="3"/></pattern>
    <pattern id="m-tiles" width="80" height="40" patternUnits="userSpaceOnUse"><rect width="80" height="40" fill="#f3dfcd"/>
      <path d="M0 0 H80 M0 0 V40" stroke="#e5c9b2" stroke-width="3"/></pattern>
  </defs>
  <rect width="1200" height="840" fill="url(#m-sky)"/>
  <g transform="translate(0 80)">
  <!-- sun -->
  <g transform="translate(1075 120)">
    <circle r="62" fill="#ffd86b" stroke="{O}" stroke-width="5"/>
    <circle cx="-20" cy="-6" r="5" fill="{O}"/><circle cx="20" cy="-6" r="5" fill="{O}"/>
    <path d="M-14 14 q14 14 28 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>
    <ellipse cx="-34" cy="10" rx="9" ry="5" fill="#ff9fb8"/><ellipse cx="34" cy="10" rx="9" ry="5" fill="#ff9fb8"/>
  </g>
  <!-- clouds -->
  <g class="m-cloud" style="animation-duration:70s;animation-delay:-20s"><g transform="translate(0 70)" fill="#fff" stroke="{O}" stroke-width="4">
    <path d="M0 40 a26 26 0 0 1 30 -32 a34 34 0 0 1 62 6 a24 24 0 0 1 24 26 z"/></g></g>
  <g class="m-cloud" style="animation-duration:90s;animation-delay:-62s"><g transform="translate(0 150)" fill="#fff" stroke="{O}" stroke-width="4">
    <path d="M0 34 a22 22 0 0 1 26 -26 a28 28 0 0 1 52 4 a20 20 0 0 1 20 22 z"/></g></g>
  <!-- distant town -->
  <g stroke="{O}" stroke-width="4" stroke-linejoin="round">
    <path d="M0 470 V330 H110 V300 H200 V470 Z" fill="#c9f2e4"/>
    <path d="M1000 470 V320 L1060 280 L1120 320 V470 Z" fill="#ffe1a8"/>
    <path d="M1110 470 V350 H1200 V470 Z" fill="#d7ecff"/>
  </g>
  <g fill="#fff" stroke="{O}" stroke-width="3"><rect x="30" y="360" width="30" height="34" rx="5"/><rect x="120" y="330" width="30" height="34" rx="5"/>
    <rect x="1040" y="350" width="40" height="40" rx="6"/><rect x="1135" y="380" width="30" height="34" rx="5"/></g>
  <!-- sidewalk + street -->
  <rect x="0" y="650" width="1200" height="80" fill="url(#m-tiles)" stroke="{O}" stroke-width="4"/>
  <rect x="0" y="726" width="1200" height="40" fill="#b9a8a0" stroke="{O}" stroke-width="4"/>
  <!-- the café -->
  <g stroke="{O}" stroke-linejoin="round">
    <rect x="215" y="270" width="770" height="392" rx="10" fill="url(#m-brick)" stroke-width="6"/>
    <rect x="200" y="254" width="800" height="30" rx="10" fill="#ff7aa2" stroke-width="5"/>
    <rect x="400" y="190" width="400" height="74" rx="22" fill="#fff" stroke-width="5"/>
  </g>
  <text x="600" y="240" text-anchor="middle" style="font:700 40px Fredoka,'Trebuchet MS',sans-serif;fill:{O}">CAFÉ</text>
  <g transform="translate(436 226)"><path d="M-14 -10 h28 v14 a14 14 0 0 1 -28 0 z" fill="#f2a46b" stroke="{O}" stroke-width="3.5"/></g>
  <g transform="translate(764 226)"><path d="M-14 -10 h28 v14 a14 14 0 0 1 -28 0 z" fill="#f2a46b" stroke="{O}" stroke-width="3.5"/></g>
  {_awning(225, 975, 300)}
  {_bulbs(235, 965, 372)}
  <!-- big window with the (sleepy, unfinished) machine inside -->
  <g stroke="{O}" stroke-linejoin="round">
    <rect x="262" y="420" width="300" height="200" rx="14" fill="url(#m-glass)" stroke-width="6"/>
    <rect x="262" y="586" width="300" height="34" fill="#e9a86e" stroke-width="5"/>
    <rect x="330" y="498" width="160" height="92" rx="22" fill="#7fd8c3" stroke-width="5"/>
    <rect x="348" y="514" width="70" height="44" rx="12" fill="#fff8f0" stroke-width="4"/>
    <rect x="432" y="512" width="40" height="16" rx="6" fill="#dfe8ee" stroke-width="3.5"/>
    <rect x="440" y="528" width="24" height="24" rx="6" fill="#dfe8ee" stroke-width="3.5"/>
  </g>
  <g class="{sleep_cls}"{sleep_show}><path d="M368 534 q8 6 14 0" fill="none" stroke="{O}" stroke-width="3" stroke-linecap="round"/>
    <path d="M388 534 q8 6 14 0" fill="none" stroke="{O}" stroke-width="3" stroke-linecap="round"/>
    <path d="M378 546 h14" stroke="{O}" stroke-width="3" stroke-linecap="round"/>
    <text x="424" y="506" style="font:700 16px Fredoka,sans-serif;fill:{O}">z</text>
    <text x="436" y="494" style="font:700 13px Fredoka,sans-serif;fill:{O}">z</text></g>
  <g class="{awake_cls}"{awake_show}><circle cx="373" cy="532" r="4.5" fill="{O}"/><circle cx="395" cy="532" r="4.5" fill="{O}"/>
    <ellipse cx="362" cy="542" rx="5" ry="3" fill="#ff9fb8"/><ellipse cx="406" cy="542" rx="5" ry="3" fill="#ff9fb8"/>
    <path d="M377 541 q7 8 14 0" fill="none" stroke="{O}" stroke-width="3" stroke-linecap="round"/>
    <path d="M444 500 q-6 -10 0 -18 M458 500 q6 -10 0 -18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/></g>
  <path d="M290 440 l60 -0 l-50 70 z" fill="#fff" opacity=".35"/>
  <path d="M480 430 l40 0 l-80 120 l-24 0 z" fill="#fff" opacity=".25"/>
  <g transform="translate(412 452)"><rect x="-92" y="-20" width="184" height="38" rx="19" fill="#ffd86b" stroke="{O}" stroke-width="4"/>
    <text y="7" text-anchor="middle" style="font:700 18px Fredoka,'Trebuchet MS',sans-serif;fill:{O}">Grand opening!</text></g>
  <!-- door -->
  <g stroke="{O}" stroke-linejoin="round">
    <rect x="612" y="420" width="150" height="242" rx="12" fill="#e9a86e" stroke-width="6"/>
    <rect x="632" y="442" width="110" height="100" rx="10" fill="url(#m-glass)" stroke-width="4"/>
    <circle cx="740" cy="575" r="8" fill="#ffd86b" stroke-width="3.5"/>
    <path d="M660 470 L687 452 L714 470" fill="none" stroke-width="3"/>
  </g>
  <g class="{closed_cls}"{closed_show}>
    <rect x="638" y="470" width="98" height="40" rx="8" fill="#fff" stroke="{O}" stroke-width="3.5"/>
    <text x="687" y="497" text-anchor="middle" style="font:700 17px Fredoka,'Trebuchet MS',sans-serif;fill:#ff5e6c">CLOSED</text>
  </g>
  <g class="{open_cls}"{open_show}>
    <rect x="638" y="470" width="98" height="40" rx="8" fill="#c9f2e4" stroke="{O}" stroke-width="3.5"/>
    <text x="687" y="497" text-anchor="middle" style="font:700 19px Fredoka,'Trebuchet MS',sans-serif;fill:#2f8f6f">OPEN</text>
  </g>
  <g{party_show}>
    <g class="m-party"><path d="M687 430 l5 12 12 5 -12 5 -5 12 -5 -12 -12 -5 12 -5z" fill="#ffd86b" stroke="{O}" stroke-width="2.5"/></g>
    <g class="m-party" style="animation-delay:.08s"><path d="M612 470 l4 9 9 4 -9 4 -4 9 -4 -9 -9 -4 9 -4z" fill="#ff9fb8" stroke="{O}" stroke-width="2.5"/></g>
    <g class="m-party" style="animation-delay:.16s"><path d="M764 466 l4 9 9 4 -9 4 -4 9 -4 -9 -9 -4 9 -4z" fill="#7fe0c8" stroke="{O}" stroke-width="2.5"/></g>
    <g class="m-party" style="animation-delay:.12s"><path d="M640 418 l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3z" fill="#9fd8ff" stroke="{O}" stroke-width="2"/></g>
    <g class="m-party" style="animation-delay:.2s"><path d="M736 418 l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3z" fill="#ffd86b" stroke="{O}" stroke-width="2"/></g>
  </g>
  <!-- small window with cups -->
  <g stroke="{O}" stroke-linejoin="round">
    <rect x="806" y="420" width="150" height="150" rx="14" fill="url(#m-glass)" stroke-width="6"/>
    <path d="M806 520 H956" stroke-width="4"/>
    <path d="M826 486 h30 v14 a15 15 0 0 1 -30 0 z" fill="#fff" stroke-width="3.5"/>
    <path d="M870 486 h30 v14 a15 15 0 0 1 -30 0 z" fill="#ff9fb8" stroke-width="3.5"/>
    <path d="M914 486 h30 v14 a15 15 0 0 1 -30 0 z" fill="#7fe0c8" stroke-width="3.5"/>
    <rect x="826" y="534" width="110" height="20" rx="10" fill="#ffd86b" stroke-width="3"/>
  </g>
  <!-- planters -->
  <g stroke="{O}" stroke-width="4" stroke-linejoin="round">
    <path d="M568 620 h40 l-6 42 h-28 z" fill="#f2a46b"/><circle cx="588" cy="604" r="22" fill="#7fd8c3"/><circle cx="574" cy="594" r="13" fill="#9be7d4"/>
    <path d="M766 620 h40 l-6 42 h-28 z" fill="#f2a46b"/><circle cx="786" cy="604" r="22" fill="#7fd8c3"/><circle cx="800" cy="594" r="13" fill="#9be7d4"/>
  </g>
  <!-- balloons -->
  <g class="m-bob">
    <path d="M220 640 Q206 560 196 500 M220 640 Q222 560 232 492 M220 640 Q236 570 262 512" stroke="{O}" stroke-width="2.5" fill="none"/>
    <ellipse cx="196" cy="480" rx="26" ry="32" fill="#ff9fb8" stroke="{O}" stroke-width="4"/>
    <ellipse cx="234" cy="466" rx="26" ry="32" fill="#ffd86b" stroke="{O}" stroke-width="4"/>
    <ellipse cx="266" cy="494" rx="24" ry="30" fill="#7fe0c8" stroke="{O}" stroke-width="4"/>
    <ellipse cx="188" cy="470" rx="6" ry="9" fill="#fff" opacity=".7"/><ellipse cx="226" cy="456" rx="6" ry="9" fill="#fff" opacity=".7"/>
  </g>
  <!-- chalkboard sign -->
  <g stroke="{O}" stroke-linejoin="round" stroke-width="5">
    <path d="M1010 708 L1040 560 M1150 708 L1120 560" fill="none"/>
    <rect x="1010" y="540" width="150" height="130" rx="12" fill="#3b4a45"/>
  </g>
  <g style="font:600 17px Fredoka,'Trebuchet MS',sans-serif" fill="#fff" text-anchor="middle">
    <text x="1085" y="574" style="font-size:16px" fill="#ffd86b">Today's special:</text>
    <text x="1085" y="600" style="font-size:19px">ESPRESSO</text>
    <text x="1085" y="624" style="font-size:19px">YOURSELF!</text>
  </g>
  <path d="M1068 642 h34 v8 a17 17 0 0 1 -34 0 z" fill="#fff" stroke="{O}" stroke-width="3"/>
  </g>
</svg>
<div class="m-over"><div class="m-title">Espresso Lab</div><div class="m-story">{STORY}</div></div>
</div>
</body></html>
"""
