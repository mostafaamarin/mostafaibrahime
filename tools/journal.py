"""Build the Journal (articles) as static pages, outside the single-page site.

Sources live in journal-src/ (excluded from deploy by .vercelignore):
  articles.json             one entry per article: slug, dates, image, and per-language title/description/sources
  <slug>.en.html / .ar.html the article body (HTML fragment). It must open with <div class="answer"> (the direct answer).

Writes journal.html, ar/journal.html, journal/<slug>.html and ar/journal/<slug>.html.
build.py calls build(root) and adds the returned pages to sitemap.xml and llms.txt.
"""
import html, json, os, re, sys

SITE = 'https://mostafaibrahime.com'
E = lambda v: html.escape(v, quote=True)
# In Tajarib the middle dot looks like the Arabic zero (٠), so Arabic uses a comma between meta items
SEP = {'en': ' · ', 'ar': '، '}
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = {'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
          'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']}

T = {
  'en': dict(home='/', journal='Journal', projects='Projects', contact='Contact', other='العربية', by='By', updated='Updated',
             read='min read', sources='Sources', about_h='About the author', cta='Book a free 15-min call', cta_h='Working on a brand?',
             cta_p='Tell me about it. You leave the call with a first honest read.', name='Mostafa Ibrahime',
             bio='Brand strategist and brand designer. I help businesses across the GCC and beyond define what they stand for and build the identity to match: positioning, Big Idea, naming and complete visual identity systems. I have also delivered more than 250 hours of brand strategy workshops.',
             j_title='Journal — Mostafa Ibrahime', j_h='Journal', j_p='Notes on brand strategy, naming and visual identity, written from real projects.',
             j_desc='Articles by Mostafa Ibrahime on brand strategy, positioning, naming and visual identity, written from real projects in the GCC and beyond.',
             crumbs_home='Home', all='All articles'),
  'ar': dict(home='/ar', journal='المقالات', projects='المشاريع', contact='تواصل', other='English', by='بقلم', updated='آخر تحديث',
             read='دقائق قراءة', sources='المصادر', about_h='عن الكاتب', cta='احجز مكالمة مجانية · ١٥ دقيقة', cta_h='تعمل على علامة؟',
             cta_p='حدّثني عنها، وستخرج من المكالمة بقراءة أولى صريحة.', name='مصطفى إبراهيم',
             bio='استراتيجي علامات ومصمم هويات بصرية. أساعد الشركات في الخليج وخارجه على تحديد ما تمثله وبناء الهوية التي تعبّر عنه: التموضع والفكرة الكبرى والتسمية وأنظمة الهوية البصرية الكاملة. وقدّمت أكثر من ٢٥٠ ساعة من ورش العمل في استراتيجية العلامة.',
             j_title='المقالات — مصطفى إبراهيم', j_h='المقالات', j_p='ملاحظات عن استراتيجية العلامة والتسمية والهوية البصرية، مكتوبة من مشاريع حقيقية.',
             j_desc='مقالات مصطفى إبراهيم عن استراتيجية العلامة والتموضع والتسمية والهوية البصرية، مكتوبة من مشاريع حقيقية في الخليج وخارجه.',
             crumbs_home='الرئيسية', all='كل المقالات'),
}

