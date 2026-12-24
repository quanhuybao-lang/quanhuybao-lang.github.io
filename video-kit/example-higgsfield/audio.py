import numpy as np, soundfile as sf, json, re
from kokoro_onnx import Kokoro
L=["Stop paying for five different AI video apps.",
"Higgsfield puts the big ones in one place. Kling, Seedance, Veo, and more.",
"Pick a model, type your idea, and pay from one credit balance.",
"Here's a trick. Make a cheap draft first, in four eighty p.",
"Then upgrade only the ones you like to ten eighty p.",
"In the US, plans start at nineteen dollars a month. The free plan is just enough for a quick test.",
"Now the downsides. Unused credits don't roll over, and some users say refunds are hard to get.",
"So start with one month. Don't buy a full year on day one.",
"The full guide is at H B computer dot com. It has an affiliate link, so we may earn a commission."]
CAP=[s.replace("four eighty p","480p").replace("ten eighty p","1080p").replace("nineteen dollars","$19").replace("H B computer dot com","hbcomputer.com") for s in L]
k=Kokoro('tts/kokoro-v1.0.onnx','tts/voices-v1.0.bin'); SR=24000; t=.25; parts=[]; meta=[]
for s,c in zip(L,CAP):
    a,sr=k.create(s,voice='am_michael',speed=1.08,lang='en-us'); assert sr==SR
    i=np.where(abs(a)>.01)[0]; a=a[max(0,i[0]-400):i[-1]+1500]; d=len(a)/SR
    w=c.split(); wt=[len(re.sub(r'\W','',x))+2+(4 if x[-1] in '.,' else 0) for x in w]; cs=np.cumsum([0]+wt)/sum(wt)*d
    meta.append(dict(start=round(t,3),end=round(t+d,3),words=[[x,round(t+cs[j],3)] for j,x in enumerate(w)])); parts.append((t,a)); t+=d+.32
T=round(t+1.0,2); n=int(T*SR); v=np.zeros(n+SR)
for s,a in parts: i=int(s*SR); v[i:i+len(a)]+=a
v=v[:n]; v/=abs(v).max()
x=np.arange(n)/SR; m=np.zeros(n); bpm=108; b=60/bpm; bar=4*b
ch=[[146.8,220,293.7,349.2],[116.5,233.1,293.7,349.2],[87.3,220,261.6,349.2],[130.8,196,261.6,329.6]]
for i in range(int(T/bar)+1):
    s=int(i*bar*SR); e=min(n,int((i+1)*bar*SR+.3*SR)); 
    if s>=n: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/.25)*np.minimum(1,np.maximum(0,(bar+.3-tt)/.35))
    for f in ch[i%4]: m[s:e]+=env*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*f*1.003*tt)+.15*np.sin(4*np.pi*f*tt))*.09
    for j in range(8):
        q=s+int(j*b/2*SR); f=ch[i%4][1+(j*2)%3]*2; l=min(int(.3*SR),n-q)
        if l>0: z=np.arange(l)/SR; m[q:q+l]+=np.sin(2*np.pi*f*z)*np.exp(-z*13)*.13
r=np.random.default_rng(1)
for i in range(int(T/b)):
    s=int(i*b*SR); l=min(int(.22*SR),n-s); z=np.arange(l)/SR
    if i%2==0: m[s:s+l]+=np.sin(2*np.pi*(50*z+5*(1-np.exp(-z*28))))*np.exp(-z*15)*.55
    q=s+int(b/2*SR); l=min(int(.05*SR),n-q)
    if l>0: m[q:q+l]+=np.diff(r.normal(size=l+1))*np.exp(-np.arange(l)/SR*90)*.05
g=np.convolve(abs(v),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(g/.06,0,1)
fx=np.zeros(n)
for q in meta[1:]:
    s=int((q['start']-.3)*SR); l=int(.35*SR); z=np.arange(l)/l; wn=np.convolve(r.normal(size=l),np.ones(9)/9,'same'); fx[s:s+l]+=wn*np.sin(np.pi*z)**2*.10
fade=np.minimum(1,np.minimum(x/.2,(T-x)/1.2)); out=v*.82+(m*.26*duck+fx)*fade
sf.write('mix.wav',np.tanh(out*1.05)*.93,SR); json.dump(dict(T=T,lines=meta),open('t.json','w')); print(T,[(q['start'],q['end']) for q in meta])
