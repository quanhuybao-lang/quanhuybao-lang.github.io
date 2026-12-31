import numpy as np, soundfile as sf, json, re
from kokoro_onnx import Kokoro
L=["Got a silent video? Type the sound you want, and ChatGPT makes it.",
"OpenAI added sound generation to ChatGPT on December twenty third.",
"It makes sound effects, background ambience, music without singing, and spoken lines.",
"Say what you want, and when. Like a door creak as someone walks in.",
"Rain too loud? Just say so, and it makes a new version.",
"The catch? It's not in the free plan. You need a paid one, from Go up.",
"It works on the web and desktop. Pick Work mode, not Instant.",
"It won't sing, copy a real voice, or clean up your own recordings.",
"And every clip reportedly carries a hidden mark that says, made by AI.",
"More new AI apps, in plain words, at H B computer dot com."]
CAP=[s.replace("twenty third","23").replace("H B computer dot com","hbcomputer.com") for s in L]
k=Kokoro('tts/kokoro-v1.0.onnx','tts/voices-v1.0.bin'); SR=24000; t=.25; parts=[]; meta=[]
for s,c in zip(L,CAP):
    a,sr=k.create(s,voice='am_michael',speed=1.17,lang='en-us'); assert sr==SR
    i=np.where(abs(a)>.01)[0]; a=a[max(0,i[0]-400):i[-1]+1500]; d=len(a)/SR
    w=c.split(); wt=[len(re.sub(r'\W','',x))+2+(4 if x[-1] in '.,' else 0) for x in w]; cs=np.cumsum([0]+wt)/sum(wt)*d
    meta.append(dict(start=round(t,3),end=round(t+d,3),words=[[x,round(t+cs[j],3)] for j,x in enumerate(w)])); parts.append((t,a)); t+=d+.32
T=round(t+1.0,2); n=int(T*SR); v=np.zeros(n+SR)
for s,a in parts: i=int(s*SR); v[i:i+len(a)]+=a
v=v[:n]; v/=abs(v).max()
x=np.arange(n)/SR; m=np.zeros(n); bpm=92; b=60/bpm; bar=4*b
ch=[[110,164.8,220,261.6],[146.8,220,261.6,349.2],[87.3,174.6,261.6,329.6],[98,196,246.9,329.6]]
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
def rain(q0,q1,g0,g1,sw):
    s=int(q0*SR); l=int((q1-q0)*SR); z=np.arange(l)/SR; w=r.normal(size=l); w=np.convolve(w,np.ones(5)/5,'same')-np.convolve(w,np.ones(60)/60,'same')
    e=np.minimum(1,np.minimum(z/.3,(q1-q0-z)/.4)); lv=g0+(g1-g0)*np.clip((z-(sw-q0))/.7,0,1); fx[s:s+l]+=w*e*lv
rain(.05,meta[1]['start']-.1,.16,.16,0)
rain(meta[4]['start']-.15,meta[5]['start']-.15,.24,.05,[w for w in meta[4]['words'] if w[0]=='new'][0][1])
fade=np.minimum(1,np.minimum(x/.2,(T-x)/1.2)); out=v*.82+(m*.26*duck+fx)*fade
sf.write('mix.wav',np.tanh(out*1.05)*.93,SR); json.dump(dict(T=T,lines=meta),open('t.json','w')); print(T,[(q['start'],q['end']) for q in meta])
