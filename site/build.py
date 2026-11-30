#!/usr/bin/env python3
"""Сборка сайта.

    python3 build.py            черновик для владелицы: index.html с местами под фото
    python3 build.py --public   версия для публикации: папка dist/

Тексты разделов — в src/template.html. Цены, вопросы, ссылки, фото,
портфолио и отзывы — в content.json.
"""
import json
import math
import re
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = "--public" in sys.argv
C = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))


# ── рисованные линии: глаз и ресницы ────────────────────────────────────────
def bez(p, t):
    u = 1 - t
    return tuple(u**3*p[0][i] + 3*u*u*t*p[1][i] + 3*u*t*t*p[2][i] + t**3*p[3][i] for i in (0, 1))


def tan(p, t):
    u = 1 - t
    d = [3*u*u*(p[1][i]-p[0][i]) + 6*u*t*(p[2][i]-p[1][i]) + 3*t*t*(p[3][i]-p[2][i]) for i in (0, 1)]
    n = math.hypot(*d) or 1
    return d[0]/n, d[1]/n


UPPER = ((110, 205), (190, 108), (370, 92), (492, 188))
LOWER = ((110, 205), (200, 272), (385, 280), (492, 188))


def lashes(curve, side, count, base, extra, start=.06, end=.985, drift=.55, seed=0.0):
    out = []
    for i in range(count):
        t = start + (end - start) * i / (count - 1)
        x, y = bez(curve, t)
        tx, ty = tan(curve, t)
        nx, ny = (ty, -tx) if side == "up" else (-ty, tx)
        swell = math.sin(math.pi * min(t / 1.4, 1)) ** 1.6          # длиннее к внешнему углу
        jitter = 1 + .2 * math.sin(i * 2.7 + seed) + .12 * math.sin(i * 7.1 + seed)
        ln = (base + extra * swell) * jitter
        lean = (t - .36) * 1.5                                      # веер: внутри к носу, снаружи к виску
        sign = -1 if side == "up" else 1
        # мягкий изгиб: корень идёт от века, кончик подкручивается
        c1x = x + nx * ln * .42 + tx * lean * ln * .12
        c1y = y + ny * ln * .42 + ty * lean * ln * .12
        c2x = x + nx * ln * .62 + tx * lean * ln * .48
        c2y = y + ny * ln * .62 + ty * lean * ln * .48
        ex = x + nx * ln * .66 + tx * lean * ln * .8
        ey = y + ny * ln * .66 + ty * lean * ln * .8 + sign * ln * .24
        out.append(f'<path class="ln" pathLength="1" d="M{x:.1f} {y:.1f}C{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {ex:.1f} {ey:.1f}"/>')
    return "".join(out)


def lid(curve):
    a, b, c, d = curve
    return f"M{a[0]} {a[1]}C{b[0]} {b[1]} {c[0]} {c[1]} {d[0]} {d[1]}"


def iris(uid):
    closed = lid(UPPER) + f"C{LOWER[2][0]} {LOWER[2][1]} {LOWER[1][0]} {LOWER[1][1]} {LOWER[0][0]} {LOWER[0][1]}Z"
    spokes = "".join(
        f'<path d="M{300+27*math.cos(a):.1f} {188+27*math.sin(a):.1f}L{300+(52+6*math.sin(5*a))*math.cos(a):.1f} {188+(52+6*math.sin(5*a))*math.sin(a):.1f}"/>'
        for a in (i * math.tau / 54 for i in range(54)))
    return (f'<clipPath id="{uid}"><path d="{closed}"/></clipPath>'
            f'<g clip-path="url(#{uid})"><circle cx="300" cy="188" r="64"/>'
            f'<g class="hair-fine">{spokes}</g><circle class="pupil" cx="300" cy="188" r="23"/>'
            f'<circle class="glint" cx="316" cy="171" r="8"/></g>')