CSS = """
@font-face{font-family:'Hanken Grotesk';src:url(/fonts/hanken-grotesk-latin.woff2) format('woff2');font-weight:100 900;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF}
@font-face{font-family:'Hanken Grotesk';src:url(/fonts/hanken-grotesk-latin-ext.woff2) format('woff2');font-weight:100 900;font-display:swap;unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1EFF,U+20A0-20C0,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Tajarib';src:url(/fonts/tajarib-300.woff2) format('woff2');font-weight:300;font-display:swap;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
@font-face{font-family:'Tajarib';src:url(/fonts/tajarib-500.woff2) format('woff2');font-weight:500;font-display:swap;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
@font-face{font-family:'Tajarib';src:url(/fonts/tajarib-700.woff2) format('woff2');font-weight:600 700;font-display:swap;unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
:root{--paper:#fff;--ink:#0E0E0D;--mute:#6B6A66;--wash:#F0EFEC;--signal:#145CD1;--font:'Hanken Grotesk','Helvetica Neue',Arial,sans-serif;color-scheme:light}
html[lang=ar]{--font:'Tajarib','Hanken Grotesk',Arial,sans-serif}
*{box-sizing:border-box}html,body{margin:0;background:var(--paper);color:var(--ink)}
body{font-family:var(--font);font-weight:300;font-size:18px;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit}:focus-visible{outline:2px solid var(--signal);outline-offset:4px;border-radius:4px}
.top{display:flex;align-items:center;gap:28px;padding:18px 20px;font-size:18px;border-bottom:1px solid var(--wash)}
.top a{text-decoration:none}.top a:hover{color:var(--signal)}.top .name{font-weight:500;margin-inline-end:auto}
.wrap{max-width:740px;margin:0 auto;padding:0 20px}
.crumbs{font-size:14px;color:var(--mute);margin:40px 0 18px}.crumbs a{text-decoration:none}.crumbs a:hover{color:var(--signal)}
h1{font-weight:400;font-size:clamp(34px,5.4vw,56px);line-height:1.1;letter-spacing:-.03em;margin:0 0 22px;text-wrap:balance}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3{letter-spacing:0;line-height:1.35}
.meta{font-size:15px;color:var(--mute);margin:0 0 34px}.meta a{text-decoration:none;color:var(--ink)}.meta a:hover{color:var(--signal)}
.answer{background:var(--wash);border-inline-start:3px solid var(--signal);border-radius:14px;padding:22px 24px;margin:0 0 40px;font-size:19px}
.answer p{margin:0}
article h2{font-weight:400;font-size:30px;line-height:1.2;letter-spacing:-.02em;margin:54px 0 14px}
article h3{font-weight:500;font-size:21px;margin:32px 0 8px}
article p{margin:0 0 16px}article ul,article ol{margin:0 0 18px;padding-inline-start:22px}article li{margin:0 0 8px}
article strong{font-weight:600}
article a{color:var(--signal);text-decoration:none}article a:hover{text-decoration:underline}
.table-wrap{overflow-x:auto;margin:8px 0 22px}
table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.45}
th,td{text-align:start;vertical-align:top;padding:12px 14px;border-bottom:1px solid var(--wash)}
thead th{font-weight:600;border-bottom:2px solid var(--ink)}tbody th{font-weight:500;color:var(--mute);width:24%}
.sources{margin:56px 0 0;padding-top:24px;border-top:1px solid var(--wash);font-size:15px}
.sources h2{font-size:22px;margin:0 0 12px}.sources li{margin:0 0 8px;word-break:break-word}
.author{display:flex;gap:18px;align-items:flex-start;margin:44px 0 0;padding:24px;border:1px solid var(--wash);border-radius:20px}
.author img{width:72px;height:72px;border-radius:50%;object-fit:cover;flex:none}
.author h2{font-size:15px;color:var(--mute);font-weight:400;margin:0 0 4px}.author p{margin:0;font-size:16px}.author b{font-weight:600}
.cta{margin:44px 0 64px;padding:32px;background:var(--ink);color:#fff;border-radius:20px}
.cta h2{font-size:28px;font-weight:400;margin:0 0 8px}.cta p{margin:0 0 20px;color:#cfcfcf}
.cta a{display:inline-block;background:var(--signal);color:#fff;text-decoration:none;padding:12px 22px;border-radius:999px;font-weight:500}
.cta a:hover{background:#fff;color:var(--ink)}
.list{list-style:none;margin:0 0 80px;padding:0}.list li{border-top:1px solid var(--wash);padding:26px 0}
.list a{text-decoration:none}.list a:hover h2{color:var(--signal)}.list h2{font-size:28px;font-weight:400;line-height:1.2;margin:0 0 8px}
.list p{margin:0;color:var(--mute)}
.foot{border-top:1px solid var(--wash);padding:22px 20px;font-size:14px;color:var(--mute);display:flex;gap:20px;flex-wrap:wrap}
.foot a{text-decoration:none}.foot a:hover{color:var(--signal)}
@media(max-width:600px){body{font-size:17px}.top{gap:16px;font-size:16px}.top .hide-s{display:none}article h2{font-size:25px}.author{flex-direction:column}.cta{padding:24px}}
"""


def fmt_date(d, lang):
    y, m, dd = d.split('-')
    s = '%d %s %s' % (int(dd), MONTHS[lang][int(m) - 1], y)
    return s.translate(AR_DIGITS) if lang == 'ar' else s


def person_node(root):
    """Reuse the Person node that the main page already declares, so both describe the same author."""
    src = open(os.path.join(root, 'index.html'), encoding='utf8').read()
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    for n in json.loads(m.group(1)).get('@graph', []):
        if n.get('@type') == 'Person':
            return n
    raise SystemExit('Person node not found in index.html')


def url(lang, path):
    return SITE + ('/ar' if lang == 'ar' else '') + path


