"""Shared SVG styling, typography, icons, and animation helpers for Pranjali's GitHub Profile."""

import base64
import html
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTWORK_DIR = os.path.join(ROOT_DIR, "assets", "artwork")
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")

# Figma Avengers Wireframe Color System
C_BG_CANVAS = "#0A0D13"
C_BG_CARD = "#0B0F17"
C_BG_PANEL = "#0E1420"
C_BG_TILE = "#101826"
C_BORDER = "#1E293B"
C_BORDER_CYAN = "#164E63"
C_BORDER_GOLD = "#785A28"
C_BORDER_RED = "#7F1D1D"

C_TEXT_PRIMARY = "#F1F5F9"
C_TEXT_BODY = "#CBD5E1"
C_TEXT_MUTED = "#94A3B8"
C_TEXT_DIM = "#64748B"

C_CYAN = "#38BDF8"
C_CYAN_BRIGHT = "#00E5FF"
C_GOLD = "#D4A853"
C_AMBER = "#F59E0B"
C_RED = "#DC2626"
C_EMERALD = "#10B981"

FONT_SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace'

REDUCED_MOTION_CSS = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } .smil-f0 { opacity: 1 !important; display: inline !important; } .smil-fn { display: none !important; } }"

SHARED_KEYFRAMES = """
  @keyframes fadeUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
  @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
  @keyframes pulseGlow { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }
  @keyframes pulseDot { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.35; transform: scale(0.8); } }
  @keyframes scanSweep { 0% { transform: translateY(-20px); opacity: 0; } 15% { opacity: 0.35; } 85% { opacity: 0.35; } 100% { transform: translateY(340px); opacity: 0; } }
  @keyframes shimmerX { 0% { transform: translateX(-180px); } 50%, 100% { transform: translateX(1200px); } }
  @keyframes floatBob { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-5px); } }
  @keyframes drawLine { from { stroke-dashoffset: 600; } to { stroke-dashoffset: 0; } }
  @keyframes barGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
  @keyframes statLock { 0% { opacity: 0.3; transform: translateY(5px); } 100% { opacity: 1; transform: translateY(0); } }
"""


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def b64_artwork(filename: str) -> str:
    path = os.path.join(ARTWORK_DIR, filename)
    with open(path, "rb") as f:
        raw = f.read()
    encoded = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def svg_open(width: int, height: int, extra_css: str = "") -> str:
    raw = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">
<style>
  .sans {{ font-family: {FONT_SANS}; }}
  .mono {{ font-family: {FONT_MONO}; }}
  .fade-up {{ animation: fadeUp 0.7s cubic-bezier(0.2, 0.8, 0.2, 1) both; }}
  .pulse-glow {{ animation: pulseGlow 3.2s ease-in-out infinite; }}
  .pulse-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseDot 2s ease-in-out infinite; }}
  .float-bob {{ animation: floatBob 4.2s ease-in-out infinite; }}
  .bar-grow {{ transform-box: fill-box; transform-origin: left center; animation: barGrow 0.9s cubic-bezier(0.2, 0.8, 0.2, 1) both; }}
{SHARED_KEYFRAMES}
{extra_css}
  {REDUCED_MOTION_CSS}
