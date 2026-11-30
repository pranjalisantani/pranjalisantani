"""Sync genuine GitHub telemetry and generate Sections 05 & 06 animated SVGs."""

import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_kit as kit  # noqa: E402

USERNAME = os.environ.get("GITHUB_USERNAME", "pranjalisantani")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

LANG_COLORS = {
    "TypeScript": "#3178C6",
    "JavaScript": "#FACC15",
    "Python": "#3B82F6",
    "CSS": "#38BDF8",
    "HTML": "#F97316",
    "PLpgSQL": "#10B981",
    "Shell": "#94A3B8",
}

MILESTONE_TITLES = {
    "the_glitched_campus": "THE GLITCHED CAMPUS",
    "shree-lakshmi-dham": "MAHALAXMI VIRTUAL AARTI ROOM",
    "SPARVYOM": "SPARVYOM",
}


def http_get(url: str, headers: dict | None = None, retries: int = 3) -> str:
    req_headers = {"User-Agent": "pranjali-profile-sync/1.0"}
    if TOKEN and "api.github.com" in url:
        req_headers["Authorization"] = f"Bearer {TOKEN}"
    if headers:
        req_headers.update(headers)
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read().decode("utf-8", "replace")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
    raise last_err


def fetch_graphql_contributions(username: str) -> list[dict] | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "User-Agent": "pranjali-profile-sync/1.0",
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    days = []
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            days.append(
                {
                    "date": day["date"],
                    "count": int(day["contributionCount"]),
                    "level": level_map.get(day["contributionLevel"], 0),
                }
            )
    return days


def fetch_html_contributions(username: str) -> list[dict]:
    html_txt = http_get(f"https://github.com/users/{username}/contributions")
    tds = re.findall(r"<td[^>]*data-date=[^>]*>", html_txt)
    tips = {}
    for tid, txt in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', html_txt, re.S):
        clean = re.sub(r"\s+", " ", txt).strip()
        m = re.match(r"^(\d+)\s+contribution", clean)
        tips[tid] = int(m.group(1)) if m else 0

    days = []
    for td in tds:
        id_m = re.search(r'id="([^"]+)"', td)
        dt_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', td)
        lv_m = re.search(r'data-level="(\d)"', td)
        if id_m and dt_m and lv_m:
            days.append(
                {
                    "date": dt_m.group(1),
                    "level": int(lv_m.group(1)),
                    "count": tips.get(id_m.group(1), 0),
                }
            )
    days.sort(key=lambda d: d["date"])
    return days


def compute_streaks(days: list[dict]) -> tuple[int, int, str]:
    if not days:
        return 0, 0, "—"

    longest = 0
    longest_end = ""
    longest_start = ""
    cur = 0
    cur_start = ""

    for d in days:
        if d["count"] > 0:
            if cur == 0:
                cur_start = d["date"]
            cur += 1
            if cur >= longest:
                longest = cur
                longest_start = cur_start
                longest_end = d["date"]
        else:
            cur = 0

    # Strict current streak (tail of sorted days; if today has 0 commits yet, current strict streak is 0)
    current_streak = 0
    for d in reversed(days):
        if d["count"] > 0:
            current_streak += 1
        else:
            break

    range_lbl = "—"
    if longest_start and longest_end:
        s_dt = datetime.date.fromisoformat(longest_start).strftime("%b %d").upper()
        e_dt = datetime.date.fromisoformat(longest_end).strftime("%b %d").upper()
        range_lbl = f"{s_dt} - {e_dt}"
    return current_streak, longest, range_lbl


