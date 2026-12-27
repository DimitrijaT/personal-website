#!/usr/bin/env python3
"""Builds index.html (English), mk/index.html (Macedonian), sitemap and redirects.

    python3 src/build.py

Edit text in T, places in PLACES and styles in src/style.css, then run it again.
No dependencies. To add a travel photo, put a .webp in assets/travel and add a
line to PLACES; the strip sorts itself by distance from Skopje.
"""
import json
import math
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dimitrijat.github.io/personal-website/"
EMAIL = "dimitrijatimeskidimitrija@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/dimitrija-timeski-9a48791b9/"
GITHUB = "https://github.com/DimitrijaT"
INSTAGRAM = "https://www.instagram.com/dimitrijatimeski/"
SKOPJE = (41.9981, 21.4254)

# file, latitude, longitude, (English place, alt), (Macedonian place, alt)
PLACES = [
    ("dubrovnik-above", 42.6507, 18.0944, ("Dubrovnik", "Dimitrija photographing the old town of Dubrovnik from the hillside above it"), ("Дубровник", "Димитрија го фотографира стариот град Дубровник од ридот над него")),
    ("dubrovnik-bay", 42.6412, 18.1064, ("Dubrovnik", "A small bay between two stone fortresses in Dubrovnik"), ("Дубровник", "Мал залив меѓу две камени тврдини во Дубровник")),
    ("budapest-basilica", 47.5009, 19.0540, ("Budapest", "The dome of St. Stephen's Basilica in Budapest"), ("Будимпешта", "Куполата на базиликата Свети Стефан во Будимпешта")),
    ("budapest-bastion", 47.5022, 19.0348, ("Budapest", "Fisherman's Bastion in Budapest seen through a stone arch"), ("Будимпешта", "Рибарската тврдина во Будимпешта низ камен лак")),
    ("bratislava", 48.1451, 17.1067, ("Bratislava", "Michael's Gate and its green tower in Bratislava"), ("Братислава", "Михајловата порта со зелената кула во Братислава")),
    ("bratislava-bridge", 48.1380, 17.1045, ("Bratislava", "The UFO tower on the SNP bridge in Bratislava"), ("Братислава", "Кулата НЛО на мостот СНП во Братислава")),
    ("devin", 48.1739, 16.9783, ("Devín", "The Maiden Tower of Devín Castle above the river"), ("Девин", "Девојчинската кула на замокот Девин над реката")),
    ("vienna-schonbrunn", 48.1822, 16.3098, ("Vienna", "The Neptune Fountain and Gloriette at Schönbrunn, Vienna"), ("Виена", "Нептуновата фонтана и Глориетата во Шенбрун, Виена")),
    ("vienna-parliament", 48.2081, 16.3585, ("Vienna", "The Austrian Parliament at night, blurred by camera movement"), ("Виена", "Австрискиот парламент ноќе, заматен од движењето на камерата")),
    ("hallstatt", 47.5622, 13.6493, ("Hallstatt", "The church spire in Hallstatt under low cloud"), ("Халштат", "Црковната камбанарија во Халштат под ниски облаци")),
    ("venice", 45.4343, 12.3388, ("Venice", "Gondolas in a narrow canal in Venice"), ("Венеција", "Гондоли во тесен канал во Венеција")),
    ("munich", 48.1374, 11.5755, ("Munich", "The New Town Hall in Munich against a deep blue sky"), ("Минхен", "Новото градско собрание во Минхен на темносино небо")),
    ("malta-harbour", 35.8417, 14.5444, ("Malta", "Painted wooden fishing boats in a harbour in Malta"), ("Малта", "Обоени дрвени рибарски чамци во пристаниште на Малта")),
    ("malta-street", 35.8989, 14.5146, ("Malta", "Pink shutters on a stone street corner in Malta"), ("Малта", "Розови капаци на камен агол во Малта")),
    ("prague", 50.0878, 14.4205, ("Prague", "Týn Church in Prague on a rainy day, with a black umbrella"), ("Прага", "Тинската црква во Прага на дождлив ден, со црн чадор")),
]

