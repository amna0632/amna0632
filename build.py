"""Profile README ke SVG cards banata hai. Sirf CONFIG badlein."""
import os, json, base64, urllib.request
from html import escape
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

# ===== CONFIG =====
NAME = "AMNA"
TAGLINE = "Full-stack MERN developer | Founder, AlphaGenz Digital"
EDUCATION = "Final-year student, AI department"
CITY = "Karachi, Pakistan"
ABOUT = [("running my web agency, AlphaGenz Digital", "now"),
         ("exploring AI / LLM integration", "learning"),
         ("final-year student in the AI department", "study"),
         ("init: MERN stack developer, Karachi", "start")]
STACK = [("JavaScript","javascript"), ("React","react"), ("Node.js","nodejs"), ("Express","express"), ("MongoDB","mongodb"), ("MySQL","mysql"), ("Python","python"),
         ("Tailwind","tailwindcss"), ("Vite","vitejs"), ("HTML5","html5"), ("CSS3","css3"), ("Git","git"), ("REST API",None)]
SOCIAL = [("Instagram","instagram"), ("GitHub","github"), ("LinkedIn","linkedin")]
ACCENT = "#ff2b2b"
# ==================

THEMES = {"dark": ("#050505", "#f5f5f5", "#1a0d0d"), "light": ("#ffffff", "#1f2328", "#ebedf0")}
W = 840

