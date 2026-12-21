"""Builds the static site for https://mrolang.org into ../docs.

    python3 site/build.py

Content fragments live in site/content/*.html; the glyphs of the script are
drawn by site/glyphs.py. Output is plain HTML + CSS, uploaded to the web server
by the deploy workflow in quantag/qnative (rsync over SSH).
"""
import datetime
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'docs')
sys.path.insert(0, HERE)
from glyphs import *  # noqa: E402,F401,F403

BASE = 'https://mrolang.org'
SITE = 'MR(O) lang'
TODAY = datetime.date.today().isoformat()

NAV = [
    ('script/', 'The Script', 'Script'),
    ('book/', 'The Algorithm Book', 'Algorithms'),
    ('concept/', 'Concept', 'Concept'),
    ('spec/', 'Specification', 'Spec'),
]

LET = (22, 164)
WRD = (0, 200)


def read(name):
    with open(os.path.join(HERE, 'content', name), encoding='utf-8') as f:
        return f.read()


def slug(text):
    t = re.sub(r'<[^>]+>', '', text)
    t = html.unescape(t).lower()
    t = re.sub(r'^[ivx]+\.\s+', '', t)
    t = re.sub(r'[^a-z0-9]+', '-', t).strip('-')
    return t or 'section'


def demote(frag):
    """Fragments were written as pages with their own h1; on the web the page
    owns the only h1, so every heading moves one level down."""
    for a, b in (('h3', 'h4'), ('h2', 'h3'), ('h1', 'h2')):
        frag = re.sub(rf'<{a}(\s|>)', rf'<{b}\1', frag)
        frag = frag.replace(f'</{a}>', f'</{b}>')
    return frag


def sections(frag):
    """Wrap each fragment section, give h2 ids, and return (html, toc)."""
    parts = frag.split('<!-- section -->')
    toc, out, seen = [], [], set()

    def h2(m):
        attrs, inner = m.group(1), m.group(2)
        sid = slug(inner)
        while sid in seen:
            sid += '-2'
        seen.add(sid)
        toc.append((sid, re.sub(r'<[^>]+>', '', inner).replace('&nbsp;', ' ')))
        return f'<h2 id="{sid}"{attrs}><a class="anchor" href="#{sid}">{inner}</a></h2>'

    for p in parts:
        p = demote(p.strip())
        p = re.sub(r'<h2([^>]*)>(.*?)</h2>', h2, p, flags=re.S)
        out.append(f'<section class="sec">{p}</section>')
    return '\n'.join(out), toc


def layout(path, title, description, h1, kicker, body, toc=None, lead='', jsonld=None, hero_extra=''):
    url = BASE + '/' + path
    nav = ''.join(
        f'<a href="/{p}"{" class=\"on\"" if p == path else ""}><span class="nl">{n}</span><span class="ns">{s}</span></a>' for p, n, s in NAV)
    side = ''
    if toc:
        side = '<nav class="toc" aria-label="Contents"><div class="toc-h">Contents</div>' + ''.join(
            f'<a href="#{i}">{html.escape(html.unescape(t))}</a>' for i, t in toc) + '</nav>'
    ld = ''
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>'
    full_title = title if path == '' else f'{title} · {SITE}'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{'website' if path == '' else 'article'}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{BASE}/og.png">
<link rel="preload" href="/fonts/eb-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
{ld}
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/" aria-label="MR(O) lang home">{svg(hcat([M(), R('', None), O()], gap=18), 0.17, (40, 160))}<span>MR(O)</span></a>
<nav class="menu">{nav}</nav>
</div></header>
<main>
<div class="hero"><div class="wrap">
<div class="kicker">{kicker}</div>
<h1>{h1}</h1>
{f'<p class="lead">{lead}</p>' if lead else ''}
{hero_extra}
</div></div>
<div class="wrap {'with-toc' if toc else ''}">
{side}
<article class="content">
{body}
</article>
</div>
</main>
<footer class="foot"><div class="wrap">
<div class="fl">{svg(hcat([M(), R('', None), O()], gap=18), 0.14, (40, 160))}</div>
<div class="fn">{''.join(f'<a href="/{p}">{n}</a>' for p, n, _ in NAV)}<a href="https://github.com/quantag/mrolang">Source</a></div>
<div class="fc">MR(O) lang · an alphabet of quantum mechanics</div>
<div class="fcopy">© Quantag IT Solutions GmbH 2027 · <a href="https://qnative.site">qnative.site</a></div>
</div></footer>
</body>
</html>
'''


def write(path, text):
    full = os.path.join(OUT, path, 'index.html') if not path.endswith('.html') else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(text)


def sg(g, s=0.42, crop=LET, cls=''):
    return svg(g, s, crop, cls)


def unit(g, tr, s=0.44):
    mw = max(120, g.w * s + 10)
    return f'<div class="unit">{sg(g, s, WRD)}<div class="tr" style="max-width:{mw:.0f}px">{tr}</div></div>'


def phrase(units):
    return f'<div class="phrase">{"".join(units)}</div>'


ORG = {'@type': 'Organization', 'name': 'Quantag IT Solutions GmbH', 'url': 'https://quantag-it.com'}


# ------------------------------------------------------------------ home
def home():
    letters = [
        (M('Z'), 'Fall', 'M(P)', 'Measurement',
         'Returns one bit and collapses the state onto the eigenspace of the Pauli string P that matches it.'),
        (R('Z', 'pts', 1), 'Turn', 'R(P,t) = exp(−itP)',
         'Rotation', 'Closed evolution. Shifts the +1 and −1 eigenspaces of P by opposite phases. Reversible; coherence survives.'),
        (O(), 'Seal', 'O = lift(f)', 'The classical rule',
         'A function written for the CPU, checked by the runtime and lifted to a coherent oracle on the QPU. It expands into Turns.'),
    ]
    cards = ''.join(f'''<div class="lcard{' red' if n == 'Seal' else ''}">
