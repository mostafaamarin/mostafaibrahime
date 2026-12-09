# SEO build (run after every change to index.html)

The site has real URLs (/driver, /ar/driver, /mind/coastra ...). Each URL is a prerendered
copy of index.html with its own title, description, canonical, hreflang and Open Graph tags.

1. Edit the source page, then copy it in as index.html (the un-prerendered source).
2. python3 tools/serve.py "$PWD" 8765 &
3. node tools/prerender.js http://127.0.0.1:8765 /tmp/routes.json
4. python3 tools/build.py "$PWD" /tmp/routes.json
   -> writes <route>.html, ar/<route>.html, sitemap.xml, robots.txt, vercel.json

Note: step 3 must load the un-prerendered source. The build reads index.html as the template,
so always restore the clean source index.html before running it again.

Keep googledae085b69bee1336.html in the repo root: it is the Google Search Console verification file.
