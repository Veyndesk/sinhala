#!/usr/bin/env python3
"""Builds the Sinhala Tools pages into docs/. Run: python3 scripts/build.py

Every page shares the header, footer, SEO + structured data, a "quick answer" summary
(for search engines and AI assistants), FAQ, and the tools grid.
"""
import html
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs"
BASE = "https://veyndesk.github.io/sinhala/"
UPDATED = "2026-12-10"
UPDATED_TXT = "December 2026"

TOOLS = [
    ("", "අ", "Singlish to Sinhala", "Type in English letters, get Sinhala Unicode as you type."),
    ("sinhala-keyboard/", "⌨", "Sinhala keyboard", "Tap Sinhala letters on screen. No install, works on any device."),
    ("fm-to-unicode/", "🔤", "FM Abhaya to Unicode", "Convert old FM / legacy font text into Unicode Sinhala."),
    ("sinhala-to-singlish/", "Aa", "Sinhala to Singlish", "Turn Sinhala Unicode into English letters (romanize)."),
    ("word-counter/", "#", "Sinhala word counter", "Count Sinhala words, letters, characters and sentences."),
]
SISTER = [("https://veyndesk.github.io/lk-calculators/", "🧮", "Sri Lanka calculators", "NIC birthday, salary and APIT, CEB bill, loan instalments."),
          ("https://veyndesk.github.io/Locationtracker/tools/", "📍", "Location tools", "Where am I, ZIP code, compass & Qibla, land area in perches."),
          ("https://veyndesk.github.io/device-test/", "✓", "Device tests", "Mic, webcam, speaker, keyboard, mouse and dead pixel tests.")]

LOGO = ('<svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#2f6bff"/>'
        '<text x="16" y="22" text-anchor="middle" font-size="19" font-weight="700" fill="#fff" '
        'font-family="Noto Sans Sinhala, Iskoola Pota, sans-serif">සි</text></svg>')
MOON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>')
GRID = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>')

CSS = """
@font-face{font-family:"Noto Sans Sinhala";font-weight:400;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2) format("woff2")}
@font-face{font-family:"Noto Sans Sinhala";font-weight:700;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-700-normal.woff2) format("woff2")}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Sinhala","Iskoola Pota",sans-serif}
.si{font-family:"Noto Sans Sinhala","Iskoola Pota","Nirmala UI",sans-serif}
textarea{font:inherit;font-size:18px;line-height:1.7;width:100%%;min-height:150px;padding:14px;border:1px solid var(--border);border-radius:14px;background:var(--surface-2);color:var(--text);resize:vertical}
textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.out{font-size:clamp(20px,4.6vw,26px);line-height:1.75;min-height:120px;white-space:pre-wrap;overflow-wrap:anywhere;padding:14px;border-radius:14px;background:var(--surface);border:1px dashed var(--border)}
.out:empty::before{content:attr(data-empty);color:var(--muted);font-size:16px}
.answer{border-left:4px solid var(--accent);background:var(--surface);border-radius:12px;padding:14px 16px;box-shadow:var(--shadow)}
.answer p{margin:0}
.map-table{width:100%%;border-collapse:collapse;font-size:15px}
.map-table th,.map-table td{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}
.map-table th{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.map-table td.si{font-size:22px}
.map-table code{font-size:14px}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.cols{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%%,300px),1fr))}
.updated{font-size:13px;color:var(--muted);margin:6px 0 0}
"""


def href(slug, depth):
    if slug.startswith("http"):
        return slug
    up = "../" * depth
    return up + slug if slug else (up or "./")


def tools_grid(current, depth, sister=True):
    items = TOOLS + (SISTER if sister else [])
    out = []
    for slug, icon, name, desc in items:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="tool" href="{href(slug, depth)}"{cur}><span class="ic si" aria-hidden="true">{icon}</span>'
                   f'<div><b>{html.escape(name)}</b><span>{html.escape(desc)}</span></div></a>')
    return '<div class="tools">' + "".join(out) + "</div>"


def node_convert(words, fn="toSinhala"):
    """Run the real engine so every example on the page is exactly what the tool outputs."""
    js = ("global.window={};global.document={addEventListener(){},documentElement:{dataset:{}}};"
          "global.localStorage={getItem(){return null},setItem(){}};global.matchMedia=()=>({matches:false});"
          f"require({json.dumps(str(ROOT / 'assets/sinhala.js'))});"
          f"process.stdout.write(JSON.stringify({json.dumps(words)}.map(w=>window.SI.{fn}(w))))")
    return json.loads(subprocess.check_output(["node", "-e", js]))