<div class="lg">{sg(g, 0.9)}</div>
<div class="ln">{n} <span class="tf">{f}</span></div>
<div class="lp">{p}</div>
<p>{d}</p></div>''' for g, n, f, p, d in letters)

    ladder = [
        ('Letters', 'M · R', 'Measurement and rotation about a Pauli string. The Seal O carries the rule of the problem from the CPU.'),
        ('Syllables', 'mix · mark · link · read · check · had',
         'One or two letters on at most two qubits, or a measurement with the correction it controls.'),
        ('Words', 'spread · zero_mark · reflect · ctrl · evolve · iqft · mark(O)',
         'Families of letter sequences over a register, each with an expansion, an action and a cost.'),
        ('Phrases', 'correct · grover · qpe · amplify',
         'Complete quantum texts that compose words with the grammar and return a state or bits.'),
        ('Tasks', 'search · period · mean · vqe · ground',
         'Dialogues of the CPU with the QPU: phrases under a schedule, closed by a check, returning an answer with its kind.'),
    ]
    lad = ''.join(f'<div class="rung"><div class="rk">{k}</div><div class="rv tf">{v}</div><div class="rd">{d}</div></div>'
                  for k, v, d in ladder)

    twins = phrase([unit(word([M('XX')]), 'x = M(XX)'), unit(word([hcat([hook([1]), R('ZI', 'pts', 1)], -4)]), 'if x: R(ZI, π/2)')])
    search = phrase([unit(spread(), 'spread'),
                     unit(power(hcat([mark_O(), spread(True), zero_mark(), spread()], 8), 'r'),
                          '( mark(O) · inv(spread) zero_mark spread )<sup>r</sup>'),
                     unit(read_all(), 'read_all')])
    gro = hcat([spread(), power(hcat([mark_O(), spread(True), zero_mark(), spread()], 8), 'r'), read_all()], 14)
    search_task = phrase(['<div class="unit">' + sg(task(gro, 'verified'), 0.44, (0, 212))
                          + '<div class="tr">repeat: x = grover(O, r); if O(x): return x verified</div></div>'])

    body = f'''
<section class="sec intro">
<p class="big">Quantum algorithms draw on superposition, entanglement, relative phase and interference. Many also exploit symmetries in the problem they solve. These principles give rise to recurring patterns. Using these patterns as building blocks makes even complex quantum algorithms much simpler to describe.</p>
<p>For example, quantum search and phase estimation both encode information in relative phases and use interference to make it measurable. MR gives these patterns names.</p>
</section>

<section class="sec">
<h2 id="letters"><a class="anchor" href="#letters">Two letters and a seal</a></h2>
<p>Measurement and rotation are the two things quantum mechanics lets us do to a state. MR takes them as its two letters. Each is necessary: measurement brings every answer to the classical world, and rotation by fine angles carries the power of the quantum computer. The Seal, O, brings the rule of the problem from the classical world. Every sign of the script is the drawing of one law of nature.</p>
<div class="lcards">{cards}</div>
</section>

<section class="sec">
<h2 id="hierarchy"><a class="anchor" href="#hierarchy">From letters to algorithms</a></h2>
<p>Rotations about Pauli strings of weight one and two generate every unitary, and measurement adds every readout and feedback. So any quantum algorithm can be written with M and R alone. Fixed combinations recur, and each recurring pattern earns a name: letters form syllables, syllables form words, words form phrases. Phrases under a classical schedule form tasks, and every quantum algorithm is a task.</p>
<div class="ladder">{lad}</div>
<p class="more"><a href="/concept/">The concept: every level with its formulas →</a></p>
</section>

