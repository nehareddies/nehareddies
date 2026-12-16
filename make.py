"""Builds the whole enchanted profile. Edit ONLY the settings block.
GitHub runs this daily (see .github/workflows/magic.yml). Local test: python3 make.py"""
import datetime, json, os, random, urllib.request
from urllib.parse import quote
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw, ImageFont, ImageOps

# ================= SETTINGS =================
NAME    = "Nehaaa"
TAGLINE = "Curious developer · Weaver of little web spells · Open source dreamer"
ABOUT   = ["Hello, traveller! I am a developer who loves turning ideas into things people can use.",
           "By day I tame bugs. By night I brew side projects under a very patient moon.",
           "✨ Fun fact: I believe every bug is just a shy little creature waiting to be understood."]
STORY   = [("Chapter V", "now: conjuring my latest project"),
           ("Chapter IV", "learned a brand new kind of magic"),
           ("Chapter III", "shipped my first real app"),
           ("Chapter II", "tamed my first bug dragon"),
           ("Chapter I", "once upon a time: Hello, World")]
SKILLS  = ["JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Python", "C", "Bootstrap", "HTML5", "CSS", "Git", "GitHub"]
SOCIALS = {"LinkedIn": "", "Instagram": "", "Email": "", "Portfolio": ""}   # full links; Email = address
PROJECTS = []  # e.g. [("repo-name", "One line about it")]
PHOTO   = "photo.jpg"  # optional: upload a photo with this name
# ============================================

USER = os.getenv("GITHUB_REPOSITORY_OWNER", "your-username")
NAME = NAME or USER
FONT = "Georgia, 'Palatino Linotype', serif"
W = 900
random.seed(7)
R = random.randint
COL = ["#ffd86b", "#7cc8ff", "#7ff0e0", "#e6d9ff", "#a6f28f", "#ff9fd6"]

