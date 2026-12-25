#!/usr/bin/env python3
"""Generate dark/light hero and live GitHub statistics SVGs for kongtou20070406.

Uses only the Python standard library so it runs identically locally and in
GitHub Actions with zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = "kongtou20070406"
DISPLAY_NAME = "Kongtou"
SUBTITLE = "Looped Language Models  ·  Formal Dynamics  ·  Analytical GPU Systems"
TAGS = [
    ("Clock-Free Recurrence", 172),
    ("Lean 4 Stability", 138),
    ("Zero-GPU Roofline", 146),
    ("Agentic Science", 132),
]

HERO_THEMES = {
    "dark": {
        "bg": "#0D1117",
        "glow_inner": "#16263E",
        "glow_outer": "#0D1117",
        "grid_dot": "#2B3A4E",
        "ring": "#253447",
        "orbit_primary": "#58A6FF",
        "orbit_secondary": "#39C5CF",
        "orbit_tertiary": "#79C0FF",
        "core_halo": "#58A6FF",
        "core_dot": "#E8A855",
        "divider": "#2B333E",
        "kicker": "#7D8590",
        "title": "#F0F6FC",
        "subtitle": "#9CA6B2",
        "chip_bg": "#151B23",
        "chip_border": "#2B323B",
        "chip_text": "#8B949E",
        "annot": "#57657A",
        "frame_border": "#21262D",
    },
    "light": {
        "bg": "#FFFFFF",
        "glow_inner": "#EBF3FC",
        "glow_outer": "#FFFFFF",
        "grid_dot": "#CBD5E1",
        "ring": "#D8E2EE",
        "orbit_primary": "#0969DA",
        "orbit_secondary": "#0E7C86",
        "orbit_tertiary": "#3B82F6",
        "core_halo": "#0969DA",
        "core_dot": "#C26D1F",
        "divider": "#D8DEE4",
        "kicker": "#57606A",
        "title": "#1F2328",
        "subtitle": "#4B5563",
        "chip_bg": "#F6F8FA",
        "chip_border": "#D0D7DE",
        "chip_text": "#4B5563",
        "annot": "#8C959F",
        "frame_border": "#D8DEE4",
    },
}

STATS_THEMES = {
    "dark": {
        "bg": "#0D1117",
        "card_bg": "#11161F",
        "border": "#242C37",
        "divider": "#212832",
        "section": "#7D8590",
        "value": "#F0F6FC",
        "label": "#8B949E",
        "muted": "#6E7681",
        "bar_bg": "#1B222C",
        "bar_zero": "#212832",
        "bar_mid": "#2B6CB0",
        "bar_hi": "#58A6FF",
        "bar_peak": "#E8A855",
        "grid_line": "#1D242E",
        "accent": "#58A6FF",
    },
    "light": {
        "bg": "#FFFFFF",
        "card_bg": "#FAFBFC",
        "border": "#D8DEE4",
        "divider": "#E5E9EF",
        "section": "#57606A",
        "value": "#1F2328",
        "label": "#57606A",
        "muted": "#6E7781",
        "bar_bg": "#EAECEF",
        "bar_zero": "#D8DEE4",
        "bar_mid": "#60A5FA",
        "bar_hi": "#0969DA",
        "bar_peak": "#C26D1F",
        "grid_line": "#EAEEF2",
        "accent": "#0969DA",
    },
}

LANG_DISPLAY = {
    "Cuda": "CUDA",
    "Lean": "Lean 4",
}

LANG_COLORS = {
    "dark": {
        "Python": "#4B8BBE",
        "C++": "#D96B8A",
        "Rust": "#CE8C66",
        "TypeScript": "#818CF8",
        "Vue": "#42B883",
        "JavaScript": "#DFC15B",
        "CUDA": "#64B950",
        "Lean 4": "#A371F7",
        "Shell": "#7EE787",
        "TeX": "#66A3A3",
        "Other": "#6E7681",
    },
    "light": {
        "Python": "#2F6FA3",
        "C++": "#C44569",
        "Rust": "#B56A40",
        "TypeScript": "#4F46E5",
        "Vue": "#2E8B63",
        "JavaScript": "#B59326",
        "CUDA": "#468E35",
        "Lean 4": "#7C3AED",
        "Shell": "#2E7D32",
        "TeX": "#3C7A7A",
        "Other": "#8C959F",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def render_hero_svg(theme_name: str) -> str:
    t = HERO_THEMES[theme_name]
    cx, cy = 216.0, 150.0

    # 5x5 subtle 2D neighborhood lattice centered around the fixed point
    grid_elems: list[str] = []
    for gx in range(-2, 3):
        for gy in range(-2, 3):
            x = cx + gx * 48.0
            y = cy + gy * 44.0
            dist = math.hypot(gx, gy)
            op = max(0.14, 0.42 - dist * 0.09)
            grid_elems.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="1.4" fill="{t["grid_dot"]}" opacity="{op:.2f}"/>'
            )

    # Concentric contraction boundary rings (rho^k)
    ring_elems: list[str] = []
    for radius, dash, op in [(108, "3 5", 0.55), (72, "2 5", 0.50), (38, "2 4", 0.45)]:
        ring_elems.append(
            f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius}" fill="none" '
            f'stroke="{t["ring"]}" stroke-width="1" stroke-dasharray="{dash}" opacity="{op:.2f}"/>'
        )

    # Three smooth damped 2x2 coupled rotation-scaling trajectories converging to the fixed point
    orbit_specs = [
        (0.0, 112.0, 0.946, 0.27, t["orbit_primary"], 1.85, 0.92),
        (2.094, 108.0, 0.946, 0.27, t["orbit_secondary"], 1.55, 0.78),
        (4.189, 104.0, 0.946, 0.27, t["orbit_tertiary"], 1.35, 0.60),
    ]
    orbit_elems: list[str] = []
    sample_dots: list[str] = []
    subdiv = 5
    for idx, (phi0, r0, rho, dtheta, color, width, op) in enumerate(orbit_specs):
        pts: list[tuple[float, float]] = []
        steps = 46 * subdiv
        for s in range(steps + 1):
            t_step = s / subdiv
            r = r0 * (rho ** t_step)
            ang = phi0 + t_step * dtheta
            # Mild elliptical projection for visual depth
            px = cx + r * math.cos(ang) * 1.06
            py = cy + r * math.sin(ang) * 0.92
            pts.append((px, py))
        path_d = f"M {pts[0][0]:.2f} {pts[0][1]:.2f} " + " ".join(
            f"L {x:.2f} {y:.2f}" for x, y in pts[1:]
        )
        orbit_elems.append(
            f'    <path d="{path_d}" fill="none" stroke="{color}" '
            f'stroke-width="{width:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="{op:.2f}"/>'
        )
        # Discrete iteration markers along the orbits
        marker_steps = [0, 5, 11, 18] if idx == 0 else [0, 8]
        for k in marker_steps:
            mx, my = pts[k * subdiv]
            mr = 3.2 if k == 0 else 2.2
            sample_dots.append(
                f'    <circle cx="{mx:.2f}" cy="{my:.2f}" r="{mr:.1f}" fill="{color}" opacity="{op:.2f}"/>'
            )

    # Bottom tags
    chip_elems: list[str] = []
    cur_x = 468
    chip_y = 208
    chip_h = 28
    for text, w in TAGS:
        tx = cur_x + w / 2.0
        chip_elems.append(
            f'  <g>\n'
            f'    <rect x="{cur_x}" y="{chip_y}" width="{w}" height="{chip_h}" rx="6" '
            f'fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1"/>\n'
            f'    <text x="{tx:.1f}" y="{chip_y + 18}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="11.5" fill="{t["chip_text"]}">{html.escape(text)}</text>\n'
            f'  </g>'
        )
        cur_x += w + 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">{DISPLAY_NAME} (@{USERNAME})</title>
  <desc id="hero-desc">Minimalist dark/light profile header featuring a contracting recurrent phase orbit and research focus areas.</desc>
  <defs>
    <radialGradient id="orbit-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["glow_inner"]}" stop-opacity="0.95"/>
      <stop offset="68%" stop-color="{t["glow_inner"]}" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="{t["glow_outer"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="core-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["core_halo"]}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t["core_halo"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="div-grad-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["divider"]}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{t["divider"]}" stop-opacity="1"/>
      <stop offset="80%" stop-color="{t["divider"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["divider"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="1200" height="300" rx="12" fill="{t["bg"]}"/>
  <rect x="0.5" y="0.5" width="1199" height="299" rx="12" fill="none" stroke="{t["frame_border"]}" stroke-width="1"/>

  <!-- Left geometric motif: contracting clock-free recurrent phase portrait -->
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="142" fill="url(#orbit-glow-{theme_name})"/>
  <g id="lattice">
{chr(10).join(grid_elems)}
  </g>
  <g id="axes" stroke="{t["ring"]}" stroke-width="1" opacity="0.45">
    <line x1="{cx - 126:.1f}" y1="{cy:.1f}" x2="{cx + 126:.1f}" y2="{cy:.1f}"/>
    <line x1="{cx:.1f}" y1="{cy - 114:.1f}" x2="{cx:.1f}" y2="{cy + 114:.1f}"/>
  </g>
  <g id="rings">
{chr(10).join(ring_elems)}
  </g>
  <g id="orbits">
{chr(10).join(orbit_elems)}
{chr(10).join(sample_dots)}
  </g>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="22" fill="url(#core-glow-{theme_name})"/>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.2" fill="{t["core_dot"]}"/>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="8.5" fill="none" stroke="{t["core_dot"]}" stroke-width="1" opacity="0.45"/>

  <text x="64" y="42" font-family="{FONT_MONO}" font-size="10.5" fill="{t["annot"]}" letter-spacing="0.6">x(t+1) = F(x(t))</text>
  <text x="368" y="266" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["annot"]}" letter-spacing="0.6">T → ∞  ·  ρ &lt; 1</text>

  <!-- Vertical separator -->
  <line x1="426" y1="42" x2="426" y2="258" stroke="url(#div-grad-{theme_name})" stroke-width="1"/>

  <!-- Right editorial typography -->
  <text x="468" y="88" font-family="{FONT_MONO}" font-size="12" fill="{t["kicker"]}" letter-spacing="2.0">@{USERNAME.upper()}</text>
  <text x="468" y="144" font-family="{FONT_SANS}" font-size="46" font-weight="700" fill="{t["title"]}" letter-spacing="-1.0">{DISPLAY_NAME}</text>
  <text x="468" y="180" font-family="{FONT_SANS}" font-size="16" font-weight="400" fill="{t["subtitle"]}">{html.escape(SUBTITLE)}</text>

  <!-- Focus keywords -->
{chr(10).join(chip_elems)}
</svg>
'''


def resolve_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if token.strip():
        return token.strip()
    try:
        p = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            check=False,
        )
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
    except FileNotFoundError:
        pass
    raise RuntimeError("No GITHUB_TOKEN found in environment and `gh auth token` is unavailable.")


def gh_request(url: str, token: str, payload: dict | None = None) -> dict | list:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-stats",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_stats(username: str, token: str) -> dict:
    # 1. Public original repos (forks and private repos excluded)
    repos = gh_request(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
        token,
    )
    assert isinstance(repos, list)
    own_public = [
        r
        for r in repos
        if not r.get("fork")
        and not r.get("private")
        and str(r.get("name", "")).lower() != username.lower()
    ]

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in own_public)
    lang_bytes: dict[str, int] = {}
    for repo in own_public:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        langs = gh_request(lang_url, token)
        if isinstance(langs, dict):
            for k, v in langs.items():
                disp = LANG_DISPLAY.get(k, k)
                lang_bytes[disp] = lang_bytes.get(disp, 0) + int(v)

    # 2. Public contribution calendar via GraphQL
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    gql = gh_request(
        "https://api.github.com/graphql",
        token,
        payload={"query": query, "variables": {"login": username}},
    )
    assert isinstance(gql, dict)
    if "errors" in gql:
        raise RuntimeError(f"GraphQL error: {gql['errors']}")

    cc = gql["data"]["user"]["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-16:]
    weekly: list[tuple[str, int]] = []
    for w in weeks:
        days = w["contributionDays"]
        if not days:
            continue
        weekly.append((days[0]["date"], sum(int(d["contributionCount"]) for d in days)))

    return {
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "original_repos": len(own_public),
        "total_stars": total_stars,
        "contributions_1y": int(cal["totalContributions"]),
        "commits_1y": int(cc["totalCommitContributions"]),
        "languages": sorted(lang_bytes.items(), key=lambda kv: -kv[1]),
        "weekly": weekly,
    }


def format_month_label(iso_date: str) -> str:
    parsed = dt.date.fromisoformat(iso_date)
    return parsed.strftime("%b %Y")


def render_stats_svg(theme_name: str, stats: dict) -> str:
    t = STATS_THEMES[theme_name]
    pal = LANG_COLORS[theme_name]

    # Prepare language slices: top 5 + Other
    raw_langs: list[tuple[str, int]] = stats["languages"]
    total_bytes = sum(v for _, v in raw_langs) or 1
    top_langs = raw_langs[:5]
    rest_langs = raw_langs[5:]
    rest_bytes = sum(v for _, v in rest_langs)

    display_langs: list[tuple[str, float]] = [
        (name, 100.0 * count / total_bytes) for name, count in top_langs
    ]
    if rest_bytes > 0:
        display_langs.append(("Other", 100.0 * rest_bytes / total_bytes))

    # Build stacked horizontal bar segments (x=372, width=372)
    bar_x = 372.0
    bar_y = 60.0
    bar_w = 372.0
    bar_h = 10.0
    seg_elems: list[str] = []
    cursor = bar_x
    for idx, (name, pct) in enumerate(display_langs):
        w = bar_w - (cursor - bar_x) if idx == len(display_langs) - 1 else (bar_w * pct / 100.0)
        color = pal.get(name, pal["Other"])
        seg_elems.append(
            f'      <rect x="{cursor:.2f}" y="{bar_y:.1f}" width="{max(w, 0.5):.2f}" '
            f'height="{bar_h:.1f}" fill="{color}"/>'
        )
        cursor += w

    # Language legend (2 columns x 3 rows)
    legend_elems: list[str] = []
    col_x = [372, 568]
    col_val_x = [542, 744]
    row_y = [104, 140, 176]
    for i, (name, pct) in enumerate(display_langs[:6]):
        col = i % 2
        row = i // 2
        lx = col_x[col]
        vx = col_val_x[col]
        ly = row_y[row]
        color = pal.get(name, pal["Other"])
        legend_elems.append(
            f'    <circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{color}"/>\n'
            f'    <text x="{lx + 16}" y="{ly}" font-family="{FONT_SANS}" font-size="13" '
            f'font-weight="500" fill="{t["value"]}">{html.escape(name)}</text>\n'
            f'    <text x="{vx}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" '
            f'font-size="12.5" fill="{t["label"]}">{pct:.1f}%</text>'
        )

    also_names = [name for name, _ in rest_langs if name in ("CUDA", "Lean 4", "JavaScript", "TeX", "Shell")][:4]
    also_line = f"Also used: {' · '.join(also_names)}" if also_names else "Original public repos only"

    # 16-week activity sparkbars (x=800..1172, width=372, y=68..178, height=110)
    weekly: list[tuple[str, int]] = stats["weekly"]
    counts = [c for _, c in weekly]
    peak = max(counts) if counts else 1
    peak_scale = max(peak, 1)
    sum_16w = sum(counts)
    start_lbl = format_month_label(weekly[0][0]) if weekly else ""
    end_lbl = format_month_label(weekly[-1][0]) if weekly else ""

    chart_x = 800.0
    chart_top = 68.0
    chart_bottom = 178.0
    chart_h = chart_bottom - chart_top
    n_bars = max(len(weekly), 1)
    gap = 6.5
    bw = (372.0 - gap * (n_bars - 1)) / n_bars

    bar_elems: list[str] = []
    for i, (week_date, cnt) in enumerate(weekly):
        bx = chart_x + i * (bw + gap)
        if cnt <= 0:
            bar_elems.append(
                f'    <rect x="{bx:.2f}" y="{chart_bottom - 2.5:.2f}" width="{bw:.2f}" '
                f'height="2.5" rx="1.2" fill="{t["bar_zero"]}"/>'
            )
            continue
        bh = max(5.0, chart_h * (cnt / peak_scale))
        by = chart_bottom - bh
        if cnt == peak:
            fill = t["bar_peak"]
        elif i >= n_bars - 4:
            fill = t["bar_hi"]
        else:
            fill = t["bar_mid"]
        bar_elems.append(
            f'    <rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
            f'rx="3" fill="{fill}"><title>{week_date}: {cnt} contributions</title></rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="248" viewBox="0 0 1200 248" role="img" aria-labelledby="stats-title stats-desc">
  <title id="stats-title">GitHub Activity and Language Overview for {USERNAME}</title>
  <desc id="stats-desc">Public original repository counts, star total, language shares excluding forks, and 16-week contribution activity.</desc>
  <defs>
    <clipPath id="lang-bar-clip-{theme_name}">
      <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5"/>
    </clipPath>
  </defs>

  <rect width="1200" height="248" rx="12" fill="{t["card_bg"]}"/>
  <rect x="0.5" y="0.5" width="1199" height="247" rx="12" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Column dividers -->
  <line x1="344" y1="24" x2="344" y2="224" stroke="{t["divider"]}" stroke-width="1"/>
  <line x1="772" y1="24" x2="772" y2="224" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Left column: Snapshot -->
  <text x="28" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["section"]}" letter-spacing="1.4">PUBLIC SNAPSHOT</text>

  <text x="28" y="92" font-family="{FONT_SANS}" font-size="30" font-weight="700" fill="{t["value"]}" letter-spacing="-0.6">{stats["total_stars"]:,}</text>
  <text x="28" y="112" font-family="{FONT_SANS}" font-size="12" fill="{t["label"]}">Original Stars</text>

  <text x="184" y="92" font-family="{FONT_SANS}" font-size="30" font-weight="700" fill="{t["value"]}" letter-spacing="-0.6">{stats["original_repos"]:,}</text>
  <text x="184" y="112" font-family="{FONT_SANS}" font-size="12" fill="{t["label"]}">Original Repos</text>

  <text x="28" y="166" font-family="{FONT_SANS}" font-size="30" font-weight="700" fill="{t["value"]}" letter-spacing="-0.6">{stats["contributions_1y"]:,}</text>
  <text x="28" y="186" font-family="{FONT_SANS}" font-size="12" fill="{t["label"]}">Contributions (1y)</text>

  <text x="184" y="166" font-family="{FONT_SANS}" font-size="30" font-weight="700" fill="{t["value"]}" letter-spacing="-0.6">{stats["commits_1y"]:,}</text>
  <text x="184" y="186" font-family="{FONT_SANS}" font-size="12" fill="{t["label"]}">Commits (1y)</text>

  <text x="28" y="222" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">Public repositories, forks excluded</text>

  <!-- Middle column: Languages -->
  <text x="372" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["section"]}" letter-spacing="1.4">LANGUAGES</text>
  <text x="744" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">By code volume</text>

  <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#lang-bar-clip-{theme_name})">
{chr(10).join(seg_elems)}
  </g>

  <g id="lang-legend">
{chr(10).join(legend_elems)}
  </g>
  <text x="372" y="222" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{html.escape(also_line)}</text>

  <!-- Right column: 16-week activity -->
  <text x="800" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["section"]}" letter-spacing="1.4">16-WEEK ACTIVITY</text>
  <text x="1172" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">Peak {peak:,} / wk</text>

  <line x1="800" y1="{chart_top:.1f}" x2="1172" y2="{chart_top:.1f}" stroke="{t["grid_line"]}" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="800" y1="{(chart_top + chart_bottom) / 2:.1f}" x2="1172" y2="{(chart_top + chart_bottom) / 2:.1f}" stroke="{t["grid_line"]}" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="800" y1="{chart_bottom:.1f}" x2="1172" y2="{chart_bottom:.1f}" stroke="{t["divider"]}" stroke-width="1"/>

  <g id="activity-bars">
{chr(10).join(bar_elems)}
  </g>

  <text x="800" y="198" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{html.escape(start_lbl)}</text>
  <text x="986" y="198" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{sum_16w:,} in 16w</text>
  <text x="1172" y="198" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{html.escape(end_lbl)}</text>

  <text x="1172" y="222" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">Updated {stats["updated_utc"]} UTC</text>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVGs.")
    parser.add_argument("--out-dir", default="assets", help="Output directory for SVG files.")
    parser.add_argument("--stats-only", action="store_true", help="Only regenerate stats SVGs.")
    parser.add_argument("--hero-only", action="store_true", help="Only regenerate hero SVGs.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not args.stats_only:
        for theme in ("dark", "light"):
            (out_dir / f"hero-{theme}.svg").write_text(
                render_hero_svg(theme), encoding="utf-8", newline="\n"
            )

    if not args.hero_only:
        token = resolve_token()
        stats = fetch_github_stats(USERNAME, token)
        for theme in ("dark", "light"):
            (out_dir / f"stats-{theme}.svg").write_text(
                render_stats_svg(theme, stats), encoding="utf-8", newline="\n"
            )
        print(
            f"Generated stats SVGs: repos={stats['original_repos']} "
            f"stars={stats['total_stars']} 1y={stats['contributions_1y']} "
            f"commits={stats['commits_1y']}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