def mapping_tables():
    groups = [
        ("Vowels – ස්වර", [("a", "අ"), ("aa", "ආ"), ("A / ae", "ඇ"), ("Aa / aae", "ඈ"), ("i", "ඉ"), ("ii / I", "ඊ"), ("u", "උ"),
                           ("uu / U", "ඌ"), ("e", "එ"), ("ee / E", "ඒ"), ("ai", "ඓ"), ("o", "ඔ"), ("oo / O", "ඕ"), ("au", "ඖ"), ("R", "ඍ"), ("RR", "ඎ")]),
        ("Consonants – ව්‍යඤ්ජන", [("k", "ක"), ("kh", "ඛ"), ("g", "ග"), ("gh", "ඝ"), ("zg", "ඟ"), ("ch", "ච"), ("chh", "ඡ"), ("j", "ජ"),
                                   ("jh", "ඣ"), ("ny", "ඤ"), ("gn", "ඥ"), ("t", "ට"), ("T", "ඨ"), ("d", "ඩ"), ("D", "ඪ"), ("zD", "ඬ"), ("N", "ණ"),
                                   ("th", "ත"), ("Th", "ථ"), ("dh", "ද"), ("Dh", "ධ"), ("n", "න"), ("zd", "ඳ"), ("p", "ප"), ("ph", "ඵ"),
                                   ("b", "බ"), ("bh", "භ"), ("m", "ම"), ("zb", "ඹ"), ("y", "ය"), ("r", "ර"), ("l", "ල"), ("v / w", "ව"),
                                   ("sh", "ශ"), ("Sh", "ෂ"), ("s", "ස"), ("h", "හ"), ("L", "ළ"), ("f", "ෆ")]),
        ("Special – විශේෂ", [("x", "ං (anusvara / බිංදුව)"), ("H", "ඃ (visarga)"), ("consonant + r", "රකාරාංශය, e.g. kra → ක්‍ර"),
                             ("consonant + y", "යංශය, e.g. dhyaa → ද්‍යා"), ("consonant, no vowel", "හල් කිරීම, e.g. k → ක්"),
                             ("{text}", "keeps English as typed")]),
    ]
    out = []
    for title, rows in groups:
        body = "".join(f"<tr><td><code>{html.escape(k)}</code></td><td class=\"si\">{html.escape(v)}</td></tr>" for k, v in rows)
        out.append(f'<div class="card tablewrap"><div class="card-h"><h3 class="label si">{title}</h3></div>'
                   f'<table class="map-table"><thead><tr><th>Type</th><th>Get</th></tr></thead><tbody>{body}</tbody></table></div>')
    return '<div class="cols">' + "".join(out) + "</div>"


def examples_table():
    words = ["kohomadha", "aayuboovan", "sthuthiyi", "mama gedhara yanavaa", "shrii laxkaava", "sixhala",
             "vidhyaava", "prashnaya", "hazda", "ammaa", "Lamayaa", "{Facebook} eke"]
    got = node_convert(words)
    rows = "".join(f'<tr><td><code>{html.escape(w)}</code></td><td class="si">{html.escape(g)}</td></tr>' for w, g in zip(words, got))
    return ('<div class="card tablewrap"><div class="card-h"><h3 class="label">Examples – උදාහරණ</h3></div>'
            f'<table class="map-table"><thead><tr><th>You type</th><th>You get</th></tr></thead><tbody>{rows}</tbody></table></div>')


