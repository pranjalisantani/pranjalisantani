"""Build all Figma-derived animated SVG modules for Pranjali's GitHub Profile README."""

import base64
import io
import os
import sys
import imageio_ffmpeg
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_kit as kit  # noqa: E402
import sync_github_stats  # noqa: E402

UPLOAD_DIR = r"C:\Users\pranjali\.gemini\antigravity\brain\e6cec74f-6125-497f-bc8b-ef1be50453a5\.user_uploaded"

VIDEOS = {
    "mahalaxmi": (
        os.path.join(UPLOAD_DIR, "media_1795803309415_4dbc87c7.mp4"),
        (0.0, 0.028, 1.0, 1.0),
        20,
        4.0,
        (420, 232),
        74,
    ),
    "sparvyom": (
        os.path.join(UPLOAD_DIR, "media_1795803328546_a8a111aa.mp4"),
        (0.015, 0.042, 0.985, 0.962),
        22,
        4.4,
        (420, 224),
        76,
    ),
    "tgc": (
        os.path.join(UPLOAD_DIR, "media_1795803328520_9441cc85.mp4"),
        (0.0, 0.0, 0.985, 0.955),
        20,
        4.2,
        (420, 226),
        74,
    ),
}


def extract_video_frames_b64(key: str) -> tuple[list[str], float]:
    path, (fl, ft, fr, fb), num_samples, dur_s, target_size, qual = VIDEOS[key]
    reader = imageio_ffmpeg.read_frames(path)
    hdr = next(reader)
    raw_frames = list(reader)
    w, h = hdr["size"]
    total = len(raw_frames)
    indices = [min(total - 1, int(round(i * (total - 1) / max(1, num_samples - 1)))) for i in range(num_samples)]

    b64_frames = []
    for idx in indices:
        im = Image.frombytes("RGB", (w, h), raw_frames[idx])
        cropped = im.crop((int(w * fl), int(h * ft), int(w * fr), int(h * fb)))
        cropped.thumbnail(target_size, Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        cropped.save(buf, format="JPEG", quality=qual, optimize=True)
        b64_frames.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii"))
    return b64_frames, dur_s


def render_smil_video_box(frames_b64: list[str], dur_s: float, x: int, y: int, w: int, h: int, clip_id: str) -> str:
    return kit.render_smil_frames(frames_b64, dur_s, x, y, w, h, clip_id=clip_id)


def build_hero_dossier() -> str:
    portrait = kit.b64_artwork("hero-iron-woman.jpg")
    extra_css = """
  .laser-bar { stroke-dasharray: 120; animation: drawBar 1.2s ease-out both; }
  @keyframes drawBar { from { stroke-dashoffset: 120; } to { stroke-dashoffset: 0; } }
  .holo-scan { animation: holoScan 5.5s linear infinite; }
  @keyframes holoScan {
    0% { transform: translateY(0px); opacity: 0; }
    15% { opacity: 0.45; }
    85% { opacity: 0.45; }
    100% { transform: translateY(395px); opacity: 0; }
  }
"""
    svg = [kit.svg_open(1120, 520, extra_css)]
    svg.append("""<defs>
  <clipPath id="clipHero"><rect x="640" y="84" width="444" height="404" rx="10"/></clipPath>
  <linearGradient id="topScanGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
    <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.9"/>
    <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="holoLineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
    <stop offset="50%" stop-color="#00E5FF" stop-opacity="0.65"/>
    <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="heroReactorGrad" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/>
    <stop offset="40%" stop-color="#00E5FF" stop-opacity="0.55"/>
    <stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/>
  </radialGradient>
</defs>""")

    svg.append(f'<rect x="2" y="2" width="1116" height="516" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')

    # Eyebrow + animated horizontal rule
    svg.append(f'<text x="34" y="38" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">AVENGERS INITIATIVE / PERSONNEL DOSSIER</text>')
    svg.append(f'<line x1="34" y1="54" x2="1084" y2="54" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append('<rect x="34" y="53" width="180" height="2" fill="url(#topScanGrad)"><animate attributeName="x" values="34;904;34" dur="6s" repeatCount="indefinite"/></rect>')

    # Left Column Typography & Pills
    svg.append(f'<text x="34" y="92" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_GOLD}">01 / PROFILE INTRODUCTION</text>')
    svg.append(f'<text x="34" y="138" class="sans" font-size="22" font-weight="500" fill="{kit.C_TEXT_BODY}">Hi, I&#39;m</text>')
    svg.append(f'<text x="34" y="192" class="sans" font-size="46" font-weight="800" letter-spacing="1.2" fill="{kit.C_TEXT_PRIMARY}">PRANJALI SANTANI</text>')
    svg.append(f'<line x1="34" y1="212" x2="146" y2="212" stroke="{kit.C_RED}" stroke-width="3.5" class="laser-bar"/>')

    svg.append(f'<text x="34" y="246" class="mono" font-size="14" font-weight="600" letter-spacing="1.2" fill="{kit.C_GOLD}">ASPIRING SYSTEMS ENGINEER &amp; TECHNOLOGY BUILDER</text>')
    svg.append(f'<text x="34" y="284" class="sans" font-size="14.5" fill="{kit.C_TEXT_BODY}">Building strong foundations in software engineering, systems architecture,</text>')
    svg.append(f'<text x="34" y="305" class="sans" font-size="14.5" fill="{kit.C_TEXT_BODY}">applied AI and computer science.</text>')

    svg.append(f'<text x="34" y="338" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.3" fill="{kit.C_GOLD}">MISSION BRIEF</text>')
    svg.append(f'<text x="34" y="360" class="sans" font-size="14" fill="{kit.C_TEXT_MUTED}">Driven to understand how complex systems work, build meaningful products</text>')
    svg.append(f'<text x="34" y="381" class="sans" font-size="14" fill="{kit.C_TEXT_MUTED}">and eventually lead technological innovation.</text>')

    # Pills Row
    pills = [
        ("SYSTEMS", 34, 102, kit.C_BORDER),
        ("SOFTWARE", 146, 112, kit.C_BORDER),
        ("APPLIED AI", 268, 118, kit.C_BORDER),
    ]
    for label, px, pw, brd in pills:
        svg.append(f'<rect x="{px}" y="404" width="{pw}" height="34" rx="6" fill="{kit.C_BG_PANEL}" stroke="{brd}" stroke-width="1.2"/>')
        svg.append(f'<text x="{px + pw/2:.1f}" y="425" class="mono" font-size="11" font-weight="600" letter-spacing="1" fill="{kit.C_TEXT_BODY}" text-anchor="middle">{label}</text>')

    # Status Pill with live pulsing indicator
    svg.append(f'<rect x="398" y="404" width="212" height="34" rx="6" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER_CYAN}" stroke-width="1.2"/>')
    svg.append(f'<circle cx="417" cy="421" r="3.8" fill="{kit.C_GOLD}" class="pulse-dot"/>')
    svg.append(f'<text x="430" y="425" class="mono" font-size="11" font-weight="600" letter-spacing="0.9" fill="{kit.C_TEXT_PRIMARY}">LEARNING &amp; BUILDING</text>')

    # Bottom Mantra
    svg.append(f'<text x="34" y="482" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_GOLD}">UNDERSTAND DEEPLY  <tspan fill="{kit.C_CYAN}" class="pulse-glow">→</tspan>  BUILD BOLDLY  <tspan fill="{kit.C_CYAN}" class="pulse-glow">→</tspan>  LEAD INNOVATION</text>')

    # Right Portrait Frame + Live Stark HUD Reticles & Reactor Pulses
    svg.append(f'<rect x="638" y="82" width="448" height="408" rx="11" fill="#070A10" stroke="#334155" stroke-width="1.2" stroke-dasharray="6 5"/>')
    svg.append(f'<image x="640" y="84" width="444" height="404" href="{portrait}" clip-path="url(#clipHero)" preserveAspectRatio="xMidYMin slice"/>')
    svg.append('<g clip-path="url(#clipHero)">')
    # Chest Arc Reactor Glow & Reticle (0.39, 0.67 -> 813, 381)
    svg.append('<circle cx="813" cy="381" r="24" fill="url(#heroReactorGrad)" class="pulse-glow"/>')
    svg.append('<circle cx="813" cy="381" r="19" fill="none" stroke="#38BDF8" stroke-width="1" stroke-dasharray="6 4" stroke-opacity="0.7"><animateTransform attributeName="transform" type="rotate" from="0 813 381" to="360 813 381" dur="9s" repeatCount="indefinite"/></circle>')
    # Palm Repulsor Pulse Waves (0.84, 0.77 -> 1013, 426)
    svg.append('<circle cx="1013" cy="426" r="14" fill="none" stroke="#E0F2FE" stroke-width="1.6"><animate attributeName="r" values="10;40" dur="2.2s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0.85;0" dur="2.2s" repeatCount="indefinite"/></circle>')
    svg.append('<circle cx="1013" cy="426" r="14" fill="none" stroke="#00E5FF" stroke-width="1.2"><animate attributeName="r" values="10;40" begin="1.1s" dur="2.2s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0.75;0" begin="1.1s" dur="2.2s" repeatCount="indefinite"/></circle>')
    # Helmet Holo & Circular Reticle (0.95, 0.44 -> 1062, 279)
    svg.append('<circle cx="1062" cy="279" r="26" fill="none" stroke="#38BDF8" stroke-width="1.2" stroke-dasharray="8 6" stroke-opacity="0.65"><animateTransform attributeName="transform" type="rotate" from="360 1062 279" to="0 1062 279" dur="12s" repeatCount="indefinite"/></circle>')
    svg.append('<rect x="1003" y="152" width="64" height="68" rx="4" fill="none" stroke="#00E5FF" stroke-width="0.9" stroke-dasharray="10 6" stroke-opacity="0.5"><animate attributeName="stroke-opacity" values="0.2;0.75;0.2" dur="2.8s" repeatCount="indefinite"/></rect>')
    svg.append('<rect class="holo-scan" x="640" y="84" width="444" height="3" fill="url(#holoLineGrad)"/>')
    svg.append('</g>')
    svg.append(kit.hud_corners(636, 80, 452, 412, size=14, color=kit.C_CYAN, stroke_w=1.8, opacity=0.8))

    svg.append("</svg>")
    return "\n".join(svg)


def build_mini_characters() -> str:
    lambo_frames, lambo_dur = kit.load_anim_frames("cosmic_lambo")
    ironman_frames, ironman_dur = kit.load_anim_frames("chibi_ironman_flames")
    drift_frames, drift_dur = kit.load_anim_frames("drift_king")

    svg = [kit.svg_open(1120, 268)]
    svg.append("""<defs>
  <radialGradient id="floorCyan" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="floorGold" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#D4A853" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="#D4A853" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="floorAmber" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
  </radialGradient>
</defs>""")

    svg.append(f'<rect x="2" y="2" width="1116" height="264" rx="14" fill="{kit.C_BG_CARD}" stroke="#273244" stroke-width="1.4" stroke-dasharray="7 5"/>')
    svg.append(f'<text x="560" y="34" class="mono" font-size="13" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}" text-anchor="middle">[ Mini characters ]</text>')

    # Grounding radial aura under each transparent cutout (no rectangular boxes!)
    svg.append('<ellipse cx="235" cy="222" rx="165" ry="22" fill="url(#floorCyan)"/>')
    svg.append('<ellipse cx="560" cy="232" rx="86" ry="18" fill="url(#floorGold)"/>')
    svg.append('<ellipse cx="882" cy="222" rx="165" ry="22" fill="url(#floorAmber)"/>')

    # Floating background-free transparent characters & cars
    svg.append(kit.render_smil_frames(lambo_frames, lambo_dur, 40, 56, 390, 174, clip_id=None, aspect="xMidYMid meet"))
    svg.append(kit.render_smil_frames(ironman_frames, ironman_dur, 464, 42, 192, 206, clip_id=None, aspect="xMidYMid meet"))
    svg.append(kit.render_smil_frames(drift_frames, drift_dur, 686, 56, 392, 174, clip_id=None, aspect="xMidYMid meet"))

    svg.append("</svg>")
    return "\n".join(svg)


def build_curiosity_file() -> str:
    duo = kit.b64_artwork("curiosity-duo.jpg")
    svg = [kit.svg_open(1120, 492)]
    svg.append("""<defs>
  <clipPath id="clipDuo"><rect x="34" y="132" width="336" height="332" rx="12"/></clipPath>
  <radialGradient id="arcPulseGrad" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#E0F2FE" stop-opacity="0.9"/>
    <stop offset="45%" stop-color="#00E5FF" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/>
  </radialGradient>
</defs>""")

    svg.append(f'<rect x="2" y="2" width="1116" height="488" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')
    svg.append(f'<text x="34" y="38" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">02 / THE CURIOSITY FILE</text>')
    svg.append(f'<text x="34" y="76" class="sans" font-size="27" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">Ever wondered what happens behind the screen</text>')
    svg.append(f'<text x="34" y="110" class="sans" font-size="27" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">when everything just works?</text>')

    # Left Artwork + Live Arc Reactor Glow, Eye Visor Gleam & Floating Sparks
    svg.append(f'<rect x="32" y="130" width="340" height="336" rx="13" fill="#05070C" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<image x="34" y="132" width="336" height="332" href="{duo}" clip-path="url(#clipDuo)" preserveAspectRatio="xMidYMin slice"/>')
    svg.append('<g clip-path="url(#clipDuo)">')
    svg.append('<circle cx="103" cy="278" r="24" fill="url(#arcPulseGrad)" class="pulse-glow"/>')
    svg.append('<circle cx="103" cy="278" r="14" fill="none" stroke="#E0F2FE" stroke-width="1.2"><animate attributeName="r" values="8;26" dur="2.6s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0.75;0" dur="2.6s" repeatCount="indefinite"/></circle>')
    svg.append('<ellipse cx="121" cy="194" rx="6" ry="2.5" fill="#E0F2FE"><animate attributeName="opacity" values="0.15;0.85;0.15" dur="2.8s" repeatCount="indefinite"/></ellipse>')
    svg.append('<ellipse cx="147" cy="194" rx="6" ry="2.5" fill="#E0F2FE"><animate attributeName="opacity" values="0.15;0.85;0.15" dur="2.8s" repeatCount="indefinite"/></ellipse>')
    svg.append('</g>')

    # Right Prose
    svg.append(f'<text x="394" y="148" class="sans" font-size="13.5" fill="{kit.C_TEXT_BODY}">That question is what pulls me deeper into technology. I don&#39;t just want to use software. I want to</text>')
    svg.append(f'<text x="394" y="169" class="sans" font-size="13.5" fill="{kit.C_TEXT_BODY}">understand the logic, architecture and decisions that make it work. From writing code to exploring</text>')
    svg.append(f'<text x="394" y="190" class="sans" font-size="13.5" fill="{kit.C_TEXT_BODY}">intelligent systems, I&#39;m constantly connecting ideas, experimenting and building things that solve</text>')
    svg.append(f'<text x="394" y="211" class="sans" font-size="13.5" fill="{kit.C_TEXT_BODY}">real problems.</text>')

    # 3 Stacked Cards with animated left rail pulse
    cards = [
        ("CURRENT MISSION", "Build strong CS foundations, strengthen software engineering skills, and turn ideas into useful projects.", 228, kit.C_CYAN, 0.0),
        ("MY MINDSET", "Curiosity  •  Systems thinking  •  Creative problem-solving  •  Learning by building.", 292, kit.C_GOLD, 1.0),
        ("NEXT FRONTIER", "System Design  •  Cloud Computing  •  Applied AI  •  Product Thinking.", 356, kit.C_EMERALD, 2.0),
    ]
    for title, desc, cy, accent, delay in cards:
        svg.append(f'<rect x="394" y="{cy}" width="692" height="54" rx="8" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
        svg.append(f'<rect x="394" y="{cy+8}" width="3" height="38" rx="1.5" fill="{accent}" class="pulse-glow" style="animation-delay:{delay}s"/>')
        svg.append(f'<text x="414" y="{cy+22}" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{kit.C_GOLD}">{title}</text>')
        svg.append(f'<text x="414" y="{cy+42}" class="sans" font-size="13" fill="{kit.C_TEXT_BODY}">{kit.esc(desc)}</text>')

    # Bottom Highlight Bar
    svg.append(f'<rect x="394" y="422" width="692" height="42" rx="8" fill="#181216" stroke="#7F1D1D" stroke-width="1.2"/>')
    svg.append(f'<text x="414" y="448" class="mono" font-size="13" fill="{kit.C_GOLD}">Stay curious. Think in systems. <tspan font-weight="700" fill="{kit.C_TEXT_PRIMARY}">Build for people.</tspan></text>')

    svg.append("</svg>")
    return "\n".join(svg)


def build_arc_reactor_arsenal() -> str:
    repulsor_frames, repulsor_dur = kit.load_anim_frames("repulsor_beam")
    extra_css = """
  @keyframes pulseBolt {
    0% { transform: translateX(0px); opacity: 0; }
    15% { opacity: 1; }
    85% { opacity: 0.9; }
    100% { transform: translateX(260px); opacity: 0; }
  }
  .bolt-1 { animation: pulseBolt 1.9s linear infinite; }
  .bolt-2 { animation: pulseBolt 1.9s linear 0.65s infinite; }
  .bolt-3 { animation: pulseBolt 1.9s linear 1.3s infinite; }
"""
    svg = [kit.svg_open(1120, 514, extra_css)]
    svg.append("""<defs>
  <clipPath id="clipRepulsor"><rect x="34" y="138" width="496" height="296" rx="8"/></clipPath>
  <radialGradient id="palmGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
    <stop offset="40%" stop-color="#00E5FF" stop-opacity="0.7"/>
    <stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="beamSurge" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#00E5FF" stop-opacity="0"/>
    <stop offset="50%" stop-color="#E0F2FE" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/>
  </linearGradient>
</defs>""")

    svg.append(f'<rect x="2" y="2" width="1116" height="510" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')

    # Header Left
    svg.append(f'<text x="34" y="38" class="mono" font-size="11" font-weight="600" letter-spacing="1.5" fill="{kit.C_GOLD}">03 / AVENGERS INITIATIVE · ENGINEERING DIVISION</text>')
    svg.append(f'<text x="34" y="74" class="sans" font-size="30" font-weight="800" letter-spacing="0.8" fill="{kit.C_TEXT_PRIMARY}">ARC REACTOR ARSENAL</text>')
    svg.append(f'<text x="34" y="98" class="sans" font-size="13.5" fill="{kit.C_TEXT_MUTED}">Built with intent. Powered by curiosity. Engineered for what comes next.</text>')

    # Header Right
    svg.append(f'<text x="1086" y="38" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{kit.C_TEXT_BODY}" text-anchor="end">STARK INDUSTRIES</text>')
    svg.append(f'<text x="1086" y="56" class="mono" font-size="10.5" letter-spacing="1.1" fill="{kit.C_TEXT_DIM}" text-anchor="end">PERSONAL POWER SYSTEM / 03</text>')
    svg.append(f'<circle cx="922" cy="73" r="3.5" fill="{kit.C_CYAN_BRIGHT}" class="pulse-dot"/>')
    svg.append(f'<text x="1086" y="77" class="mono" font-size="10.5" font-weight="600" letter-spacing="1" fill="{kit.C_CYAN}" text-anchor="end">REPULSOR LINK / ONLINE</text>')

    # Left Live Animated Repulsor Panel
    svg.append(f'<rect x="32" y="124" width="500" height="340" rx="10" fill="#030508" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(kit.render_smil_frames(repulsor_frames, repulsor_dur, 34, 138, 496, 296, clip_id="clipRepulsor"))

    # Repulsor Beam Energy Bolts streaming from palm into tech panel
    svg.append('<circle cx="348" cy="285" r="22" fill="url(#palmGlow)" class="pulse-glow"/>')
    svg.append('<g clip-path="url(#clipRepulsor)">')
    svg.append('<rect x="345" y="281" width="76" height="5" rx="2.5" fill="url(#beamSurge)" class="bolt-1"/>')
    svg.append('<rect x="345" y="283" width="60" height="3" rx="1.5" fill="url(#beamSurge)" class="bolt-2"/>')
    svg.append('<rect x="345" y="280" width="90" height="4" rx="2" fill="url(#beamSurge)" class="bolt-3"/>')
    svg.append('</g>')
    svg.append(f'<line x1="48" y1="448" x2="48" y2="436" stroke="{kit.C_BORDER_CYAN}" stroke-width="2"/>')
    svg.append(f'<text x="58" y="446" class="mono" font-size="10.5" letter-spacing="1" fill="{kit.C_TEXT_DIM}">REPULSOR / POWER SOURCE</text>')

    # Right Tech Grid (13 technologies in exact 3 Figma tiers)
    rx0 = 548
    # Tier 1: Core Arsenal (7 items)
    svg.append(f'<text x="{rx0}" y="138" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{kit.C_GOLD}">01  CORE ARSENAL</text>')
    svg.append(f'<text x="1086" y="138" class="mono" font-size="10" letter-spacing="1" fill="{kit.C_TEXT_DIM}" text-anchor="end">07 SYSTEMS · BUILT &amp; PRACTICED</text>')
    tier1 = [
        ("C", 0, 0, 126),
        ("C++", 1, 0, 126),
        ("Python", 2, 0, 126),
        ("HTML", 3, 0, 126),
        ("CSS", 0, 1, 168),
        ("JavaScript", 1, 1, 174),
        ("GSAP", 2, 1, 168),
    ]
    for label, col, row, tw in tier1:
        if row == 0:
            tx = rx0 + col * 136
            ty = 148
        else:
            tx = rx0 + (0 if col == 0 else (180 if col == 1 else 366))
            ty = 198
        svg.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="40" rx="6" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER_CYAN}" stroke-opacity="0.7" stroke-width="1.1"/>')
        svg.append(kit.tech_icon(label, tx + 22, ty + 20))
        svg.append(f'<text x="{tx+44}" y="{ty+25}" class="sans" font-size="13.5" font-weight="600" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(label)}</text>')

    # Tier 2: In The Lab (3 items)
    svg.append(f'<line x1="{rx0}" y1="254" x2="1086" y2="254" stroke="{kit.C_BORDER}" stroke-width="1"/>')
    svg.append(f'<text x="{rx0}" y="276" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{kit.C_GOLD}">02  IN THE LAB</text>')
    svg.append(f'<text x="1086" y="276" class="mono" font-size="10" letter-spacing="1" fill="{kit.C_TEXT_DIM}" text-anchor="end">03 SYSTEMS · CURRENTLY LEARNING</text>')
    for idx, label in enumerate(["React", "SQL", "Git"]):
        tx = rx0 + idx * 182
        ty = 288
        svg.append(f'<rect x="{tx}" y="{ty}" width="170" height="44" rx="6" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.1"/>')
        svg.append(kit.tech_icon(label, tx + 24, ty + 22))
        svg.append(f'<text x="{tx+48}" y="{ty+27}" class="sans" font-size="14" font-weight="600" fill="{kit.C_TEXT_PRIMARY}">{label}</text>')

    # Tier 3: Next Frontier (3 items)
    svg.append(f'<line x1="{rx0}" y1="348" x2="1086" y2="348" stroke="{kit.C_BORDER}" stroke-width="1"/>')
    svg.append(f'<text x="{rx0}" y="370" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{kit.C_GOLD}">03  NEXT FRONTIER</text>')
    svg.append(f'<text x="1086" y="370" class="mono" font-size="10" letter-spacing="1" fill="{kit.C_TEXT_DIM}" text-anchor="end">03 SYSTEMS · EXPLORING NEXT</text>')
    tier3 = [
        ("AI/ML", ["AI/ML"]),
        ("Cloud Computing", ["Cloud", "Computing"]),
        ("System Design", ["System", "Design"]),
    ]
    for idx, (full_name, lines) in enumerate(tier3):
        tx = rx0 + idx * 182
        ty = 382
        svg.append(f'<rect x="{tx}" y="{ty}" width="170" height="52" rx="6" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER_GOLD}" stroke-opacity="0.7" stroke-width="1.1"/>')
        svg.append(kit.tech_icon(full_name, tx + 24, ty + 26))
        if len(lines) == 1:
            svg.append(f'<text x="{tx+48}" y="{ty+31}" class="sans" font-size="14" font-weight="600" fill="{kit.C_TEXT_PRIMARY}">{lines[0]}</text>')
        else:
            svg.append(f'<text x="{tx+48}" y="{ty+23}" class="sans" font-size="13" font-weight="600" fill="{kit.C_TEXT_PRIMARY}">{lines[0]}</text>')
            svg.append(f'<text x="{tx+48}" y="{ty+40}" class="sans" font-size="13" font-weight="600" fill="{kit.C_TEXT_PRIMARY}">{lines[1]}</text>')

    # Footer count
    svg.append(f'<text x="1086" y="488" class="mono" font-size="10.5" letter-spacing="1.1" fill="{kit.C_TEXT_DIM}" text-anchor="end">13 TECHNOLOGIES · ONE CONTINUOUS MISSION</text>')
    svg.append("</svg>")
    return "\n".join(svg)


def build_missions_header() -> str:
    charger_frames, charger_dur = kit.load_anim_frames("green_charger")
    svg = [kit.svg_open(1120, 140)]
    svg.append(f'<rect x="2" y="24" width="1116" height="114" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')
    svg.append(f'<text x="34" y="62" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">04 / FEATURED ENGINEERING PROJECTS</text>')
    svg.append(f'<text x="34" y="98" class="sans" font-size="30" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">Missions worth sharing</text>')
    svg.append(f'<text x="34" y="124" class="sans" font-size="14" fill="{kit.C_TEXT_MUTED}">Two flagship experiences. One challenge-driven mission.</text>')

    # Background-free transparent Green Dodge Charger floating over top-right corner
    svg.append(kit.render_smil_frames(charger_frames, charger_dur, 738, 2, 358, 132, clip_id=None, aspect="xMidYMid meet"))
    svg.append("</svg>")
    return "\n".join(svg)


def build_mission_card(
    video_key: str,
    mission_tag: str,
    title: str,
    tagline: str,
    desc_lines: list[str],
    highlights: str,
    techs: list[str],
    action_label: str | None = "VIEW SOURCE CODE",
) -> str:
    frames_b64, dur_s = extract_video_frames_b64(video_key)
    clip_id = f"clipVid_{video_key}"
    svg = [kit.svg_open(1120, 232)]
    svg.append(f"""<defs>
  <clipPath id="{clip_id}"><rect x="24" y="22" width="340" height="188" rx="9"/></clipPath>
</defs>""")

    svg.append(f'<rect x="2" y="2" width="1116" height="228" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER_CYAN}" stroke-opacity="0.7" stroke-width="1.4"/>')

    # Left Animated Video Preview Monitor
    svg.append(f'<rect x="22" y="20" width="344" height="192" rx="10" fill="#05080E" stroke="#334155" stroke-width="1.2"/>')
    svg.append(render_smil_video_box(frames_b64, dur_s, 24, 22, 340, 188, clip_id))
    svg.append(kit.hud_corners(20, 18, 348, 196, size=10, color=kit.C_CYAN, stroke_w=1.4, opacity=0.85))
    # Subtle Live Preview Pill top-left of monitor
    svg.append(f'<rect x="30" y="28" width="98" height="18" rx="4" fill="#05080E" fill-opacity="0.78" stroke="{kit.C_BORDER_CYAN}" stroke-width="0.8"/>')
    svg.append(f'<circle cx="40" cy="37" r="2.8" fill="{kit.C_EMERALD}" class="pulse-dot"/>')
    svg.append(f'<text x="48" y="40.5" class="mono" font-size="8.5" font-weight="700" fill="{kit.C_TEXT_PRIMARY}">LIVE PREVIEW</text>')

    # Right Mission Info
    rx = 388
    svg.append(f'<text x="{rx}" y="42" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{kit.C_GOLD}">{kit.esc(mission_tag)}</text>')
    svg.append(f'<text x="{rx}" y="72" class="sans" font-size="22" font-weight="800" letter-spacing="0.5" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(title)}</text>')
    svg.append(f'<text x="{rx}" y="94" class="sans" font-size="13.5" font-weight="600" fill="{kit.C_CYAN}">{kit.esc(tagline)}</text>')

    for idx, line in enumerate(desc_lines):
        svg.append(f'<text x="{rx}" y="{118 + idx * 19}" class="sans" font-size="13" fill="{kit.C_TEXT_BODY}">{kit.esc(line)}</text>')

    svg.append(f'<text x="{rx}" y="160" class="sans" font-size="12" fill="{kit.C_TEXT_MUTED}">{kit.esc(highlights)}</text>')

    # Tech stack badges cleanly packed along bottom
    px = rx
    for t in techs:
        tw = max(46, len(t) * 7 + 18)
        svg.append(f'<rect x="{px}" y="176" width="{tw}" height="28" rx="5" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1"/>')
        svg.append(f'<text x="{px + tw/2:.1f}" y="194" class="mono" font-size="10.5" fill="{kit.C_TEXT_BODY}" text-anchor="middle">{kit.esc(t)}</text>')
        px += tw + 8

    # Top-right Action Pill (or Action Hint for Mission 03 which has dual links right below)
    if action_label:
        svg.append(f'<rect x="898" y="24" width="194" height="36" rx="7" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER_CYAN}" stroke-width="1.2"/>')
        svg.append(f'<circle cx="918" cy="42" r="7" fill="none" stroke="{kit.C_TEXT_PRIMARY}" stroke-width="1.3"/>')
        svg.append(f'<circle cx="918" cy="42" r="2.2" fill="{kit.C_CYAN}"/>')
        svg.append(f'<text x="932" y="46" class="mono" font-size="11" font-weight="700" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(action_label)}</text>')
        svg.append(f'<text x="1078" y="46" class="mono" font-size="12" fill="{kit.C_CYAN}" text-anchor="end">↗</text>')
    else:
        svg.append(f'<rect x="892" y="24" width="200" height="34" rx="7" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1"/>')
        svg.append(f'<circle cx="909" cy="41" r="3" fill="{kit.C_CYAN}" class="pulse-dot"/>')
        svg.append(f'<text x="920" y="45" class="mono" font-size="10.5" font-weight="600" fill="{kit.C_CYAN}">SOURCE + LIVE DEMO ↓</text>')

    svg.append("</svg>")
    return "\n".join(svg)


def build_dual_pill(title: str, subtitle: str, badge_txt: str, accent: str) -> str:
    svg = [kit.svg_open(554, 66)]
    svg.append(f'<rect x="2" y="2" width="550" height="62" rx="10" fill="{kit.C_BG_CARD}" stroke="{accent}" stroke-opacity="0.6" stroke-width="1.4"/>')
    svg.append(f'<rect x="16" y="14" width="38" height="38" rx="8" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1"/>')
    svg.append(f'<text x="35" y="38" class="mono" font-size="13" font-weight="800" fill="{accent}" text-anchor="middle">{kit.esc(badge_txt)}</text>')
    svg.append(f'<text x="68" y="30" class="mono" font-size="12.5" font-weight="700" letter-spacing="0.8" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(title)}</text>')
    svg.append(f'<text x="68" y="48" class="mono" font-size="11" fill="{accent}">{kit.esc(subtitle)}</text>')
    svg.append(f'<text x="530" y="39" class="mono" font-size="16" font-weight="700" fill="{accent}" text-anchor="end">↗</text>')
    svg.append("</svg>")
    return "\n".join(svg)


def build_missions_footer() -> str:
    svg = [kit.svg_open(1120, 52)]
    svg.append(f'<rect x="2" y="2" width="1116" height="48" rx="10" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="560" y="31" class="mono" font-size="12" font-weight="700" letter-spacing="1.4" fill="{kit.C_TEXT_MUTED}" text-anchor="middle">GITHUB / @pranjalisantani <tspan fill="{kit.C_CYAN}">↗</tspan></text>')
    svg.append("</svg>")
    return "\n".join(svg)


def build_contact_header() -> str:
    bmw_frames, bmw_dur = kit.load_anim_frames("bmw_halo")
    globe = kit.b64_artwork("contact-globe.jpg")

    svg = [kit.svg_open(1120, 478)]
    svg.append("""<defs>
  <clipPath id="clipGlobe"><rect x="34" y="146" width="376" height="310" rx="12"/></clipPath>
  <radialGradient id="globeGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#E0F2FE" stop-opacity="0.45"/>
    <stop offset="55%" stop-color="#00E5FF" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#00E5FF" stop-opacity="0"/>
  </radialGradient>
</defs>""")

    svg.append(f'<rect x="2" y="34" width="1116" height="440" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')

    # Header Left
    svg.append(f'<text x="34" y="72" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">07 / CONTACT · COLLABORATION</text>')
    svg.append(f'<text x="34" y="108" class="sans" font-size="30" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">Let&#39;s build something extraordinary.</text>')
    svg.append(f'<text x="34" y="132" class="sans" font-size="14" fill="{kit.C_TEXT_MUTED}">Have an interesting idea? Let&#39;s turn curiosity into something real.</text>')

    # Background-free transparent BMW Halo floating on top-right corner
    svg.append(kit.render_smil_frames(bmw_frames, bmw_dur, 774, 0, 314, 152, clip_id=None, aspect="xMidYMid meet"))

    # Left Visual: Holographic Globe Iron Woman + 3D Spinning Globe Wireframe + HUD Pulses
    svg.append(f'<rect x="32" y="144" width="380" height="314" rx="13" fill="#05080F" stroke="{kit.C_BORDER_CYAN}" stroke-width="1.2"/>')
    svg.append(f'<image x="34" y="146" width="376" height="310" href="{globe}" clip-path="url(#clipGlobe)" preserveAspectRatio="xMidYMid slice"/>')
    svg.append('<g clip-path="url(#clipGlobe)">')
    # Full holographic 3D rotating Earth overlay at (254, 399, r=54)
    svg.append('<circle cx="254" cy="399" r="58" fill="url(#globeGlow)" class="pulse-glow"/>')
    svg.append('<circle cx="254" cy="399" r="54" fill="none" stroke="#38BDF8" stroke-width="1.1" stroke-dasharray="7 5" stroke-opacity="0.72"><animateTransform attributeName="transform" type="rotate" from="0 254 399" to="360 254 399" dur="14s" repeatCount="indefinite"/></circle>')
    svg.append('<ellipse cx="254" cy="399" rx="54" ry="18" fill="none" stroke="#00E5FF" stroke-width="0.9" stroke-opacity="0.55" transform="rotate(-14 254 399)"/>')
    svg.append('<ellipse cx="254" cy="399" rx="18" ry="54" fill="none" stroke="#38BDF8" stroke-width="1" stroke-opacity="0.6"><animate attributeName="rx" values="52;6;52" dur="6.5s" repeatCount="indefinite"/></ellipse>')
    svg.append('<ellipse cx="254" cy="399" rx="38" ry="54" fill="none" stroke="#E0F2FE" stroke-width="0.8" stroke-opacity="0.45"><animate attributeName="rx" values="10;52;10" dur="6.5s" repeatCount="indefinite"/></ellipse>')
    # HUD reticle, chest & palm pulses
    svg.append('<circle cx="350" cy="260" r="14" fill="none" stroke="#38BDF8" stroke-width="1" stroke-dasharray="4 3" stroke-opacity="0.6"><animateTransform attributeName="transform" type="rotate" from="0 350 260" to="360 350 260" dur="8s" repeatCount="indefinite"/></circle>')
    svg.append('<circle cx="354" cy="331" r="10" fill="none" stroke="#E0F2FE" stroke-width="1.3"><animate attributeName="r" values="8;26" dur="2.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0.8;0" dur="2.4s" repeatCount="indefinite"/></circle>')
    svg.append('<circle cx="183" cy="335" r="11" fill="none" stroke="#00E5FF" stroke-width="1.2" class="pulse-glow"/>')
    svg.append('</g>')
    svg.append(kit.hud_corners(30, 142, 384, 318, size=12, color=kit.C_CYAN, stroke_w=1.6, opacity=0.8))

    # Right Side Intro & Next Chapter Card
    rx = 442
    svg.append(f'<text x="{rx}" y="182" class="mono" font-size="22" font-weight="700" letter-spacing="0.8" fill="{kit.C_CYAN}">ASSEMBLE / OPEN A CHANNEL</text>')
    svg.append(f'<text x="{rx}" y="206" class="mono" font-size="11.5" letter-spacing="1.2" fill="{kit.C_TEXT_DIM}">HUMAN IDEAS. EXTRAORDINARY POSSIBILITIES.</text>')
    svg.append(f'<line x1="{rx}" y1="224" x2="1086" y2="224" stroke="{kit.C_BORDER}" stroke-width="1"/>')

    # Available for the next chapter panel
    svg.append(f'<rect x="{rx}" y="246" width="644" height="126" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<rect x="{rx}" y="264" width="3.5" height="90" rx="1.7" fill="{kit.C_CYAN}" class="pulse-glow"/>')
    svg.append(f'<text x="{rx+22}" y="284" class="mono" font-size="11" font-weight="700" letter-spacing="1.2" fill="{kit.C_CYAN}">AVAILABLE FOR THE NEXT CHAPTER</text>')
    svg.append(f'<text x="{rx+22}" y="314" class="sans" font-size="15" font-weight="500" fill="{kit.C_TEXT_PRIMARY}">Open to learning, meaningful collaborations and building impactful technology.</text>')
    svg.append(f'<text x="{rx+22}" y="346" class="mono" font-size="11" fill="{kit.C_TEXT_MUTED}">BASE: NAGPUR, INDIA  ·  STATUS: ACTIVE DUTY  ·  CHANNELS BELOW ↓</text>')

    # Clean direct status bar bottom-right
    svg.append(f'<rect x="{rx}" y="394" width="644" height="58" rx="8" fill="#09111B" stroke="{kit.C_BORDER_CYAN}" stroke-opacity="0.55" stroke-width="1"/>')
    svg.append(f'<circle cx="{rx+20}" cy="423" r="4" fill="{kit.C_EMERALD}" class="pulse-dot"/>')
    svg.append(f'<text x="{rx+34}" y="427" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.9" fill="{kit.C_TEXT_BODY}">CLICKABLE UPLINK CHANNELS: GITHUB · EMAIL · LINKEDIN · PORTFOLIO STATUS</text>')

    svg.append("</svg>")
    return "\n".join(svg)


def build_contact_button(icon_txt: str, title: str, subtitle: str, value: str, arrow: str, accent: str) -> str:
    svg = [kit.svg_open(554, 102)]
    svg.append(f'<rect x="2" y="2" width="550" height="98" rx="11" fill="{kit.C_BG_CARD}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>')
    svg.append(f'<rect x="18" y="20" width="46" height="46" rx="9" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.1"/>')
    svg.append(f'<text x="41" y="49" class="mono" font-size="16" font-weight="800" fill="{kit.C_CYAN}" text-anchor="middle">{kit.esc(icon_txt)}</text>')

    svg.append(f'<text x="80" y="34" class="mono" font-size="13" font-weight="700" letter-spacing="1" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(title)}</text>')
    svg.append(f'<text x="80" y="51" class="mono" font-size="10.5" letter-spacing="0.9" fill="{kit.C_TEXT_DIM}">{kit.esc(subtitle)}</text>')
    svg.append(f'<text x="80" y="79" class="sans" font-size="15.5" font-weight="700" fill="{accent}">{kit.esc(value)}</text>')
    ul_w = min(220, max(90, len(value) * 8))
    svg.append(f'<line x1="80" y1="88" x2="{80 + ul_w}" y2="88" stroke="{accent}" stroke-opacity="0.4" stroke-width="1"/>')
    svg.append(f'<text x="530" y="44" class="mono" font-size="17" font-weight="700" fill="{accent}" text-anchor="end">{kit.esc(arrow)}</text>')
    svg.append("</svg>")
    return "\n".join(svg)


def build_contact_footer() -> str:
    embers_frames, embers_dur = kit.load_anim_frames("chibi_ironman_embers")
    svg = [kit.svg_open(1120, 152)]

    svg.append(f'<rect x="2" y="28" width="1116" height="104" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.4"/>')
    svg.append(f'<text x="34" y="74" class="mono" font-size="15" font-weight="700" letter-spacing="1.6" fill="{kit.C_GOLD}">THINK BEYOND LIMITS.  <tspan fill="{kit.C_TEXT_PRIMARY}">ENGINEER WHAT&#39;S NEXT.</tspan></text>')
    svg.append(f'<text x="34" y="102" class="mono" font-size="10.5" letter-spacing="1.2" fill="{kit.C_TEXT_DIM}">END OF TRANSMISSION / BEGINNING OF SOMETHING NEW</text>')

    # Background-free transparent Chibi Iron Man floating above/on footer right edge like Megha
    svg.append(kit.render_smil_frames(embers_frames, embers_dur, 944, 0, 146, 150, clip_id=None, aspect="xMidYMid meet"))

    svg.append("</svg>")
    return "\n".join(svg)


def write_svg(name: str, content: str):
    path = os.path.join(kit.ASSETS_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {name:34s} ({len(content):,} bytes)")


def main():
    write_svg("hero-dossier.svg", build_hero_dossier())
    write_svg("mini-characters.svg", build_mini_characters())
    write_svg("curiosity-file.svg", build_curiosity_file())
    write_svg("arc-reactor-arsenal.svg", build_arc_reactor_arsenal())
    write_svg("missions-header.svg", build_missions_header())

    write_svg(
        "mission-01-mahalaxmi.svg",
        build_mission_card(
            video_key="mahalaxmi",
            mission_tag="MISSION 01 / FLAGSHIP PROJECT",
            title="MAHALAXMI VIRTUAL AARTI ROOM",
            tagline="Where devotion meets interaction.",
            desc_lines=[
                "An immersive virtual temple where users participate in Aarti through hand gestures,",
                "with live Aarti rounds and devotional audio controls.",
            ],
            highlights="Hand-gesture Aarti  •  Interactive temple  •  Devotional audio",
            techs=["HTML5", "CSS3", "JavaScript", "GSAP", "MediaPipe Hands", "Canvas 2D", "Web Audio API"],
            action_label="VIEW SOURCE CODE",
        ),
    )
    write_svg(
        "mission-02-sparvyom.svg",
        build_mission_card(
            video_key="sparvyom",
            mission_tag="MISSION 02 / FLAGSHIP PROJECT",
            title="SPARVYOM",
            tagline="Move your hands. Shape a universe.",
            desc_lines=[
                "An interactive particle universe where hand movements shape real-time cosmic",
                "visuals, combining computer vision with GPU-powered graphics.",
            ],
            highlights="Real-time hand tracking  •  Particle simulation  •  Cosmic visual modes",
            techs=["React", "TypeScript", "Three.js", "WebGL2", "GLSL", "MediaPipe Hand Landmarker", "Web Audio API"],
            action_label="VIEW SOURCE CODE",
        ),
    )
    write_svg(
        "mission-03-glitched-campus.svg",
        build_mission_card(
            video_key="tgc",
            mission_tag="MISSION 03 / SUPPORTING PROJECT",
            title="THE GLITCHED CAMPUS",
            tagline="Five stages. One mission. Find the anomaly.",
            desc_lines=[
                "A dark, immersive cybersecurity campus experience with a multi-stage challenge",
                "journey and participant sign-in flow.",
            ],
            highlights="Multi-stage challenges  •  Participant access  •  Cybersecurity theme",
            techs=["Next.js", "React", "TypeScript", "Tailwind CSS", "Node.js", "Express", "Supabase / PostgreSQL"],
            action_label=None,
        ),
    )
    write_svg(
        "btn-tgc-source.svg",
        build_dual_pill(
            "VIEW SOURCE CODE — THE GLITCHED CAMPUS",
            "github.com/pranjalisantani/the_glitched_campus",
            "GH",
            kit.C_CYAN,
        ),
    )
    write_svg(
        "btn-tgc-demo.svg",
        build_dual_pill(
            "LAUNCH LIVE DEMO — VERCEL DEPLOYMENT",
            "the-glitched-campus2.vercel.app",
            "▶",
            kit.C_EMERALD,
        ),
    )
    write_svg("missions-footer.svg", build_missions_footer())

    write_svg("contact-header.svg", build_contact_header())
    write_svg(
        "btn-contact-github.svg",
        build_contact_button("GH", "GITHUB", "EXPLORE REPOSITORIES", "github.com/pranjalisantani", "↗", kit.C_CYAN),
    )
    write_svg(
        "btn-contact-email.svg",
        build_contact_button("@", "EMAIL", "OPEN CHANNEL", "pranjalisantani5@gmail.com", "↗", kit.C_GOLD),
    )
    write_svg(
        "btn-contact-linkedin.svg",
        build_contact_button("in", "LINKEDIN", "OPEN CHANNEL", "Pranjali Santani", "↗", kit.C_CYAN),
    )
    write_svg(
        "btn-contact-portfolio.svg",
        build_contact_button("://", "PORTFOLIO / SOCIAL", "COMING SOON · NO LINK", "PORTFOLIO IN DEVELOPMENT", "…", kit.C_TEXT_MUTED),
    )
    write_svg("contact-footer.svg", build_contact_footer())

    # Also build Sections 05 & 06 via live GitHub sync
    sync_github_stats.main()


if __name__ == "__main__":
    main()