def head(lang, title, desc, can, en_url, ar_url, og_type, image, ld):
    return ('<!DOCTYPE html>\n<html lang="%s"%s>\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'
            '<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="ar" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n'
            '<meta property="og:type" content="%s">\n<meta property="og:site_name" content="Mostafa Ibrahime">\n<meta property="og:locale" content="%s">\n'
            '<meta property="og:url" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:image" content="%s">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
            '<link rel="preload" href="/fonts/%s" as="font" type="font/woff2" crossorigin>\n'
            '<script type="application/ld+json">%s</script>\n<style>%s</style>\n</head>\n') % (
        lang, ' dir="rtl"' if lang == 'ar' else '', E(title), E(desc), E(can), E(en_url), E(ar_url), E(en_url),
        og_type, 'ar_AR' if lang == 'ar' else 'en_US', E(can), E(title), E(desc), E(SITE + '/' + image),
        'tajarib-300.woff2' if lang == 'ar' else 'hanken-grotesk-latin.woff2',
        json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'), CSS.strip())


def topbar(lang, other_url):
    t = T[lang]
    return ('<header class="top"><a class="name" href="%s">%s</a><a class="hide-s" href="%s/projects">%s</a>'
            '<a href="%s/journal">%s</a><a class="hide-s" href="%s/contact">%s</a><a href="%s" hreflang="%s" lang="%s">%s</a></header>\n') % (
        t['home'], t['name'], '/ar' if lang == 'ar' else '', t['projects'], '/ar' if lang == 'ar' else '', t['journal'],
        '/ar' if lang == 'ar' else '', t['contact'], other_url.replace(SITE, '') or '/', 'en' if lang == 'ar' else 'ar', 'en' if lang == 'ar' else 'ar', t['other'])


def footer(lang):
    t = T[lang]; p = '/ar' if lang == 'ar' else ''
    return ('<footer class="foot"><span>© %s</span><a href="%s">%s</a><a href="%s/projects">%s</a><a href="%s/contact">%s</a>'
            '<a href="https://www.linkedin.com/in/mostafa-ibrahime" rel="noopener">LinkedIn</a><a href="https://www.behance.net/mostafaibrahim30" rel="noopener">Behance</a></footer>\n</body>\n</html>\n') % (
        ('٢٠٢٦ مصطفى إبراهيم' if lang == 'ar' else '2026 Mostafa Ibrahime'), t['home'], t['crumbs_home'], p, t['projects'], p, t['contact'])


def breadcrumb_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}


def article_page(root, a, lang, person):
    t = T[lang]; L = a[lang]; slug = a['slug']
    can = url(lang, '/journal/' + slug); en_u = url('en', '/journal/' + slug); ar_u = url('ar', '/journal/' + slug)
    body = open(os.path.join(root, 'journal-src', '%s.%s.html' % (slug, lang)), encoding='utf8').read().strip()
    assert body.startswith('<div class="answer">'), slug + ': the article must open with the direct answer'
    words = len(re.sub(r'<[^>]+>', ' ', body).split())
    home = SITE + ('/ar' if lang == 'ar' else '/')
    ld = {'@context': 'https://schema.org', '@graph': [
        person,
        {'@type': 'BlogPosting', '@id': can + '#article', 'headline': L['title'], 'description': L['description'],
         'inLanguage': lang, 'url': can, 'mainEntityOfPage': can, 'image': SITE + '/' + a['image'],
         'datePublished': a['published'], 'dateModified': a['modified'], 'wordCount': words,
         'author': {'@id': person['@id']}, 'publisher': {'@id': person['@id']},
         'isPartOf': {'@type': 'Blog', '@id': url(lang, '/journal') + '#blog', 'name': t['journal'], 'url': url(lang, '/journal')},
         'citation': [u for _, u in L['sources']],
         'translationOfWork' if lang == 'ar' else 'workTranslation': {'@id': (en_u if lang == 'ar' else ar_u) + '#article'}},
        breadcrumb_ld([(t['crumbs_home'], home), (t['journal'], url(lang, '/journal')), (L['short'], can)])]}
    date_line = fmt_date(a['published'], lang)
    if a['modified'] != a['published']:
        date_line += SEP[lang] + '%s %s' % (t['updated'], fmt_date(a['modified'], lang))
    mins = str(L['minutes']).translate(AR_DIGITS) if lang == 'ar' else str(L['minutes'])
    src_items = ''.join('<li id="src-%d"><a href="%s" rel="noopener">%s</a></li>' % (i + 1, E(u), E(n)) for i, (n, u) in enumerate(L['sources']))
    p = '/ar' if lang == 'ar' else ''
    out = head(lang, L['title'] + (' — مصطفى إبراهيم' if lang == 'ar' else ' — Mostafa Ibrahime'), L['description'], can, en_u, ar_u, 'article', a['image'], ld)
    out += '<body>\n' + topbar(lang, ar_u if lang == 'en' else en_u)
    out += '<main class="wrap">\n<nav class="crumbs" aria-label="Breadcrumb"><a href="%s">%s</a> / <a href="%s/journal">%s</a></nav>\n' % (t['home'], t['crumbs_home'], p, t['journal'])
    out += '<article>\n<h1>%s</h1>\n<p class="meta">%s <a href="%s" rel="author">%s</a>%s<time datetime="%s">%s</time>%s%s %s</p>\n' % (
        E(L['title']), t['by'], t['home'], t['name'], SEP[lang], a['published'], date_line, SEP[lang], mins, t['read'])
    out += body + '\n<section class="sources"><h2>%s</h2><ol>%s</ol></section>\n</article>\n' % (t['sources'], src_items)
    out += '<aside class="author"><img src="/img/m/portrait.jpg" alt="%s" width="72" height="72" loading="lazy"><div><h2>%s</h2><p><b>%s</b> — %s</p></div></aside>\n' % (
        E(t['name']), t['about_h'], t['name'], t['bio'])
    out += '<section class="cta"><h2>%s</h2><p>%s</p><a href="%s/contact">%s</a></section>\n</main>\n' % (t['cta_h'], t['cta_p'], p, t['cta'])
    out += footer(lang)
    path = os.path.join(root, ('ar/' if lang == 'ar' else '') + 'journal', slug + '.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf8').write(out)
    return dict(can=can, en=en_u, ar=ar_u, title=L['title'], desc=L['description'], lang=lang, lastmod=a['modified'])