def svg(h, body, flies=10):
    stars = "".join(f'<circle class="t" cx="{R(8,W-8)}" cy="{R(8,h-8)}" r="{random.uniform(.5,1.6):.1f}" fill="#fff" style="animation-delay:-{R(0,40)/10}s"/>' for _ in range(h//3))
    fl = "".join(f'<circle class="f" cx="{R(30,W-30)}" cy="{R(20,h-20)}" r="2.6" fill="#ffe9a3" filter="url(#glow)" style="animation-delay:-{R(0,90)/10}s"/>' for _ in range(flies))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" font-family="{FONT}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d0b2b"/><stop offset=".6" stop-color="#2a1657"/><stop offset="1" stop-color="#5a2a74"/></linearGradient>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<style>.t{{animation:t 4s ease-in-out infinite}}.f{{animation:f 9s ease-in-out infinite}}
@keyframes t{{50%{{opacity:.15}}}}@keyframes f{{33%{{transform:translate(16px,-20px)}}66%{{transform:translate(-14px,-8px);opacity:.3}}}}</style>
<rect width="{W}" height="{h}" rx="18" fill="url(#sky)"/>{stars}{body}{fl}</svg>'''

def text(x, y, s, size=17, fill="#f1eaff", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'

def star(x, y, r, d=0):
    return f'<path class="t" style="animation-delay:-{d}s" filter="url(#glow)" fill="#ffe9a3" d="M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z"/>'

def dust(mask, x0, y0, step):
    return "".join(f'<circle cx="{x0+x*step:.1f}" cy="{y0+y*step:.1f}" r="{step*.55:.1f}" fill="{random.choice(["#ffe9a3","#fff6d5","#ffc6ec"])}"/>'
                   for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y)) > 90)

def name_art(s, cy, maxw=620):
    font = ImageFont.truetype("DejaVuSerif-Bold.ttf", 24)
    l, t, r, b = font.getbbox(s)
    m = Image.new("L", (r-l, b-t))
    ImageDraw.Draw(m).text((-l, -t), s, font=font, fill=255)
    step = min(maxw/m.width, 4.4)
    return f'<g filter="url(#glow)">{dust(m, (W-m.width*step)/2, cy-m.height*step/2, step)}</g>'

def forest(base, layers=(("#23124a", 16, 52), ("#0d0826", 0, 36))):
    out = ""
    for color, lift, tall in layers:
        x = -10
        while x < W+10:
            hh, ww, y = R(tall//2, tall), R(16, 30), base-lift
            out += f'<path fill="{color}" d="M{x} {base}V{y}L{x+ww/2} {y-hh}L{x+ww} {y}V{base}Z"/>'
            x += ww-7
    return out

def cottage(x, y, s, cap):
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-22" y="-34" width="44" height="36" rx="12" fill="#e9d8ff"/>'
            f'<path d="M-48 -28Q-40 -86 0 -88Q40 -86 48 -28Q0 -44 -48 -28Z" fill="{cap}"/>'
            '<circle cx="-20" cy="-56" r="6" fill="#fff" opacity=".7"/><circle cx="12" cy="-70" r="8" fill="#fff" opacity=".7"/><circle cx="27" cy="-48" r="4" fill="#fff" opacity=".7"/>'
            '<path d="M-7 2V-14Q0 -24 7 -14V2Z" fill="#ffd86b" filter="url(#glow)"/><circle class="t" cx="-13" cy="-20" r="4" fill="#ffd86b" filter="url(#glow)"/><circle cx="14" cy="-20" r="4" fill="#ffd86b" filter="url(#glow)"/></g>')

def lantern_tree():
    o = '<path d="M905 420Q830 330 845 230Q850 180 800 140L815 135Q875 165 880 230Q885 180 905 160Z" fill="#160c33"/>'
    for x, y, r in [(850,120,62),(800,150,45),(890,180,60),(880,90,50)]:
        o += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1c1040"/>'
    for i, (x, y) in enumerate([(775,185),(808,210),(842,170),(868,235),(890,205),(822,125)]):
        o += f'<g class="s" style="animation-delay:-{i}s"><path d="M{x} {y-28}V{y}" stroke="#8d78c9"/><rect x="{x-6}" y="{y}" width="12" height="17" rx="5" fill="{COL[i%6]}" filter="url(#glow)"/></g>'
    return o

def fairy(path, dur, wing="#bfe9ff"):
    trail = "".join(f'<circle class="t" cx="{-12-i*11}" cy="{R(-3,9)}" r="{2.6-i*.3:.1f}" fill="#fff1c1" style="animation-delay:-{i*.4}s"/>' for i in range(7))
    w = "".join(f'<ellipse cx="{x}" cy="-6" rx="10" ry="5" fill="{wing}" fill-opacity=".8" transform="rotate({a} {x} -6)"/>' for x, a in [(-6,35),(7,-35)])
    return f'<g filter="url(#glow)">{trail}{w}<circle r="4.5" fill="#fff6d5"/><animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></g>'

def hero():
    css = '<style>.s{animation:sw 6s ease-in-out infinite}@keyframes sw{50%{transform:translateX(3px)}}.a{animation:t 8s ease-in-out infinite}</style>'
    moon = '<circle cx="130" cy="120" r="78" fill="#fff1c1" opacity=".12" filter="url(#glow)"/><circle cx="130" cy="120" r="54" fill="#fff1c1" filter="url(#glow)"/><circle cx="112" cy="104" r="11" fill="#f0dca6"/><circle cx="150" cy="138" r="7" fill="#f0dca6"/>'
    if os.path.exists(PHOTO):
        im = ImageOps.fit(ImageOps.exif_transpose(Image.open(PHOTO)).convert("L"), (44, 44))
        m = Image.new("L", im.size); ImageDraw.Draw(m).ellipse((0, 0, 43, 43), fill=255)
        moon = dust(Image.composite(ImageOps.autocontrast(im), Image.new("L", im.size), m), 64, 54, 3)
    aurora = "".join(f'<path class="a" d="M0 {y}C220 {y-90} 420 {y+70} 640 {y-30}S840 {y-20} 900 {y-50}" stroke="{c}" stroke-width="34" opacity=".13" fill="none" filter="url(#glow)" style="animation-delay:-{d}s"/>' for y, c, d in [(190,"#7ff0e0",0),(235,"#ff9fd6",3)])
    hills = '<path d="M0 345Q120 250 260 320Q390 230 520 315Q660 240 900 330V440H0Z" fill="#2d1a5c"/><path d="M0 370Q200 320 420 365T900 355V440H0Z" fill="#1a0f3d"/>'
    water = '<rect y="405" width="900" height="55" fill="#161a4d"/>' + "".join(f'<path class="t" d="M{R(10,850)} {R(415,452)}h{R(12,44)}" stroke="{random.choice(COL)}" stroke-width="2" opacity=".7" style="animation-delay:-{R(0,40)/10}s"/>' for _ in range(34))
    scene = (css + aurora + moon + hills + forest(392) + water
             + '<path d="M0 408Q140 385 330 408Z M560 408Q720 378 900 400V408Z" fill="#100a2b"/>'
             + cottage(150, 402, .9, "#ff6fae") + cottage(232, 405, .6, "#9d7bff") + cottage(668, 400, .75, "#4fd6c8")
             + lantern_tree() + name_art(NAME, 228)
             + text(450, 305, "✦ welcome to my enchanted corner ✦", 18, "#ffc6ec", 'text-anchor="middle" font-style="italic"')
             + fairy("M-60 90C150 0 300 180 480 70S760 20 980 120", 15)
             + fairy("M960 330C760 250 620 380 430 320S150 240 -70 310", 19, "#ffc6ec"))
    return svg(460, scene, 22)

def header(title):
    w = 26 + len(title)*13
    return svg(64, star(34, 32, 13) + text(58, 41, title, 26, "#ffc6ec", 'font-style="italic"')
               + f'<path d="M{70+w} 33H860" stroke="#c9a7ff" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>' + star(868, 33, 9, 2), 4)

def story():
    o = f'<path d="M62 42V{42+48*(len(STORY)-1)}" stroke="#c9a7ff" stroke-width="2" stroke-dasharray="2 7"/>'
    for i, (c, t) in enumerate(STORY):
        y = 42+48*i
        o += star(62, y, 13, i*.7) + text(94, y+6, c, 17, "#ffe9a3") + text(220, y+6, t)
    return svg(42+48*len(STORY), o)

def api(url, body=None):
    head = {"User-Agent": USER}
    if os.getenv("GH_TOKEN"): head["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    req = urllib.request.Request("https://api.github.com" + url, data=json.dumps(body).encode() if body else None, headers=head)
    return json.load(urllib.request.urlopen(req, timeout=30))

def fetch():
    """Public data only. Returns None outside GitHub, so placeholders are shown."""
    if not os.getenv("GH_TOKEN"): return None
    u = api(f"/users/{USER}")
    repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
    langs = {}
    for r in repos:
        for k, v in api(f"/repos/{r['full_name']}/languages").items():
            langs[k] = langs.get(k, 0)+v
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}"
    c = api("/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    return {"Stars": sum(r["stargazers_count"] for r in repos), "Spells cast (past year)": c,
            "Repositories": u["public_repos"], "Followers": u["followers"], "langs": langs}

def stats(d):
    keys = ["Spells cast (past year)", "Stars", "Repositories", "Followers"]
    o = text(40, 46, "my stardust", 21, "#ffe9a3")
    for i, k in enumerate(keys):
        o += star(50, 84+40*i, 8, i) + text(70, 90+40*i, k) + text(400, 90+40*i, d[k] if d else "…", 19, "#ffe9a3", 'text-anchor="end"')
    o += text(470, 46, "languages of magic", 21, "#7ff0e0")
    total = sum(d["langs"].values()) if d else 0
    top = sorted(d["langs"].items(), key=lambda x: -x[1])[:5] if total else []
    for i, (k, v) in enumerate(top):
        y, p = 78+38*i, v/total
        o += text(470, y+6, k, 15) + f'<rect x="590" y="{y-6}" width="210" height="12" rx="6" fill="#fff" opacity=".12"/><rect x="590" y="{y-6}" width="{max(12,210*p):.0f}" height="12" rx="6" fill="{COL[i]}" filter="url(#glow)"/>' + text(850, y+6, f"{p:.0%}", 14, extra='text-anchor="end"')
    if not top: o += text(470, 100, "appears after the first magic run", 15)
    return svg(270, o, 6)

def relics(d):
    items = [("Spell Caster", "Spells cast (past year)", [1,50,300,1000]), ("Star Catcher", "Stars", [1,10,50,200]),
             ("World Builder", "Repositories", [1,10,30,75]), ("Fellowship", "Followers", [1,10,50,200])]
    o = ""
    for i, (title, k, steps) in enumerate(items):
        x, v = 130+213*i, d[k] if d else 0
        rank = sum(v >= s for s in steps)
        label = ["Sleeping", "Seedling", "Apprentice", "Enchanter", "Archmage"][rank]
        o += (f'<circle cx="{x}" cy="80" r="50" fill="{COL[i]}" fill-opacity=".16" stroke="{COL[i]}" stroke-width="2" filter="url(#glow)"/>'
              f'<path d="M{x} 46L{x+22} 74L{x} 116L{x-22} 74Z" fill="{COL[i]}" filter="url(#glow)"/><path d="M{x-22} 74H{x+22}M{x} 46V116" stroke="#fff" opacity=".5"/>'
              + star(x+38, 44, 11, i) + text(x, 160, title, 19, "#ffe9a3", 'text-anchor="middle"') + text(x, 184, label, 14, extra='text-anchor="middle"'))
    return svg(205, o, 6)

def wisdom():
    lines = ["Every bug is a riddle waiting for its hero.", "Small commits, like stars, make whole constellations.",
             "Be patient with yourself. Even moonlight takes a moment to arrive.", "A good name for a variable is a tiny kindness to the future.",
             "Courage is pressing deploy. Wisdom is knowing how to roll back.", "Ask for help. No quest was finished alone.", "Rest is part of the spell."]
    q = lines[datetime.date.today().toordinal() % len(lines)]
    return svg(130, text(450, 62, f"“{q}”", 22, extra='text-anchor="middle" font-style="italic"') + text(450, 100, "today's whisper from the forest", 14, "#ffc6ec", 'text-anchor="middle"'))

def footer():
    o = '<circle cx="780" cy="55" r="26" fill="#fff1c1" filter="url(#glow)"/>' + forest(230)
    for x, s, c in [(90,.5,"#4fd6c8"),(170,.75,"#ff6fae"),(330,.55,"#ffb05c"),(460,.9,"#9d7bff"),(590,.6,"#ff6fae"),(730,.8,"#4fd6c8"),(820,.5,"#ffb05c")]:
        o += cottage(x, 225, s, c)
    o += text(450, 60, "thank you for wandering through", 26, "#ffc6ec", 'text-anchor="middle" font-style="italic"') + text(450, 92, "may your builds be green and your nights be starry", 16, extra='text-anchor="middle"')
    return svg(230, o + fairy("M-60 140C200 90 500 190 980 110", 17), 18)

def badge(label, color, logo, link=""):
    img = f'<img src="https://img.shields.io/badge/{quote(label.replace("-", "--"))}-{color}?style=for-the-badge&logo={logo}&logoColor=white" alt="{label}">'
    return f'<a href="{link}">{img}</a>' if link else img

def build():
    os.makedirs("assets", exist_ok=True)
    try:
        d = fetch()
    except Exception as e:  # never break the page if GitHub is having a bad day
        print("stats unavailable:", e); d = None
    page = []
    def add(name, content, alt):
        open(f"assets/{name}.svg", "w").write(content)
        page.append(f'<p align="center"><img src="assets/{name}.svg" width="100%" alt="{escape(alt)}"></p>')
    def head(name, title): add("h-"+name, header(title), title)
    mid = lambda s: page.append(f'<p align="center">\n{s}\n</p>')
    add("hero", hero(), f"{NAME}'s enchanted profile")
    mid(f"<b>{escape(TAGLINE)}</b>")
    head("about", "once upon a time"); mid("<br>\n".join(map(escape, ABOUT)))
    links = [(k, v) for k, v in SOCIALS.items() if v]
    if links:
        head("social", "send an owl")
        style = {"LinkedIn": ("6a4bd1","maildotru"), "Instagram": ("c2479b","instagram"), "Email": ("b5548f","gmail"), "Portfolio": ("3f8f9e","firefox")}
        mid("\n".join(badge(k, *style.get(k, ("6a4bd1","github")), link=("mailto:" if k == "Email" else "")+v) for k, v in links))
    head("story", "the story so far"); add("story", story(), "; ".join(t for _, t in STORY))
    head("skills", "my spellbook")
    logos = {"Next.js": "nextdotjs", "Node.js": "nodedotjs"}
    purple = ["5b3fa8", "8a4bb8", "b5548f", "3f6fb5", "2f8f8a"]
    mid("\n".join(badge(s, purple[i % 5], logos.get(s, s.lower())) for i, s in enumerate(SKILLS)))
    head("stats", "stardust collected"); add("stats", stats(d), "GitHub statistics")
    head("relics", "enchanted relics"); add("relics", relics(d), "Achievements")
    if PROJECTS:
        head("projects", "potions I have brewed")
        mid("<br>\n".join(f'✨ <a href="https://github.com/{USER}/{n}"><b>{escape(n)}</b></a>: {escape(t)}' for n, t in PROJECTS))
    head("wisdom", "forest wisdom"); add("wisdom", wisdom(), "Quote of the day")
    head("visitors", "travellers who passed by")
    mid(f'<img src="https://komarev.com/ghpvc/?username={USER}&label=travellers&color=8a4bb8&style=for-the-badge" alt="Profile views">')
    add("footer", footer(), "Thank you for visiting")
    open("README.md", "w").write("\n\n".join(page)+"\n")

build()
