#!/usr/bin/env python3
"""Builds index.html (English), mk/index.html (Macedonian), src/cv.html, sitemap and redirects.

    python3 src/build.py

Edit text in T and styles in src/style.css, then run it again. No dependencies.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dimitrijat.github.io/personal-website/"
EMAIL = "dimitrijatimeskidimitrija@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/dimitrija-timeski/"
GITHUB = "https://github.com/DimitrijaT"
INSTAGRAM = "https://www.instagram.com/dimitrijatimeski/"
APPSTORE = "https://www.amazon.com/Dimitrija-MKLearner/dp/B0CX4DWKSR"

# Photos near the end: files in assets/travel as NAME-640.webp and NAME-1280.webp (3:4),
# then caption and alt text in English and in Macedonian
PHOTOS = [
    ("budapest-chain-bridge", ("Budapest, 2025", "Dimitrija on the Chain Bridge in Budapest at dusk, with the lamps lit"), ("Будимпешта, 2025", "Димитрија на Синџирскиот мост во Будимпешта на самрак, со запалени светилки")),
    ("dubrovnik", ("Dubrovnik, 2025", "Dimitrija on the city walls above the red roofs of Dubrovnik"), ("Дубровник, 2025", "Димитрија на ѕидините над црвените покриви на Дубровник")),
    ("hallstatt-village", ("Hallstatt, 2025", "Dimitrija in front of the wooden houses and mountains of Hallstatt"), ("Халштат, 2025", "Димитрија пред дрвените куќи и планините во Халштат")),
    ("ohrid-bay", ("Lake Ohrid, 2025", "Dimitrija above a turquoise bay on Lake Ohrid"), ("Охридско Езеро, 2025", "Димитрија над тиркизен залив на Охридското Езеро")),
    ("vienna", ("Vienna, 2025", "Dimitrija in a flat cap at night, with the Austrian parliament blurred behind"), ("Виена, 2025", "Димитрија со капа ноќе, со заматениот австриски парламент зад него")),
    ("matka", ("Matka, 2026", "Dimitrija with his arms crossed by the river at Matka, below green mountains"), ("Матка, 2026", "Димитрија со прекрстени раце крај реката на Матка, под зелени планини")),
    ("skopje", ("Skopje, 2026", "Dimitrija on Mount Vodno with Skopje below"), ("Скопје, 2026", "Димитрија на Водно, со Скопје под него")),
    ("prague-old-town", ("Prague, 2025", "Dimitrija with a black umbrella in front of Týn Church in Prague"), ("Прага, 2025", "Димитрија со црн чадор пред Тинската црква во Прага")),
    ("bratislava-cathedral", ("Bratislava, 2026", "Dimitrija in front of the green and gold spire of St. Martin’s Cathedral in Bratislava"), ("Братислава, 2026", "Димитрија пред зелено-златната камбанарија на катедралата Свети Мартин во Братислава")),
    ("snowy-forest", ("Near Skopje, 2026", "Dimitrija smiling in a checked jacket and scarf in a snowy forest"), ("Крај Скопје, 2026", "Димитрија насмеан, со карирана јакна и шал, во снежна шума")),
    ("bratislava-bridge", ("Bratislava, 2026", "Dimitrija above Bratislava, with the tower of the UFO bridge behind"), ("Братислава, 2026", "Димитрија над Братислава, со кулата на мостот НЛО зад него")),
]
# These two fill four places in the grid. The grid stays full with 11 photos and the Instagram tile.
LARGE = {"budapest-chain-bridge", "matka"}

T = {
"en": dict(
    name=("Dimitrija", "Timeski"),
    title="Dimitrija Timeski, full-stack developer",
    desc="Full-stack developer in Skopje working in Flutter, React, Java Spring Boot, Oracle and PostgreSQL. Pharmacy app, web shop and a self-checkout in production.",
    nav=[("#work", "Work"), ("#background", "Background"), ("#contact", "Contact")], other="Македонски", skip="Skip to content",
    lead="Full-stack developer in Skopje. I build mobile and web products end to end, from the database to the screen.",
    email="Email me", cv="Download CV", portrait="Portrait of Dimitrija Timeski, smiling and looking up",
    ai=("AI helps me get things done faster.", "I use ChatGPT, Claude and Gemini in my day-to-day work."),
    thesis=("Degree thesis", "MKLearner", "A mobile app that teaches Macedonian, with quizzes generated through the OpenAI API. Flutter, Firebase, Python. Defended December 2024.", "On the Amazon Appstore"),
    learn=("Courses and certificates", [("Generative AI", "EESTech Challenge certificate"), ("Deep learning", "Course in TensorFlow and PyTorch"), ("Big data in Python", "HPC.mk certificate, 2023"), ("Hadoop, Spark and Flink", "Courses in Map/Reduce and stream processing")]),
    wh="In production",
    z=("Zegin: the pharmacy app, web shop and admin dashboard", ["I develop and maintain Zegin’s mobile app and e-commerce platform. I also design and build internal applications, including a mobile admin dashboard.", "In November 2026 we presented the app at the E-commerce Conference in Skopje, where I showed it to visitors and collected their feedback."], "February 2026 to present", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL", "The Zegin pharmacy app open on a phone at the company’s conference stand", "Zegin’s stand banner promoting the mobile app"),
    k=("Kiimo: a self-checkout that went live", ["At Kiimo, Zegin’s outsourcing partner, I implemented a self-checkout application that was put into production.", "I also maintained and extended Zegin’s enterprise software: backend logic, Oracle SQL optimisation, and front ends in React and Angular. Feedback came to me directly from the client."], "July 2024 to December 2025", "React, Angular, Java Spring Boot, Oracle SQL"),
    till=("Vitamin C", "Plasters", "Sun cream", "Total", "Drawing, not the real interface", "A drawing of a self-checkout till scanning a box and printing a receipt"),
    bh="Background", eh="Experience and education",
    time=[("February 2026 to present", "Zegin", "Software programmer"), ("July 2024 to December 2025", "Kiimo", "Full-stack software developer"), ("2020 to 2024", "Faculty of Computer Science and Engineering, Skopje", "BSc, Application of Information Technologies. Average grade 8.92 out of 10."), ("2015 to 2019", "SETU “Mihajlo Pupin”, Skopje", "Electrical technician, computer technology and automation")],
    sh="Tools", tools=[("Backend", "Java Spring Boot, C# .NET, Python Django"), ("Mobile", "Flutter, Kotlin"), ("Web", "React, Angular, MUI, Tailwind"), ("Databases", "Oracle, PL/SQL, PostgreSQL"), ("Architecture", "Onion, MVC, REST"), ("Testing", "JUnit, Selenium"), ("Delivery", "Docker, Jenkins, GitHub Actions"), ("Design", "Figma, Excalidraw"), ("AI", "ChatGPT, Claude, Gemini")],
    lh="Languages", langs=[("Macedonian", "Native"), ("English", "C2"), ("German", "B1")],
    hello="Dimitrija laughing in a green sweatshirt in the winter sun",
    oh="Away from the desk", op="I travel with a camera.", insta="Photos on Instagram",
    hh=("Building something?", "Write to me."), hp="Tell me what you’re making and where it’s stuck. English, Macedonian or German all work.",
),
"mk": dict(
    name=("Димитрија", "Тимески"),
    title="Димитрија Тимески, full-stack програмер",
    desc="Full-stack програмер во Скопје: Flutter, React, Java Spring Boot, Oracle и PostgreSQL. Аптекарска апликација, веб-продавница и самонаплата во продукција.",
    nav=[("#work", "Работа"), ("#background", "Биографија"), ("#contact", "Контакт")], other="English", skip="Оди на содржината",
    lead="Full-stack програмер од Скопје. Градам мобилни и веб-производи од почеток до крај, од базата до екранот.",
    email="Пиши ми", cv="Преземи CV", portrait="Портрет на Димитрија Тимески, насмеан, гледа нагоре",
    ai=("Со AI побрзо ја завршувам работата.", "Секојдневно користам ChatGPT, Claude и Gemini."),
    thesis=("Дипломска работа", "MKLearner", "Мобилна апликација што учи македонски, со квизови генерирани преку OpenAI API. Flutter, Firebase, Python. Одбранета во декември 2024.", "На Amazon Appstore"),
    learn=("Курсеви и сертификати", [("Генеративна AI", "Сертификат од EESTech Challenge"), ("Длабоко учење", "Курс со TensorFlow и PyTorch"), ("Големи податоци во Python", "Сертификат од HPC.mk, 2023"), ("Hadoop, Spark и Flink", "Курсеви за Map/Reduce и проточни податоци")]),
    wh="Во продукција",
    z=("Зегин: аптекарска апликација, веб-продавница и админ-панел", ["Ги развивам и одржувам мобилната апликација и платформата за е-трговија на Зегин. Дизајнирам и градам и интерни апликации, меѓу кои и мобилен админ-панел.", "Во ноември 2026 ја претставивме апликацијата на Конференцијата за е-трговија во Скопје, каде што им ја покажав на посетителите и собирав повратни информации."], "Февруари 2026 до денес", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL", "Апликацијата на Зегин отворена на телефон на штандот на конференцијата", "Банерот на Зегин за мобилната апликација"),
    k=("Kiimo: самонаплата што профункционира", ["Во Kiimo, надворешен партнер на Зегин, изработив апликација за самонаплата што беше пуштена во продукција.", "Го одржував и проширував и деловниот софтвер на Зегин: бекенд логика, оптимизација на Oracle SQL и интерфејси во React и Angular. Повратните информации ги добивав директно од клиентот."], "Јули 2024 до декември 2025", "React, Angular, Java Spring Boot, Oracle SQL"),
    till=("Витамин Ц", "Фластери", "Крема", "Вкупно", "Цртеж, не вистинскиот интерфејс", "Цртеж на каса за самонаплата што скенира кутија и печати сметка"),
    bh="Биографија", eh="Искуство и образование",
    time=[("Февруари 2026 до денес", "Зегин", "Програмер"), ("Јули 2024 до декември 2025", "Kiimo", "Full-stack програмер"), ("2020 до 2024", "Факултет за информатички науки и компјутерско инженерство, Скопје", "Дипломиран инженер, Примена на информациски технологии. Просек 8,92 од 10."), ("2015 до 2019", "СЕТУ „Михајло Пупин“, Скопје", "Електротехничар за компјутерска техника и автоматика")],
    sh="Алатки", tools=[("Бекенд", "Java Spring Boot, C# .NET, Python Django"), ("Мобилно", "Flutter, Kotlin"), ("Веб", "React, Angular, MUI, Tailwind"), ("Бази", "Oracle, PL/SQL, PostgreSQL"), ("Архитектура", "Onion, MVC, REST"), ("Тестирање", "JUnit, Selenium"), ("Испорака", "Docker, Jenkins, GitHub Actions"), ("Дизајн", "Figma, Excalidraw"), ("AI", "ChatGPT, Claude, Gemini")],
    lh="Јазици", langs=[("Македонски", "Мајчин"), ("Англиски", "C2"), ("Германски", "B1")],
    hello="Димитрија се смее во зелен дуксер на зимско сонце",
    oh="Надвор од работа", op="Патувам со фотоапарат.", insta="Фотографии на Instagram",
    hh=("Градите нешто?", "Пишете ми."), hp="Кажете ми што правите и каде е заглавено. Може на македонски, англиски или германски.",
),
}


def webp_size(path):
    b = path.read_bytes()  # lossy VP8 files, as this site uses
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def edge(a, b):
    """A strip where dots of colour b grow until they close over colour a."""
    dots = []
    for i, r in enumerate((1.2, 2.4, 3.7, 5.1, 6.5, 8, 9.6, 13)):
        for x in ((9,) if i % 2 else (0, 18)):
            dots.append(f"radial-gradient(circle at {x}px 9px,var(--{b}) {r}px,#0000 {r + .7:.1f}px) 0 {i * 15}px/18px 18px repeat-x")
    return f'<div class="edge" aria-hidden="true" style="background:{",".join(dots)},var(--{a})"></div>'


def sign():
    """The sign </> drawn in dots."""
    on = {(x + d, y) for y in range(9) for x in (abs(y - 4), 11 - y // 2, 18 - abs(y - 4)) for d in (0, 1)}
    dots = "".join(f'<circle cx="{x * 10 + 5}" cy="{y * 10 + 5}" r="{4.9 if (x, y) in on else 1.3}"{"" if (x, y) in on else ' fill="#6b5f59"'}/>' for y in range(9) for x in range(20))
    return f'<svg viewBox="0 0 200 90" fill="#ffd21e" aria-hidden="true">{dots}</svg>'


def kiosk(t):
    a, b, c, total, _, alt = t
    bars = lambda x, y, h: "".join(f'<path d="M{x + o} {y}v{h}" stroke-width="{w}"/>' for o, w in ((0, 3), (6, 2), (11, 5), (18, 2), (23, 3), (30, 6), (37, 2), (42, 4), (48, 2)))
    line = lambda y, n, p, z="", w=600: f'<text x="0" y="{y}" font-weight="{w}"{z}>{n}</text><text x="214" y="{y}" text-anchor="end" font-weight="{w}"{z}>{p}</text>'
    return f"""<svg viewBox="0 0 640 660" role="img" aria-label="{escape(alt)}" font-family="Flex,sans-serif">
