"""Serifenurr profil README'si: her karti karelerden kurulan animasyonlu bir SVG olarak uretir.

GitHub GraphQL API'sinden gercek veriyi ceker (GITHUB_TOKEN ortam degiskeni gerekir)
ve assets/ klasorune SVG dosyalarini yazar. GitHub Actions her gun yeniden calistirir.
"""
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "Serifenurr"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Profilde gosterilecek projeler (sadece herkese acik depolar)
PROJECTS = ["DataDetective", "DekoHome", "ai-talent-matcher", "Kod-Hekim"]
HIDDEN_LANGS = {"Jupyter Notebook", "Procfile"}

STACK = [  # (kisa etiket, ad, zemin rengi, yazi rengi)
    ("Py", "Python", "#3776ab", "#ffd43b"),
    ("Dt", "Dart", "#0175c2", "#ffffff"),
    ("Fl", "Flutter", "#02569b", "#5fc9f8"),
    ("JS", "JavaScript", "#f7df1e", "#1a1a1a"),
    ("TS", "TypeScript", "#3178c6", "#ffffff"),
    ("Re", "React", "#20232a", "#61dafb"),
    ("H5", "HTML", "#e34f26", "#ffffff"),
    ("C3", "CSS", "#663399", "#ffffff"),
    ("Pd", "Pandas", "#150458", "#e70488"),
    ("Sk", "scikit-learn", "#f7931e", "#29abe2"),
    ("Gt", "Git", "#f05032", "#ffffff"),
    ("GH", "GitHub", "#24292f", "#ffffff"),
    ("VS", "VS Code", "#007acc", "#ffffff"),
    ("Fb", "Firebase", "#ffca28", "#dd2c00"),
]

ABOUT = [  # (kisa hash, HEAD mi, mesaj, sag sutun)
    ("a3f9c21", True, "yapay zekâ projeleri üzerinde çalışıyor", "şimdi"),
    ("7d2e8b4", False, "DataDetective: CSV'den EDA, hipotez ve model önerisi", ""),
    ("c41a9f0", False, "ai-talent-matcher ve Kod-Hekim'i geliştirdi", ""),
    ("58be3d7", False, "DekoHome ile takım halinde e-ticaret sitesi kurdu", ""),
    ("1f0c6a2", False, "Flutter ile mobil uygulamalara başladı", ""),
    ("0b51e07", False, "init: bilgisayar mühendisliği yolculuğu", "Oca 2024"),
]

# ------------------------------------------------------------------ tema
BG = "#0d0b14"
PANEL = "#120e1d"
BORDER = "#2a1f3d"
TEXT = "#e9ddff"
MUTED = "#8f7fb3"
DIM = "#5b4d7a"
P = ["#3c126e", "#5a189a", "#7b2cbf", "#9d4edd", "#c77dff", "#e0aaff"]
EMPTY = "#1b1528"

# Baslik animasyonu zamanlamasi (saniye)
PORTRAIT_SECONDS = 6.0   # portre pikselleri bu surede tane tane dolar
GRID_START = 0.3         # isim alaninda katki tablosu bu anda dolmaya baslar
GRID_SPAN = 2.4          # tablo soldan saga bu surede dolar
MORPH_START = 3.4        # tablo bu anda isme donusmeye baslar
MORPH_SPAN = 2.8         # donusum soldan saga bu surede ilerler
TEXT_AT = 7.0            # alt yazilar ve tarama cizgisi en erken bu anda baslar
FONT = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
W = 900

# ------------------------------------------------------------------ veri
QUERY = """
query($login: String!) {
  user(login: $login) {
    name createdAt
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions
        weeks { contributionDays { date contributionCount weekday } } }
    }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        name description stargazerCount url isFork
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
        repositoryTopics(first: 4) { nodes { topic { name } } }
      }
    }
  }
}
"""


def fetch():
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-readme-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL hatası: {data['errors']}")
    return data["data"]["user"]


# ------------------------------------------------------------------ yardimcilar
def svg(h, body, w=W):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}">\n'
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{BORDER}"/>\n'
        + "".join(body) + "</svg>\n"
    )


def title(x, y, name, cmd=""):
    s = f'<rect x="{x}" y="{y-11}" width="11" height="11" rx="2" fill="{P[3]}"/>'
    s += f'<text x="{x+20}" y="{y}" font-size="16" font-weight="700" fill="{TEXT}">{name}'
    if cmd:
        s += f'<tspan dx="12" font-size="13" font-weight="400" fill="{MUTED}">{escape(cmd)}</tspan>'
    return s + "</text>\n"