def eye_plate():
    guides = ('<path d="M40 197H560M110 40V320M300 24V336M492 40V320"/>'
              '<ellipse cx="300" cy="188" rx="238" ry="150"/>')
    hair = "".join(f'<path d="M{44+i*9} 22C{-2+i*11} 120 {80+i*6} 210 {22+i*10} 342"/>' for i in range(5))
    fabric = ('<path d="M390 318C440 352 500 300 580 330M402 332C455 366 512 318 578 346'
              'M420 346C462 372 505 340 560 358"/>')
    shadow = "M110 205C150 80 385 40 515 150C490 168 492 180 492 188C370 92 190 108 110 205Z"
    return (
        '<svg class="eye draw" viewBox="0 0 600 370" role="img" aria-label="Линейная схема глаза с факторами моделирования">'
        f'<g data-part="proportions" class="p-guides">{guides}</g>'
        f'<g data-part="hair" class="p-soft">{hair}</g>'
        f'<g data-part="makeup" class="p-shadow"><path d="{shadow}"/></g>'
        f'<g data-part="style" class="p-soft">{fabric}</g>'
        f'<g data-part="anatomy" class="p-lid"><path class="ln" pathLength="1" d="{lid(UPPER)}"/><path class="ln" pathLength="1" d="{lid(LOWER)}"/>{iris("irisA")}</g>'
        f'<g data-part="lashes" class="p-lash">{lashes(UPPER,"up",46,17,34)}{lashes(LOWER,"down",24,8,11,.14,.96,.7,2.0)}</g>'
        '</svg>')


def eye_accent():
    return (
        '<svg class="eye eye--accent" viewBox="40 20 520 350" role="img" aria-label="Схема: акценты верхних и нижних ресниц">'
        f'<g class="p-lid"><path d="{lid(UPPER)}"/><path d="{lid(LOWER)}"/>{iris("irisB")}</g>'
        f'<g class="p-lash">{lashes(UPPER,"up",52,19,38)}</g>'
        f'<g class="p-lower-natural">{lashes(LOWER,"down",18,6,7,.18,.94,.6,4.0)}</g>'
        f'<g class="p-lower-added">{lashes(LOWER,"down",28,11,18,.12,.975,.8,1.2)}</g>'
        '<g class="a-upper"><path d="M500 150Q530 140 556 146"/><path d="M545 138L558 146L546 154"/></g>'
        '<g class="a-lower"><path d="M300 306V348"/><path d="M292 338L300 350L308 338"/></g>'
        '</svg>')


# ── медиа ───────────────────────────────────────────────────────────────────
def has(src):
    return bool(src) and (ROOT / "media" / src).is_file()