<ellipse cx="320" cy="640" rx="290" ry="16" fill="#14100e" opacity=".22"/>
<path d="M286 380h70v212h-70z" fill="#14100e"/><path d="M286 380h22v212h-22z" fill="#3a302c"/><path d="M196 590h250l24 46H172z" fill="#14100e"/><path d="M196 590h250l4 9H192z" fill="#4b3f3a"/>
<rect x="118" y="24" width="408" height="374" rx="22" fill="#14100e"/><path d="M140 24h12v374h-12a22 22 0 0 1-22-22V46a22 22 0 0 1 22-22z" fill="#3a302c"/>
<rect x="150" y="48" width="352" height="300" rx="6" fill="#fff"/><path d="M150 54a6 6 0 0 1 6-6h340a6 6 0 0 1 6 6v46H150z" fill="#ffd21e"/>
<text x="174" y="82" font-size="24" font-weight="900" fill="#14100e">3</text><circle cx="470" cy="74" r="9" fill="#14100e"/><circle cx="444" cy="74" r="9" fill="#14100e"/><circle cx="418" cy="74" r="9" fill="#14100e"/>
<g font-size="21" fill="#14100e" transform="translate(174 0)">{line(144, a, "240").replace('x="214"', 'x="304"')}{line(186, b, "95").replace('x="214"', 'x="304"')}{line(228, c, "610").replace('x="214"', 'x="304"')}<path d="M0 252h304" stroke="#14100e" stroke-width="2"/></g>
<text x="174" y="304" font-size="34" font-weight="900" fill="#14100e">{total}</text><text x="478" y="304" font-size="34" font-weight="900" text-anchor="end" fill="#14100e">945</text>
<circle cx="326" cy="373" r="7" fill="#3a302c"/>
<path d="M100 470h440v44H100z" fill="#14100e"/><path d="M100 470h440v10H100z" fill="#4b3f3a"/><path d="M262 470h116l-14 10h-88z" fill="#fff"/>
<path class="beam" d="M276 470 236 392h168l-40 78z" fill="#ffd21e" opacity=".9"/>
<g class="item"><path d="M262 412h104v58H262z" fill="#fff"/><path d="M262 412h104l14-14H276z" fill="#ffe98f"/><path d="M366 412l14-14v58l-14 14z" fill="#d9b200"/><g stroke="#14100e">{bars(289, 424, 34)}</g></g>
<path d="M452 514h64v8h-64z" fill="#000"/><clipPath id="slot"><path d="M440 519h90v130h-90z"/></clipPath>
<g clip-path="url(#slot)"><g class="roll"><path d="M458 500h52v108l-6.500-6-6.500 6-6.500-6-6.500 6-6.500-6-6.500 6-6.500-6-6.500 6z" fill="#fff"/><path d="M466 534h36M466 546h26M466 558h36M466 570h20" stroke="#14100e" stroke-width="4"/><path d="M466 586h36" stroke="#ff4a2b" stroke-width="6"/></g></g>
</svg>"""


def page(lang):
    t, up = T[lang], "" if lang == "en" else "../"
    A, e = up + "assets", escape
    en = lang == "en"
    url = SITE + ("" if en else "mk/")

    def img(name, widths, sizes, alt, extra='loading="lazy" decoding="async"'):
        w, h = webp_size(ROOT / f"assets/img/{name}-{widths[-1]}.webp")
        srcset = ", ".join(f"{A}/img/{name}-{x}.webp {webp_size(ROOT / f'assets/img/{name}-{x}.webp')[0]}w" for x in widths)
        return f'<img src="{A}/img/{name}-{widths[-1]}.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {extra}>'

    def travel(name, sizes, alt):
        w, h = webp_size(ROOT / f"assets/travel/{name}-1280.webp")
        srcset = ", ".join(f"{A}/travel/{name}-{x}.webp {x}w" for x in (640, 1280))
        return f'<img src="{A}/travel/{name}-1280.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'

    def photo(name, cap, alt):
        big = name in LARGE
        sizes = "(max-width:599px) 92vw, (max-width:1100px) 60vw, 31vw" if big else "(max-width:599px) 46vw, (max-width:1100px) 30vw, 15vw"
        return f'<li{" class=big" if big else ""}><figure>{travel(name, sizes, alt)}<figcaption>{e(cap)}</figcaption></figure></li>'

    paras = lambda ps: "".join(f"<p>{e(p)}</p>" for p in ps)
    dl = lambda rows: "<dl>" + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in rows) + "</dl>"
    person = {"@context": "https://schema.org", "@type": "Person", "name": " ".join(t["name"]), "jobTitle": "Full-stack developer", "url": SITE,
              "image": SITE + "assets/img/portrait-800.webp", "email": "mailto:" + EMAIL, "address": {"@type": "PostalAddress", "addressLocality": "Skopje", "addressCountry": "MK"},
              "worksFor": {"@type": "Organization", "name": "Zegin"}, "alumniOf": "Faculty of Computer Science and Engineering, Skopje",
              "knowsAbout": ["Java", "Spring Boot", "Flutter", "React", "Angular", "Oracle", "PostgreSQL", "Python"],
              "knowsLanguage": ["mk", "en", "de"], "sameAs": [LINKEDIN, GITHUB, INSTAGRAM]}
    css = re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", (ROOT / "src/style.css").read_text(), flags=re.S)).replace("ASSETS", A)
    ai, z, k, th = t["ai"], t["z"], t["k"], t["thesis"]
    full = " ".join(t["name"])
    return f"""<!DOCTYPE html>