<section class="sec">
<h2 id="example"><a class="anchor" href="#example">The shortest text: two qubits become twins</a></h2>
<div class="ins">{twins}</div>
<pre class="code">qubits a, b            # fresh: |00&gt;
x = M(XX)              # do they agree along X?
if x: R(ZI, pi/2)      # turn the sign back</pre>
<p>|00⟩ already answers ZZ = +1. XX commutes with ZZ, so asking it lands on a common eigenstate of both: the pair (|00⟩ + |11⟩)/√2. The entanglement is born from a single measurement under a tie: the question itself binds the two qubits.</p>
</section>

<section class="sec">
<h2 id="search"><a class="anchor" href="#search">The search, in the script</a></h2>
<div class="ins">{search}</div>
<p>Spread a register over all answers. Then, r times: mark the answers the Seal accepts, and reflect about the spread state. Read every qubit. An accepted answer appears with high probability. The red ring is where the problem enters this text; everything else is Fall and Turn.</p>
</section>

<section class="sec">
<h2 id="task"><a class="anchor" href="#task">The search, as a task</a></h2>
<div class="ins">{search_task}</div>
<pre class="code">task search(O, n) -&gt; x : verified | spent
    k = 1
    repeat within q &lt;= B:
        r = uniform(k)                 # rounds of this run
        x = grover(O, r)               # the phrase, on fresh qubits
        if O(x): return x verified     # the Seal checks its own answer
        k = min(6/5 * k, sqrt(2^n))
    spent</pre>
<p>A task is a dialogue. The phrase asks, the CPU checks the answer with the same Seal, and the phrase is spoken again on fresh qubits until the check accepts. The arc under the text is the Return; the small red ring at its end is the verdict. Every answer of a task carries its kind: read, verified, estimate, spent or classical.</p>
</section>