def fade(begin, dur=0.3):
    return f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'


def sq(x, y, s, color, begin=None, rx=1.5, extra=""):
    if begin is None:
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{rx}" fill="{color}"{extra}/>\n'
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{rx}" fill="{color}" opacity="0"{extra}>'
            f'{fade(begin)}</rect>\n')


def fmt(n):
    return f"{n:,}".replace(",", ".")


GLYPHS = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["000"] * 7,
}


def glyph(ch):
    top = bottom = "00000"
    if ch == "Ş":
        ch, bottom = "S", "00100"
    elif ch == "İ":
        ch, top = "I", "00100"
    rows = GLYPHS[ch]
    w = len(rows[0])
    return [top[:w]] + rows + [bottom[:w]]


# ------------------------------------------------------------------ kartlar
def header():
    body = [
        '<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1">'
        f'<stop offset="0" stop-color="{P[5]}"/><stop offset="0.5" stop-color="{P[3]}"/>'
        f'<stop offset="1" stop-color="{P[2]}"/></linearGradient>'
        '<linearGradient id="scan" x1="0" x2="0" y1="0" y2="1">'
        f'<stop offset="0" stop-color="{P[5]}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{P[5]}" stop-opacity="0.35"/>'
        f'<stop offset="1" stop-color="{P[5]}" stop-opacity="0"/></linearGradient>'
        '<clipPath id="pc"><rect x="28" y="28" width="264" height="264" rx="10"/></clipPath></defs>\n',
        f'<rect x="28" y="28" width="264" height="264" rx="10" fill="{PANEL}" stroke="{BORDER}"/>\n',
        '<g clip-path="url(#pc)">\n',
    ]
    grid = json.loads((ASSETS / "portrait.json").read_text(encoding="utf-8"))
    n = len(grid)
    cell = 260 / n
    rnd = random.Random(LOGIN)
    # Her piksel ayri bir kare: hucre ya "#rrggbb" (kendi rengi) ya da 1-6 mor seviyesi, 0 = bos.
    # Pikseller rastgele daginik noktalar halinde tane tane yoktan belirir.
    # 4096 piksel 256 kucuk dalgaya bolunur (her dalgada ~16 piksel) ve ~4.4 saniyeye yayilir.
    sz = cell - 0.6
    waves = 256
    buckets = [[] for _ in range(waves)]
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            if val:
                buckets[rnd.randrange(waves)].append((r, c, val))
    for k, pix in enumerate(buckets):
        begin = 0.1 + PORTRAIT_SECONDS * (k / waves) ** 0.85
        body.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" '
                    f'begin="{begin:.2f}s" dur="0.25s" fill="freeze"/>\n')
        for r, c, val in pix:
            color = val if isinstance(val, str) else P[min(5, val - 1)]
            x, y = 30 + c * cell, 30 + r * cell
            if rnd.random() < 0.025:
                body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{color}">'
                            f'<animate attributeName="opacity" values="1;0.4;1" begin="{TEXT_AT + rnd.random():.2f}s" '
                            f'dur="{1.8 + rnd.random() * 2.5:.2f}s" repeatCount="indefinite"/></rect>')
            else:
                body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{color}"/>')
        body.append("\n</g>\n")
    body.append('<rect x="28" y="-40" width="264" height="40" fill="url(#scan)">'
                f'<animate attributeName="y" values="-40;300" begin="{TEXT_AT:.1f}s" dur="3.2s" repeatCount="indefinite"/></rect>\n</g>\n')

    px, gap, x0 = 8, 1, 320

    heat = [EMPTY, P[1], P[2], P[3], P[4]]
    heat_w = [0.38, 0.27, 0.18, 0.11, 0.06]

    def name(text, y0, morph_start):
        """Videodaki efekt: isim alani once bir GitHub katki tablosu (repo takip grafigi) gibi
        soldan saga hafta hafta dolar; sonra tablo soldan saga isme donusur: harf olmayan
        kareler soner, harf kareleri parlayarak isim rengine gecer. Bitis zamanini dondurur."""
        cells, col = [], 0
        for ch in text:
            g = glyph(ch)
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    cells.append((col + c, r, bit == "1"))
            col += len(g[0]) + 1
        # harfler arasindaki bosluk sutunlari da tabloya dahil
        letter = {(c, r) for c, r, on in cells if on}
        total = col - 1
        last = 0
        for c in range(total):
            for r in range(9):
                x, y = x0 + c * (px + gap), y0 + r * (px + gap)
                appear = GRID_START + c / total * GRID_SPAN + rnd.random() * 0.35
                morph = morph_start + c / total * MORPH_SPAN + rnd.random() * 0.2
                last = max(last, morph)
                color = rnd.choices(heat, heat_w)[0]
                body.append(
                    f'<rect x="{x}" y="{y}" width="{px}" height="{px}" rx="1.5" fill="{color}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;1" begin="{appear:.2f}s" dur="0.2s" fill="freeze"/>'
                    f'<animate attributeName="opacity" values="1;0" begin="{morph:.2f}s" dur="0.4s" fill="freeze"/></rect>')
                if (c, r) in letter:
                    body.append(
                        f'<rect x="{x}" y="{y}" width="{px}" height="{px}" rx="1.5" fill="url(#g)" opacity="0">'
                        f'<animate attributeName="opacity" values="0;1" begin="{morph:.2f}s" dur="0.35s" fill="freeze"/></rect>'
                        f'<rect x="{x}" y="{y}" width="{px}" height="{px}" rx="1.5" fill="{P[5]}" opacity="0">'
                        f'<animate attributeName="opacity" values="0;0.9;0" begin="{morph:.2f}s" dur="0.6s" fill="freeze"/></rect>')
            body.append("\n")
        return last + 0.6

    end = name("ŞERİFE NUR", 30, MORPH_START)
    end = max(end, name("YILMAZ", 116, MORPH_START + 0.6))
    t = max(TEXT_AT, end + 0.3)  # isim bittikten sonra alt yazilar
    body += [
        f'<g opacity="0">{fade(t, 0.4)}<rect x="320" y="216" width="10" height="10" fill="{P[3]}"/>'
        f'<text x="340" y="226" fill="{TEXT}" font-size="20" font-weight="700">Bilgisayar Mühendisi Adayı</text></g>\n',
        f'<g opacity="0">{fade(t + 0.3, 0.4)}<text x="340" y="254" fill="{MUTED}" font-size="15">Python · Flutter · Web · Yapay Zekâ</text></g>\n',
        f'<g opacity="0">{fade(t + 0.6, 0.4)}<text x="320" y="290" fill="{P[4]}" font-size="15">~/serifenurr $ <tspan fill="{TEXT}">whoami</tspan></text>'
        f'<rect x="514" y="277" width="9" height="16" fill="{P[5]}">'
        '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect></g>\n',
    ]
    return svg(320, body)


