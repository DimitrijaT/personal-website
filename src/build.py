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
LINKEDIN = "https://www.linkedin.com/in/dimitrija-timeski-9a48791b9/"
GITHUB = "https://github.com/DimitrijaT"
INSTAGRAM = "https://www.instagram.com/dimitrijatimeski/"
APPSTORE = "https://www.amazon.com/Dimitrija-MKLearner/dp/B0CX4DWKSR"
ABC = json.loads((ROOT / "assets/net.json").read_text())["abc"]
WEIGHTS = (ROOT / "assets/net.bin").stat().st_size  # one byte each

# Photos in the small band near the end: file in assets/travel, English alt, Macedonian alt
PHOTOS = [
    ("camera", "Dimitrija photographing snowy mountains and a winding lake", "Димитрија фотографира снежни планини и езеро"),
    ("dubrovnik-above", "The old town of Dubrovnik from the hillside above it", "Стариот град Дубровник од ридот над него"),
    ("prague", "Týn Church in Prague on a rainy day", "Тинската црква во Прага на дождлив ден"),
    ("budapest-bastion", "Fisherman's Bastion in Budapest through a stone arch", "Рибарската тврдина во Будимпешта низ камен лак"),
    ("hallstatt", "The church spire in Hallstatt under low cloud", "Црковната камбанарија во Халштат под ниски облаци"),
]

