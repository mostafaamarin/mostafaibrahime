import json, os, re, html, sys
root=sys.argv[1]; data=json.load(open(sys.argv[2]))
src=open(os.path.join(root,'index.html')).read()
E_=lambda v: html.escape(v, quote=True)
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
# sitemap
L=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for r in urls:
    pr='1.0' if r['h']=='' else ('0.9' if r['h'] in ('projects',) else '0.8')
    L.append('<url><loc>%s</loc><xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="ar" href="%s"/><xhtml:link rel="alternate" hreflang="x-default" href="%s"/><changefreq>monthly</changefreq><priority>%s</priority></url>'%(E_(r['can']),E_(r['en']),E_(r['ar']),E_(r['en']),pr))
L.append('</urlset>')
open(os.path.join(root,'sitemap.xml'),'w').write('\n'.join(L)+'\n')
open(os.path.join(root,'robots.txt'),'w').write('User-agent: *\nAllow: /\n\nSitemap: https://mostafaibrahime.com/sitemap.xml\n')
json.dump({"cleanUrls":True,"trailingSlash":False,"rewrites":[{"source":"/ar/:path*","destination":"/ar.html"},{"source":"/:path*","destination":"/index.html"}]},open(os.path.join(root,'vercel.json'),'w'),indent=2)
import shutil
for n in ('about','services'):
    shutil.copy(os.path.join(root,'index.html'),os.path.join(root,n+'.html')); shutil.copy(os.path.join(root,'ar.html'),os.path.join(root,'ar',n+'.html'))
print('pages',len(urls))