def gather_github_data(username: str) -> dict:
    user = json.loads(http_get(f"https://api.github.com/users/{username}"))
    repos = json.loads(http_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"))

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    lang_bytes: dict[str, int] = {}
    milestones = []

    for r in repos:
        if r["name"] in MILESTONE_TITLES:
            created_dt = datetime.date.fromisoformat(r["created_at"][:10])
            milestones.append(
                {
                    "iso": r["created_at"][:10],
                    "date_label": created_dt.strftime("%b %d, %Y").upper(),
                    "title": MILESTONE_TITLES[r["name"]],
                    "repo": r["name"],
                }
            )
        try:
            lb = json.loads(http_get(r["languages_url"]))
            for lang, b in lb.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(b)
        except Exception:
            pass

    milestones.sort(key=lambda m: m["iso"])
    total_lang_bytes = sum(lang_bytes.values()) or 1
    languages = [
        {
            "name": k,
            "bytes": v,
            "pct": round(v * 100.0 / total_lang_bytes, 2),
            "color": LANG_COLORS.get(k, "#94A3B8"),
        }
        for k, v in sorted(lang_bytes.items(), key=lambda x: -x[1])
    ]

    days = fetch_graphql_contributions(username)
    if not days:
        try:
            days = fetch_html_contributions(username)
        except Exception as exc:
            cache_path = os.path.join(kit.ASSETS_DIR, "github-stats.json")
            if os.path.exists(cache_path):
                with open(cache_path, encoding="utf-8") as f:
                    cached = json.load(f)
                days = cached.get("contributions", {}).get("days", [])
                print(f"Warning: /contributions HTML fetch failed ({exc}); using verified cached calendar ({len(days)} days).")
            else:
                raise

    total_contrib = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    current_streak, longest_streak, longest_range = compute_streaks(days)

    active_list = [d for d in days if d["count"] > 0]
    peak_days = sorted(active_list, key=lambda d: (-d["count"], -int(d["date"].replace("-", ""))))[:3]
    latest_day = active_list[-1] if active_list else {"date": "—", "count": 0}

    return {
        "username": username,
        "synced_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "public_repos": int(user.get("public_repos", len(repos))),
        "total_stars": total_stars,
        "followers": int(user.get("followers", 0)),
        "total_bytes": total_lang_bytes,
        "languages": languages,
        "milestones": milestones,
        "contributions": {
            "total": total_contrib,
            "active_days": active_days,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "longest_streak_range": longest_range,
            "date_start": days[0]["date"] if days else "—",
            "date_end": days[-1]["date"] if days else "—",
            "peak_days": peak_days,
            "latest_day": latest_day,
            "days": days,
        },
    }


def level_color(level: int) -> str:
    return {
        0: "#111A29",
        1: "#124259",
        2: "#0B76A0",
        3: "#0EA5E9",
        4: "#38BDF8",
    }.get(level, "#111A29")


def build_mission_record_svg(stats: dict) -> str:
    lanyard_uri = kit.b64_artwork("lanyard-badge.jpg")

    repos_n = stats["public_repos"]
    stars_n = stats["total_stars"]
    total_contrib = stats["contributions"]["total"]
    active_days = stats["contributions"]["active_days"]
    langs = stats["languages"][:6]
    days = stats["contributions"]["days"]
    milestones = stats["milestones"]

    extra_css = """
  .lanyard-swing {
    transform-origin: 185px 12px;
    animation: badgeDrop 1.8s cubic-bezier(0.22, 1, 0.36, 1) both, badgeSway 6.2s ease-in-out 1.8s infinite;
  }
  @keyframes badgeDrop {
    0% { transform: translateY(-48px) rotate(-1.5deg); opacity: 0; }
    35% { transform: translateY(4px) rotate(1.8deg); opacity: 1; }
    65% { transform: translateY(-2px) rotate(-1.0deg); }
    100% { transform: translateY(0px) rotate(0deg); opacity: 1; }
  }
  @keyframes badgeSway {
    0%, 100% { transform: rotate(-1.3deg); }
    50% { transform: rotate(1.3deg); }
  }
  .foil-sweep {
    animation: foilGlide 6.5s ease-in-out infinite;
  }
  @keyframes foilGlide {
    0% { transform: translateX(-280px); opacity: 0; }
    18% { opacity: 0.42; }
    48% { transform: translateX(340px); opacity: 0.15; }
    55%, 100% { transform: translateX(360px); opacity: 0; }
  }
"""

    svg = [kit.svg_open(1120, 610, extra_css)]
    svg.append("""<defs>
  <clipPath id="clipBadge"><rect x="44" y="138" width="284" height="442" rx="16"/></clipPath>
  <linearGradient id="foilGrad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
    <stop offset="45%" stop-color="#38BDF8" stop-opacity="0.22"/>
    <stop offset="52%" stop-color="#FDE68A" stop-opacity="0.38"/>
    <stop offset="60%" stop-color="#FFFFFF" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="lanyardRibbon" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#7F1D1D"/>
    <stop offset="100%" stop-color="#B91C1C"/>
  </linearGradient>
</defs>""")

    # Card background
    svg.append(f'<rect x="2" y="2" width="1116" height="606" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')

    # Header
    svg.append(f'<text x="34" y="38" class="mono" font-size="11" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">05 / GITHUB STATISTICS &amp; ACHIEVEMENTS</text>')
    svg.append(f'<text x="34" y="74" class="sans" font-size="30" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">Mission record</text>')
    svg.append(f'<text x="34" y="98" class="mono" font-size="11" letter-spacing="1.4" fill="{kit.C_TEXT_MUTED}">STARK INDUSTRIES / GITHUB INTELLIGENCE</text>')

    # Right header live pill
    svg.append(f'<rect x="898" y="32" width="188" height="28" rx="6" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER_CYAN}" stroke-width="1"/>')
    svg.append(f'<circle cx="916" cy="46" r="4" fill="{kit.C_EMERALD}" class="pulse-dot"/>')
    svg.append(f'<text x="928" y="50" class="mono" font-size="10.5" font-weight="600" fill="{kit.C_CYAN}" letter-spacing="0.8">SYNCED · {kit.esc(stats["synced_at_utc"][:10])}</text>')

    # Left Column: Hanging Lanyard ID Card with drop + sway + foil sheen
    svg.append('<g class="lanyard-swing">')
    svg.append('<rect x="171" y="114" width="30" height="30" rx="2" fill="#5A0B0E" stroke="#991B1B" stroke-width="0.9"/>')
    svg.append('<rect x="44" y="138" width="284" height="442" rx="16" fill="#05070C" stroke="#B91C1C" stroke-opacity="0.65" stroke-width="1.6"/>')
    svg.append(f'<image x="42" y="136" width="288" height="446" href="{lanyard_uri}" clip-path="url(#clipBadge)" preserveAspectRatio="xMidYMid slice"/>')
    # Foil shimmer & badge live scan clipped inside badge
    svg.append('<g clip-path="url(#clipBadge)"><rect class="foil-sweep" x="44" y="120" width="140" height="490" fill="url(#foilGrad)" transform="skewX(-18)"/><rect x="44" y="140" width="284" height="2" fill="#38BDF8" fill-opacity="0.45"><animate attributeName="y" values="145;572;145" dur="4.8s" repeatCount="indefinite"/></rect></g>')
    svg.append(f'<rect x="44" y="138" width="284" height="442" rx="16" fill="none" stroke="{kit.C_GOLD}" stroke-opacity="0.38" stroke-width="1.2"/>')
    svg.append('</g>')

    # Right Top-Left: PROFILE INTELLIGENCE
    svg.append(f'<rect x="352" y="120" width="356" height="162" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="374" y="148" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_CYAN}">PROFILE INTELLIGENCE</text>')
    svg.append(kit.smil_discrete_counter(374, 212, repos_n, pad=2, dur=1.9, fill=kit.C_CYAN, font_size=46))
    svg.append(f'<text x="374" y="236" class="mono" font-size="10.5" letter-spacing="1.1" fill="{kit.C_TEXT_MUTED}">PUBLIC REPOSITORIES</text>')
    svg.append(kit.smil_discrete_counter(544, 212, stars_n, pad=2, dur=2.1, fill=kit.C_CYAN, font_size=46))
    svg.append(f'<text x="544" y="236" class="mono" font-size="10.5" letter-spacing="1.1" fill="{kit.C_TEXT_MUTED}">STAR EARNED</text>')
    svg.append(f'<circle cx="378" cy="262" r="2.5" fill="{kit.C_EMERALD}"/>')
    svg.append(f'<text x="388" y="266" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}" letter-spacing="0.8">VERIFIED PROFILE COUNTS · GITHUB API</text>')

    # Right Top-Right: LANGUAGE MATRIX (Verified real shares + animated grow bars)
    svg.append(f'<rect x="724" y="120" width="364" height="162" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="746" y="148" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_CYAN}">LANGUAGE MATRIX</text>')
    svg.append(f'<text x="1068" y="148" class="mono" font-size="9.5" fill="{kit.C_TEXT_DIM}" text-anchor="end">VERIFIED BYTES</text>')

    # Segmented stacked overview bar (full geometry always rendered; CSS transform scales in smoothly)
    bar_x0, bar_y, bar_w = 746, 162, 322
    svg.append(f'<rect x="{bar_x0}" y="{bar_y}" width="{bar_w}" height="8" rx="4" fill="#162032"/>')
    svg.append('<g class="bar-grow">')
    cur_x = float(bar_x0)
    for lang in langs:
        seg_w = max(2.0, bar_w * (lang["pct"] / 100.0))
        if cur_x + seg_w > bar_x0 + bar_w:
            seg_w = (bar_x0 + bar_w) - cur_x
        if seg_w > 0:
            svg.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="8" rx="2" fill="{lang["color"]}"/>')
            cur_x += seg_w
    svg.append('</g>')

    # 2x3 language breakdown labels cleanly aligned
    for idx, lang in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = 746 + col * 166
        ly = 194 + row * 28
        svg.append(f'<circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{lang["color"]}"/>')
        svg.append(f'<text x="{lx+16}" y="{ly}" class="sans" font-size="12" font-weight="600" fill="{kit.C_TEXT_BODY}">{kit.esc(lang["name"])}</text>')
        svg.append(f'<text x="{lx+148}" y="{ly}" class="mono" font-size="11.5" font-weight="700" fill="{kit.C_TEXT_PRIMARY}" text-anchor="end">{lang["pct"]:.2f}%</text>')

    # Right Middle: CONTRIBUTION ACTIVITY mini heatmap strip
    svg.append(f'<rect x="352" y="296" width="736" height="142" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="374" y="322" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_CYAN}">CONTRIBUTION ACTIVITY</text>')
    svg.append(f'<text x="1068" y="322" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}" text-anchor="end">GITHUB CONTRIBUTION CALENDAR</text>')

    # Plot 53 weeks x 7 days cleanly inside (x=374..1068, y=336..412)
    cell_sz, gap = 10, 3
    if days:
        start_dt = datetime.date.fromisoformat(days[0]["date"])
        # GitHub Sunday=0 ... Saturday=6 (Python weekday(): Mon=0..Sun=6 -> (weekday+1)%7)
        start_row = (start_dt.weekday() + 1) % 7
        for i, d in enumerate(days):
            idx_pos = start_row + i
            col = idx_pos // 7
            row = idx_pos % 7
            if col >= 53:
                continue
            cx = 374 + col * (cell_sz + gap)
            cy = 335 + row * (cell_sz + gap)
            col_hex = level_color(d["level"])
            svg.append(f'<rect x="{cx}" y="{cy}" width="{cell_sz}" height="{cell_sz}" rx="2" fill="{col_hex}"/>')

    svg.append(f'<text x="374" y="428" class="mono" font-size="10.5" font-weight="600" fill="{kit.C_CYAN}">{total_contrib} CONTRIBUTIONS IN LAST YEAR · {active_days} ACTIVE DAYS</text>')
    svg.append(f'<text x="1068" y="428" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}" text-anchor="end">{kit.esc(stats["contributions"]["date_start"])} → {kit.esc(stats["contributions"]["date_end"])}</text>')

    # Right Bottom: BUILD MILESTONES
    svg.append(f'<rect x="352" y="452" width="736" height="130" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="374" y="480" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{kit.C_CYAN}">BUILD MILESTONES</text>')

    for idx, ms in enumerate(milestones[:3]):
        my = 508 + idx * 26
        svg.append(f'<rect x="374" y="{my-9}" width="7" height="7" rx="1.5" fill="{kit.C_CYAN_BRIGHT}"/>')
        svg.append(f'<text x="394" y="{my}" class="mono" font-size="12" fill="{kit.C_TEXT_MUTED}">{kit.esc(ms["date_label"])}</text>')
        svg.append(f'<text x="530" y="{my}" class="sans" font-size="12.5" font-weight="700" letter-spacing="0.4" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(ms["title"])}</text>')

    svg.append("</svg>")
    return "\n".join(svg)


def build_contribution_activity_svg(stats: dict) -> str:
    c = stats["contributions"]
    days = c["days"]
    drift_frames, drift_dur = kit.load_anim_frames("drift_king")

    extra_css = """
  .pulse-cell {
    animation: cellGlow 4.5s ease-in-out infinite;
  }
  @keyframes cellGlow {
    0%, 100% { opacity: 0.78; }
    50% { opacity: 1; }
  }
"""
    svg = [kit.svg_open(1120, 502, extra_css)]
    svg.append("""<defs>
  <radialGradient id="floorAmber" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
  </radialGradient>
</defs>""")

    # Main outer card aligned cleanly with standard section top padding
    svg.append(f'<rect x="2" y="2" width="1116" height="498" rx="14" fill="{kit.C_BG_CARD}" stroke="{kit.C_BORDER}" stroke-width="1.5"/>')

    # Header
    svg.append(f'<text x="34" y="38" class="mono" font-size="11" font-weight="600" letter-spacing="1.6" fill="{kit.C_GOLD}">06 / CONTRIBUTION ACTIVITY</text>')
    svg.append(f'<text x="34" y="76" class="sans" font-size="30" font-weight="800" fill="{kit.C_TEXT_PRIMARY}">Every commit, part of the story.</text>')
    svg.append(f'<text x="34" y="102" class="sans" font-size="14" fill="{kit.C_TEXT_MUTED}">Every experiment, challenge and breakthrough adds to the journey.</text>')

    # Top-right animated Drift King sports car accent in header area above Telemetry panel
    svg.append('<ellipse cx="936" cy="113" rx="122" ry="12" fill="url(#floorAmber)"/>')
    svg.append(kit.render_smil_frames(drift_frames, drift_dur, 780, 10, 304, 113, clip_id=None, aspect="xMidYMid meet"))

    # Left Card: Full 52-week Heatmap
    svg.append(f'<rect x="34" y="128" width="698" height="248" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="56" y="156" class="mono" font-size="12" font-weight="700" fill="{kit.C_CYAN}">GITHUB / @{kit.esc(stats["username"])}</text>')
    svg.append(f'<circle cx="59" cy="174" r="3.5" fill="{kit.C_EMERALD}" class="pulse-dot"/>')
    svg.append(f'<text x="69" y="178" class="mono" font-size="10" letter-spacing="0.8" fill="{kit.C_EMERALD}">VERIFIED GITHUB SNAPSHOT</text>')

    year_span = f'{c["date_start"][:4]}-{c["date_end"][:4]}'
    svg.append(f'<rect x="614" y="140" width="96" height="24" rx="5" fill="{kit.C_BG_TILE}" stroke="{kit.C_BORDER}" stroke-width="1"/>')
    svg.append(f'<text x="662" y="156" class="mono" font-size="11" fill="{kit.C_TEXT_BODY}" text-anchor="middle">{year_span}</text>')

    # Month labels + Weekday labels + 53x7 Grid
    grid_x0, grid_y0 = 88, 212
    cell_sz, gap = 9.5, 2.2
    step = cell_sz + gap

    for r_idx, wlabel in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        svg.append(f'<text x="56" y="{grid_y0 + r_idx * step + 8:.1f}" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}">{wlabel}</text>')

    if days:
        start_dt = datetime.date.fromisoformat(days[0]["date"])
        start_row = (start_dt.weekday() + 1) % 7
        last_month = ""
        last_label_col = -4
        for i, d in enumerate(days):
            idx_pos = start_row + i
            col = idx_pos // 7
            row = idx_pos % 7
            if col >= 53:
                continue
            dt_obj = datetime.date.fromisoformat(d["date"])
            m_lbl = dt_obj.strftime("%b")
            if row == 0 and m_lbl != last_month and col <= 50 and (col - last_label_col >= 3):
                svg.append(f'<text x="{grid_x0 + col * step:.1f}" y="202" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}">{m_lbl}</text>')
                last_label_col = col
            last_month = m_lbl if row == 0 else last_month

            cx = grid_x0 + col * step
            cy = grid_y0 + row * step
            fill_c = level_color(d["level"])
            cls_attr = f' class="pulse-cell" style="animation-delay:{(col % 8) * 0.25:.2f}s"' if d["level"] >= 2 else ""
            svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_sz}" height="{cell_sz}" rx="2" fill="{fill_c}"{cls_attr}/>')

    svg.append(f'<text x="56" y="356" class="mono" font-size="10" letter-spacing="0.8" fill="{kit.C_TEXT_DIM}">GENUINE TRAIL ({kit.esc(c["date_start"])} TO {kit.esc(c["date_end"])})</text>')
    svg.append(f'<text x="568" y="356" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}">Less</text>')
    for lvl in range(5):
        lx = 600 + lvl * 14
        svg.append(f'<rect x="{lx}" y="347" width="10" height="10" rx="2" fill="{level_color(lvl)}"/>')
    svg.append(f'<text x="676" y="356" class="mono" font-size="10" fill="{kit.C_TEXT_DIM}">More</text>')

    # Right Card: Peak & Latest Activity Telemetry (adapted cleanly for static GitHub README)
    svg.append(f'<rect x="748" y="128" width="338" height="248" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
    svg.append(f'<text x="770" y="156" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{kit.C_GOLD}">DAY / ACTIVITY TELEMETRY</text>')

    latest = c["latest_day"]
    svg.append(f'<text x="770" y="194" class="mono" font-size="23" font-weight="700" fill="{kit.C_TEXT_PRIMARY}">{kit.esc(latest["date"])}</text>')
    svg.append(f'<text x="770" y="216" class="mono" font-size="11" fill="{kit.C_CYAN}">LATEST COMMIT DAY · {latest["count"]} CONTRIBUTION</text>')
    svg.append(f'<line x1="770" y1="232" x2="1064" y2="232" stroke="{kit.C_BORDER}" stroke-width="1"/>')

    svg.append(f'<text x="770" y="256" class="mono" font-size="10.5" font-weight="600" letter-spacing="1" fill="{kit.C_TEXT_MUTED}">PEAK OUTPUT DAYS</text>')
    for idx, pd in enumerate(c["peak_days"][:3]):
        py = 280 + idx * 24
        svg.append(f'<circle cx="775" cy="{py-4}" r="3" fill="{kit.C_CYAN_BRIGHT}"/>')
        svg.append(f'<text x="788" y="{py}" class="mono" font-size="12" fill="{kit.C_TEXT_BODY}">{kit.esc(pd["date"])}</text>')
        svg.append(f'<text x="1064" y="{py}" class="mono" font-size="12" font-weight="700" fill="{kit.C_CYAN}" text-anchor="end">{pd["count"]:02d} commits</text>')

    svg.append(f'<text x="770" y="358" class="mono" font-size="9.5" fill="{kit.C_TEXT_DIM}">MANUALLY REFRESHED</text>')

    # Bottom 3 KPI Cards
    kpis = [
        ("TOTAL CONTRIBUTIONS", "Σ", c["total"], "VERIFIED LAST 365 DAYS", 34),
        ("CURRENT STREAK", "//", c["current_streak"], f'BEST: {c["longest_streak"]:02d} DAYS ({c["longest_streak_range"]})', 392),
        ("ACTIVE DAYS", "◷", c["active_days"], "DAYS WITH COMMITS", 750),
    ]
    for title, icon, val, sub, kx in kpis:
        svg.append(f'<rect x="{kx}" y="390" width="336" height="90" rx="10" fill="{kit.C_BG_PANEL}" stroke="{kit.C_BORDER}" stroke-width="1.2"/>')
        svg.append(f'<text x="{kx+20}" y="416" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.1" fill="{kit.C_TEXT_MUTED}">{title}</text>')
        svg.append(f'<text x="{kx+314}" y="420" class="mono" font-size="16" font-weight="700" fill="{kit.C_GOLD}" text-anchor="end">{icon}</text>')
        svg.append(kit.smil_discrete_counter(kx + 20, 458, val, pad=2 if val < 100 else 3, dur=2.1, fill=kit.C_CYAN, font_size=30))
        svg.append(f'<text x="{kx+314}" y="456" class="mono" font-size="9.5" fill="{kit.C_TEXT_DIM}" text-anchor="end">{kit.esc(sub)}</text>')

    svg.append("</svg>")
    return "\n".join(svg)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Sync GitHub telemetry or regenerate SVGs from cached stats.")
    parser.add_argument("--from-cache", action="store_true", help="Read assets/github-stats.json instead of querying GitHub.")
    args, _ = parser.parse_known_args()

    stats_path = os.path.join(kit.ASSETS_DIR, "github-stats.json")
    if args.from_cache:
        with open(stats_path, "r", encoding="utf-8") as f:
            stats = json.load(f)
    else:
        stats = gather_github_data(USERNAME)
        with open(stats_path, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)

    rec_svg = build_mission_record_svg(stats)
    rec_path = os.path.join(kit.ASSETS_DIR, "mission-record.svg")
    with open(rec_path, "w", encoding="utf-8") as f:
        f.write(rec_svg)

    act_svg = build_contribution_activity_svg(stats)
    act_path = os.path.join(kit.ASSETS_DIR, "contribution-activity.svg")
    with open(act_path, "w", encoding="utf-8") as f:
        f.write(act_svg)

    print(
        f"Synced GitHub stats for @{USERNAME}: repos={stats['public_repos']}, "
        f"stars={stats['total_stars']}, contrib={stats['contributions']['total']}, "
        f"active_days={stats['contributions']['active_days']}, "
        f"best_streak={stats['contributions']['longest_streak']}"
    )
    print(f"Wrote {rec_path} ({len(rec_svg)} bytes)")
    print(f"Wrote {act_path} ({len(act_svg)} bytes)")


if __name__ == "__main__":
    main()