def index_page(root, arts, lang, person):
    t = T[lang]; can = url(lang, '/journal')
    items = sorted(arts, key=lambda a: a['published'], reverse=True)
    home = SITE + ('/ar' if lang == 'ar' else '/')
    ld = {'@context': 'https://schema.org', '@graph': [person,
          {'@type': 'Blog', '@id': can + '#blog', 'name': t['journal'], 'description': t['j_desc'], 'url': can, 'inLanguage': lang,
           'author': {'@id': person['@id']}, 'publisher': {'@id': person['@id']},
           'blogPost': [{'@id': url(lang, '/journal/' + a['slug']) + '#article'} for a in items]},
          breadcrumb_ld([(t['crumbs_home'], home), (t['journal'], can)])]}
    out = head(lang, t['j_title'], t['j_desc'], can, url('en', '/journal'), url('ar', '/journal'), 'website', 'img/og.jpg', ld)
    out += '<body>\n' + topbar(lang, url('ar' if lang == 'en' else 'en', '/journal'))
    out += '<main class="wrap">\n<h1 style="margin-top:48px">%s</h1>\n<p class="meta">%s</p>\n<ul class="list">' % (t['j_h'], t['j_p'])
    p = '/ar' if lang == 'ar' else ''
    for a in items:
        out += '<li><a href="%s/journal/%s"><h2>%s</h2><p>%s%s<time datetime="%s">%s</time></p></a></li>' % (
            p, a['slug'], E(a[lang]['title']), E(a[lang]['description']), SEP[lang], a['published'], fmt_date(a['published'], lang))
    out += '</ul>\n</main>\n' + footer(lang)
    open(os.path.join(root, ('ar/' if lang == 'ar' else '') + 'journal.html'), 'w', encoding='utf8').write(out)
    return dict(can=can, en=url('en', '/journal'), ar=url('ar', '/journal'), title=t['j_title'], desc=t['j_desc'], lang=lang,
                lastmod=max(a['modified'] for a in arts))


def build(root):
    mf = os.path.join(root, 'journal-src', 'articles.json')
    if not os.path.exists(mf):
        return []
    arts = [a for a in json.load(open(mf, encoding='utf8')) if a.get('live', True)]
    if not arts:
        return []
    person = person_node(root)
    pages = []
    for lang in ('en', 'ar'):
        pages.append(index_page(root, arts, lang, person))
        pages += [article_page(root, a, lang, person) for a in arts]
    return pages


if __name__ == '__main__':
    for p in build(sys.argv[1] if len(sys.argv) > 1 else '.'):
        print(p['can'])
