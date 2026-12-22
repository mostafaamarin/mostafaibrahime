import json, os, re, html, sys
root=sys.argv[1]; data=json.load(open(sys.argv[2]))
src=open(os.path.join(root,'index.html')).read()
E_=lambda v: html.escape(v, quote=True)
SITE='https://mostafaibrahime.com'
PID=SITE+'/#mostafa'; WID=SITE+'/#site'
SECTIONS={'projects':('Projects','المشاريع'),'contact':('Contact','تواصل'),'mind':('Mind Behind','العقل وراء العمل'),'services/all':('Services','الخدمات'),'files':('Files','الملفات')}
def kind(h):
    if h in ('','about','services'): return 'home'
    if h in SECTIONS: return 'section'
    if h.startswith('mind/'): return 'strategy'
    if h.startswith('files/'): return 'file'
    return 'case'
def page_ld(r):
    """Per-page schema.org graph: the page, its breadcrumb and, for projects and strategies, the work itself."""
    h=r['h']; ar=r['l']=='ar'; k=kind(h); can=r['can']
    home=SITE+('/ar' if ar else '/'); name=r['title'].split(' — ')[0]
    crumbs=[('الرئيسية' if ar else 'Home',home)]
    if k=='case': crumbs.append((SECTIONS['projects'][ar],SITE+('/ar' if ar else '')+'/projects'))
    if k=='strategy': crumbs.append((SECTIONS['mind'][ar],SITE+('/ar' if ar else '')+'/mind'))
    if k=='file': crumbs.append((SECTIONS['files'][ar],SITE+('/ar' if ar else '')+'/files'))
    if k!='home': crumbs.append((SECTIONS[h][ar] if k=='section' else name,can))
    ptype='ProfilePage' if k=='home' else ('ContactPage' if h=='contact' else ('CollectionPage' if h in ('projects','mind','files') else 'WebPage'))
    page={'@type':ptype,'@id':can+'#webpage','url':can,'name':r['title'],'description':r['desc'],'inLanguage':r['l'],
          'isPartOf':{'@id':WID},'primaryImageOfPage':{'@type':'ImageObject','url':r['ogi']},'breadcrumb':{'@id':can+'#breadcrumb'}}
    if k=='home': page['mainEntity']={'@id':PID}
    elif k in ('case','strategy','file'): page['mainEntity']={'@id':can+'#work'}
    else: page['author']={'@id':PID}
    graph=[page,{'@type':'BreadcrumbList','@id':can+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':u} for i,(n,u) in enumerate(crumbs)]}]
    if k in ('case','strategy'):
        wname=name if k=='case' else (name.replace(' strategy','').replace('استراتيجية ','')+(' — استراتيجية العلامة' if ar else ' — brand strategy'))
        graph.append({'@type':'CreativeWork','@id':can+'#work','name':wname,'description':r['desc'],'url':can,'image':r['ogi'],'inLanguage':r['l'],
                      'genre':('استراتيجية علامة' if ar else 'Brand strategy') if k=='strategy' else ('هوية بصرية' if ar else 'Brand identity'),
                      'creator':{'@id':PID},'mainEntityOfPage':{'@id':can+'#webpage'}})
    if k=='file':
        pdf=re.search(r'href="(downloads/[^"]+\.pdf)"',r['main']).group(1)
        graph.append({'@type':'DigitalDocument','@id':can+'#work','name':name,'description':r['desc'],'url':can,'image':r['ogi'],'inLanguage':'ar','isAccessibleForFree':True,
                      'encoding':{'@type':'MediaObject','contentUrl':SITE+'/'+pdf,'encodingFormat':'application/pdf'},
                      'creator':{'@id':PID},'mainEntityOfPage':{'@id':can+'#webpage'}})
    return {'@context':'https://schema.org','@graph':graph}
def page(r):
    s=src
    s=re.sub(r'<html[^>]*>', '<html lang="%s"%s>'%(r['lang'], ' dir="rtl"' if r['dir']=='rtl' else ''), s, count=1)
    s=re.sub(r'<title>.*?</title>', '<title>%s</title>'%html.escape(r['title']), s, count=1, flags=re.S)
    def setm(sel_re, val):
        nonlocal s
        s=re.sub(sel_re, lambda m: m.group(1)+E_(val)+m.group(3), s, count=1)
    setm(r'(<meta name="description" content=")([^"]*)(")', r['desc'])
    setm(r'(<meta property="og:title" content=")([^"]*)(")', r['ogt'])
    setm(r'(<meta property="og:description" content=")([^"]*)(")', r['ogd'])
    setm(r'(<meta property="og:url" content=")([^"]*)(")', r['ogu'])
    setm(r'(<meta property="og:image" content=")([^"]*)(")', r['ogi'])
    setm(r'(<meta name="twitter:title" content=")([^"]*)(")', r['ogt'])
    setm(r'(<meta name="twitter:description" content=")([^"]*)(")', r['ogd'])
    setm(r'(<meta name="twitter:image" content=")([^"]*)(")', r['ogi'])
    setm(r'(<link rel="canonical" href=")([^"]*)(")', r['can'])
    extra='<base href="/">\n<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="ar" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n<meta property="og:locale" content="%s">\n'%(E_(r['en']),E_(r['ar']),E_(r['en']),r['ogl'])
    s=s.replace('<meta charset="utf-8">','<meta charset="utf-8">\n'+extra,1) if '<meta charset="utf-8">' in s else s.replace('<head>','<head>\n'+extra,1)
    ld=page_ld(r)
    s=re.sub(r'(<script type="application/ld\+json">.*?</script>)', lambda m: m.group(1)+'\n<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace('</','<\\/')+'</script>', s, count=1, flags=re.S)
    assert s.count('<main id="main"></main>')==1
    # A <video data-src> gets its film from the script (chosen for the screen size), so the static copy carries no src
    main=re.sub(r'<video\b[^>]*\bdata-src="[^"]*"[^>]*>', lambda m: re.sub(r'\ssrc="[^"]*"', '', m.group(0)), r['main'])
    s=s.replace('<main id="main"></main>','<main id="main">'+main+'</main>')
    return s
urls=[]
for r in data:
    rel=r['url'].strip('/')
    fn='index.html' if rel=='' else rel+'.html'
    out=os.path.join(root,fn); os.makedirs(os.path.dirname(out) or root, exist_ok=True)
    open(out,'w').write(page(r)); urls.append(r)
# journal (static article pages built from journal-src/)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import journal
jpages=journal.build(root)
# sitemap
L=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for r in urls:
    pr='1.0' if r['h']=='' else ('0.9' if r['h'] in ('projects',) else '0.8')
    L.append('<url><loc>%s</loc><xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="ar" href="%s"/><xhtml:link rel="alternate" hreflang="x-default" href="%s"/><changefreq>monthly</changefreq><priority>%s</priority></url>'%(E_(r['can']),E_(r['en']),E_(r['ar']),E_(r['en']),pr))
for j in jpages:
    if j['lang']!='en': continue
    L.append('<url><loc>%s</loc><xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="ar" href="%s"/><xhtml:link rel="alternate" hreflang="x-default" href="%s"/><lastmod>%s</lastmod><priority>0.7</priority></url>'%(E_(j['can']),E_(j['en']),E_(j['ar']),E_(j['en']),j['lastmod']))
for j in jpages:
    if j['lang']!='ar': continue
    L.append('<url><loc>%s</loc><xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="ar" href="%s"/><xhtml:link rel="alternate" hreflang="x-default" href="%s"/><lastmod>%s</lastmod><priority>0.7</priority></url>'%(E_(j['can']),E_(j['en']),E_(j['ar']),E_(j['en']),j['lastmod']))
L.append('</urlset>')
open(os.path.join(root,'sitemap.xml'),'w').write('\n'.join(L)+'\n')
ROBOTS = """# robots.txt for mostafaibrahime.com
# Search engines and AI search/answer bots: welcome. They fetch pages and link back to them.
User-agent: *
Allow: /

User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: PerplexityBot
User-agent: Perplexity-User
Allow: /

# AI training crawlers: not allowed. They copy content to train models.
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: Google-Extended
User-agent: CCBot
User-agent: Applebot-Extended
Disallow: /

Sitemap: https://mostafaibrahime.com/sitemap.xml
"""
open(os.path.join(root,'robots.txt'),'w').write(ROBOTS)
# llms.txt: a short, plain map of the site for AI assistants (llmstxt.org)
def llm_line(r): return '- [%s](%s): %s'%(r['title'].split(' — ')[0],r['can'],r['desc'])
en=[r for r in urls if r['l']=='en']
LL=['# Mostafa Ibrahime','',
 '> Mostafa Ibrahime (مصطفى إبراهيم) is a brand strategist and brand designer working with businesses across the GCC and beyond. He defines what a brand stands for (positioning, Big Idea, naming, brand story) and builds the visual identity to match (logo, colour, typography, guidelines). The site is in English and Arabic; every English page has an Arabic twin under /ar/.','',
 'Contact page: https://mostafaibrahime.com/contact · LinkedIn: https://www.linkedin.com/in/mostafa-ibrahime · Behance: https://www.behance.net/mostafaibrahim30','',
 '## Main pages']+[llm_line(r) for r in en if kind(r['h']) in ('home','section')]
LL+=['','## Project case studies']+[llm_line(r) for r in en if kind(r['h'])=='case']
LL+=['','## Brand strategy write-ups (Mind Behind)']+[llm_line(r) for r in en if kind(r['h'])=='strategy']
LL+=['','## Free files for designers']+[llm_line(r) for r in en if kind(r['h'])=='file']
ja=[j for j in jpages if j['lang']=='en' and '/journal/' in j['can']]
if ja: LL+=['','## Articles']+['- [%s](%s): %s'%(j['title'],j['can'],j['desc']) for j in ja]
LL+=['','## Optional','- [Arabic home page](https://mostafaibrahime.com/ar): the full site in Arabic.','- [Sitemap](https://mostafaibrahime.com/sitemap.xml): every page with its language versions.']
open(os.path.join(root,'llms.txt'),'w').write('\n'.join(LL)+'\n')

json.dump({"cleanUrls":True,"trailingSlash":False,"rewrites":[{"source":"/ar/:path*","destination":"/ar.html"},{"source":"/:path*","destination":"/index.html"}]},open(os.path.join(root,'vercel.json'),'w'),indent=2)
import shutil
for n in ('about','services'):
    shutil.copy(os.path.join(root,'index.html'),os.path.join(root,n+'.html')); shutil.copy(os.path.join(root,'ar.html'),os.path.join(root,'ar',n+'.html'))
print('pages',len(urls))