def about():
    step, top = 40, 78
    h = top + step * (len(ABOUT) - 1) + 40
    lx = 48
    body = [title(30, 40, "about", "git log --graph"),
            f'<line x1="{lx}" y1="{top}" x2="{lx}" y2="{top + step*(len(ABOUT)-1)}" stroke="{P[2]}" stroke-width="3"/>\n']
    for i, (sha, head, msg, date) in enumerate(ABOUT):
        y = top + i * step
        body.append(f'<g opacity="0">{fade(0.25 * i, 0.4)}\n')
        if head:
            body.append(f'<circle cx="{lx}" cy="{y}" r="8" fill="{BG}" stroke="{P[5]}" stroke-width="3"/>\n')
        else:
            body.append(sq(lx - 6, y - 6, 12, P[4 if i % 2 else 3], rx=2))
        t = f'<text x="{lx+26}" y="{y+5}" font-size="15"><tspan fill="{MUTED}">{sha}</tspan> '
        if head:
            t += f'<tspan fill="{P[5]}" font-weight="700">(HEAD → main)</tspan> '
        body.append(t + f'<tspan fill="{TEXT}" font-weight="600">{escape(msg)}</tspan></text>\n')
        if date:
            body.append(f'<text x="{W-30}" y="{y+5}" font-size="13" fill="{MUTED}" text-anchor="end">{date}</text>\n')
        body.append("</g>\n")
    return svg(h, body)


