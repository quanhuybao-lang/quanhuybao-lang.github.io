"""Usage: python3 _tools/add_post.py post.json   (run from the repository root; see GUIDE.md)"""
import json,re,sys,os,datetime
from html import escape
from urllib.parse import urlparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cover
p=json.load(open(sys.argv[1])); S='https://hbcomputer.com'
for k in 'slug title summary category icon alt price app_url body sources checked'.split(): assert p.get(k),f'missing {k}'
slug=p['slug']; assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*',slug),'bad slug'
f=f'posts/{slug}.html'; assert not os.path.exists(f),'post already exists'
assert len(p['sources'])>=2,'need at least 2 sources'
for u in p['sources']+[p['app_url']]: assert u.startswith('https://'),u
assert not re.search(r'<(?!/?(p|h2|ul|li|strong|em)>)',p['body']),'body: only plain p h2 ul li strong em tags'
date=datetime.date.fromisoformat(p['date']) if p.get('date') else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).date()
nice=f'{date.day} {date:%b %Y}'; e=escape; T,D=e(p['title']),e(p['summary']); cat=e(p['category']); alt=e(p['alt'])
idx=open('index.html').read(); rows=re.findall(r'<a class="row".*?</a>',idx,re.S); assert rows
im=cover.draw(p['icon'],slug); im.save(f'img/{slug}.webp',quality=84); im.resize((640,360)).save(f'img/{slug}-s.webp',quality=80); im.save(f'img/{slug}.jpg',quality=85)
def pic(up,sizes,first): return f'<img src="{up}img/{slug}{first}.webp" srcset="{up}img/{slug}-s.webp 640w, {up}img/{slug}.webp 1280w" sizes="{sizes}" width="1280" height="720" alt="{alt}"'
spec=f'<div><dt>Price</dt><dd>{e(p["price"])}</dd></div>'+(f'<div><dt>Free plan</dt><dd class="free">{e(p["free"])}</dd></div>' if p.get('free') else '')
t=open('posts/kling-4-5.html').read()   # layout template
def sub(a,b,s,n=1):
    s,c=re.subn(a,lambda m:b,s,count=n,flags=re.S); assert c,f'template changed: {a}'; return s
ld=json.dumps({"@context":"https://schema.org","@type":"BlogPosting","headline":p['title'],"description":p['summary'],"datePublished":str(date),"image":f"{S}/img/{slug}.jpg","author":{"@type":"Organization","name":"HB AI"}}).replace('<','\\u003c')
t=sub(r'<title>.*?</title>',f'<title>{T} | HB AI</title>',t)
t=sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{D}">',t)
t=sub(r'(?<=og:title" content=")[^"]*',f'{T} | HB AI',t); t=sub(r'(?<=og:description" content=")[^"]*',D,t)
t=t.replace(S+'/posts/kling-4-5',f'{S}/posts/{slug}'); t=sub(r'(?<=og:image" content=")[^"]*',f'{S}/img/{slug}.jpg',t)
t=sub(r'<script type="application/ld\+json">.*?</script>',f'<script type="application/ld+json">{ld}</script>',t)
src=', '.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(urlparse(u).netloc.removeprefix("www."))}</a>' for u in p['sources'])
c=datetime.date.fromisoformat(p['checked'])
more=''
for r in rows[:9]:
    h=re.search(r'href="posts/([^"]+)"',r)[1]; i=re.search(r'<img.*?>',r,re.S)[0].replace('img/','../img/'); h3=re.search(r'<h3>.*?</h3>',r,re.S)[0]
    if 'data-pin' in r and more.count('<h3>')==0 and len(rows)>4: continue
    more+=f'<a href="{h}">{i}{h3}</a>'
    if more.count('<h3>')==3: break
main=f'''<main class="wrap"><div class="cover">{pic("../","(max-width:1300px) 92vw, 1240px","")}></div><article class="art"><h1>{T}</h1><div class="main"><p class="sum">{D}</p><div class="body">{p["body"]}</div><div class="src">Compiled from public sources, not hands-on testing. Prices checked {c.day} {c:%b %Y}.<br>Sources: {src}</div></div>
<aside class="side"><dl class="spec"><div><dt>Published</dt><dd>{nice}</dd></div></dl><div style="height:12px"></div><dl class="spec">{spec}</dl><a class="btn" href="{e(p["app_url"])}" target="_blank" rel="noopener">Visit the app</a></aside></article><section class="more"><h2>Read next</h2><div class="grid">{more}</div></section></main>'''
t=sub(r'<main.*?</main>',main,t); open(f,'w').write(t)
text=e(f"{p['title']} {p['summary']} {p['category']}".lower())
row=f'<a class="row" href="{f}" data-cat="{cat}" data-text="{text}">{pic("","(max-width:680px) 90vw, 400px","-s")} loading=lazy><div><h3>{T}</h3><p>{D}</p><p class="when">{nice}</p></div><dl class="spec">{spec}</dl></a>'
at=idx.index(next(r for r in rows if 'data-pin' not in r)); idx=idx[:at]+row+idx[at:]
if f'data-cat="{cat}" aria-pressed' not in idx:
    a='</div><input id="q"'; assert a in idx; idx=idx.replace(a,f'<button type="button" data-cat="{cat}" aria-pressed="false">{cat}</button>'+a)
open('index.html','w').write(idx)
s=open('sitemap.xml').read(); open('sitemap.xml','w').write(s.replace('</urlset>',f'<url><loc>{S}/posts/{slug}</loc></url>\n</urlset>'))
print('added',f)
