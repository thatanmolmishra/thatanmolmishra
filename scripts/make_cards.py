#!/usr/bin/env python3
"""Draw the soft, minimal cards on the profile README as self-contained SVGs.

Cream, blush and lavender, with small, slow motion. GitHub strips CSS from README
files, so every card carries its own colours and animation.
Run:  python3 scripts/make_cards.py   (writes into assets/)
The header, typing line and footer are hand-made SVGs that live in assets/ too.
"""

from __future__ import annotations

import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
W = 840

CREAM = "#FDF8F3"
LINE = "#EADDE6"
INK = "#4B3A5A"
MUTE = "#6E5C7E"
LAV = "#9C86C9"
LAV_D = "#7B5EA7"
LAV_L = "#E9DFF7"
LAV_XL = "#F3ECF7"
BLUSH = "#E8A0AE"
BLUSH_D = "#C27088"
BLUSH_L = "#FBE3E7"
ACCENTS = [(LAV, LAV_XL, LAV_D), (BLUSH, BLUSH_L, BLUSH_D)]

STYLE = f"""
  text {{ font-family: {SANS}; }}
  .serif {{ font-family: {SERIF}; }}
  .rise {{ animation: rise 1s ease-out both; }}
  .twinkle {{ animation: twinkle 3.2s ease-in-out infinite; }}
  .breathe {{ transform-box: fill-box; transform-origin: center; animation: breathe 3s ease-in-out infinite; }}
  .sway {{ transform-box: fill-box; transform-origin: 50% 100%; animation: sway 6s ease-in-out infinite; }}
  .draw {{ stroke-dasharray: 1200; animation: draw 2.4s ease-out both; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes twinkle {{ 0%,100% {{ opacity: .3; }} 50% {{ opacity: 1; }} }}
  @keyframes breathe {{ 0%,100% {{ transform: scale(1); opacity: .9; }} 50% {{ transform: scale(1.5); opacity: .35; }} }}
  @keyframes sway {{ 0%,100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(4deg); }} }}
  @keyframes draw {{ from {{ stroke-dashoffset: 1200; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def svg(width: int, height: int, label: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" aria-label="{esc(label)}"><style>{STYLE}</style>{body}</svg>\n')


def tw(s: str, size: float, bold: bool = False) -> float:
    return len(s) * size * (0.57 if bold else 0.52)


def card_bg(h: int, x: int = 0, w: int = W) -> str:
    return f'<rect x="{x + 1}" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="{CREAM}" stroke="{LINE}" stroke-width="1.5"/>'


def sprig(x: float, y: float, scale: float = 1, delay: float = 0) -> str:
    """A small lavender sprig that sways."""
    buds = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="3.2" ry="5" fill="{c}" transform="rotate({r} {dx} {dy})"/>'
                   for dx, dy, r, c in [(0, -30, 0, LAV), (-5, -22, -30, "#B8A4DA"), (5, -22, 30, "#B8A4DA"),
                                        (-6, -13, -35, "#C9B8E8"), (6, -13, 35, "#C9B8E8")])
    return (f'<g transform="translate({x} {y}) scale({scale})"><g class="sway" style="animation-delay:{delay}s">'
            f'<path d="M0 0 Q 2 -14 0 -32" stroke="#B8A4DA" stroke-width="1.6" fill="none"/>{buds}</g></g>')


def pill(x: float, y: float, label: str, accent: int = 0, size: int = 15) -> tuple[str, float]:
    edge, fill, ink = ACCENTS[accent % 2]
    w = tw(label, size, True) + 24
    h = size + 14
    return (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="{h / 2}" fill="{fill}"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + size + 2}" text-anchor="middle" font-size="{size}" font-weight="600" fill="{ink}">{esc(label)}</text>', w)


# ---------------------------------------------------------------- pieces

def section(title: str, accent: int) -> str:
    edge = ACCENTS[accent % 2][0]
    x_end = 44 + tw(title, 30) + 16
    body = (sprig(22, 48, .8, accent * .7) +
            f'<text class="serif rise" x="44" y="40" font-size="30" fill="{INK}">{esc(title)}</text>'
            f'<path class="draw" d="M44 56 H {x_end:.0f}" stroke="{edge}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle class="twinkle" cx="{x_end + 14:.0f}" cy="56" r="3" fill="{edge}"/>')
    return svg(W, 66, title, body)


def about() -> str:
    q1 = "\u201cI didn't grow up surrounded by technology,"
    q2 = "but I grew up curious.\u201d"
    rows = [("Studying", ["B.Tech CSE, Big Data Analytics \u00b7 LPU \u00b7 2023 to 2027",
                          "BS Data Science \u00b7 IIT Madras \u00b7 2024 to 2028"]),
            ("Recently", ["Research Intern \u00b7 IIT Kharagpur", "Delegate \u00b7 HPAIR (Harvard), Tokyo"]),
            ("Interests", ["AI for social good \u00b7 data science \u00b7 product", "IoT and smart systems \u00b7 sustainability"]),
            ("Languages", ["English \u00b7 Hindi \u00b7 German \u00b7 Python"]),
            ("Ask me about", ["AI projects \u00b7 hackathons \u00b7 building products", "getting started in tech"])]
    body = (f'<rect x="36" y="34" width="3" height="60" rx="1.5" fill="{BLUSH}"/>'
            f'<text class="serif rise" x="56" y="58" font-size="24" font-style="italic" fill="{LAV_D}">{esc(q1)}</text>'
            f'<text class="serif rise" style="animation-delay:.2s" x="56" y="88" font-size="24" font-style="italic" fill="{LAV_D}">{esc(q2)}</text>')
    y = 132
    for i, (label, lines) in enumerate(rows):
        p, _ = pill(36, y, label, i, 15)
        body += f'<g class="rise" style="animation-delay:{.12 * i:.2f}s">{p}'
        for j, ln in enumerate(lines):
            body += f'<text x="196" y="{y + 20 + j * 28}" font-size="19" fill="{INK}">{esc(ln)}</text>'
        body += "</g>"
        y += 28 * len(lines) + 20
    h = y + 14
    body = card_bg(h) + sprig(W - 44, 92, 1.3, .4) + sprig(W - 70, 96, 1, 1.3) + body
    return svg(W, h, f"About me. {q1} {q2} Studying B.Tech CSE (Big Data Analytics) at LPU, 2023 to 2027, and a BS in Data Science "
               "at IIT Madras, 2024 to 2028. Recently a Research Intern at IIT Kharagpur and HPAIR delegate in Tokyo.", body)


def project(name: str, desc: str, area: str, tags: str, status: str, accent: int) -> str:
    edge, fill, ink = ACCENTS[accent % 2]
    live = status in ("live", "live site", "open source")
    dot = "#8FBF9F" if live else edge
    h = 132
    body = card_bg(h)
    body += (f'<rect x="1" y="26" width="3" height="{h - 52}" rx="1.5" fill="{edge}"/>'
             f'<g class="rise"><text class="serif" x="30" y="48" font-size="25" fill="{INK}">{esc(name)}</text>'
             f'<text x="30" y="80" font-size="18" fill="{MUTE}">{esc(desc)}</text>'
             f'<text x="30" y="110" font-size="15" font-weight="600" fill="{ink}">{esc(tags)}</text></g>')
    aw = tw(area, 14, True) + 24
    a, _ = pill(W - 24 - aw, 24, area, accent, 14)
    sw = tw(status, 14, True) + 24
    sx = W - 24 - sw
    body += a
    body += (f'<rect x="{sx:.0f}" y="88" width="{sw:.0f}" height="28" rx="14" fill="none" stroke="{dot}" stroke-width="1.3"/>'
             f'<text x="{sx + sw / 2:.0f}" y="107" text-anchor="middle" font-size="14" font-weight="600" fill="{MUTE}">{esc(status)}</text>'
             f'<circle class="breathe" cx="{sx - 12:.0f}" cy="102" r="4.5" fill="{dot}"/>')
    return svg(W, h, f"{name}: {desc}. {area}. {status}.", body)


def highlights() -> str:
    items = [("Winner", "IBM EdTech AI Youth Challenge", "top 3 nationally"),
             ("3rd globally", "Erasmus+ Green Urban", "Environments (EU-funded)"),
             ("110K+ live viewers", "AWS \u201cCoding for SDGs\u201d", "youth panelist"),
             ("Top 15 in India", "IBM \u00d7 CBSE EdTech", "Internship"),
             ("National TV", "EPIC IQ Challenge", "Epic Channel"),
             ("Top 400 of 15,000+", "ENpower India", "Future Tycoons"),
             ("1M1B Green Intern", "with AICTE \u00b7 Salesforce", "India \u00b7 SEMI"),
             ("HPAIR Delegate", "Harvard Project for Asian", "and International Relations")]
    cw, ch, gap = (W - 16) // 2, 132, 16
    body = ""
    for i, (big, l1, l2) in enumerate(items):
        x, y = (i % 2) * (cw + gap), (i // 2) * (ch + gap)
        edge, fill, ink = ACCENTS[(i // 2 + i % 2) % 2]
        body += (f'<g class="rise" style="animation-delay:{.08 * i:.2f}s">'
                 f'<rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" rx="18" fill="{CREAM}" stroke="{LINE}" stroke-width="1.5"/>'
                 f'<circle class="twinkle" style="animation-delay:{.4 * i:.1f}s" cx="{x + 32}" cy="{y + 38}" r="5" fill="{edge}"/>'
                 f'<text class="serif" x="{x + 48}" y="{y + 46}" font-size="25" fill="{ink}">{esc(big)}</text>'
                 f'<text x="{x + 30}" y="{y + 82}" font-size="17" fill="{INK}">{esc(l1)}</text>'
                 f'<text x="{x + 30}" y="{y + 107}" font-size="17" fill="{MUTE}">{esc(l2)}</text></g>')
    return svg(W, 4 * ch + 3 * gap, "Highlights: " + "; ".join(f"{a}, {b} {c}" for a, b, c in items), body)


def journey() -> str:
    rows = [("2025 \u2192", "Delegate", "HPAIR (Harvard), Tokyo"),
            ("2025", "Research Intern", "IIT Kharagpur \u00b7 data analysis and technical research"),
            ("2025", "Green Intern", "1M1B \u00d7 AICTE \u00d7 Salesforce \u00b7 climate-impact work"),
            ("2024", "Associate PM", "Mind Inc. \u00b7 market research, customer data, React"),
            ("2024", "Broadcast Media Intern", "Ministry of Social Justice \u00b7 Radio Gunjan"),
            ("2024", "Graphic Designer", "Saranda House, IIT Madras BS"),
            ("2023\u201324", "Ops and Execution Manager", "International Global Conference \u00b7 40-member team"),
            ("2021", "Student Intern", "IBM \u00b7 led Paylo through a full product cycle"),
            ("2021", "Panelist", "AWS \u00b7 Chat with Purpose \u00b7 coding for the UN SDGs"),
            ("2021", "Global Winner", "Erasmus+ \u00b7 co-designed a green city model"),
            ("2020\u201321", "AI Trainee", "Intel AI for Youth \u00b7 built Granger"),
            ("2020\u201321", "AI Youth Challenge, top 3", "IBM \u00d7 CBSE"),
            ("2017\u201322", "Member", "Atal Tinkering Lab, NITI Aayog")]
    step = 64
    h = 40 + step * len(rows)
    body = card_bg(h) + f'<path class="draw" d="M150 40 V {h - 40}" stroke="{LAV_L}" stroke-width="2"/>'
    for i, (when, role, where) in enumerate(rows):
        y = 52 + i * step
        edge, _, ink = ACCENTS[i % 2]
        body += (f'<g class="rise" style="animation-delay:{.06 * i:.2f}s">'
                 f'<text x="128" y="{y + 6}" text-anchor="end" font-size="16" font-weight="600" fill="{ink}">{esc(when)}</text>'
                 + (f'<circle class="breathe" cx="150" cy="{y}" r="7" fill="{edge}" opacity=".5"/>' if i == 0 else "") +
                 f'<circle cx="150" cy="{y}" r="5.5" fill="{CREAM}" stroke="{edge}" stroke-width="2"/>'
                 f'<text x="174" y="{y + 2}" font-size="19" font-weight="600" fill="{INK}">{esc(role)}</text>'
                 f'<text x="174" y="{y + 27}" font-size="16" fill="{MUTE}">{esc(where)}</text></g>')
    return svg(W, h, "Journey: " + "; ".join(f"{a} {b}, {c}" for a, b, c in rows), body)


def chip_groups(groups: list[tuple[str, list[str]]], label: str, size: int = 15) -> str:
    y, body = 24, ""
    for gi, (title, items) in enumerate(groups):
        if title:
            body += f'<text class="serif" x="30" y="{y + 20}" font-size="19" fill="{LAV_D}">{esc(title)}</text>'
            y += 32
        x = 30
        for i, it in enumerate(items):
            w = tw(it, size, True) + 24
            if x + w > W - 30:
                x, y = 30, y + 40
            p, _ = pill(x, y, it, (gi + i) % 2, size)
            body += f'<g class="rise" style="animation-delay:{.03 * (gi * 7 + i):.2f}s">{p}</g>'
            x += w + 8
        y += 50
    h = y + 4
    return svg(W, h, label, card_bg(h) + body)


def tools() -> str:
    groups = [("Languages", ["Python", "JavaScript", "TypeScript", "C++", "SQL", "HTML", "CSS"]),
              ("Data and ML", ["pandas", "Apache Spark", "scikit-learn", "TensorFlow", "IBM SPSS Modeler", "Streamlit"]),
              ("AI", ["Gemini API", "LLM agents", "NLP"]),
              ("Web and backend", ["React", "Node.js", "Express", "FastAPI", "PostgreSQL", "Tailwind", "Vite"]),
              ("Cloud and DevOps", ["Git", "GitHub Actions", "Vercel", "Google Cloud", "Linux"]),
              ("Also", ["Figma", "VS Code", "Arduino"])]
    return chip_groups(groups, "Tools I use: " + "; ".join(f"{t}: {', '.join(i)}" for t, i in groups))


def certs() -> str:
    cols = [("Certifications", ["Predictive Analytics, IBM SPSS (Adv.)", "Microservices Architecture", "Big Data 101",
                                "Software Engineer Certificate", "Introduction to Python"]),
            ("Honours", ["Green Olympiad Topper", "2nd, Swami Vivekananda Quiz", "Gr\u00fc\u00df Dich Himachal",
                         "Bharat Ko Jano", "National Children's Science Congress"])]
    cw = (W - 16) // 2
    h = 66 + 34 * 5 + 18
    body = ""
    for k, (title, items) in enumerate(cols):
        x = k * (cw + 16)
        edge, _, ink = ACCENTS[k]
        body += card_bg(h, x, cw) + sprig(x + cw - 32, 54, .7, k * .8)
        body += f'<text class="serif" x="{x + 26}" y="46" font-size="22" fill="{ink}">{esc(title)}</text>'
        for i, it in enumerate(items):
            yy = 86 + i * 34
            body += (f'<g class="rise" style="animation-delay:{.07 * i:.2f}s"><circle cx="{x + 30}" cy="{yy - 6}" r="3.5" fill="{edge}"/>'
                     f'<text x="{x + 44}" y="{yy}" font-size="16" fill="{INK}">{esc(it)}</text></g>')
    return svg(W, h, "Certifications: " + ", ".join(cols[0][1]) + ". Honours: " + ", ".join(cols[1][1]) + ".", body)


def beyond() -> str:
    items = ["Anchor, LPU Event Management Cell", "Anchor, YouthVibe (LPU's global fest)",
             "Coding Blocks community: hackathons and workshops", "International Robotics League \u00b7 Avishkaar",
             "Former Kapit\u00e4n of my school's Deutsch Club", "Junior Head Girl", "#GirlsInAI advocate \u00b7 equity in education"]
    return chip_groups([("", items)], "Beyond code: " + "; ".join(items), 16)


LINKS = [("linkedin", "LinkedIn", "in"), ("portfolio", "Portfolio", "\u25B8"), ("call", "Book a call", "\u2706"),
         ("x", "X", "\u2715"), ("email", "Email", "@")]


def link_pill(label: str, glyph: str, accent: int) -> str:
    edge, fill, ink = ACCENTS[accent % 2]
    w = int(tw(label, 17, True) + 66)
    body = (f'<rect x="1" y="1" width="{w - 2}" height="42" rx="21" fill="{fill}" stroke="{edge}" stroke-width="1.2"/>'
            f'<circle cx="23" cy="22" r="13" fill="{CREAM}"/>'
            f'<text x="23" y="28" text-anchor="middle" font-size="15" font-weight="700" fill="{ink}">{esc(glyph)}</text>'
            f'<text x="44" y="28" font-size="17" font-weight="600" fill="{ink}">{esc(label)}</text>')
    return svg(w, 44, label, body)


PROJECTS = [
    ("mini-data-warehouse", "Mini Data Warehouse", "Messy CSVs to a tested star schema, loaded incrementally", "Data engineering", "Python \u00b7 SQLite \u00b7 pandas \u00b7 pytest", "live"),
    ("churn", "Customer Churn Prediction", "Predicts who will leave and explains why", "Machine learning", "Python \u00b7 scikit-learn \u00b7 pandas", "coming soon"),
    ("research-agent", "AI Research Assistant Agent", "Plans searches, reads sources, writes a cited brief", "AI agents", "Python \u00b7 guardrails \u00b7 citation checks", "coming soon"),
    ("task-api", "Task Manager REST API", "Secure API with login, search, sorting and paging", "Backend", "FastAPI \u00b7 SQLite \u00b7 Docker \u00b7 pytest", "coming soon"),
    ("sales-dashboard", "Interactive Sales Dashboard", "Filter, compare KPIs and drill down to cities", "Dashboards", "Plotly Dash \u00b7 pandas", "coming soon"),
    ("ci-cd", "CI-CD Pipeline for a Python App", "Lint, test, Docker build and release on every push", "DevOps", "GitHub Actions \u00b7 Docker \u00b7 ruff", "coming soon"),
    ("delhi-air", "Delhi Air Quality Tracker", "A dataset that updates itself every day", "Data pipelines", "Python \u00b7 GitHub Actions", "live"),
    ("triageai", "TriageAI", "Emergency-room triage run by a multi-agent pipeline", "AI \u00b7 healthcare", "FastAPI \u00b7 Gemini \u00b7 Python", "open source"),
    ("notegenie", "NoteGenie", "An AI second brain that makes notes revision-ready", "AI \u00b7 education", "JavaScript \u00b7 AI summarisation", "open source"),
    ("matrix", "MATRIX", "LinkedIn client management: calendar, analytics, tasks", "Full stack", "React \u00b7 Node.js \u00b7 PostgreSQL", "live site"),
    ("career-lens", "Career Lens", "Resume screener that predicts the best-fit job of 25", "NLP", "scikit-learn \u00b7 Streamlit \u00b7 TF-IDF", "private repo"),
    ("paylo", "Paylo", "Expense tracking and investment advice, pitched in 2 weeks", "Product", "Design thinking \u00b7 UX", "IBM, 2021"),
    ("granger", "Granger", "Multilingual chatbot with 30% faster data extraction", "AI \u00b7 NLP", "Built at Intel AI for Youth", "Intel, 2021"),
]

SECTIONS = [("about", "About me"), ("projects", "Projects across the stack"), ("earlier", "Earlier work"),
            ("highlights", "Highlights"), ("journey", "Journey"), ("tools", "Tools I use"), ("stats", "GitHub in numbers"),
            ("snake", "My contribution garden"), ("certs", "Certifications and honours"), ("beyond", "Beyond code")]


def main() -> None:
    for d in ("sections", "projects", "links"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    files = {"about.svg": about(), "highlights.svg": highlights(), "journey.svg": journey(),
             "tools.svg": tools(), "certs.svg": certs(), "beyond.svg": beyond()}
    for i, (slug, title) in enumerate(SECTIONS):
        files[f"sections/{slug}.svg"] = section(title, i)
    for i, p in enumerate(PROJECTS):
        files[f"projects/{p[0]}.svg"] = project(*p[1:], accent=i)
    for i, (slug, label, glyph) in enumerate(LINKS):
        files[f"links/{slug}.svg"] = link_pill(label, glyph, i)
    for rel, content in files.items():
        (OUT / rel).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} SVGs")


if __name__ == "__main__":
    main()