def stack():
    per = 7
    cw, tile = 120, 46
    rows = (len(STACK) + per - 1) // per
    h = 70 + rows * 96 + 10
    body = [title(30, 40, "stack", f"ls ~/stack | wc -l   {len(STACK)}")]
    for i, (abbr, name, bg, fg) in enumerate(STACK):
        r, c = divmod(i, per)
        cx = 30 + c * cw + cw / 2 - 10
        y = 66 + r * 96
        d = 0.08 * i
        body.append(f'<g opacity="0">{fade(d, 0.35)}'
                    f'<rect x="{cx - tile/2:.0f}" y="{y}" width="{tile}" height="{tile}" rx="6" fill="{bg}"/>'
                    f'<text x="{cx:.0f}" y="{y + 30}" font-size="17" font-weight="800" fill="{fg}" text-anchor="middle">{abbr}</text>'
                    f'<text x="{cx:.0f}" y="{y + tile + 22}" font-size="12" fill="{TEXT}" text-anchor="middle">{escape(name)}</text></g>\n')
    return svg(h, body)


def stats(user):
    cc = user["contributionsCollection"]
    repos = user["repositories"]["nodes"]
    items = [
        ("commits", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
        ("PRs", cc["totalPullRequestContributions"]),
        ("issues", cc["totalIssueContributions"]),
        ("stars", sum(r["stargazerCount"] for r in repos if not r["isFork"])),
        ("repos", user["repositories"]["totalCount"]),
    ]
    h = 340
    body = [title(30, 40, "stats", "bu yıl"), title(530, 40, "languages")]
    s, maxblocks, base = 14, 11, 290
    top = max(v for _, v in items) or 1
    for i, (label, v) in enumerate(items):
        blocks = 0 if v == 0 else max(1, round((v / top) ** 0.6 * maxblocks))
        x = 40 + i * 92
        for b in range(blocks):
            shade = P[min(5, 1 + b * 5 // maxblocks)]
            body.append(f'<rect x="{x}" y="{base - (b+1)*(s+2)}" width="60" height="{s}" rx="2" fill="{shade}" opacity="0">'
                        f'{fade(0.15 * i + 0.05 * b, 0.2)}</rect>\n')
        if blocks == 0:
            body.append(f'<rect x="{x}" y="{base - s - 2}" width="60" height="{s}" rx="2" fill="{EMPTY}"/>\n')
        body.append(f'<text x="{x+30}" y="{base - max(1, blocks)*(s+2) - 10}" font-size="16" font-weight="800" '
                    f'fill="{TEXT}" text-anchor="middle" opacity="0">{fmt(v)}{fade(0.15*i + 0.05*blocks)}</text>\n')
        body.append(f'<text x="{x+30}" y="{base + 24}" font-size="13" fill="{MUTED}" text-anchor="middle">{label}</text>\n')

    # dil dagilimi: 10x10 kare
    sizes = {}
    for r in repos:
        if r["name"] == LOGIN or (r["isFork"] and r["name"] not in PROJECTS):
            continue
        for e in r["languages"]["edges"]:
            nm = e["node"]["name"]
            if nm not in HIDDEN_LANGS:
                sizes[nm] = sizes.get(nm, 0) + e["size"]
    total = sum(sizes.values()) or 1
    langs = sorted(sizes.items(), key=lambda kv: -kv[1])
    top5 = langs[:5]
    other = total - sum(v for _, v in top5)
    if other > 0:
        top5.append(("Diğer", other))
    cols = [P[5], P[4], P[3], P[2], P[1], "#4a3a66"]
    cells = []
    for idx, (nm, v) in enumerate(top5):
        cells += [idx] * round(v / total * 100)
    cells = (cells + [len(top5) - 1] * 100)[:100]
    gs, gx, gy = 16, 530, 70
    for k, idx in enumerate(cells):
        r, c = divmod(k, 10)
        body.append(sq(gx + c * (gs + 2), gy + r * (gs + 2), gs, cols[idx], 0.6 + 0.012 * k, rx=2))
    lx = gx + 10 * (gs + 2) + 18
    for i, (nm, v) in enumerate(top5):
        y = gy + 14 + i * 30
        body.append(sq(lx, y - 10, 11, cols[i], rx=2))
        body.append(f'<text x="{lx+18}" y="{y}" font-size="13" fill="{TEXT}">{escape(nm)}</text>\n')
        body.append(f'<text x="{W-30}" y="{y}" font-size="12" fill="{MUTED}" text-anchor="end">{v/total*100:.1f}%</text>\n')
    return svg(h, body)


def streak(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]

    cur = 0
    i = len(days) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # bugun henuz katki yoksa seri bozulmus sayilmaz
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)

    nz = sorted(c for c in counts if c > 0)
    q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)] if nz else [1, 2, 3]

    def level(c):
        if c == 0:
            return EMPTY
        return P[2] if c <= q[0] else P[3] if c <= q[1] else P[4] if c <= q[2] else P[5]

    s, gap, gx, gy = 10, 2, 66, 80
    body = [title(30, 40, "streak", "git log --since=\"1 year ago\"")]
    months = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    last_month = None
    for wi, w in enumerate(weeks):
        x = gx + wi * (s + gap)
        first = w["contributionDays"][0]
        m = int(first["date"][5:7])
        if m != last_month and int(first["date"][8:10]) <= 7:
            body.append(f'<text x="{x}" y="{gy - 10}" font-size="11" fill="{MUTED}">{months[m-1]}</text>\n')
            last_month = m
        for d in w["contributionDays"]:
            y = gy + d["weekday"] * (s + gap)
            body.append(sq(x, y, s, level(d["contributionCount"]), 0.1 + wi * 0.025, rx=2))
    for wd, lab in ((1, "Pzt"), (3, "Çar"), (5, "Cum")):
        body.append(f'<text x="30" y="{gy + wd*(s+gap) + 9}" font-size="10" fill="{MUTED}">{lab}</text>\n')
    gw = len(weeks) * (s + gap)
    body.append(f'<rect x="{gx}" y="{gy - 4}" width="{3*(s+gap)}" height="{7*(s+gap)+6}" rx="4" fill="{P[5]}" opacity="0.18">'
                f'<animate attributeName="x" values="{gx};{gx + gw - 3*(s+gap)};{gx}" dur="6s" begin="1.5s" repeatCount="indefinite"/></rect>\n')
    # sag taraf: ozet
    sx = W - 165
    blocks = [(fmt(cal["totalContributions"]), "bu yıl katkı"), (f"{cur} gün", "güncel seri"), (f"{longest} gün", "en uzun seri")]
    for i, (big, small) in enumerate(blocks):
        y = gy + 16 + i * 34
        body.append(f'<g opacity="0">{fade(1.2 + 0.2*i)}<text x="{sx}" y="{y}" font-size="18" font-weight="800" fill="{P[5] if i==0 else TEXT}">{big}</text>'
                    f'<text x="{sx}" y="{y+14}" font-size="11" fill="{MUTED}">{small}</text></g>\n')
    # renk lejanti
    ly = gy + 7 * (s + gap) + 26
    body.append(f'<text x="{gx}" y="{ly + 9}" font-size="11" fill="{MUTED}">az</text>\n')
    for i, col in enumerate([EMPTY, P[2], P[3], P[4], P[5]]):
        body.append(sq(gx + 24 + i * (s + 3), ly, s, col, rx=2))
    body.append(f'<text x="{gx + 24 + 5*(s+3) + 4}" y="{ly + 9}" font-size="11" fill="{MUTED}">çok</text>\n')
    return svg(ly + 34, body)


