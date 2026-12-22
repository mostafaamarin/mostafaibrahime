# SEO build (run after every change to index.html)

The site has real URLs (/driver, /ar/driver, /mind/coastra ...). Each URL is a prerendered
copy of index.html with its own title, description, canonical, hreflang and Open Graph tags.

1. Edit the source page, then copy it in as index.html (the un-prerendered source).
2. Serve a folder that holds ONLY the source index.html plus links to img/, films/, fonts/ and the favicons
   (if you serve the repo itself, serve.py hands back the old built <route>.html files and the build copies stale content):
   mkdir /tmp/srv && cp index.html /tmp/srv/ && for d in img films fonts favicon-16.png favicon-32.png favicon.ico apple-touch-icon.png; do ln -s "$PWD/$d" /tmp/srv/$d; done
   python3 tools/serve.py /tmp/srv 8766 &
3. node tools/prerender.js http://127.0.0.1:8766 /tmp/routes.json
4. python3 tools/build.py "$PWD" /tmp/routes.json
   -> writes <route>.html, ar/<route>.html, sitemap.xml, robots.txt, vercel.json

Note: step 3 must load the un-prerendered source. The build reads index.html as the template,
so always restore the clean source index.html before running it again.

Keep googledae085b69bee1336.html in the repo root: it is the Google Search Console verification file.

A <video data-src="..."> gets its film from the script (chosen for the screen size); build.py strips its src from the static copy.

## Search and AI files (written by build.py on every build)
- robots.txt: search engines and AI search bots (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User) allowed; AI training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot, Applebot-Extended) disallowed. Edit ROBOTS in build.py, not the file.
- llms.txt: a plain map of the site for AI assistants, generated from the page titles and descriptions.
- Every page gets a second JSON-LD block (page type, breadcrumb, and a CreativeWork for each project and strategy).

## Journal (articles)
- Sources in journal-src/ (not deployed): articles.json plus <slug>.en.html and <slug>.ar.html. Each body must open with <div class="answer"> (the direct answer), and each article lists its sources in articles.json.
- build.py calls tools/journal.py, which writes journal.html, ar/journal.html, journal/<slug>.html and ar/journal/<slug>.html, and adds them to sitemap.xml and llms.txt.
- When you edit an article, change "modified" in articles.json.

## IndexNow
- The key file is the <32 hex>.txt in the repo root; keep it there.
- After a deploy is live: python3 tools/indexnow.py (whole sitemap) or python3 tools/indexnow.py URL ... (only the changed pages).

## Files (free downloads)
- Data: `FILES` in index.html. Each entry has an id (-> /files/<id>), a PDF in downloads/, a cover and three page images in img/ (plus img/m/ copies) and a 1200x630 share image `file_<id>_og.jpg`.
- Every English string needs an `AR` entry, including "<Name> file" (the page title).
- Clarity events: file_download, file_read and file_<id>.