def page(p):
    slug, depth = p["slug"], (1 if p["slug"] else 0)
    up = "../" * depth
    url = BASE + slug
    faq = p.get("faq", [])
    graph = [
        {"@type": "WebApplication", "@id": url + "#app", "name": p["app_name"], "alternateName": p.get("alt_names", []),
         "url": url, "description": p["description"], "inLanguage": ["si", "en"],
         "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any (web browser)", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "dateModified": UPDATED,
         "featureList": p.get("features", []),
         "publisher": {"@type": "Organization", "name": "Veyndesk", "url": "https://veyndesk.github.io/", "sameAs": ["https://github.com/veyndesk"]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Sinhala Tools", "item": BASE}] + (
            [{"@type": "ListItem", "position": 2, "name": p["app_name"], "item": url}] if slug else [])},
    ]
    if p.get("steps"):
        graph.append({"@type": "HowTo", "name": p.get("steps_title", "How to use " + p["app_name"]),
                      "step": [{"@type": "HowToStep", "position": i, "name": t, "text": html.unescape(d)} for i, (t, d) in enumerate(p["steps"], 1)]})
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld = {"@context": "https://schema.org", "@graph": graph}

    steps = "".join(f'<div class="card"><h3><b>{i}</b>{html.escape(t)}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(p.get("steps", []), 1))
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)
    info = f'<div class="answer"><p><b>Quick answer:</b> {p["answer"]}</p><p class="updated">Updated {UPDATED_TXT} · Free · Works offline once loaded · Nothing is uploaded</p></div>'
    if steps:
        info += f'<div><h2>{html.escape(p.get("steps_title", "How to use it"))}</h2></div><div class="steps">{steps}</div>'
    info += p.get("extra", "")
    if faq_html:
        info += f'<div class="card faq"><h2 style="font-size:18px;margin:0 0 14px">Frequently asked questions – නිතර අසන ප්‍රශ්න</h2>{faq_html}</div>'
    info += '<div><h2>More free Sinhala tools</h2></div>' + tools_grid(slug, depth)
    crumbs = "" if not slug else f'<p class="crumbs"><a href="{up}">Sinhala Tools</a> › {html.escape(p["app_name"])}</p>'
    scripts = "".join(f'<script src="{up}{s}"></script>' for s in p.get("scripts", []))

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["description"])}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="si" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#f5f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website"><meta property="og:site_name" content="Veyndesk">
<meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["description"])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}og-image.png"><meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="si_LK">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="preload" href="{up}vendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/tools.css">
<style>{CSS % {"up": up}}{p.get("css", "")}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{up or './'}">{LOGO}<span>Sinhala Tools<small>by Veyndesk</small></span></a>
    <div class="spacer"></div>
    <a class="btn small-btn" href="{up or './'}#tools" aria-label="All Sinhala tools">{GRID}<span>Tools</span></a>
    <button class="icon-btn" id="themeBtn" aria-label="Toggle dark mode">{MOON}</button>
  </div>
</header>
<main class="wrap">
  {crumbs}
  <div class="hero"><h1>{p["h1"]}</h1><p>{p["intro"]}</p></div>
  {p["body"]}
  <section class="info" id="tools">{info}</section>
</main>
<footer>
  <div class="wrap">
    <span>© <span id="year"></span> <a href="https://veyndesk.github.io/">Veyndesk</a></span>
    <a href="{up or './'}">Sinhala Tools</a>
    <a href="https://veyndesk.github.io/Locationtracker/tools/">Location tools</a>
    <a href="https://github.com/veyndesk/sinhala" rel="noopener">Source on GitHub</a>
    <span>Your text never leaves your device.</span>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/sinhala.js"></script>
{scripts}
<script>
{p.get("js", "")}
</script>
</body>
</html>
"""


COMMON_ACTIONS = """
<div class="row" style="margin-top:12px">
  <button class="primary" id="copyBtn">📋 Copy Sinhala</button>
  <a class="btn wa" id="waBtn" target="_blank" rel="noopener">WhatsApp</a>
  <button id="dlBtn">⬇ Download .txt</button>
  <button id="clearBtn">Clear</button>
</div>"""

PAGES = []

# ------------------------------------------------------------------ Singlish -> Sinhala (home)
PAGES.append(dict(
    slug="", app_name="Singlish to Sinhala converter",
    alt_names=["Sinhala typing online", "English to Sinhala typing", "සිංහල ටයිපින්"],
    title="Singlish to Sinhala Converter – Sinhala Typing Online",
    description="Type Sinhala online with English letters. Free Singlish to Sinhala Unicode converter that works as you type, with copy, WhatsApp and download. සිංහල ටයිප් කරන්න.",
    h1='Singlish to Sinhala typing <span class="si" style="color:var(--muted);font-weight:600">· සිංහල ටයිපින්</span>',
    intro='Type Sinhala words with English letters and get Sinhala Unicode instantly. Copy it into Facebook, WhatsApp, Word or anywhere. <span class="si">ඉංග්‍රීසි අකුරෙන් ටයිප් කරන්න, සිංහලෙන් ලැබෙනවා.</span>',
    features=["Live Singlish to Sinhala Unicode as you type", "Rakaransaya and yansaya", "Copy, WhatsApp share and .txt download", "Full key mapping table", "Works offline, no ads"],
    body="""
