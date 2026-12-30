import http.server,threading,functools,base64,json,sys
from playwright.sync_api import sync_playwright
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/build');h.log_message=lambda *a:None
s=http.server.ThreadingHTTPServer(('127.0.0.1',8123),h);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    g=b.new_page();g.on('console',lambda m:print(m.text[:200]) if m.type=='error' else None);g.on('pageerror',lambda e:print('ERR',e))
    g.goto('http://127.0.0.1:8123/render.html');g.wait_for_function('window.ready',timeout=60000)
    out={}
    for k in g.evaluate('kinds'):
        m=g.evaluate('k=>sheet(k,32,8,176,0,2)',k);hi=g.evaluate('k=>sheet(k,2,2,256,Math.PI/2,3)',k)
        out[k]=[*m,*hi];print(k,[len(x)//1024 for x in out[k]],flush=True)
    open('sprites.json','w').write(json.dumps(out));b.close()