T = {
"en": dict(
    name="Dimitrija<br>Timeski", plain="Dimitrija Timeski",
    title="Dimitrija Timeski, full-stack developer in Skopje",
    desc="Full-stack developer in Skopje working in Flutter, React, Java Spring Boot, Oracle and PostgreSQL. Pharmacy app, web shop and a self-checkout in production.",
    nav=[("#work", "Work"), ("#travel", "Travel"), ("#contact", "Contact")], other="Македонски", skip="Skip to content",
    lead="Full-stack developer in Skopje. I build the app in the customer’s hand, the service behind it and the database under both.",
    email="Email me", cv="Download CV", portrait="Dimitrija Timeski smiling, looking up, under hanging green vines",
    facts=[("Self-checkout, in production", "A checkout app I implemented for Zegin while at Kiimo."), ("Pharmacy app, in the stores", "Zegin’s mobile app, on the App Store and Google Play."), ("Language app, published", "MKLearner, my thesis project, on the Amazon Appstore.")],
    fh="Pull any layer into focus", fp="Most features cross every layer of a product. Turn the ring to see the four I work in.",
    ring="Focus distance",
    layers=[("Phone", "Flutter. Zegin’s customer app and a mobile admin dashboard."), ("Interface", "React and Angular. Web shop and internal business tools."), ("Service", "Java and Spring Boot. REST APIs, onion architecture, JUnit."), ("Database", "Oracle and PostgreSQL. The schemas and queries underneath.")],
    note="The code on the planes is written for this page. It is not client source.",
    appalt="The Zegin pharmacy app open on a phone at the company’s conference stand",
    wh="Work people use",
    z=("Zegin: the pharmacy app, web shop and admin dashboard", ["At the pharmacy company Zegin I develop and maintain the mobile app and the e-commerce platform. I also design and build internal applications, including a mobile admin dashboard.", "In November 2026 we presented the app at the E-commerce Conference in Skopje, where I showed it to visitors and collected their feedback."], [("When", "February 2026 to present"), ("Built with", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL")], "Zegin’s stand banner promoting the mobile app, with App Store and Google Play badges"),
    k=("Kiimo: a self-checkout that went live", ["Kiimo was Zegin’s outsourcing partner. I implemented a self-checkout application there that was put into production.", "Alongside it I maintained, refactored and extended the existing applications, and collected feedback directly from the client."], [("When", "July 2024 to December 2025")]),
    till=["Self-checkout", ("Interface", "React, Angular"), ("Service", "Java Spring Boot"), ("Database", "Oracle SQL"), ("Status", "In production")],
    m=("MKLearner: Macedonian, taught by a phone", ["Macedonian is often missing from the big language apps. For my degree thesis I built one that teaches it, with a level map, daily streaks, a leaderboard and quizzes generated through the OpenAI API."], [("When", "Thesis defended December 2024"), ("Built with", "Flutter, Firebase, Python, OpenAI API")], "See it on the Amazon Appstore", "Dimitrija presenting MKLearner on a projector at his thesis defence"),
    mh="Smaller projects",
    more=[("Urban Nest", "Marketplace for reselling furniture between people. Python, Django, Bootstrap.", [("Live", "https://dimitrija.pythonanywhere.com/"), ("Code", GITHUB + "/urban-nest")]),
          ("PulseEco Forecaster", "Air pollution forecasts as a web app. Python, Streamlit.", [("Live", "https://air-forecasting-app.streamlit.app/"), ("Code", GITHUB + "/eestec-challenge")]),
          ("Food price prediction", "Machine learning models for food prices, in collaboration with the FAO of the United Nations. Python.", []),
          ("Online IT Store", "Computer and tech shop. C#, ASP.NET, Bootstrap.", [("Code", GITHUB + "/online-it-store")]),
          ("Galaxy Invaders", "An arcade shooter that runs in the browser. JavaScript.", [("Play", "https://dimitrijat.github.io/galaxy-invaders")])],
    th="Focus, further out", tp="When I’m not building software I travel with a camera. These are in order of distance from home, the way a lens is marked: nearest first, infinity last.",
    insta="More on Instagram", camalt="Dimitrija photographing snowy mountains and a winding lake", km="km", strip="Travel photos by distance from Skopje",
    moon=("The Moon", "Four black and white strips: a zebra crossing, birds, stars and the Moon"),
    bh="Background", eh="Experience and education",
    time=[("February 2026 to present", "Zegin", "Software programmer"), ("July 2024 to December 2025", "Kiimo", "Full-stack software developer"), ("2020 to 2024", "Faculty of Computer Science and Engineering, Skopje", "BSc in computer science and engineering, Application of Information Technologies. Average grade 8.92 out of 10."), ("2015 to 2019", "SETU “Mihajlo Pupin”, Skopje", "Electrical technician, computer technology and automation")],
    sh="Tools", tools=[("Backend", "Java, Spring Boot"), ("Mobile", "Flutter, Dart"), ("Web", "React, MUI, Angular"), ("Data", "Oracle, PL/SQL, PostgreSQL"), ("Testing", "JUnit, Selenium"), ("Delivery", "Docker, Jenkins, GitHub Actions"), ("Design", "Figma, Excalidraw")],
    lh="Languages", langs=[("Macedonian", "Native"), ("English", "C2"), ("German", "B1")],
    hh="Building something? Write to me.", hp="Tell me what you’re building and which layer needs work. English, Macedonian or German all work.",
),
"mk": dict(
    name="Димитрија<br>Тимески", plain="Димитрија Тимески",
    title="Димитрија Тимески, full-stack програмер во Скопје",
    desc="Full-stack програмер во Скопје: Flutter, React, Java Spring Boot, Oracle и PostgreSQL. Аптекарска апликација, веб-продавница и самонаплата во продукција.",
    nav=[("#work", "Работа"), ("#travel", "Патувања"), ("#contact", "Контакт")], other="English", skip="Оди на содржината",
    lead="Full-stack програмер од Скопје. Ја градам апликацијата во рацете на корисникот, сервисот зад неа и базата под нив.",
    email="Пиши ми", cv="Преземи CV", portrait="Димитрија Тимески насмеан, гледа нагоре, под зелена лоза",
    facts=[("Самонаплата, во продукција", "Апликација што ја изработив за Зегин додека работев во Kiimo."), ("Аптекарска апликација", "Мобилната апликација на Зегин, на App Store и Google Play."), ("Апликација за јазици", "MKLearner, мојата дипломска работа, на Amazon Appstore.")],
    fh="Изостри го секој слој", fp="Повеќето функционалности минуваат низ сите слоеви на еден производ. Заврти го прстенот и види ги четирите во кои работам.",
    ring="Растојание на фокус",
    layers=[("Телефон", "Flutter. Корисничката апликација на Зегин и мобилен админ-панел."), ("Интерфејс", "React и Angular. Веб-продавница и интерни деловни алатки."), ("Сервис", "Java и Spring Boot. REST API, onion архитектура, JUnit."), ("База", "Oracle и PostgreSQL. Шемите и SQL-барањата под сè.")],
    note="Кодот на плочите е напишан за оваа страница и не е код од клиент.",
    appalt="Апликацијата на Зегин отворена на телефон на штандот на конференцијата",
    wh="Софтвер што се користи",
    z=("Зегин: аптекарска апликација, веб-продавница и админ-панел", ["Во Зегин ги развивам и одржувам мобилната апликација и платформата за е-трговија. Дизајнирам и градам и интерни апликации, меѓу кои и мобилен админ-панел.", "Во ноември 2026 ја претставивме апликацијата на Конференцијата за е-трговија во Скопје, каде што им ја покажав на посетителите и собирав повратни информации."], [("Период", "февруари 2026 до денес"), ("Технологии", "Flutter, React, Java Spring Boot, Oracle, PostgreSQL")], "Банерот на Зегин за мобилната апликација, со ознаки за App Store и Google Play"),
    k=("Kiimo: самонаплата што профункционира", ["Kiimo беше надворешен партнер на Зегин. Таму изработив апликација за самонаплата што беше пуштена во продукција.", "Паралелно ги одржував, рефакторирав и проширував постојните апликации и собирав повратни информации директно од клиентот."], [("Период", "јули 2024 до декември 2025")]),
    till=["Самонаплата", ("Интерфејс", "React, Angular"), ("Сервис", "Java Spring Boot"), ("База", "Oracle SQL"), ("Статус", "Во продукција")],
    m=("MKLearner: македонски јазик, од телефон", ["Македонскиот често го нема во големите апликации за јазици. За дипломската работа изработив апликација што го учи, со мапа на нивоа, дневни низи, табела на натпреварувачи и квизови генерирани преку OpenAI API."], [("Кога", "Одбрането во декември 2024"), ("Технологии", "Flutter, Firebase, Python, OpenAI API")], "Види ја на Amazon Appstore", "Димитрија ја претставува MKLearner на одбраната на дипломската работа"),
    mh="Помали проекти",
    more=[("Urban Nest", "Огласник за препродажба на мебел меѓу корисници. Python, Django, Bootstrap.", [("Отвори", "https://dimitrija.pythonanywhere.com/"), ("Код", GITHUB + "/urban-nest")]),
          ("PulseEco Forecaster", "Прогноза на загаденоста на воздухот како веб-апликација. Python, Streamlit.", [("Отвори", "https://air-forecasting-app.streamlit.app/"), ("Код", GITHUB + "/eestec-challenge")]),
          ("Предвидување цени на храна", "Модели за машинско учење, во соработка со ФАО при Обединетите нации. Python.", []),
          ("Online IT Store", "Продавница за компјутери и техника. C#, ASP.NET, Bootstrap.", [("Код", GITHUB + "/online-it-store")]),
          ("Galaxy Invaders", "Аркадна игра во прелистувач. JavaScript.", [("Играј", "https://dimitrijat.github.io/galaxy-invaders")])],
    th="Фокус, подалеку", tp="Кога не градам софтвер, патувам со фотоапарат. Фотографиите се подредени по растојание од дома, како ознаките на објектив: најблиското прво, бесконечноста на крај.",
    insta="Повеќе на Instagram", camalt="Димитрија фотографира снежни планини и езеро", km="км", strip="Фотографии од патувања по растојание од Скопје",
    moon=("Месечината", "Четири црно-бели ленти: пешачки премин, птици, ѕвезди и Месечината"),
    bh="Биографија", eh="Искуство и образование",
    time=[("Февруари 2026 до денес", "Зегин", "Програмер"), ("Јули 2024 до декември 2025", "Kiimo", "Full-stack програмер"), ("2020 до 2024", "Факултет за информатички науки и компјутерско инженерство, Скопје", "Дипломиран инженер, насока Примена на информациски технологии. Просек 8,92 од 10."), ("2015 до 2019", "СЕТУ „Михајло Пупин“, Скопје", "Електротехничар за компјутерска техника и автоматика")],
    sh="Алатки", tools=[("Бекенд", "Java, Spring Boot"), ("Мобилно", "Flutter, Dart"), ("Веб", "React, MUI, Angular"), ("Податоци", "Oracle, PL/SQL, PostgreSQL"), ("Тестирање", "JUnit, Selenium"), ("Испорака", "Docker, Jenkins, GitHub Actions"), ("Дизајн", "Figma, Excalidraw")],
    lh="Јазици", langs=[("Македонски", "Мајчин"), ("Англиски", "C2"), ("Германски", "B1")],
    hh="Градите нешто? Пишете ми.", hp="Кажете ми што градите и кој слој бара работа. Може на македонски, англиски или германски.",
),
}

# <i> marks keywords, <u> marks strings and names
CODE = ["""<i>function</i> <u>Basket</u>({ items }) {
  <i>const</i> total = useTotal(items);

  <i>return</i> (
    &lt;<u>Panel</u>&gt;
      {items.map(item =&gt; (
        &lt;<u>Line</u> key={item.id}
              {...item} /&gt;
      ))}
      &lt;<u>Pay</u> amount={total} /&gt;
    &lt;/<u>Panel</u>&gt;
  );
}""", """<i>@RestController</i>
<i>class</i> <u>CheckoutController</u> {

  <i>private final</i> Checkout till;

  <i>@PostMapping</i>(<u>"/orders"</u>)
  Receipt pay(<i>@Valid @RequestBody</i>
              Basket basket) {
    <i>return</i> till.complete(basket);
  }
}""", """<i>SELECT</i> p.name,
       s.quantity
<i>FROM</i>   product p
<i>JOIN</i>   stock s
  <i>ON</i>   s.product_id = p.id
<i>WHERE</i>  p.barcode = <u>:barcode</u>
  <i>AND</i>  s.quantity &gt; 0
<i>FOR UPDATE OF</i> s.quantity;"""]


def distance(lat, lon):
    a, b, c, d = map(math.radians, (*SKOPJE, lat, lon))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def webp_size(path):
    b = path.read_bytes()  # lossy VP8 files, as this site uses
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def page(lang):
    t, up = T[lang], "" if lang == "en" else "../"
    A = up + "assets"
    e = escape
    other = "mk/" if lang == "en" else "../"
    url = SITE + ("" if lang == "en" else "mk/")

    def img(name, widths, sizes, alt, extra='loading="lazy" decoding="async"'):
        w, h = webp_size(ROOT / f"assets/img/{name}-{widths[-1]}.webp")
        srcset = ", ".join(f"{A}/img/{name}-{x}.webp {webp_size(ROOT / f'assets/img/{name}-{x}.webp')[0]}w" for x in widths)
        return f'<img src="{A}/img/{name}-{widths[-1]}.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {extra}>'

    def photo(name, alt):
        w, h = webp_size(ROOT / f"assets/travel/{name}.webp")
        return f'<img src="{A}/travel/{name}.webp" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'

    paras = lambda ps: "".join(f"<p>{e(p)}</p>" for p in ps)
    dl = lambda rows: "<dl>" + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in rows) + "</dl>"
    stops = sorted((distance(la, lo), f, en if lang == "en" else mk) for f, la, lo, en, mk in PLACES)
    strip = "".join(f'<li>{photo(f, alt)}<span class="scale"></span><b>{round(d, -1):.0f} {t["km"]}</b><span class="pl">{e(pl)}</span></li>' for d, f, (pl, alt) in stops)
    strip += f'<li>{photo("monochrome", t["moon"][1])}<span class="scale"></span><b>∞</b><span class="pl">{t["moon"][0]}</span></li>'
    planes = f'<div class="plane" style="--i:0">{img("zegin-app", [480, 900], "(max-width:860px) 70vw, 33vw", t["appalt"])}</div>'
    planes += "".join(f'<div class="plane" style="--i:{i}" aria-hidden="true"><pre>{c}</pre></div>' for i, c in enumerate(CODE, 1))
    person = {"@context": "https://schema.org", "@type": "Person", "name": t["plain"], "jobTitle": "Full-stack developer", "url": SITE,
              "image": SITE + "assets/img/portrait-800.webp", "email": "mailto:" + EMAIL, "address": {"@type": "PostalAddress", "addressLocality": "Skopje", "addressCountry": "MK"},
              "alumniOf": "Faculty of Computer Science and Engineering, Skopje", "knowsAbout": ["Java", "Spring Boot", "Flutter", "React", "Angular", "Oracle", "PostgreSQL"],
              "knowsLanguage": ["mk", "en", "de"], "sameAs": [LINKEDIN, GITHUB, INSTAGRAM]}
    css = re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", (ROOT / "src/style.css").read_text())).replace("ASSETS", A)
    sub = "latin" if lang == "en" else "cyrillic"
    links = f'<a href="{LINKEDIN}">LinkedIn</a><a href="{GITHUB}">GitHub</a><a href="{INSTAGRAM}">Instagram</a>'
    z, ki, m = t["z"], t["k"], t["m"]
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
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0f3a2c">
<link rel="icon" href="{A}/favicon.svg" type="image/svg+xml">
<link rel="preload" as="font" type="font/woff2" crossorigin href="{A}/fonts/sofia-sans-extra-condensed-{sub}-wght-normal.woff2">
<link rel="preload" as="font" type="font/woff2" crossorigin href="{A}/fonts/sofia-sans-{sub}-wght-normal.woff2">
<style>{css}</style>
<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
<script defer src="{A}/main.js"></script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="hero">
<nav class="top">{"".join(f'<a href="{h}">{n}</a>' for h, n in t["nav"])}<a class="lang" href="{other}" hreflang="{"mk" if lang == "en" else "en"}" lang="{"mk" if lang == "en" else "en"}">{t["other"]}</a></nav>
<div class="say"><h1>{t["name"]}</h1><p>{e(t["lead"])}</p><div class="acts"><a class="btn" href="mailto:{EMAIL}">{t["email"]}</a><a class="btn ghost" href="{up}CV.pdf">{t["cv"]}</a></div></div>
<div class="pic">{img("portrait", [480, 800], "(max-width:860px) 100vw, 46vw", t["portrait"], 'fetchpriority="high"')}</div>
</header>
<main id="main">
<div class="facts"><ul class="wrap">{"".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in t["facts"])}</ul></div>

<section class="focus band" style="--f:0;--gap:clamp(150px,24vw,330px)"><div class="wrap">
<header><h2>{t["fh"]}</h2><p>{e(t["fp"])}</p></header>
<div class="stage">{planes}</div>
<div class="ring"><div class="knurl"></div><div class="marks" aria-hidden="true">{"".join(f'<span style="--i:{i}">{a}</span>' for i, (a, _) in enumerate(t["layers"]))}</div><div class="needle"></div><input type="range" min="0" max="3" step="1" value="0" aria-label="{t["ring"]}"></div>
<div class="layers">{"".join(f'<button type="button" aria-pressed="{str(i == 0).lower()}"><b>{a}</b><span>{e(b)}</span></button>' for i, (a, b) in enumerate(t["layers"]))}</div>
<p class="note">{e(t["note"])}</p>
</div></section>

<section class="band" id="work"><div class="wrap">
<h2>{t["wh"]}</h2>
<article class="case c1">{img("zegin-banner", [480, 800], "(max-width:860px) 90vw, 48vw", z[3])}<div><h3>{e(z[0])}</h3>{paras(z[1])}{dl(z[2])}</div></article>
<article class="case c2"><div><h3>{e(ki[0])}</h3>{paras(ki[1])}{dl(ki[2])}</div><div class="till"><ol><li>{t["till"][0]}</li>{"".join(f"<li><span>{a}</span><span>{b}</span></li>" for a, b in t["till"][1:])}</ol></div></article>
<article class="case c3">{img("mklearner", [720, 1400], "(max-width:1360px) 90vw, 1240px", m[4])}<div class="txt"><h3>{e(m[0])}</h3><div>{paras(m[1])}<p><a href="https://www.amazon.com/Dimitrija-MKLearner/dp/B0CX4DWKSR">{m[3]}</a></p><br>{dl(m[2])}</div></div></article>
<div class="more"><h3>{t["mh"]}</h3><ul>{"".join(f'<li><b>{e(n)}</b><span>{e(d)}</span><span>{"".join(f"""<a href="{u}" aria-label="{a}: {e(n)}">{a}</a>""" for a, u in ls)}</span></li>' for n, d, ls in t["more"])}</ul></div>
</div></section>

<section class="travel band" id="travel">
<div class="wrap"><header><div><h2>{t["th"]}</h2><p>{e(t["tp"])}</p><a class="btn ghost" href="{INSTAGRAM}">{t["insta"]}</a></div>{photo("camera", t["camalt"])}</header></div>
<ul class="strip" tabindex="0" aria-label="{t["strip"]}">{strip}</ul>
</section>

<section class="band"><div class="wrap bg">
<h2>{t["bh"]}</h2>
<div><section><h3>{t["eh"]}</h3><ul class="time">{"".join(f"<li><span>{a}</span><div><b>{e(b)}</b><br>{e(c)}</div></li>" for a, b, c in t["time"])}</ul></section>
<section><h3>{t["sh"]}</h3>{dl(t["tools"])}</section>
<section><h3>{t["lh"]}</h3>{dl(t["langs"])}</section></div>
</div></section>

<section class="hire band" id="contact"><div class="wrap">
<h2>{t["hh"]}</h2><p>{e(t["hp"])}</p>
<a class="mail" href="mailto:{EMAIL}">{EMAIL.replace("@", "<wbr>@")}</a>
<div class="acts"><a class="btn" href="{LINKEDIN}">LinkedIn</a><a class="btn ghost" href="{up}CV.pdf">{t["cv"]}</a></div>
</div></section>
</main>
<footer><div class="wrap"><span>© 2026 {t["plain"]}</span>{links}</div></footer>
</body>
</html>
"""


def cv():
    """A4 CV from the same facts as the page. src/cv.mjs prints it to CV.pdf."""
    t, e = T["en"], escape
    F = "../assets/fonts/sofia-sans"
    job = lambda c, ps=None: f"<section><h3>{e(c[0])}</h3>" + "".join(f"<p>{e(p)}</p>" for p in c[1]) + "<p class=s>" + ". ".join(f"{e(a)}: {e(b)}" for a, b in c[2]) + "</p></section>"
    rows = lambda r: "".join(f"<p><b>{e(a)}</b><br>{e(b)}</p>" for a, b in r)
    edu = "".join(f"<p><b>{e(b)}</b><br>{e(c)}<br><span class=s>{e(a)}</span></p>" for a, b, c in t["time"][2:])
    more = "".join(f"<p><b>{e(n)}.</b> {e(d)}</p>" for n, d, _ in t["more"][:3])
    k = ("Full-stack software developer, Kiimo", t["k"][1], t["k"][2] + [("Built with", "React, Angular, Java Spring Boot, Oracle SQL")])
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>CV, {t["plain"]}</title><style>
@font-face{{font-family:S;src:url({F}-latin-wght-normal.woff2);font-weight:1 1000}}@font-face{{font-family:X;src:url({F}-extra-condensed-latin-wght-normal.woff2);font-weight:1 1000}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:10.4pt/1.42 S;color:#101916;-webkit-print-color-adjust:exact}}
header{{background:#0f3a2c;color:#fff;padding:13mm 16mm 10mm;display:grid;grid-template-columns:1fr auto;align-items:end}}h1{{font:850 47pt/.86 X;margin:0 0 3mm}}header p{{margin:0}}header a{{color:#fff;text-decoration:none;display:block}}
main{{display:grid;grid-template-columns:1fr 58mm;gap:12mm;padding:9mm 16mm}}h2{{font:800 19pt/1 X;margin:0 0 3mm;color:#0f3a2c}}h3{{font:800 15pt/1.05 X;margin:0 0 1.5mm}}p{{margin:0 0 2mm}}section{{margin-bottom:5mm}}.s{{color:#4b5a53}}
</style><header><div><h1>{t["name"]}</h1><p>Full-stack software developer, Skopje</p></div><div><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+38975218410">+389 75 218 410</a><a href="{SITE}">dimitrijat.github.io/personal-website</a><a href="{LINKEDIN}">LinkedIn: dimitrija-timeski</a><a href="{GITHUB}">github.com/DimitrijaT</a></div></header>
<main><div><h2>Experience</h2>{job(("Software programmer, Zegin", *t["z"][1:]))}{job(k)}<h2>Projects</h2>{job(("MKLearner, degree thesis", *t["m"][1:]))}{more}</div>
<div><section><h2>Tools</h2>{rows(t["tools"])}</section><section><h2>Education</h2>{edu}</section><section><h2>Languages</h2><p>{"<br>".join(f"{a}, {b}" for a, b in t["langs"])}</p></section></div></main></html>"""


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