<div class="grid2">
  <div class="card">
    <label class="label" for="in">Type in English letters (Singlish)</label>
    <textarea id="in" style="margin-top:8px" placeholder="e.g. kohomadha oyaata? mama hoxdhin innavaa." autocapitalize="off" autocomplete="off" autocorrect="off" spellcheck="false"></textarea>
    <p class="msg">Tip: <code>dh</code> = ද, <code>d</code> = ඩ, <code>th</code> = ත, <code>t</code> = ට, <code>x</code> = ං, <code>{English}</code> stays English. <a href="#keys">See all keys</a></p>
  </div>
  <div class="card">
    <div class="label">Sinhala Unicode</div>
    <div class="out si" id="out" lang="si" style="margin-top:8px" data-empty="ඔබේ සිංහල අකුරු මෙතන පෙනේවි…"></div>""" + COMMON_ACTIONS + """
  </div>
</div>""",
    js=r"""
const { $, copy, download, draft } = UI;
const inp = $('in'), out = $('out');
function run() { out.textContent = SI.toSinhala(inp.value); $('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(out.textContent); }
draft('si-singlish', inp); inp.addEventListener('input', run); run();
$('copyBtn').addEventListener('click', () => copy(out.textContent, 'Sinhala text'));
$('dlBtn').addEventListener('click', () => out.textContent && download(out.textContent, 'sinhala.txt'));
$('clearBtn').addEventListener('click', () => { inp.value = ''; inp.dispatchEvent(new Event('input')); inp.focus(); });
""",
    answer="Singlish is Sinhala written with English (Latin) letters, such as <code>kohomadha</code> for <span class=\"si\">කොහොමද</span>. Type Singlish in the box and this tool converts it to standard Sinhala Unicode as you type, so you can paste it anywhere. Use <code>dh</code> for ද and <code>d</code> for ඩ, <code>th</code> for ත and <code>t</code> for ට, and <code>x</code> for ං.",
    steps=[("Type with English letters", "Write the word the way it sounds, e.g. <code>mama gedhara yanavaa</code>."),
           ("See Sinhala instantly", "The Sinhala Unicode appears on the right (below on a phone) while you type."),
           ("Copy or share", "Tap Copy, send it straight to WhatsApp, or download it as a text file.")],
    steps_title="How to type Sinhala with English letters",
    extra='<div id="keys"><h2>Singlish key map – ටයිප් කරන ආකාරය</h2><p class="lead muted" style="margin:4px 0 0">Every key this converter understands. Capital letters matter: <code>t</code> ට, <code>T</code> ඨ; <code>n</code> න, <code>N</code> ණ.</p></div>'
          + "%%EXAMPLES%%" + "%%MAPPING%%",
    faq=[("How do I type Sinhala on a computer without a Sinhala keyboard?", "Use this page. Type the Sinhala word with English letters (Singlish) and copy the Sinhala Unicode result. Nothing needs to be installed."),
         ("How do I type ද and ඩ, or ත and ට?", "Type dh for ද and d for ඩ. Type th for ත and t for ට. This follows how the sounds are written in English."),
         ("How do I type ශ්‍රී, ක්‍ර or ද්‍ය?", "Put r or y straight after a consonant and before the vowel. shrii gives ශ්‍රී, kra gives ක්‍ර and dhyaa gives ද්‍යා."),
         ("How do I type ං (bindu) as in සිංහල?", "Type x. sixhala gives සිංහල and laxkaava gives ලංකාව."),
         ("Can I paste the Sinhala text on Facebook and WhatsApp?", "Yes. The output is standard Sinhala Unicode, so it works on Facebook, WhatsApp, Word, Google Docs and websites."),
         ("Is this the same as Helakuru or Wijesekara typing?", "No. Wijesekara is a Sinhala keyboard layout and Helakuru is a keyboard app. This tool is a phonetic Singlish converter in the browser, with no app to install."),
         ("Is my text sent anywhere?", "No. The conversion runs in your browser and your text is never uploaded.")],
))

# ------------------------------------------------------------------ Sinhala keyboard
KEYS_V = ["අ", "ආ", "ඇ", "ඈ", "ඉ", "ඊ", "උ", "ඌ", "එ", "ඒ", "ඓ", "ඔ", "ඕ", "ඖ", "ඍ"]
KEYS_C = list("කඛගඝඟචඡජඣඤඥටඨඩඪඬණතථදධනඳපඵබභමඹයරලවශෂසහළෆ")
KEYS_S = [("ා", "aa"), ("ැ", "A"), ("ෑ", "Aa"), ("ි", "i"), ("ී", "ii"), ("ු", "u"), ("ූ", "uu"), ("ෙ", "e"), ("ේ", "ee"),
          ("ෛ", "ai"), ("ො", "o"), ("ෝ", "oo"), ("ෞ", "au"), ("ෘ", "R"), ("්", "hal"), ("ං", "x"), ("ඃ", "H")]
kb = ('<div class="kb si" id="kb">'
      '<div class="kb-sec"><div class="label">Signs – පිලි</div>' + "".join(f'<button type="button" data-k="{s}" class="sign"><span>◌{s}</span></button>' for s, _ in KEYS_S)
      + '<button type="button" data-k="්‍ර" class="sign"><span>◌්‍ර</span></button><button type="button" data-k="්‍ය" class="sign"><span>◌්‍ය</span></button></div>'
      '<div class="kb-sec"><div class="label">Consonants – ව්‍යඤ්ජන</div>' + "".join(f'<button type="button" data-k="{c}">{c}</button>' for c in KEYS_C) + '</div>'
      '<div class="kb-sec"><div class="label">Vowels – ස්වර</div>' + "".join(f'<button type="button" data-k="{v}">{v}</button>' for v in KEYS_V) + '</div>'
      '<div class="kb-sec"><button type="button" data-k=" " class="wide">space</button><button type="button" data-act="back" class="wide">⌫ delete</button>'
      '<button type="button" data-k="\n" class="wide">↵ new line</button></div></div>')
PAGES.append(dict(
    slug="sinhala-keyboard/", app_name="Sinhala keyboard online", alt_names=["On-screen Sinhala keyboard", "සිංහල යතුරු පුවරුව"],
    title="Sinhala Keyboard Online – Type Sinhala Without Installing",
    description="Free on-screen Sinhala keyboard. Tap Sinhala letters and vowel signs to type Unicode Sinhala on any phone or computer, then copy or share. No install needed.",
    h1='Sinhala keyboard online <span class="si" style="color:var(--muted);font-weight:600">· සිංහල යතුරු පුවරුව</span>',
    intro="Tap the letters to type Sinhala on any device, even a shared or office computer where you cannot install a Sinhala keyboard.",
    features=["Every Sinhala vowel, consonant and sign", "Rakaransaya and yansaya keys", "Copy, WhatsApp, download", "Works on phones and computers"],
    css=""".kb{display:grid;gap:12px;margin-top:12px}.kb-sec{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.kb-sec .label{width:100%}
.kb button{min-height:46px;min-width:46px;padding:4px 8px;font-size:22px;font-weight:500;border-radius:10px}
.kb button.sign{background:var(--accent-soft)}.kb button.wide{font-size:15px;flex:1 1 110px}
#ta{font-size:22px;min-height:130px}""",
    body="""
<div class="card">
  <label class="label" for="ta">Your Sinhala text</label>
  <textarea id="ta" class="si" lang="si" inputmode="none" style="margin-top:8px" placeholder="අකුරු ඔබන්න…"></textarea>""" + COMMON_ACTIONS.replace("Copy Sinhala", "Copy") + kb + """
  <p class="msg">Type a consonant first, then its vowel sign (e.g. ක then ා = කා). <a href="../">Prefer typing in English letters? Use Singlish to Sinhala.</a></p>
</div>""",
    js=r"""
const { $, copy, download, draft } = UI;
const ta = $('ta');
draft('si-keyboard', ta);
function insert(t) {
  const s = ta.selectionStart ?? ta.value.length, e = ta.selectionEnd ?? ta.value.length;
  ta.value = ta.value.slice(0, s) + t + ta.value.slice(e); const p = s + t.length; ta.setSelectionRange(p, p);
  ta.dispatchEvent(new Event('input')); upd();
}
function upd() { $('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(ta.value); }
$('kb').addEventListener('pointerdown', (e) => { if (e.target.closest('button')) e.preventDefault(); }); // keep the caret
$('kb').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.act === 'back') {
    const s = ta.selectionStart, en = ta.selectionEnd;
    if (s !== en) { ta.value = ta.value.slice(0, s) + ta.value.slice(en); ta.setSelectionRange(s, s); }
    else if (s > 0) { const cut = [...ta.value.slice(0, s)]; cut.pop(); if (cut[cut.length - 1] === '‍') cut.pop(); const nv = cut.join(''); ta.value = nv + ta.value.slice(s); ta.setSelectionRange(nv.length, nv.length); }
    ta.dispatchEvent(new Event('input')); upd(); return;
  }
  insert(b.dataset.k);
});
ta.addEventListener('input', upd); upd();
$('copyBtn').addEventListener('click', () => copy(ta.value, 'Sinhala text'));
$('dlBtn').addEventListener('click', () => ta.value && download(ta.value, 'sinhala.txt'));
$('clearBtn').addEventListener('click', () => { ta.value = ''; ta.dispatchEvent(new Event('input')); upd(); });
""",
    answer="An online Sinhala keyboard lets you type Sinhala by tapping letters on the screen instead of installing a keyboard. Tap a consonant such as ක, then a vowel sign such as ා to make කා. Use ◌් for hal, ◌්‍ර for rakaransaya and ◌්‍ය for yansaya. The result is Sinhala Unicode you can copy anywhere.",
    steps=[("Tap a consonant", "For example ම."), ("Add its vowel sign", "For example ා to make මා. Leave it bare for the inherent 'a' sound."),
           ("Copy or share", "Copy the text or send it straight to WhatsApp.")],
    steps_title="How to use the Sinhala keyboard",
    faq=[("Do I need to install a Sinhala font or keyboard?", "No. Modern phones and computers already display Sinhala Unicode. This keyboard runs in the browser."),
         ("How do I type කෝ or කො?", "Tap ක, then the sign ෝ for කෝ or ො for කො. The sign is drawn on both sides of the letter automatically."),
         ("Is there a faster way to type?", "Yes. If you can spell Sinhala words in English letters, the Singlish to Sinhala converter on this site is faster."),
         ("What is the Wijesekara keyboard?", "Wijesekara is the standard Sinhala typewriter keyboard layout in Sri Lanka, standardised as SLS 1134. This page is a tap-to-type keyboard and needs no layout knowledge.")],
))

# ------------------------------------------------------------------ FM Abhaya -> Unicode
PAGES.append(dict(
    slug="fm-to-unicode/", app_name="FM Abhaya to Unicode converter", alt_names=["Sinhala font converter", "Legacy Sinhala to Unicode"],
    scripts=["vendor/fm/fm-abhaya.js"],
    title="FM Abhaya to Unicode Converter – Sinhala Font to Unicode",
    description="Convert Sinhala text typed in FM Abhaya and other FM legacy fonts into Unicode Sinhala that works on Facebook, Google and phones. Free and instant, nothing uploaded.",
    h1="FM Abhaya to Unicode converter",
    intro="Text typed in old FM fonts looks like <code>isxy,</code> on other computers. Paste it here to get proper Unicode Sinhala: <span class=\"si\">සිංහල</span>.",
    features=["FM Abhaya and FM-family legacy fonts to Unicode", "Instant, in-browser conversion", "Copy and download"],
    body="""
<div class="grid2">
  <div class="card">
    <label class="label" for="in">Paste FM / legacy font text</label>
    <textarea id="in" style="margin-top:8px;font-family:var(--mono);font-size:16px" placeholder="e.g. isxy, Y%S ,xld wdhqfndajka" spellcheck="false" autocapitalize="off"></textarea>
    <p class="msg">Copy the text from Word or Photoshop while it is still in the FM font, then paste it here.</p>
  </div>
  <div class="card">
    <div class="label">Unicode Sinhala</div>
    <div class="out si" id="out" lang="si" style="margin-top:8px" data-empty="Unicode සිංහල මෙතන පෙනේවි…"></div>""" + COMMON_ACTIONS.replace("Copy Sinhala", "Copy Unicode") + """
  </div>
</div>""",
    js=r"""
const { $, copy, download, draft } = UI;
const inp = $('in'), out = $('out');
function run() { out.textContent = inp.value ? SI.fixUnicode(window.fmAbayaToUnicode(inp.value)) : ''; $('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(out.textContent); }
draft('si-fm', inp); inp.addEventListener('input', run); run();
$('copyBtn').addEventListener('click', () => copy(out.textContent, 'Unicode text'));
$('dlBtn').addEventListener('click', () => out.textContent && download(out.textContent, 'sinhala-unicode.txt'));
$('clearBtn').addEventListener('click', () => { inp.value = ''; inp.dispatchEvent(new Event('input')); inp.focus(); });
""",
    answer="FM Abhaya is a legacy Sinhala font that draws Sinhala shapes on top of English letter codes, so the text only looks right where that font is installed. Unicode stores real Sinhala characters that display everywhere. Paste FM text here, for example <code>isxy,</code>, and it becomes Unicode <span class=\"si\">සිංහල</span>.",
    steps=[("Copy the FM text", "From Word, Photoshop or a PDF while it is still set in the FM font."),
           ("Paste it here", "The Unicode version appears straight away."),
           ("Use the Unicode text", "Paste it into Facebook, Google Docs, websites or your phone. Pick a Unicode font such as Iskoola Pota or Noto Sans Sinhala in Word.")],
    steps_title="How to convert FM Abhaya to Unicode",
    faq=[("Why does my Sinhala text show as English letters like isxy,?", "It was typed in a legacy FM font. Without that font installed, the computer shows the underlying English letters. Convert it to Unicode to fix this permanently."),
         ("Which fonts does this convert?", "FM Abhaya and fonts that use the same FM layout, such as many FM-family fonts. DL fonts and other layouts use a different encoding and may not convert correctly."),
         ("Will the converted text work in Word?", "Yes. Paste it and choose a Unicode Sinhala font such as Iskoola Pota, Nirmala UI or Noto Sans Sinhala."),
         ("Is my document uploaded?", "No. The conversion runs entirely in your browser.")],
))

# ------------------------------------------------------------------ Sinhala -> Singlish
PAGES.append(dict(
    slug="sinhala-to-singlish/", app_name="Sinhala to Singlish converter", alt_names=["Sinhala romanizer", "Sinhala to English letters"],
    title="Sinhala to Singlish Converter – Sinhala to English Letters",
    description="Convert Sinhala Unicode text into Singlish (English letters) instantly. Useful for names, URLs, messages and learning to read Sinhala. Free, in your browser.",
    h1="Sinhala to Singlish converter",
    intro='Paste Sinhala and get it written in English letters. <span class="si">කොහොමද</span> becomes <code>kohomadha</code>.',
    features=["Sinhala Unicode to Singlish (romanised)", "Handles rakaransaya, yansaya and hal", "Round-trips with the Singlish to Sinhala converter"],
    body="""
<div class="grid2">
  <div class="card">
    <label class="label" for="in">Paste Sinhala Unicode</label>
    <textarea id="in" class="si" lang="si" style="margin-top:8px" placeholder="උදා: ආයුබෝවන්! ඔබට කොහොමද?"></textarea>
  </div>
  <div class="card">
    <div class="label">Singlish (English letters)</div>
    <div class="out" id="out" style="margin-top:8px;font-family:var(--mono);font-size:20px" data-empty="aayuboovan! obata kohomadha?"></div>""" + COMMON_ACTIONS.replace("Copy Sinhala", "Copy Singlish") + """
  </div>
</div>""",
    js=r"""
const { $, copy, download, draft } = UI;
const inp = $('in'), out = $('out');
function run() { out.textContent = SI.toSinglish(inp.value); $('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(out.textContent); }
draft('si-tosinglish', inp); inp.addEventListener('input', run); run();
$('copyBtn').addEventListener('click', () => copy(out.textContent, 'Singlish text'));
$('dlBtn').addEventListener('click', () => out.textContent && download(out.textContent, 'singlish.txt'));
$('clearBtn').addEventListener('click', () => { inp.value = ''; inp.dispatchEvent(new Event('input')); inp.focus(); });
""",
    answer="Sinhala to Singlish converts Sinhala script into English (Latin) letters using the same phonetic keys as the Singlish typing tool: ද becomes <code>dh</code>, ඩ becomes <code>d</code>, ත becomes <code>th</code> and ං becomes <code>x</code>. For example <span class=\"si\">ශ්‍රී ලංකාව</span> becomes <code>shrii laxkaava</code>.",
    steps=[("Paste Sinhala text", "Any Sinhala Unicode text, from a message, web page or document."),
           ("Read the Singlish", "It appears instantly in English letters."),
           ("Copy it", "Use it for names, file names, captions or to practise reading.")],
    faq=[("Why does it write ද as dh and ඩ as d?", "So every Sinhala letter has its own spelling and you can convert back exactly. It uses the same key map as the Singlish to Sinhala converter."),
         ("Is this a translation to English?", "No. It changes the script, not the language. කොහොමද becomes kohomadha, not 'how are you'."),
         ("What does x mean in the result?", "x stands for ං (bindu), as in sixhala for සිංහල.")],
))

# ------------------------------------------------------------------ Word counter
PAGES.append(dict(
    slug="word-counter/", app_name="Sinhala word counter", alt_names=["Sinhala character counter", "සිංහල වචන ගණනය"],
    title="Sinhala Word Counter – Count Sinhala Words & Letters Online",
    description="Count Sinhala words, letters, characters and sentences as you type. Counts Sinhala letters correctly, not just code points. Free, live and private.",
    h1='Sinhala word counter <span class="si" style="color:var(--muted);font-weight:600">· වචන ගණනය</span>',
    intro="Paste or type Sinhala (or mixed Sinhala and English) text. Counts update as you type.",
    features=["Live word, letter, character and sentence counts", "Grapheme-aware Sinhala letter count", "Separate Sinhala and English word counts", "Reading time"],
    css=".nums{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(140px,1fr))}.num{background:var(--surface-2);border-radius:12px;padding:12px}.num b{display:block;font-size:28px;letter-spacing:-.02em}.num span{font-size:13px;color:var(--muted)}",
    body="""
<div class="stack">
  <div class="card">
    <label class="label" for="in">Your text</label>
    <textarea id="in" class="si" lang="si" style="margin-top:8px;min-height:200px" placeholder="මෙතන ඔබේ ලිපිය ඇලවීම හෝ ටයිප් කරන්න…"></textarea>
    <div class="row" style="margin-top:10px"><button id="copyBtn">📋 Copy counts</button><button id="clearBtn">Clear</button></div>
  </div>
  <div class="nums" id="nums" aria-live="polite"></div>
</div>""",
    js=r"""
const { $, copy, draft } = UI;
const inp = $('in');
const LABELS = [['words', 'Words – වචන'], ['sinhalaWords', 'Sinhala words'], ['englishWords', 'English words'], ['letters', 'Letters – අකුරු'],
  ['characters', 'Characters'], ['charactersNoSpaces', 'Characters (no spaces)'], ['sentences', 'Sentences'], ['paragraphs', 'Paragraphs'], ['readingMin', 'Reading time (min)']];
let last = {};
function run() { last = SI.stats(inp.value); $('nums').innerHTML = LABELS.map(([k, l]) => '<div class="num"><b>' + last[k].toLocaleString() + '</b><span>' + l + '</span></div>').join(''); }
draft('si-counter', inp); inp.addEventListener('input', run); run();
$('copyBtn').addEventListener('click', () => copy(LABELS.map(([k, l]) => l + ': ' + last[k]).join('\n'), 'Counts'));
$('clearBtn').addEventListener('click', () => { inp.value = ''; inp.dispatchEvent(new Event('input')); inp.focus(); });
""",
    answer="This Sinhala word counter counts words, Sinhala letters, characters and sentences live. It counts a Sinhala letter with its vowel sign, such as <span class=\"si\">කෝ</span>, as one letter, the way a person reads it, instead of counting the separate Unicode code points.",
    steps=[("Paste or type", "Sinhala, English or a mix of both."), ("Read the counts", "Words, letters, characters, sentences and reading time update instantly."),
           ("Copy the numbers", "Tap Copy counts to paste them into a report or assignment.")],
    faq=[("How are Sinhala letters counted?", "A consonant with its vowel signs, like කෝ or ශ්‍රී, counts as one letter, as you would count by eye. The 'Characters' total counts every visible character including spaces."),
         ("Does it count English words too?", "Yes. It shows the total and splits it into Sinhala and English words."),
         ("Is my text saved?", "Only in your own browser, so it is still there if you reload. It is never uploaded.")],
))


def main():
    mapping, examples = mapping_tables(), examples_table()
    for p in PAGES:
        if "extra" in p:
            p["extra"] = p["extra"].replace("%%MAPPING%%", mapping).replace("%%EXAMPLES%%", examples)
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(p), encoding="utf-8")
        print("wrote", out.relative_to(ROOT.parent))
    urls = [p["slug"] for p in PAGES]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod><priority>{'1.0' if not u else '0.8'}</priority></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print("wrote docs/sitemap.xml")


if __name__ == "__main__":
    main()