def img(src, alt, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="media/{escape(src)}" alt="{escape(alt or "")}" {load}>'


def placeholder(note):
    curve = ((20, 20), (55, 58), (125, 58), (160, 20))
    motif = f'<svg viewBox="0 0 180 90" aria-hidden="true"><path d="{lid(curve)}"/>{lashes(curve,"down",17,6,12,.06,.95,.8,3.0)}</svg>'
    return f'<div class="ph">{motif}<span><i>фото</i><br>{escape(note)}</span></div>'


def slot(name, cls):
    p = C["photos"].get(name, {})
    if has(p.get("src")):
        return f'<figure class="shot {cls}">{img(p["src"], p.get("alt"), name == "hero")}</figure>'
    if PUBLIC:
        return ""
    return f'<figure class="shot shot--empty {cls}">{placeholder(p.get("note", name))}</figure>'


def portfolio_section():
    items = [w for w in C["portfolio"] if not PUBLIC or has(w.get("src"))]
    works = []
    for i, w in enumerate(items):
        if has(w.get("src")):
            media = (f'<button type="button" class="work__open" data-zoom aria-label="Увеличить: {escape(w["title"])}">'
                     f'{img(w["src"], w.get("alt"))}</button>')
            empty = ""
        else:
            media, empty = placeholder(f'{w["title"]} · {w["detail"].lower()}'), " shot--empty"
        works.append(f'<figure class="work work--{i % 5 + 1}"><div class="shot{empty}">{media}</div>'
                     f'<figcaption><i>{escape(w["title"])}</i><span>{escape(w["detail"])}</span></figcaption></figure>')
    cases = "".join(case(c) for c in C["cases"])
    if not works and not cases:
        return ""
    grid = f'<div class="spread">{"".join(works)}</div>' if works else ""
    return ('<section class="portfolio section" id="portfolio" aria-labelledby="portfolio-title">'
            '<h2 id="portfolio-title" class="h2">Индивидуальность <em>в каждом образе</em></h2>'
            f'{grid}{cases}</section>')


def case(c):
    b, a = c.get("before", {}), c.get("after", {})
    ready = has(b.get("src")) and has(a.get("src"))
    steps = [("Запрос клиентки", "request"), ("Исходные данные", "given"),
             ("Моделирование и обоснование", "solution"), ("Результат", "result")]
    if PUBLIC and not ready:
        return ""
    before = img(b["src"], b.get("alt") or "До") if has(b.get("src")) else placeholder("кадр «до»")
    after = img(a["src"], a.get("alt") or "После") if has(a.get("src")) else placeholder("кадр «после»")
    items = "".join(
        f'<li><h4><i>{t}</i></h4><p>{escape(c.get(k) or "заполнить после отбора работ")}</p></li>'
        for t, k in steps if c.get(k) or not PUBLIC)
    story = f'<ol class="thread">{items}</ol>' if items else ""
    return ('<div class="case">'
            '<div class="compare" data-compare>'
            f'<div class="compare__layer compare__after{"" if has(a.get("src")) else " shot--empty"}">{after}</div>'
            f'<div class="compare__layer compare__before{"" if has(b.get("src")) else " shot--empty"}">{before}</div>'
            '<svg class="compare__edge" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path/></svg>'
            '<span class="compare__tag compare__tag--l"><i>до</i></span><span class="compare__tag compare__tag--r"><i>после</i></span>'
            '<span class="compare__knob" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/></svg></span>'
            '<input type="range" min="0" max="100" value="50" aria-label="Сравнение до и после: положение границы">'
            f'</div>{story}</div>')


def complex_pair():
    a, b = slot("complex_a", "pair__a"), slot("complex_b", "pair__b")
    if PUBLIC and not (a and b):
        return ""
    wrap = lambda s, t: f'<div class="pair__item">{s}<p><i>{t}</i></p></div>'
    return (f'<div class="pair">{wrap(a, "Верхнее наращивание")}{wrap(b, "Верхнее и нижнее")}'
            '<p class="pair__note">Одна модель</p></div>')


def reviews_section():
    items = C.get("reviews") or []
    link = C["links"].get("reviews")
    if PUBLIC and not items and not link:
        return ""
    if items:
        body = "".join(
            f'<figure class="review"><blockquote><p>{escape(r["text"])}</p></blockquote>'
            f'<figcaption><i>{escape(r["author"])}</i><span>{escape(r.get("source", ""))}</span></figcaption></figure>'
            for r in items)
    elif not PUBLIC:
        body = "".join('<figure class="review review--empty"><blockquote><p><i>Место для реального отзыва</i></p></blockquote>'
                       '<figcaption><span>после отбора и согласования с гостьей</span></figcaption></figure>' for _ in range(3))
    else:
        body = ""
    more = (f'<p class="reviews__more"><a class="textlink" href="{escape(link)}" target="_blank" rel="noopener">'
            'Все отзывы на Яндекс.Картах</a></p>') if link else ""
    return ('<section class="reviews section" id="reviews" aria-labelledby="reviews-title">'
            '<h2 id="reviews-title" class="h2">Впечатления <em>гостей</em></h2>'
            f'<div class="reviews__grid">{body}</div>{more}</section>')


# ── прайс, вопросы, кнопки ──────────────────────────────────────────────────
def dial(minutes):
    return ('<svg class="dial" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
            f'<circle class="dial__arc" cx="12" cy="12" r="9" pathLength="180" stroke-dasharray="{min(minutes,180)} 180"/></svg>')


def rows(items):
    return "".join(
        f'<li class="row"><span class="row__name">{escape(r["name"])}</span>'
        f'<span class="row__lead" aria-hidden="true"></span><span class="row__price">{escape(r["price"])}</span>'
        f'<span class="row__time">{dial(r["minutes"])}{escape(r["time"])}</span></li>' for r in items)


def flagship():
    f = C["prices"]["flagship"]
    return (f'<h3>{escape(f["name"])}</h3><p class="flagship__note"><i>{escape(f["note"])}</i></p>'
            f'<p class="flagship__price">{escape(f["price"])}</p>'
            f'<p class="flagship__time">{dial(f["minutes"])}{escape(f["time"])}</p>'
            f'{button("booking", "Записаться на визит", "btn btn--light")}')


def faq():
    eye = ('<svg class="qa__eye" viewBox="0 0 40 28" aria-hidden="true">'
           '<g class="shut"><path d="M4 11q16 13 32 0M9 15l-3 5M16 17.5l-1.5 6M24 17.5l1.5 6M31 15l3 5"/></g>'
           '<g class="open"><path d="M4 15q16-15 32 0q-16 13-32 0z"/><circle cx="20" cy="14.5" r="4.5"/>'
           '<path d="M10 10L7 5M17 7.8L16 2M24 7.8L25.500 2M31 10.500L34.500 6"/></g></svg>')
    return "".join(
        f'<details class="qa" name="faq"><summary>{eye}<span>{escape(x["q"])}</span><b aria-hidden="true"></b></summary>'
        f'<div class="qa__a">{"".join(f"<p>{escape(p)}</p>" for p in x["a"])}</div></details>' for x in C["faq"])


ARROW = '<svg viewBox="0 0 28 10" aria-hidden="true"><path d="M0 5h26M21 1l5 4-5 4"/></svg>'


def button(kind, label, cls="btn"):
    url = C["links"].get(kind)
    if url:
        return f'<a class="{cls}" href="{escape(url)}" target="_blank" rel="noopener">{label}{ARROW}</a>'
    return f'<button type="button" class="{cls}" data-pending="{kind}">{label}{ARROW}</button>'


# ── типографика: неразрывные пробелы после коротких слов и перед тире ───────
SHORT = r"(?<![\w-])(в|во|и|а|с|со|к|ко|о|об|у|на|не|по|из|за|от|до|для|без|но|я|мы|вы|ни|же|то|что|как|или)"


def typograf(html):
    parts = re.split(r"(<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>)", html)
    for i in range(0, len(parts), 2):
        s = parts[i]
        for _ in range(2):
            s = re.sub(SHORT + r" (?=\S)", "\\1\u00a0", s, flags=re.I)
        s = re.sub(r" —", "\u00a0—", s)
        s = re.sub(r"(\d) (?=(ч|мин|лет|₽|недел)|\d{3})", "\\1\u00a0", s)
        parts[i] = s
    return "".join(parts)


# ── сборка ──────────────────────────────────────────────────────────────────
def check_public():
    missing = []
    for key in ("booking", "telegram"):
        if not C["links"].get(key):
            missing.append(f"links.{key} — ссылка не указана")
    for key in ("hero", "about"):
        if not has(C["photos"][key].get("src")):
            missing.append(f"photos.{key}.src — нет файла в media/")
    if not any(has(w.get("src")) for w in C["portfolio"]):
        missing.append("portfolio — нужна хотя бы одна настоящая работа")
    if missing:
        sys.exit("Публичную версию собрать пока нельзя:\n  • " + "\n  • ".join(missing))


def build():
    if PUBLIC:
        check_public()
    domain = C.get("domain", "").rstrip("/")
    head = [] if PUBLIC else ['<meta name="robots" content="noindex,nofollow">']
    head += ['<meta property="og:type" content="website">', '<meta property="og:locale" content="ru_RU">',
             '<meta property="og:title" content="Адаптированное наращивание ресниц | Кристина Штепина">',
             '<meta property="og:description" content="Приватный кабинет на Парнасе. Услуги, стоимость и онлайн-запись">']
    if domain:
        head += [f'<link rel="canonical" href="{domain}/">', f'<meta property="og:url" content="{domain}/">']
        if has(C["photos"]["og"].get("src")):
            head.append(f'<meta property="og:image" content="{domain}/media/{C["photos"]["og"]["src"]}">')

    bar = (f'<div class="mobile-bar" data-mobile-bar>{button("booking", "Записаться на визит")}</div>'
           if C.get("mobile_booking_bar") else "")
    dialog = "" if PUBLIC else (
        '<dialog class="notice" data-notice><p class="notice__title"></p><p>Ссылка ещё не подключена. '
        'Добавьте её в content.json — запись сейчас не создаётся.</p>'
        '<form method="dialog"><button class="btn">Понятно</button></form></dialog>')
    route = C["links"].get("route")

    values = {
        "head_extra": "\n".join(head),
        "body_class": "is-public" if PUBLIC else "is-draft",
        "btn_header": button("booking", "Записаться на визит", "btn btn--small header__cta"),
        "btn_menu": button("booking", "Записаться на визит", "btn btn--light"),
        "btn_hero": button("booking", "Записаться на визит"),
        "btn_prices": button("booking", "Записаться на визит"),
        "btn_contact": button("booking", "Выбрать время визита", "btn btn--light"),
        "btn_telegram": button("telegram", "Связаться со мной", "btn btn--ghost"),
        "eye_plate": eye_plate(),
        "eye_accent": eye_accent(),
        "portfolio_section": portfolio_section(),
        "complex_pair": complex_pair(),
        "accent_third": escape(C["accents"]["third"]),
        "flagship": flagship(),
        "price_main": rows(C["prices"]["main"]),
        "price_corrections": rows(C["prices"]["corrections"]),
        "reviews_section": reviews_section(),
        "faq": faq(),
        "map_widget": escape(C["links"]["map_widget"]),
        "map_link": escape(C["links"]["map"]),
        "route_link": (f'<a class="textlink" href="{escape(route)}" target="_blank" rel="noopener">Построить маршрут</a>' if route else ""),
        "mobile_bar": bar,
        "draft_dialog": dialog,
    }

    html = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{slot:(\w+):([\w-]+)\}\}", lambda m: slot(m[1], m[2]), html)
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], html)
    if PUBLIC:
        if "<section class=\"portfolio" not in html:
            html = html.replace('<a href="#portfolio">Работы</a>', "")
        html = re.sub(r"<!--[\s\S]*?-->\n?", "", html)   # внутренние пометки не публикуются
    html = typograf(html)

    out = ROOT / "dist" if PUBLIC else ROOT
    if PUBLIC:
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(ROOT / "assets", out / "assets")
        shutil.copytree(ROOT / "media", out / "media", ignore=shutil.ignore_patterns(".*", "*.md"))
        robots = "User-agent: *\nAllow: /\n"
        if domain:
            robots += f"Sitemap: {domain}/sitemap.xml\n"
            (out / "sitemap.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                f"<url><loc>{domain}/</loc></url></urlset>\n", encoding="utf-8")
        (out / "robots.txt").write_text(robots, encoding="utf-8")
    (out / "index.html").write_text(html, encoding="utf-8")
    print("Готово:", out / "index.html")


if __name__ == "__main__":
    build()
