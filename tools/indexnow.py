"""Tell IndexNow search engines (Bing, Yandex, Naver, Seznam...) which pages changed.

Usage (after a deploy is live):
  python3 tools/indexnow.py                 # submit every URL in sitemap.xml
  python3 tools/indexnow.py URL [URL ...]   # submit only these URLs

The key is the name of the <key>.txt file in the repo root, which Vercel serves at
https://mostafaibrahime.com/<key>.txt. Keep that file in the repo permanently.
"""
import glob, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'mostafaibrahime.com'
keys = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, '*.txt'))
        if re.fullmatch(r'[0-9a-f]{32}', os.path.basename(p)[:-4])]
if len(keys) != 1:
    sys.exit('Expected exactly one IndexNow key file (<32 hex chars>.txt) in the repo root, found %d' % len(keys))
key = keys[0]
urls = sys.argv[1:] or re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf8').read())
body = json.dumps({'host': HOST, 'key': key, 'keyLocation': 'https://%s/%s.txt' % (HOST, key), 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print('IndexNow answered', r.status, 'for', len(urls), 'URLs (200 = received, 202 = received, key check pending)')
except urllib.error.HTTPError as e:
    print('IndexNow answered', e.code, e.read()[:300].decode('utf8', 'replace'))
    print('403 = key file not reachable yet; 422 = a URL is not on', HOST, '; 429 = too many requests, try later')