def fetch():
    token = os.getenv("GH_TOKEN"); user = os.getenv("GITHUB_REPOSITORY_OWNER")
    if not (token and user): return None
    q = """query($u:String!){user(login:$u){
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){totalCount nodes{stargazerCount primaryLanguage{name}}}
      pinnedItems(first:4,types:REPOSITORY){nodes{... on Repository{name description primaryLanguage{name}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(), {"Authorization": f"bearer {token}"})
    res = json.load(urllib.request.urlopen(req))
    if res.get("errors"): raise SystemExit(res["errors"])
    return res["data"]["user"]

def text(x, y, s, fill, size=14, bold=False):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>'

def sq(x, y, s, fill, i=None, op=1):
    a = "" if i is None else f' class="p d{(i*7)%8}" style="animation-delay:{(x*3+i*13)%1200/1000:.2f}s"'
    return f'<g opacity="{op}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="1" fill="{fill}"{a}/></g>'

DIRS = [(-90,-40),(70,-60),(120,20),(-60,55),(30,80),(-130,10),(90,60),(-20,-90)]
ANIM = ".p{animation:9s cubic-bezier(.2,.8,.2,1) infinite both}" + "".join(
    f".d{i}{{animation-name:k{i}}}@keyframes k{i}{{0%{{opacity:0;transform:translate({x}px,{y}px)}}22%,90%{{opacity:1;transform:none}}100%{{opacity:0;transform:translate({x}px,{y}px)}}}}"
    for i, (x, y) in enumerate(DIRS))

def card(name, theme, h, body):
    bg = THEMES[theme][0]
    css = "text{font-family:ui-monospace,Consolas,monospace}" + ANIM
    with open(f"assets/{name}-{theme}.svg", "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}"><style>{css}</style><rect width="{W}" height="{h}" rx="10" fill="{bg}"/>{body}</svg>')

def title(label, cmd, fg):
    return sq(24, 20, 12, ACCENT) + text(46, 31, label, fg, 16, True) + text(60 + len(label)*10, 31, cmd, "#8b949e", 13)

def hero(theme):
    _, fg, _ = THEMES[theme]
    try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 13)
    except OSError: font = ImageFont.load_default()
    d0 = Image.new("1", (200, 30)); ImageDraw.Draw(d0).text((0, 0), NAME, 1, font=font)
    mask = d0.crop(d0.getbbox())
    left = 310; cell = min(14, (W - left - 24) // mask.width)
    b, i = "", 0
    for y in range(mask.height):
        for x in range(mask.width):
            if mask.getpixel((x, y)):
                b += sq(left + x*cell, 80 + y*cell, cell-2, ACCENT, i); i += 1
    # profile picture jaisa: asli rang, gol background aur laal glow
    n, c, x0, y0 = 80, 3.45, 14, 22
    full = Image.open("photo.png").convert("RGBA")
    side = max(full.size)
    sq_im = Image.new("RGBA", (side, side))
    sq_im.paste(full, ((side-full.width)//2, side-full.height))
    im = sq_im.resize((n, n), Image.LANCZOS)
    groups = [""]*8
    for y in range(n):
        for x in range(n):
            dist = ((x-(n-1)/2)**2 + (y-(n-1)/2)**2) ** .5
            if dist > n/2: continue
            r, gr, bl, al = im.getpixel((x, y))
            back = (44, 62, 74) if y < n*.6 else (30, 42, 52)
            t = al/255
            col = [round(v*t + k*(1-t)) for v, k in zip((r, gr, bl), back)]
            near = any(im.getpixel((min(n-1, max(0, x+dx)), min(n-1, max(0, y+dy))))[3] > 127 for dx in (-2, 0, 2) for dy in (-2, 0, 2))
            if al < 128 and near and y < n*.65: col = [170, 40, 45]
            if dist > n/2-1.2: col = [200, 205, 212]
            groups[(x*7+y*3) % 8] += f'<rect x="{x0+x*c:.1f}" y="{y0+y*c:.1f}" width="3.15" height="3.15" fill="#{col[0]:02x}{col[1]:02x}{col[2]:02x}"/>'
    b += "".join(f'<g class="p d{k}">{v}</g>' for k, v in enumerate(groups))
    b += text(left, 235, TAGLINE, fg, 13, True) + text(left, 258, EDUCATION, fg, 13) + sq(left, 272, 9, ACCENT) + text(left+16, 281, CITY, "#8b949e", 13)
    card("hero", theme, 320, b)

def about(theme):
    _, fg, _ = THEMES[theme]
    b = title("about", "git log --graph", fg) + f'<path d="M30 60V{60+32*(len(ABOUT)-1)}" stroke="{ACCENT}" stroke-width="2"/>'
    for i, (line, when) in enumerate(ABOUT):
        y = 65 + i*32
        b += sq(24, y-10, 12, ACCENT, i*9)
        b += text(48, y, ["a7f3c21","5be9d04","c14a8e7","1f0b6aa"][i % 4], "#8b949e", 13)
        if i == 0: b += text(112, y, "(HEAD -> main)", ACCENT, 13, True)
        b += text(230 if i == 0 else 112, y, line, fg, 13) + text(740, y, when, "#8b949e", 12)
    card("about", theme, 70+32*len(ABOUT), b)

def stack(theme):
    _, fg, _ = THEMES[theme]
    b = title("stack", f"ls ~/stack | wc -l  {len(STACK)}", fg)
    step = (W-48)/7
    for i, (label, icon) in enumerate(STACK):
        cx = 24 + step*(i%7) + step/2; dy = (i//7)*92
        inner = ""
        if icon:
            svg = open(f"icons/{icon}.svg").read()
            if icon == "express" and theme == "dark": svg = svg.replace("<svg ", '<svg fill="#fff" ', 1)
            uri = base64.b64encode(svg.encode()).decode()
            inner = f'<image x="{cx-24:.0f}" y="{55+dy}" width="48" height="48" href="data:image/svg+xml;base64,{uri}"/>'
        else:
            inner = f'<text x="{cx:.0f}" y="{90+dy}" fill="{ACCENT}" font-size="30" text-anchor="middle">{{ }}</text>'
        b += f'<g class="p d{i%8}" style="animation-delay:{i*.12:.2f}s">{inner}</g>'
        b += f'<text x="{cx:.0f}" y="{128+dy}" fill="{fg}" font-size="12" text-anchor="middle">{label}</text>'
    card("stack", theme, 240, b)

def stats(theme, d):
    _, fg, empty = THEMES[theme]
    b = title("stats", "gh api /me", fg)
    c = d["contributionsCollection"] if d else None
    repos = d["repositories"] if d else None
    vals = [("commits", c and c["totalCommitContributions"]), ("PRs", c and c["totalPullRequestContributions"]),
            ("issues", c and c["totalIssueContributions"]), ("stars", repos and sum(r["stargazerCount"] for r in repos["nodes"])),
            ("repos", repos and repos["totalCount"])]
    top = max([v or 0 for _, v in vals] + [1])
    for i, (label, v) in enumerate(vals):
        x = 24 + i*92
        n = max(1, round(10*(v or 0)/top))
        for row in range(n):
            for col in range(4):
                b += sq(x+col*13, 196-row*13, 11, ACCENT, row*4+col+i*5, round(1-row*.04, 2))
        b += text(x, 196-n*13+4, "--" if v is None else v, fg, 16, True) + text(x, 225, label, "#8b949e", 13)
    langs = {}
    for r in (repos["nodes"] if repos else []):
        if r["primaryLanguage"]:
            k = r["primaryLanguage"]["name"]; langs[k] = langs.get(k, 0) + 1
    best = sorted(langs.items(), key=lambda p: -p[1])[:4]
    total_l = sum(v for _, v in best) or 1
    shades = [1, .7, .45, .25]
    cells = [shades[i] for i, (_, v) in enumerate(best) for _ in range(round(100*v/total_l))][:100]
    for i in range(100):
        has = i < len(cells)
        b += sq(500+(i%10)*14, 80+(i//10)*14, 12, ACCENT if has else empty, i, cells[i] if has else 1)
    b += text(500, 68, "languages", fg, 13, True)
    for i, (k, v) in enumerate(best):
        b += sq(660, 86+i*24, 10, ACCENT, None, shades[i]) + text(678, 96+i*24, f"{k[:11]} {round(100*v/total_l)}%", fg, 12)
    weeks = c["contributionCalendar"]["weeks"] if c else [{"contributionDays": [{"contributionCount": 0}]*7}]*53
    total = c["contributionCalendar"]["totalContributions"] if c else "--"
    days = [d_["contributionCount"] for w in weeks for d_ in w["contributionDays"]]
    run = longest = 0
    for n in days:
        run = run+1 if n else 0; longest = max(longest, run)
    cur = 0
    for n in reversed(days if days[-1] else days[:-1]):
        if not n: break
        cur += 1
    b += title_at(262, "streak", f"{total} contributions | current {cur} days | longest {longest} days", fg)
    for row, lab in ((1,"Mon"),(3,"Wed"),(5,"Fri")):
        b += text(24, 310+row*14.5, lab, "#8b949e", 10)
    last_m, last_x = None, -3
    for x, w in enumerate(weeks[-53:]):
        date = w["contributionDays"][0].get("date")
        if date and date[5:7] != last_m:
            last_m = date[5:7]
            if x - last_x >= 3 and x < 51:
                b += text(52+x*14.5, 291, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(last_m)-1], "#8b949e", 10); last_x = x
        for y, day in enumerate(w["contributionDays"]):
            n = day["contributionCount"]
            b += sq(52+x*14.5, 300+y*14.5, 12, ACCENT if n else empty, x+y, min(1, .35+n*.13) if n else 1)
    card("stats", theme, 415, b)

def title_at(y, label, cmd, fg):
    return f'<g transform="translate(0,{y-20})">' + title(label, cmd, fg) + "</g>"

def social(theme):
    _, fg, box = THEMES[theme]
    for label, icon in SOCIAL:
        svg = open(f"icons/{icon}.svg").read().replace("<svg ", f'<svg fill="{ACCENT}" ', 1)
        if icon == "linkedin": svg = svg.replace("<path ", f'<path style="fill:{ACCENT}" ')
        uri = base64.b64encode(svg.encode()).decode()
        with open(f"assets/{icon}-{theme}.svg", "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="56" viewBox="0 0 200 56"><rect width="200" height="56" rx="10" fill="{box}"/><image x="34" y="16" width="24" height="24" href="data:image/svg+xml;base64,{uri}"/><text x="70" y="33" fill="{fg}" font-size="15" font-weight="700" font-family="monospace">{label}</text></svg>')

def push(theme):
    _, fg, _ = THEMES[theme]
    b = title("git push origin main", "", fg) + text(24, 60, "Writing objects: 100%, done. Let's build something.", fg, 13)
    for i in range(61):
        b += f'<rect x="{24+i*13}" y="75" width="10" height="14" fill="{ACCENT}"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{i/90:.3f};{i/90+.01:.3f};.95;1" dur="6s" repeatCount="indefinite"/></rect>'
    card("push", theme, 108, b)

def projects(theme, d):
    _, fg, box = THEMES[theme]
    items = d["pinnedItems"]["nodes"] if d else []
    b = title("projects", "gh repo list --pinned", fg)
    if not items: b += text(24, 70, "Apne GitHub profile par repos pin karein.", "#8b949e")
    for i, r in enumerate(items):
        x, y = 24 + (i % 2)*402, 50 + (i//2)*100
        desc = r["description"] or ""
        desc = desc[:44] + "..." if len(desc) > 44 else desc
        lang = (r["primaryLanguage"] or {}).get("name", "")
        b += f'<rect x="{x}" y="{y}" width="390" height="88" rx="6" fill="{box}"/>' + text(x+14, y+26, r["name"][:40], ACCENT, 15, True) + text(x+14, y+50, desc, fg, 12) + text(x+14, y+74, lang, "#8b949e", 12)
    card("projects", theme, 60 + 100*max(1, (len(items)+1)//2), b)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    data = fetch()
    for t in THEMES:
        hero(t); about(t); stack(t); stats(t, data); projects(t, data); social(t); push(t)
