import http.server, os, sys
root=sys.argv[1]; port=int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def log_message(s,*a): pass
    def send_head(s):
        p=s.path.split('?')[0].split('#')[0]
        fp=os.path.join(root,p.lstrip('/'))
        if p!='/' and not os.path.isfile(fp):
            if os.path.isfile(fp.rstrip('/')+'.html'): s.path=p.rstrip('/')+'.html'
            elif not os.path.splitext(p)[1]: s.path='/index.html'
        return super().send_head()
http.server.ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