<section class="sec">
<div class="tiles">
<a class="tile" href="/script/"><div class="tk">The Script</div><div class="td">The signs of the alphabet: Fall, Turn and Seal, the marks, the table of letters, syllables, words, phrases, tasks and specimens of writing.</div></a>
<a class="tile" href="/book/"><div class="tk">The Algorithm Book</div><div class="td">Eighteen quantum algorithms written in the language and in its script, from the Twins to Shor, HHL, VQE and QAOA.</div></a>
<a class="tile" href="/concept/"><div class="tk">Concept</div><div class="td">The hierarchy with its formulas, the growth rule, the oracle as a CPU lambda, and a molecule solved step by step.</div></a>
<a class="tile" href="/spec/"><div class="tk">Specification</div><div class="td">The text form, the grammar, the normative expansion of every element, the tasks with their guarantees and the cost model.</div></a>
</div>
</section>
'''
    hero = '<div class="hero-letters">' + ''.join(
        f'<div class="hl{c}">{sg(g, 0.95, (40, 160))}<span>{n}</span></div>'
        for g, n, c in ((M(), 'Fall · M', ''), (R('', None), 'Turn · R', ''), (O(), 'Seal · O', ' red'))) + '</div>'
    ld = [
        {'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'url': BASE + '/',
         'description': 'MR(O): a hierarchical language and script for quantum algorithms, built from measurement (M), rotation (R) and a classical oracle (O).',
         'publisher': ORG},
        {'@context': 'https://schema.org', '@type': 'ComputerLanguage', 'name': 'MR(O)',
         'alternateName': ['MRO lang', 'MR language'], 'url': BASE + '/',
         'description': 'A hierarchical quantum programming language: letters M (measurement) and R (rotation about a Pauli string), syllables, words, phrases and tasks, and O, a CPU function lifted to a quantum oracle.'},
    ]
    return layout('', 'MR(O) lang: an alphabet of quantum mechanics',
                  'MR(O) is a hierarchical language for quantum algorithms. Two letters, measurement M and rotation R, grow into syllables, words, phrases and tasks; O lifts a CPU function to a quantum oracle.',
                  'An alphabet of quantum mechanics', 'MR(O) LANG', body,
                  lead='Two letters, measurement and rotation, and one seal for the classical rule. From them grow syllables, words, phrases and tasks, and every quantum algorithm.',
                  jsonld=ld, hero_extra=hero)


def article_ld(path, headline, desc):
    return {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': headline,
            'description': desc, 'url': BASE + '/' + path, 'inLanguage': 'en', 'dateModified': TODAY,
            'author': ORG, 'publisher': ORG, 'about': {'@type': 'ComputerLanguage', 'name': 'MR(O)'},
            'image': BASE + '/og.png'}


def page_script():
    body, toc = sections(read('script.html'))
    d = 'The MR(O) script: every sign is the drawing of one principle of quantum mechanics. Fall (measurement), Turn (rotation), Seal (classical rule), their marks, syllables, words, phrases, tasks and specimens.'
    hero = f'<div class="hero-art small">{sg(hcat([M(), R("", None), O()], gap=50), 0.6, (40, 160))}</div>'
    return layout('script/', 'The Script: an alphabet of nature', d, 'The Script', 'MR(O) LANG · THE SIGNS',
                  body, toc,
                  lead='An alphabet of nature: the signs, their making, and specimens of writing. Each sign is the drawing of one principle of quantum mechanics, as each letter of an old alphabet once stood for a thing of the world.',
                  jsonld=article_ld('script/', 'The MR(O) Script', d), hero_extra=hero)


def page_book():
    frag = read('book.html')
    toc, seen = [], set()

    def rn(m):
        num, name = m.group(1), m.group(2)
        sid = slug(name)
        while sid in seen:
            sid += '-2'
        seen.add(sid)
        toc.append((sid, f'{num}. {name}'))
        return f'<div class="rh" id="{sid}"><span class="rn">{num}</span><span class="rname"><a class="anchor" href="#{sid}">{name}</a></span>'

    frag = re.sub(r'<div class="rh"><span class="rn">(\d+)</span><span class="rname">(.*?)</span>', rn, frag)
    body, toc2 = sections(frag)
    toc = [t for t in toc2 if t[0].startswith('how')] + toc + [t for t in toc2 if not t[0].startswith('how')]
    d = 'Eighteen quantum algorithms written in MR(O) and its script: Bell pair, teleportation, dense coding, Deutsch–Jozsa, Bernstein–Vazirani, Simon, Shor, Grover, amplitude estimation, phase estimation, HHL, VQE, QAOA.'
    return layout('book/', 'The Algorithm Book', d, 'The Algorithm Book', 'MR(O) LANG · ALGORITHMS',
                  body, toc,
                  lead='Eighteen quantum algorithms, written in the language and in its script. Each entry gives the aim, its level (phrase or task), the text in MR(O), the same text in signs, the number of calls to the Seal, and why it works.',
                  jsonld=article_ld('book/', 'The Algorithm Book', d))


def page_concept():
    body, toc = sections(read('concept.html'))
    d = 'The MR(O) language concept: measurement and rotation as letters, syllables, words, phrases and tasks with explicit formulas, the growth rule, the oracle as a CPU lambda, and the H6 ground state in 17 lines.'
    return layout('concept/', 'Concept: a hierarchical quantum language', d, 'Concept', 'MR(O) LANG · FOUNDATIONS',
                  body, toc,
                  lead='Measurement and rotation are the two physical principles at the base. Every level above is built from the one below it, and every element expands into letters.',
                  jsonld=article_ld('concept/', 'MR(O): a hierarchical quantum language', d))


def page_spec():
    body, toc = sections(read('spec.html'))
    d = 'Specification of the MR(O) language: text form, grammar, letters, syllables, words, phrases and tasks with normative expansions, the oracle contract and the cost model.'
    return layout('spec/', 'Specification', d, 'Specification', 'MR(O) LANG · LANGUAGE 0.10',
                  body, toc,
                  lead='The normative definition of MR(O): what a program is, what each element means, and what it costs.',
                  jsonld=article_ld('spec/', 'MR(O) language specification', d))


def page_404():
    body = '<section class="sec"><p>The alphabet starts <a href="/">here</a>.</p></section>'
    t = layout('404.html', '404', 'Page 404.', '404', 'MR(O) LANG', body)
    return t.replace('<link rel="canonical" href="https://mrolang.org/404.html">', '<meta name="robots" content="noindex">')


def main():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n == 'og.png':
                continue
            p = os.path.join(OUT, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    write('', home())
    write('script/', page_script())
    write('book/', page_book())
    write('concept/', page_concept())
    write('spec/', page_spec())
    write('404.html', page_404())
    shutil.copy(os.path.join(HERE, 'style.css'), OUT)
    shutil.copytree(os.path.join(HERE, 'fonts'), os.path.join(OUT, 'fonts'))
    with open(os.path.join(OUT, 'favicon.svg'), 'w') as f:
        f.write(svg(R('', None), 1, (40, 160)).replace('class="gl "', ''))
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
    urls = [('', '1.0'), ('script/', '0.9'), ('book/', '0.9'), ('concept/', '0.8'), ('spec/', '0.8')]
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, p in urls:
            f.write(f'  <url><loc>{BASE}/{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n')
        f.write('</urlset>\n')
    print('built', OUT)


if __name__ == '__main__':
    main()