</style>'''
    return "\n".join(line.rstrip() for line in raw.splitlines())


def hud_corners(x: int, y: int, w: int, h: int, size: int = 12, color: str = C_CYAN, stroke_w: float = 1.6, opacity: float = 0.85) -> str:
    x2, y2 = x + w, y + h
    s = size
    return (
        f'<g fill="none" stroke="{color}" stroke-width="{stroke_w}" stroke-opacity="{opacity}" stroke-linecap="square">'
        f'<path d="M {x} {y+s} L {x} {y} L {x+s} {y}" />'
        f'<path d="M {x2-s} {y} L {x2} {y} L {x2} {y+s}" />'
        f'<path d="M {x} {y2-s} L {x} {y2} L {x+s} {y2}" />'
        f'<path d="M {x2-s} {y2} L {x2} {y2} L {x2} {y2-s}" />'
        f'</g>'
    )


def smil_discrete_counter(x: int, y: int, target_val: int, pad: int = 2, dur: float = 1.8, fill: str = C_CYAN, font_size: int = 44) -> str:
    """Renders verified genuine telemetry digits with an animated HUD lock-in reveal so real values are always displayed."""
    final_label = f"{target_val:0{pad}d}" if pad > 1 else str(target_val)
    return (
        f'<text x="{x}" y="{y}" class="mono" font-size="{font_size}" font-weight="700" fill="{fill}" '
        f'style="animation: statLock {min(1.0, dur * 0.5):.2f}s cubic-bezier(0.2, 0.8, 0.2, 1) both;">{final_label}</text>'
    )


def load_anim_frames(name: str) -> tuple[list[str], float]:
    """Load pre-rendered multi-frame JPEG data URIs and duration from assets/animated using Python stdlib only."""
    import json

    path = os.path.join(ASSETS_DIR, "animated", f"{name}.json")
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload["frames"], float(payload["dur_s"])


def render_smil_frames(
    frames_b64: list[str],
    dur_s: float,
    x: int,
    y: int,
    w: int,
    h: int,
    clip_id: str | None = None,
    aspect: str = "xMidYMid slice",
) -> str:
    """Render an auto-playing GitHub-compatible SMIL discrete opacity frame sequence."""
    n = len(frames_b64)
    wrap_open = f'<g clip-path="url(#{clip_id})">' if clip_id else "<g>"
    out = [wrap_open]
    for i, uri in enumerate(frames_b64):
        t0 = i / n
        t1 = (i + 1) / n
        cls = "smil-f0" if i == 0 else "smil-fn"
        if i == 0:
            anim = f'<animate attributeName="opacity" calcMode="discrete" values="1;0" keyTimes="0;{t1:.4f}" dur="{dur_s:.2f}s" repeatCount="indefinite"/>'
            init_op = "1"
        elif i == n - 1:
            anim = f'<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;{t0:.4f}" dur="{dur_s:.2f}s" repeatCount="indefinite"/>'
            init_op = "0"
        else:
            anim = f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" dur="{dur_s:.2f}s" repeatCount="indefinite"/>'
            init_op = "0"
        out.append(
            f'  <image class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" href="{uri}" opacity="{init_op}" preserveAspectRatio="{aspect}">{anim}</image>'
        )
    out.append("</g>")
    return "\n".join(out)


def tech_icon(name: str, cx: int, cy: int) -> str:
    """Clean minimalist monochrome/accent vector badge icon (20x20 box centered at cx, cy)."""
    n = name.upper()
    if n in ("C", "C++"):
        lbl = n
        fs = 10 if n == "C" else 8
        return (
            f'<g transform="translate({cx-11},{cy-11})">'
            f'<polygon points="11,1 20,6 20,16 11,21 2,16 2,6" fill="#0F2744" stroke="#38BDF8" stroke-width="1.2"/>'
            f'<text x="11" y="14.5" class="mono" font-size="{fs}" font-weight="800" fill="#7DD3FC" text-anchor="middle">{lbl}</text>'
            f'</g>'
        )
    if n == "PYTHON":
        return (
            f'<g transform="translate({cx-10},{cy-10})">'
            f'<rect x="2" y="2" width="9" height="9" rx="3" fill="#3B82F6"/>'
            f'<rect x="9" y="9" width="9" height="9" rx="3" fill="#FBBF24"/>'
            f'<circle cx="5.5" cy="5.5" r="1.1" fill="#0B0F17"/>'
            f'<circle cx="14.5" cy="14.5" r="1.1" fill="#0B0F17"/>'
            f'</g>'
        )
    if n == "HTML":
        return (
            f'<g transform="translate({cx-10},{cy-10})">'
            f'<polygon points="3,2 17,2 15.5,16.5 10,18.5 4.5,16.5" fill="#EA580C" fill-opacity="0.9"/>'
            f'<text x="10" y="13" class="mono" font-size="9" font-weight="800" fill="#FFFFFF" text-anchor="middle">5</text>'
            f'</g>'
        )
    if n == "CSS":
        return (
            f'<g transform="translate({cx-10},{cy-10})">'
            f'<polygon points="3,2 17,2 15.5,16.5 10,18.5 4.5,16.5" fill="#2563EB" fill-opacity="0.9"/>'
            f'<text x="10" y="13" class="mono" font-size="9" font-weight="800" fill="#FFFFFF" text-anchor="middle">3</text>'
            f'</g>'
        )
    if n == "JAVASCRIPT":
        return (
            f'<g transform="translate({cx-10},{cy-10})">'
            f'<rect x="2" y="2" width="16" height="16" rx="3" fill="#FACC15"/>'
            f'<text x="10.5" y="14" class="mono" font-size="9" font-weight="900" fill="#0B0F17" text-anchor="middle">JS</text>'
            f'</g>'
        )
    if n == "GSAP":
        return (
            f'<g transform="translate({cx-10},{cy-10})">'
            f'<circle cx="10" cy="10" r="8.5" fill="#064E3B" stroke="#10B981" stroke-width="1.2"/>'
            f'<text x="10" y="13" class="mono" font-size="7.5" font-weight="800" fill="#6EE7B7" text-anchor="middle">GS</text>'
            f'</g>'
        )
    if n == "REACT":
        return (
            f'<g transform="translate({cx},{cy})" fill="none" stroke="#38BDF8" stroke-width="1.1">'
            f'<circle cx="0" cy="0" r="2" fill="#38BDF8"/>'
            f'<ellipse rx="9" ry="3.6"/>'
            f'<ellipse rx="9" ry="3.6" transform="rotate(60)"/>'
            f'<ellipse rx="9" ry="3.6" transform="rotate(120)"/>'
            f'</g>'
        )
    if n == "SQL":
        return (
            f'<g transform="translate({cx-9},{cy-9})" fill="none" stroke="#38BDF8" stroke-width="1.2">'
            f'<ellipse cx="9" cy="4" rx="7" ry="2.6" fill="#0F2744"/>'
            f'<path d="M 2 4 L 2 14 C 2 15.6 16 15.6 16 14 L 16 4"/>'
            f'<path d="M 2 9 C 2 10.6 16 10.6 16 9"/>'
            f'</g>'
        )
    if n == "GIT":
        return (
            f'<g transform="translate({cx},{cy})">'
            f'<rect x="-7" y="-7" width="14" height="14" rx="2.5" transform="rotate(45)" fill="#0F172A" stroke="#F97316" stroke-width="1.3"/>'
            f'<circle cx="-2" cy="-1" r="1.5" fill="#F97316"/>'
            f'<circle cx="2.5" cy="2" r="1.5" fill="#F97316"/>'
            f'<path d="M -2 -5 L -2 4 M -2 -1 L 2.5 2" stroke="#F97316" stroke-width="1.2"/>'
            f'</g>'
        )
    if n == "AI/ML":
        return (
            f'<g transform="translate({cx-9},{cy-9})" fill="none" stroke="#D4A853" stroke-width="1.2">'
            f'<rect x="4" y="4" width="10" height="10" rx="2" fill="#1E1B12"/>'
            f'<rect x="7" y="7" width="4" height="4" fill="#D4A853"/>'
            f'<path d="M 6 1 V 4 M 12 1 V 4 M 6 14 V 17 M 12 14 V 17 M 1 6 H 4 M 1 12 H 4 M 14 6 H 17 M 14 12 H 17"/>'
            f'</g>'
        )
    if "CLOUD" in n:
        return (
            f'<g transform="translate({cx-10},{cy-9})" fill="none" stroke="#D4A853" stroke-width="1.3">'
            f'<path d="M 5 14 H 16 A 3.5 3.5 0 0 0 16.5 7.2 A 5 5 0 0 0 7 6.5 A 3.8 3.8 0 0 0 5 14 Z" fill="#1E1B12"/>'
            f'</g>'
        )
    # System Design
    return (
        f'<g transform="translate({cx-9},{cy-9})" fill="none" stroke="#D4A853" stroke-width="1.2">'
        f'<rect x="6.5" y="1" width="5" height="4" rx="1" fill="#1E1B12"/>'
        f'<rect x="1" y="13" width="5" height="4" rx="1" fill="#1E1B12"/>'
        f'<rect x="12" y="13" width="5" height="4" rx="1" fill="#1E1B12"/>'
        f'<path d="M 9 5 V 9 M 3.5 13 V 9 H 14.5 V 13"/>'
        f'</g>'
    )