T = {
"en": dict(
    name=("Dimitrija", "Timeski"),
    title="Dimitrija Timeski, full-stack and AI developer",
    desc="Full-stack and AI developer in Skopje. Flutter, React, Java Spring Boot, Python and machine learning: a pharmacy app, a self-checkout in production, an AI language app.",
    nav=[("#ai", "AI"), ("#work", "Work"), ("#background", "Background"), ("#contact", "Contact")], other="Македонски", skip="Skip to content",
    lead="Full-stack and AI developer in Skopje. I build mobile and web products end to end, and the machine learning that goes in them.",
    email="Email me", cv="Download CV", portrait="Portrait of Dimitrija Timeski, smiling and looking up",
    lab=dict(h="Draw a letter. Watch a neural network read it.", p="Use your mouse or finger to draw a Macedonian capital, or pick one below and the page will write it.",
        hint="Draw here", clear="Clear", maps="What it sees|8 edge maps|16 shape maps", pad="Drawing area for one capital letter", viz="Activity in the network’s layers while it reads the letter", abc="Letters the network can answer; choose one to have it written",
        note=f"This is a real convolutional network, trained for this page. It has {WEIGHTS:,} weights at one byte each and runs in your browser, so nothing you draw is sent anywhere. It learned from synthetic pen strokes, so unusual handwriting can still fool it.", fail="The network could not load. Reload the page to try again."),
    aih="Machine learning, put to use",
    ml=("MKLearner teaches Macedonian, with quizzes written by AI", ["Macedonian is often missing from the big language apps, so I built one for my degree thesis. Its assistant, Miki AI, generates new quizzes through the OpenAI API.", "Around it are lessons, a level map, daily streaks and a leaderboard. The app is published on the Amazon Appstore."], "Flutter, Firebase, Python, OpenAI API. Thesis defended December 2024.", "See it on the Amazon Appstore", "Dimitrija presenting MKLearner on a projector at his thesis defence"),
    air=("PulseEco Forecaster", "Forecasts air pollution and shows the result as a web app.", "Python, Streamlit.", "Live app", "Code"),
    grain=("Food price prediction", "Machine learning models that predict food prices, made in collaboration with the FAO, the UN’s food and agriculture organisation.", "Python."),
    learn=("AI training", [("Generative AI", "EESTech Challenge certificate"), ("Deep learning", "Course in TensorFlow and PyTorch"), ("Big data in Python", "High-performance data processing course"), ("Hadoop, Spark and Flink", "Courses in Map/Reduce and stream processing"), ("AI Tech Summit 2026", "Attended in Skopje")]),
    wh="In production",
    z=("Zegin: the pharmacy app, web shop and admin dashboard", ["I develop and maintain Zegin’s mobile app and e-commerce platform. I also design and build internal applications, including a mobile admin dashboard.", "In November 2026 we presented the app at the E-commerce Conference in Skopje, where I showed it to visitors and collected their feedback."], "February 2026 to present", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL", "The Zegin pharmacy app open on a phone at the company’s conference stand", "Zegin’s stand banner promoting the mobile app"),
    k=("Kiimo: a self-checkout that went live", ["At Kiimo, Zegin’s outsourcing partner, I implemented a self-checkout application that was put into production.", "I also maintained, refactored and extended the existing applications, and collected feedback directly from the client."], "July 2024 to December 2025", "React, Angular, Java Spring Boot, Oracle SQL"),
    till=("Vitamin C", "Plasters", "Sun cream", "Total", "Drawing, not the real interface", "A drawing of a self-checkout till scanning a box and printing a receipt"),
    mh="Also built",
    more=[("Urban Nest", "Marketplace for reselling furniture between people. Python, Django, Bootstrap.", [("Live", "https://dimitrija.pythonanywhere.com/"), ("Code", GITHUB + "/urban-nest")]),
          ("Online IT Store", "Computer and tech shop. C#, ASP.NET, Bootstrap.", [("Code", GITHUB + "/online-it-store")]),
          ("Galaxy Invaders", "An arcade shooter that runs in the browser. JavaScript.", [("Play", "https://dimitrijat.github.io/galaxy-invaders")])],
    bh="Background", eh="Experience and education",
    time=[("February 2026 to present", "Zegin", "Software programmer"), ("July 2024 to December 2025", "Kiimo", "Full-stack software developer"), ("2020 to 2024", "Faculty of Computer Science and Engineering, Skopje", "BSc, Application of Information Technologies. Average grade 8.92 out of 10."), ("2015 to 2019", "SETU “Mihajlo Pupin”, Skopje", "Electrical technician, computer technology and automation")],
    sh="Tools", tools=[("AI and data", "Python, OpenAI API, TensorFlow, PyTorch, Streamlit"), ("Backend", "Java, Spring Boot"), ("Mobile", "Flutter, Dart"), ("Web", "React, MUI, Angular"), ("Databases", "Oracle, PL/SQL, PostgreSQL"), ("Testing", "JUnit, Selenium"), ("Delivery", "Docker, Jenkins, GitHub Actions"), ("Design", "Figma, Excalidraw")],
    lh="Languages", langs=[("Macedonian", "Native"), ("English", "C2"), ("German", "B1")],
    oh="Away from the desk", op="I travel with a camera.", insta="Photos on Instagram",
    hh=("Building something?", "Write to me."), hp="Tell me what you’re making and where it’s stuck. English, Macedonian or German all work.",
),
"mk": dict(
    name=("Димитрија", "Тимески"),
    title="Димитрија Тимески, full-stack и AI програмер",
    desc="Full-stack и AI програмер во Скопје. Flutter, React, Java Spring Boot, Python и машинско учење: аптекарска апликација, самонаплата во продукција, AI апликација за јазик.",
    nav=[("#ai", "AI"), ("#work", "Работа"), ("#background", "Биографија"), ("#contact", "Контакт")], other="English", skip="Оди на содржината",
    lead="Full-stack и AI програмер од Скопје. Градам мобилни и веб-производи од почеток до крај, заедно со машинското учење во нив.",
    email="Пиши ми", cv="Преземи CV", portrait="Портрет на Димитрија Тимески, насмеан, гледа нагоре",
    lab=dict(h="Нацртај буква. Гледај како ја чита невронска мрежа.", p="Нацртај голема македонска буква со глувчето или со прст, или избери една подолу и страницата ќе ја напише.",
        hint="Цртај тука", clear="Избриши", maps="Што гледа|8 мапи на рабови|16 мапи на форми", pad="Поле за цртање една голема буква", viz="Активност во слоевите на мрежата додека ја чита буквата", abc="Букви што мрежата ги препознава; избери една за да се напише",
        note=f"Ова е вистинска конволуциска мрежа, обучена за оваа страница. Има {WEIGHTS:,} тежини од по еден бајт и работи во твојот прелистувач, па ништо од нацртаното не се испраќа никаде. Учела од синтетички потези, па необичен ракопис сè уште може да ја збуни.".replace(",055", ".055"), fail="Мрежата не се вчита. Освежи ја страницата и обиди се повторно."),
    aih="Машинско учење што се користи",
    ml=("MKLearner учи македонски, со квизови напишани од AI", ["Македонскиот често го нема во големите апликации за јазици, па за дипломската работа изработив своја. Асистентот Miki AI генерира нови квизови преку OpenAI API.", "Околу него има лекции, мапа на нивоа, дневни низи и табела на натпреварувачи. Апликацијата е објавена на Amazon Appstore."], "Flutter, Firebase, Python, OpenAI API. Одбрането во декември 2024.", "Види ја на Amazon Appstore", "Димитрија ја претставува MKLearner на одбраната на дипломската работа"),
    air=("PulseEco Forecaster", "Ја прогнозира загаденоста на воздухот и ја прикажува како веб-апликација.", "Python, Streamlit.", "Апликација", "Код"),
    grain=("Предвидување цени на храна", "Модели за машинско учење што предвидуваат цени на храна, во соработка со ФАО, организацијата за храна и земјоделство на ОН.", "Python."),
    learn=("Обуки за AI", [("Генеративна AI", "Сертификат од EESTech Challenge"), ("Длабоко учење", "Курс со TensorFlow и PyTorch"), ("Големи податоци во Python", "Курс за обработка со високи перформанси"), ("Hadoop, Spark и Flink", "Курсеви за Map/Reduce и проточни податоци"), ("AI Tech Summit 2026", "Посетител, Скопје")]),
    wh="Во продукција",
    z=("Зегин: аптекарска апликација, веб-продавница и админ-панел", ["Ги развивам и одржувам мобилната апликација и платформата за е-трговија на Зегин. Дизајнирам и градам и интерни апликации, меѓу кои и мобилен админ-панел.", "Во ноември 2026 ја претставивме апликацијата на Конференцијата за е-трговија во Скопје, каде што им ја покажав на посетителите и собирав повратни информации."], "Февруари 2026 до денес", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL", "Апликацијата на Зегин отворена на телефон на штандот на конференцијата", "Банерот на Зегин за мобилната апликација"),
    k=("Kiimo: самонаплата што профункционира", ["Во Kiimo, надворешен партнер на Зегин, изработив апликација за самонаплата што беше пуштена во продукција.", "Ги одржував, рефакторирав и проширував и постојните апликации и собирав повратни информации директно од клиентот."], "Јули 2024 до декември 2025", "React, Angular, Java Spring Boot, Oracle SQL"),
    till=("Витамин Ц", "Фластери", "Крема", "Вкупно", "Цртеж, не вистинскиот интерфејс", "Цртеж на каса за самонаплата што скенира кутија и печати сметка"),
    mh="Други проекти",
    more=[("Urban Nest", "Огласник за препродажба на мебел меѓу корисници. Python, Django, Bootstrap.", [("Отвори", "https://dimitrija.pythonanywhere.com/"), ("Код", GITHUB + "/urban-nest")]),
          ("Online IT Store", "Продавница за компјутери и техника. C#, ASP.NET, Bootstrap.", [("Код", GITHUB + "/online-it-store")]),
          ("Galaxy Invaders", "Аркадна игра во прелистувач. JavaScript.", [("Играј", "https://dimitrijat.github.io/galaxy-invaders")])],
    bh="Биографија", eh="Искуство и образование",
    time=[("Февруари 2026 до денес", "Зегин", "Програмер"), ("Јули 2024 до декември 2025", "Kiimo", "Full-stack програмер"), ("2020 до 2024", "Факултет за информатички науки и компјутерско инженерство, Скопје", "Дипломиран инженер, Примена на информациски технологии. Просек 8,92 од 10."), ("2015 до 2019", "СЕТУ „Михајло Пупин“, Скопје", "Електротехничар за компјутерска техника и автоматика")],
    sh="Алатки", tools=[("AI и податоци", "Python, OpenAI API, TensorFlow, PyTorch, Streamlit"), ("Бекенд", "Java, Spring Boot"), ("Мобилно", "Flutter, Dart"), ("Веб", "React, MUI, Angular"), ("Бази", "Oracle, PL/SQL, PostgreSQL"), ("Тестирање", "JUnit, Selenium"), ("Испорака", "Docker, Jenkins, GitHub Actions"), ("Дизајн", "Figma, Excalidraw")],
    lh="Јазици", langs=[("Македонски", "Мајчин"), ("Англиски", "C2"), ("Германски", "B1")],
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

    def photo(name, alt):
        w, h = webp_size(ROOT / f"assets/travel/{name}.webp")
        return f'<li><img src="{A}/travel/{name}.webp" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async"></li>'

    paras = lambda ps: "".join(f"<p>{e(p)}</p>" for p in ps)
    dl = lambda rows: "<dl>" + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in rows) + "</dl>"
    links = lambda ls, n: "".join(f'<a href="{u}" aria-label="{a}: {e(n)}">{a}</a>' for a, u in ls)
    person = {"@context": "https://schema.org", "@type": "Person", "name": " ".join(t["name"]), "jobTitle": "Full-stack and AI developer", "url": SITE,
              "image": SITE + "assets/img/portrait-800.webp", "email": "mailto:" + EMAIL, "address": {"@type": "PostalAddress", "addressLocality": "Skopje", "addressCountry": "MK"},
              "worksFor": {"@type": "Organization", "name": "Zegin"}, "alumniOf": "Faculty of Computer Science and Engineering, Skopje",
              "knowsAbout": ["Machine learning", "Artificial intelligence", "Python", "Java", "Spring Boot", "Flutter", "React", "Angular", "Oracle", "PostgreSQL"],
              "knowsLanguage": ["mk", "en", "de"], "sameAs": [LINKEDIN, GITHUB, INSTAGRAM]}
    css = re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", (ROOT / "src/style.css").read_text(), flags=re.S)).replace("ASSETS", A)
    L, m, z, k, air, grain = t["lab"], t["ml"], t["z"], t["k"], t["air"], t["grain"]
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
<script defer src="{A}/main.js"></script><script defer src="{A}/net.js"></script>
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
<section class="lab ink band" id="ai" data-fail="{e(L["fail"])}"><div class="wrap">
<header><h2>{e(L["h"])}</h2><p class="lede">{e(L["p"])}</p></header>
<div class="net">
<div class="pad"><canvas role="img" aria-label="{e(L["pad"])}"></canvas><p>{L["hint"]}</p></div>
<canvas id="maps" role="img" aria-label="{e(L["viz"])}" data-names="{e(L["maps"])}"></canvas>
<div class="read" aria-hidden="true"><b>?</b><span>&nbsp;</span></div>
</div>
<div class="out"><canvas id="wires" aria-hidden="true"></canvas><div class="abc" role="group" aria-label="{e(L["abc"])}">{"".join(f'<button type="button" lang="mk">{c}</button>' for c in ABC)}</div></div>
<footer><button type="button" class="btn line clear">{L["clear"]}</button><p>{e(L["note"])}</p></footer>
<p class="skip" aria-live="polite"></p>
</div></section>
{edge("ink", "white")}

<section class="band"><div class="wrap">
<h2>{e(t["aih"])}</h2>
<article class="ml">{img("mklearner", [720, 1400], "(max-width:860px) 92vw, 56vw", m[4])}<div><h3>{e(m[0])}</h3>{paras(m[1])}<p class="by">{e(m[2])}</p><p><a href="{APPSTORE}">{m[3]}</a></p></div></article>
<div class="two">
<article><canvas id="air" aria-hidden="true"></canvas><h3>{air[0]}</h3><p>{e(air[1])}</p><p class="by">{e(air[2])}</p><div class="acts"><a href="https://air-forecasting-app.streamlit.app/">{air[3]}</a><a href="{GITHUB}/eestec-challenge" aria-label="{air[4]}: {air[0]}">{air[4]}</a></div></article>
<article><canvas id="grain" aria-hidden="true"></canvas><h3>{grain[0]}</h3><p>{e(grain[1])}</p><p class="by">{e(grain[2])}</p></article>
</div>
<div class="learn"><h3>{t["learn"][0]}</h3><ul>{"".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in t["learn"][1])}</ul></div>
</div></section>

{edge("white", "ink")}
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
{edge("red", "white")}

<section class="wrap" style="padding-top:56px"><h2>{t["mh"]}</h2>
<ul class="rows">{"".join(f"<li><div><b>{e(n)}</b><span>{e(d)}</span><span>{links(ls, n)}</span></div></li>" for n, d, ls in t["more"])}</ul></section>

<section class="band" id="background"><div class="wrap">
<h2>{t["bh"]}</h2>
<div class="bg"><div><h3>{t["eh"]}</h3><ul class="time">{"".join(f"<li><span>{a}</span><b>{e(b)}</b>{e(c)}</li>" for a, b, c in t["time"])}</ul></div>
<div><h3>{t["sh"]}</h3>{dl(t["tools"])}</div></div>
<div class="langs"><h3>{t["lh"]}</h3>{"".join(f"<p><b>{b}</b>{a}</p>" for a, b in t["langs"])}</div>
</div></section>

<section class="wrap"><div class="off"><div><h3>{t["oh"]}</h3><p>{t["op"]} <a href="{INSTAGRAM}">{t["insta"]}</a></p></div><ul>{"".join(photo(f, a if en else b) for f, a, b in PHOTOS)}</ul></div></section>

{edge("white", "red")}
<section class="hire red" id="contact"><div class="wrap band" style="padding-bottom:40px">
<h2>{t["hh"][0]} <br>{t["hh"][1]}</h2><p class="lede">{e(t["hp"])}</p>
<a class="mail" href="mailto:{EMAIL}">{EMAIL.replace("@", "<wbr>@")}</a>
<div class="acts"><a class="btn" href="{LINKEDIN}">LinkedIn</a><a class="btn line" href="{up}CV.pdf">{t["cv"]}</a></div>
</div></section>
</main>
<footer class="ink"><div class="wrap foot"><span>© 2026 {full}</span><a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a><a href="{INSTAGRAM}">Instagram</a></div></footer>
</body>
</html>
"""


def cv():
    """A4 CV from the same facts as the page. src/cv.mjs prints it to CV.pdf."""
    t, e = T["en"], escape
    z, k, m, air, grain = t["z"], t["k"], t["ml"], t["air"], t["grain"]
    job = lambda h, ps, by: f"<section><h3>{e(h)}</h3><p class=s>{e(by)}</p>" + "".join(f"<p>{e(p)}</p>" for p in ps) + "</section>"
    small = "".join(f"<p><b>{e(a)}.</b> {e(b)}</p>" for a, b in [(air[0], f"{air[1]} {air[2]}"), (grain[0], f"{grain[1]} {grain[2]}"), t["more"][0][:2]])
    inline = lambda r: "".join(f"<p><b>{e(a)}:</b> {e(b)}</p>" for a, b in r)
    edu = "".join(f"<p><b>{e(b)}</b><br>{e(c)}<br><span class=s>{e(a)}</span></p>" for a, b, c in t["time"][2:])
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>CV, Dimitrija Timeski</title><style>
@font-face{{font-family:F;src:url(../assets/fonts/flex-latin.woff2);font-weight:100 1000;font-stretch:25% 151%}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:9.2pt/1.4 F;color:#14100e;-webkit-print-color-adjust:exact}}
header{{background:#ff4a2b;padding:9mm 15mm 6mm}}h1{{font-size:62.5pt;font-weight:900;font-stretch:75%;line-height:.86;letter-spacing:-.02em;margin:0 0 5mm -.04em;color:#fff;white-space:nowrap}}
header div{{display:grid;grid-template-columns:1fr auto;gap:10mm}}header p{{font-size:13pt;font-weight:700;line-height:1.25;margin:0;max-width:80mm}}header a{{color:inherit;text-decoration:none;display:block;font-weight:500}}
main{{display:grid;grid-template-columns:1fr 60mm;gap:11mm;padding:6mm 15mm 0}}h2{{font-size:15pt;font-weight:900;font-stretch:90%;letter-spacing:-.02em;line-height:1;margin:0 0 3mm;padding-top:2.4mm;border-top:.7mm solid}}h3{{font-size:11pt;font-weight:800;line-height:1.1;margin:0 0 .6mm}}p{{margin:0 0 1.2mm}}section{{margin-bottom:3mm}}.s{{color:#5b524e}}a{{color:inherit}}
</style><header><h1>Dimitrija Timeski</h1><div><p>Full-stack and AI developer in Skopje</p><span><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+38975218410">+389 75 218 410</a></span></div></header>
<main><div><h2>Experience</h2>{job("Software programmer, Zegin", z[1], f"{z[2]}. {z[3]}")}{job("Full-stack software developer, Kiimo", k[1], f"{k[2]}. {k[3]}")}<h2>AI and other projects</h2>{job("MKLearner, degree thesis", m[1], m[2])}{small}<h2 style="margin-top:4mm">AI training</h2>{inline(t["learn"][1])}</div>
<div><section><h2>Tools</h2>{inline(t["tools"])}</section><section><h2>Education</h2>{edu}</section><section><h2>Languages</h2><p>{", ".join(f"{a} ({b})" for a, b in t["langs"])}</p></section><section><h2>Links</h2><p><a href="{SITE}">dimitrijat.github.io/personal-website</a><br><a href="{GITHUB}">github.com/DimitrijaT</a><br><a href="{LINKEDIN}">LinkedIn profile</a></p></section></div></main></html>"""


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
