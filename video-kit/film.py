import sys,json,subprocess
from playwright.sync_api import sync_playwright
D=json.load(open('t.json')); N=round(D['T']*30); mode=sys.argv[1]
with sync_playwright() as p:
    g=p.chromium.launch(args=['--allow-file-access-from-files']).new_page(viewport={'width':1080,'height':1920}); g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file://'+__import__('os').path.abspath('page.html')); g.evaluate('d=>init(d)',D)
    if mode=='still':
        for i,t in enumerate(map(float,sys.argv[2:])): g.evaluate('t=>draw(t)',t); g.screenshot(path=f's{i}.jpg',type='jpeg',quality=92)
    else:
        k,K=int(sys.argv[2]),int(sys.argv[3]); a,b=N*k//K,N*(k+1)//K
        f=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -framerate 30 -i - -vf scale=in_range=full:out_range=tv,format=yuv420p -c:v libx264 -crf 18 -preset veryfast -threads 1 tmp{k}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b): g.evaluate('t=>draw(t)',n/30); f.stdin.write(g.screenshot(type='jpeg',quality=92))
        f.stdin.close(); assert f.wait()==0; subprocess.run(['mv',f'tmp{k}.mp4',f'part{k}.mp4'])