def project_card(repo, idx):
    w, h = 440, 150
    lang = repo["primaryLanguage"] or {"name": "—", "color": P[3]}
    desc = (repo["description"] or "Açıklama eklenmedi.").strip()
    words, lines, cur = desc.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 52:
            lines.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]
        lines[1] = lines[1][:49] + "…"
    topics = [t["topic"]["name"] for t in repo["repositoryTopics"]["nodes"]][:3]
    others = [e["node"]["name"] for e in repo["languages"]["edges"][1:3] if e["node"]["name"] not in HIDDEN_LANGS]
    tags = topics or others
    d0 = 0.15 * idx
    body = [f'<g opacity="0">{fade(d0, 0.4)}',
            f'<rect x="22" y="26" width="12" height="15" rx="2" fill="none" stroke="{MUTED}" stroke-width="1.6"/>',
            f'<text x="44" y="39" font-size="17" font-weight="800" fill="{P[4]}">{escape(repo["name"])}</text>',
            f'<text x="{44 + len(repo["name"])*10.4 + 10:.0f}" y="38" font-size="11" fill="{MUTED}">Public</text>']
    for i, ln in enumerate(lines):
        body.append(f'<text x="22" y="{70 + i*18}" font-size="12.5" fill="{TEXT}">{escape(ln)}</text>')
    body.append(f'<circle cx="28" cy="{h-26}" r="6" fill="{lang["color"] or P[3]}"/>'
                f'<text x="40" y="{h-22}" font-size="12" font-weight="700" fill="{TEXT}">{escape(lang["name"])}</text>')
    tx = 40 + len(lang["name"]) * 8 + 18
    for t in tags:
        body.append(f'<text x="{tx:.0f}" y="{h-22}" font-size="11" fill="{MUTED}">{escape(t)}</text>')
        tx += len(t) * 7 + 16
    if repo["stargazerCount"]:
        body.append(f'<text x="{w-24}" y="{h-22}" font-size="12" fill="{MUTED}" text-anchor="end">★ {repo["stargazerCount"]}</text>')
    body.append("</g>")
    for k in range(3):  # sag ustte kucuk kareler
        body.append(f'<rect x="{w - 64 + k*14}" y="26" width="10" height="10" rx="2" fill="{P[3+k] if k < 3 else P[5]}">'
                    f'<animate attributeName="opacity" values="1;0.3;1" dur="2.4s" begin="{k*0.4:.1f}s" repeatCount="indefinite"/></rect>')
    return svg(h, [x + "\n" for x in body], w=w)