<html lang="{lang}" class="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}"><link rel="alternate" hreflang="mk" href="{SITE}mk/"><link rel="alternate" hreflang="x-default" href="{SITE}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{e(t["title"])}"><meta property="og:description" content="{e(t["desc"])}"><meta property="og:image" content="{SITE}assets/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#ff4a2b">
<link rel="icon" href="{A}/favicon.svg" type="image/svg+xml">
<link rel="preload" as="font" type="font/woff2" crossorigin href="{A}/fonts/flex-{"latin" if en else "cyrillic"}.woff2">
<style>{css}</style>
<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
<script defer src="{A}/main.js"></script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="hero">
<div class="pic">{img("portrait", [480, 800], "(max-width:860px) 132vw, 80vw", t["portrait"], 'fetchpriority="high"')}</div><canvas aria-hidden="true"></canvas>
<nav class="top">{"".join(f'<a href="{h}">{n}</a>' for h, n in t["nav"])}<a class="lang" href="{"mk/" if en else "../"}" hreflang="{"mk" if en else "en"}" lang="{"mk" if en else "en"}">{t["other"]}</a></nav>
<h1><span>{t["name"][0]}</span> <span>{t["name"][1]}</span></h1>
<div class="say"><p>{e(t["lead"])}</p><div class="acts"><a class="btn" href="mailto:{EMAIL}">{t["email"]}</a><a class="btn line" href="{up}CV.pdf">{t["cv"]}</a></div></div>
</header>
<main id="main">
{edge("red", "ink")}
<section class="zegin ink band" id="work"><div class="wrap">
<h2>{t["wh"]}</h2>
<div class="shots">{img("zegin-app", [480, 900], "(max-width:860px) 92vw, 60vw", z[4])}{img("zegin-banner", [480, 800], "(max-width:860px) 92vw, 30vw", z[5])}</div>
<div class="cols"><h3>{e(z[0])}</h3><div>{paras(z[1])}<p class="by">{e(z[2])}. {e(z[3])}.</p></div></div>
</div></section>
{edge("ink", "red")}
<section class="kiimo red band"><div class="wrap">
<div><h3>{e(k[0]).replace("self-checkout", "<span class=nb>self-checkout</span>")}</h3>{paras(k[1])}<p class="by">{e(k[2])}. {e(k[3])}.</p></div>
<div>{kiosk(t["till"])}<p class="cap">{t["till"][4]}</p></div>
</div></section>
{edge("red", "ink")}
<section class="how ink"><div class="wrap">{sign()}<div><h2>{e(ai[0])}</h2><p class="lede">{e(ai[1])}</p></div></div></section>
{edge("ink", "white")}

<section class="band" id="background"><div class="wrap">
<h2>{t["bh"]}</h2>
<div class="bg"><div><h3>{t["eh"]}</h3><ul class="time">{"".join(f"<li><span>{a}</span><b>{e(b)}</b>{e(c)}</li>" for a, b, c in t["time"])}</ul></div>
<div><h3>{t["sh"]}</h3>{dl(t["tools"])}</div></div>
<div class="langs"><h3>{t["lh"]}</h3>{"".join(f"<p><b>{b}</b>{a}</p>" for a, b in t["langs"])}</div>
<div class="learn"><h3>{th[0]}</h3><div><b>{th[1]}</b><p>{e(th[2])} <a href="{APPSTORE}">{th[3]}</a></p></div></div>
<div class="learn"><h3>{t["learn"][0]}</h3><ul>{"".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in t["learn"][1])}</ul></div>
</div></section>

<section class="wrap"><div class="off"><div class="offh"><h2>{t["oh"]}</h2><p class="lede">{t["op"]}</p></div><ul>{"".join(photo(f, *(a if en else b)) for f, a, b in PHOTOS)}<li class="ig"><a href="{INSTAGRAM}">{t["insta"]}</a></li></ul></div></section>

{edge("white", "red")}
<section class="hire red" id="contact"><div class="wrap band">
<h2>{t["hh"][0]} <br>{t["hh"][1]}</h2><div class="write"><div><p class="lede">{e(t["hp"])}</p>
<a class="mail" href="mailto:{EMAIL}">{EMAIL.replace("@", "<wbr>@")}</a>
<div class="acts"><a class="btn" href="{LINKEDIN}">LinkedIn</a><a class="btn line" href="{up}CV.pdf">{t["cv"]}</a></div></div>
{travel("winter-sun", "(max-width:599px) 92vw, 24vw", t["hello"])}</div>
</div></section>
</main>
<footer class="ink"><div class="wrap foot"><span>© 2026 {full}</span><a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a><a href="{INSTAGRAM}">Instagram</a></div></footer>
</body>
</html>
"""


def cv():
    """A4 CV from the same facts as the page. src/cv.mjs prints it to CV.pdf."""
    t, e = T["en"], escape
    z, k, th = t["z"], t["k"], t["thesis"]
    job = lambda h, ps, by: f"<section><h3>{e(h)}</h3><p class=s>{e(by)}</p>" + "".join(f"<p>{e(p)}</p>" for p in ps) + "</section>"
    inline = lambda r: "".join(f"<p><b>{e(a)}:</b> {e(b)}</p>" for a, b in r)
    edu = "".join(f"<p><b>{e(b)}</b><br>{e(c)}<br><span class=s>{e(a)}</span></p>" for a, b, c in t["time"][2:])
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>CV, Dimitrija Timeski</title><style>
@font-face{{font-family:F;src:url(../assets/fonts/flex-latin.woff2);font-weight:100 1000;font-stretch:25% 151%}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:10pt/1.45 F;color:#14100e;-webkit-print-color-adjust:exact}}
header{{background:#ff4a2b;padding:9mm 15mm 6mm}}h1{{font-size:62.5pt;font-weight:900;font-stretch:75%;line-height:.86;letter-spacing:-.02em;margin:0 0 5mm -.04em;color:#fff;white-space:nowrap}}
header div{{display:grid;grid-template-columns:1fr auto;gap:10mm}}header p{{font-size:13pt;font-weight:700;line-height:1.25;margin:0;max-width:80mm}}header a{{color:inherit;text-decoration:none;display:block;font-weight:500}}
main{{display:grid;grid-template-columns:1fr 60mm;gap:11mm;padding:6mm 15mm 0}}h2{{font-size:15pt;font-weight:900;font-stretch:90%;letter-spacing:-.02em;line-height:1;margin:0 0 3mm;padding-top:2.4mm;border-top:.7mm solid}}h3{{font-size:11pt;font-weight:800;line-height:1.1;margin:0 0 .6mm}}p{{margin:0 0 1.2mm}}section{{margin-bottom:3mm}}.s{{color:#5b524e}}a{{color:inherit}}
</style><header><h1>Dimitrija Timeski</h1><div><p>Full-stack developer in Skopje</p><span><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+38975218410">+389 75 218 410</a></span></div></header>
<main><div><h2>Experience</h2>{job("Software programmer, Zegin", z[1], f"{z[2]}. {z[3]}")}{job("Full-stack software developer, Kiimo", k[1], f"{k[2]}. {k[3]}")}<h2>Degree thesis</h2><section><h3>{th[1]}</h3><p>{e(th[2])} <a href="{APPSTORE}">{th[3]}</a></p></section><h2>Courses and certificates</h2>{inline(t["learn"][1])}</div>
<div><section><h2>Tools</h2>{inline(t["tools"])}</section><section><h2>Education</h2>{edu}</section><section><h2>Languages</h2><p>{", ".join(f"{a} ({b})" for a, b in t["langs"])}</p></section><section><h2>Links</h2><p><a href="{SITE}">dimitrijat.github.io/personal-website</a><br><a href="{GITHUB}">github.com/DimitrijaT</a><br><a href="{LINKEDIN}">linkedin.com/in/dimitrija-timeski</a></p></section></div></main></html>"""


def redirect(path, to):
    out = ROOT / path
    out.parent.mkdir(exist_ok=True)
    out.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Dimitrija Timeski</title><link rel="canonical" href="{SITE}"><meta http-equiv="refresh" content="0;url={to}"><a href="{to}">Dimitrija Timeski</a>\n')


(ROOT / "index.html").write_text(page("en"))
(ROOT / "mk").mkdir(exist_ok=True)
(ROOT / "mk/index.html").write_text(page("mk"))
(ROOT / "src/cv.html").write_text(cv())
# Addresses of the previous site keep working.
for old, to in {"aboutMe": "mk/", "projects": "mk/#work", "contact": "mk/#contact"}.items():
    redirect(f"{old}.html", to)
for old, to in {"index": "../", "aboutMe": "../", "projects": "../#work", "contact": "../#contact"}.items():
    redirect(f"en/{old}_en.html", to)
redirect("404.html", "/personal-website/")
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE}</loc></url><url><loc>{SITE}mk/</loc></url></urlset>\n')