def section_title(name, cmd):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="50" viewBox="0 0 {W} 50" font-family="{FONT}">\n'
            + title(6, 32, name, cmd) + "</svg>\n")


CONTACTS = [  # (ad, gorunen adres) - README'de baglantilari eklenir
    ("GitHub", "github.com/Serifenurr"),
]


def contact_badge(name, sub):
    w, h = 280, 64
    body = [f'<g opacity="0">{fade(0.2)}',
            f'<rect x="20" y="20" width="24" height="24" rx="5" fill="{P[2]}"/>',
            f'<text x="32" y="37" font-size="13" font-weight="800" fill="{TEXT}" text-anchor="middle">{name[0]}</text>',
            f'<text x="56" y="31" font-size="15" font-weight="800" fill="{TEXT}">{escape(name)}</text>',
            f'<text x="56" y="48" font-size="11" fill="{MUTED}">{escape(sub)}</text>',
            f'<rect x="56" y="53" width="0" height="2" fill="{P[4]}"><animate attributeName="width" from="0" '
            f'to="{len(sub)*6.6:.0f}" begin="0.5s" dur="0.8s" fill="freeze"/></rect></g>']
    return svg(h, [x + "\n" for x in body], w=w)


def footer():
    body = [f'<text x="30" y="40" font-size="16" fill="{P[4]}">$ <tspan fill="{TEXT}" font-weight="700">git push origin main</tspan></text>\n']
    n, bw = 60, 12
    for i in range(n):
        body.append(f'<rect x="{30 + i*(bw+2)}" y="58" width="{bw}" height="14" rx="2" fill="{P[1 + (i*5)//n]}" opacity="0.12">'
                    f'<animate attributeName="opacity" from="0.12" to="1" begin="{0.4 + i*0.04:.2f}s" dur="0.15s" fill="freeze"/></rect>\n')
    done = 0.4 + n * 0.04
    body.append(f'<text x="30" y="100" font-size="14" fill="{MUTED}" opacity="0">Writing objects: 100%, done. '
                f'<tspan fill="{P[5]}">Ziyaretin için teşekkürler ✦</tspan>{fade(done, 0.4)}</text>\n')
    return svg(120, body)


def main():
    user = fetch()
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "projects").mkdir(exist_ok=True)
    out = {
        "header.svg": header(),
        "about.svg": about(),
        "stack.svg": stack(),
        "stats.svg": stats(user),
        "streak.svg": streak(user),
        "projects-title.svg": section_title("projects", "gh repo list --pinned"),
        "contact-title.svg": section_title("contact", "cat ~/.links"),
        "footer.svg": footer(),
    }
    for name, sub in CONTACTS:
        out[f"contact-{name.lower()}.svg"] = contact_badge(name, sub)
    by_name = {r["name"]: r for r in user["repositories"]["nodes"]}
    for i, name in enumerate(PROJECTS):
        if name in by_name:
            out[f"projects/{name}.svg"] = project_card(by_name[name], i)
    for fn, content in out.items():
        (ASSETS / fn).write_text(content, encoding="utf-8")
    print("yazıldı:", ", ".join(out), "|", dt.date.today().isoformat())


if __name__ == "__main__":
    main()
