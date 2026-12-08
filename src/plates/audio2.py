"""Soundtrack derived from the same state functions that drive the picture."""
import numpy as np, math, wave, sys
from scipy.signal import fftconvolve, butter, sosfilt
sys.argv=['x']
import nous2 as M
import os
RAW=os.environ.get('NOUS_RAW')=='1'
sr=48000; D=160.0 if RAW else 150.0; N=int(sr*D); t=np.arange(N)/sr
rng=np.random.default_rng(5)
TS=[0,12,30,50,70,90,105,120,135,150]
def env(a,b,fi=3,fo=3): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
L=np.zeros(N); R=np.zeros(N); wet=np.zeros((2,N))
# drone (return motif: it is all that remains at the end)
for f,amp,lf in ((55,.5,.05),(82.5,.22,.07),(110,.34,.043),(165,.16,.09),(220,.12,.061),(275,.05,.11),(330,.05,.083)):
    for ch,det in ((L,-0.07),(R,0.07)):
        ph=rng.random()*6.28
        ch+=amp*(0.72+0.28*np.sin(2*np.pi*lf*t+ph))*np.sin(2*np.pi*(f+det)*t+ph)
sw=env(105,121,4,4); L+=0.22*sw*np.sin(2*np.pi*73.4*t); R+=0.22*sw*np.sin(2*np.pi*73.5*t+1)
air=sosfilt(butter(2,[300,1400],'bp',fs=sr,output='sos'),rng.normal(0,1,N))
L+=0.018*air; R+=0.018*np.roll(air,2400)
# a held breath where the fingertip stops short
dip=1-0.6*env(131.0,134.0,1.2,1.5)
L*=dip; R*=dip
def glass(t0,f,amp,att=1.6,dec=7.0,pan=0.5):
    i0=int(t0*sr); n=min(int((att+dec*3)*sr),N-i0)
    if n<=0: return
    tt=np.arange(n)/sr
    e=np.clip(tt/att,0,1)**2*np.exp(-np.clip(tt-att,0,None)/dec)
    s=np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*f*2.005*tt)+0.08*np.sin(2*np.pi*f*2.76*tt)
    wet[0,i0:i0+n]+=amp*e*s*(1-pan); wet[1,i0:i0+n]+=amp*e*s*pan
def pluck(t0,f,amp,pan=0.5,dec=0.5):
    glass(t0,f,amp,att=0.012,dec=dec,pan=pan)
def tick(t0,amp):
    i0=int(t0*sr); n=int(0.25*sr); tt=np.arange(n)/sr
    s=np.sin(2*np.pi*1750*tt)*np.exp(-tt/0.012)+0.6*np.sin(2*np.pi*520*tt)*np.exp(-tt/0.03)+0.5*rng.normal(0,1,n)*np.exp(-tt/0.003)
    for c in (0,1): wet[c,i0:i0+n]+=amp*s*0.5
    L[i0:i0+n]+=amp*s; R[i0:i0+n]+=amp*s
H=55.0
chords=[[16],[12,16],[12,16,20],[16,20,24],[12,18,24],[16,20,27],[10,15,20],[12,16,18,24],[8,12,16]]
for k,ch in enumerate(chords):
    for j,h in enumerate(ch):
        glass(TS[k]+0.3+j*1.4,H*h,0.085,pan=0.3+0.4*((j+k)%2))
for c_ in TS[1:9]: tick(c_,0.4)
# DISTINCTION: two sustained tones whose stereo positions follow the two states; they trade sides at each exchange
th=np.array([M.st_dyad(x)[1] for x in t[::480]]); th=np.interp(t,t[::480],th)
e2=env(14.5,30.5,2,1.5)*0.07
pan0=(1-np.cos(th))/2
for f,p in ((660.0,pan0),(880.0,1-pan0)):
    s=np.sin(2*np.pi*f*t)*e2
    wet[0]+=s*(1-p); wet[1]+=s*p
# DIMENSIONAL EXPANSION: each duplication adds the octave above
for t0,f in ((31.0,440),(35.5,880),(40.0,1760)): glass(t0,f,0.09,att=2.6,dec=4)
# SYMMETRY: each new solid sounds as the old one still rings
for t0,fs in ((52.4,(660,990)),(56.4,(660,880,1320)),(61.4,(550,825,1100)),(65.8,(495,660,990))):
    for j,f in enumerate(fs): glass(t0+j*0.25,f,0.06,att=1.0,dec=3.5,pan=0.35+0.3*(j%2))
# PERIODICITY: the shared counter plucks one of three tones and one of four; the pair repeats only after twelve
f3=(440.0,550.0,660.0); f4=(880.0,990.0,1100.0,1320.0)
for n in range(1,13):
    t0=M.T_STEP0+M.STEP*n+0.7
    if t0<89.9:
        pluck(t0,f3[(-n)%3],0.07,0.3); pluck(t0+0.02,f4[n%4],0.05,0.7)
# CHANGE OF BASIS: a dense cluster of twelve partials thins to pure tones as the operator becomes diagonal
tau=np.array([M.ss(95.6,98.4,x) for x in t[::480]]); tau=np.interp(t,t[::480],tau)
ce=env(91.5,99.5,2.5,1.5)
for k in range(12):
    f=330*2**(k/12.0)*(1+0.0)
    ft=330*(1+k/4.0) if k<8 else 330*(k-5)
    fr=f+(ft-f)*tau
    ph=2*np.pi*np.cumsum(fr)/sr
    s=np.sin(ph)*ce*0.018*(1-0.75*tau*(k%4!=0))
    wet[k%2]+=s
# PHYSICAL DYNAMICS: two tones a fifth apart (3:2), each as loud as its pendulum's swing
pd=np.array([M.st_pend(x)[1:] for x in t[::240]]); p_=np.interp(t,t[::240],pd[:,0]); m_=np.interp(t,t[::240],pd[:,1])
pe=env(98.5,104.9,1.0,0.8)
xl=np.abs(p_+m_)/0.8; xr=np.abs(p_-m_)/0.8
sm=np.ones(4800)/4800
xl=np.convolve(xl,sm,'same'); xr=np.convolve(xr,sm,'same')
L+=0.16*pe*xl*np.sin(2*np.pi*220*t); R+=0.16*pe*xr*np.sin(2*np.pi*330*t)
# MATTER: the resultant falls in pitch as the angle opens (2cos(theta/2))
thw=np.array([M.st_water(x) for x in t[::480]]); thw=np.interp(t,t[::480],thw)
fw=220*2*np.cos(thw/2)
s=np.sin(2*np.pi*np.cumsum(fw)/sr)*env(113.4,119.8,1.2,1.5)*0.05
wet[0]+=s; wet[1]+=s
# RETURN: the chord contracts to one note, then the drone alone
for j,(t0,f) in enumerate(((145.6,1320),(146.1,990),(146.6,880),(147.1,660))): pluck(t0,f,0.05,0.3+0.13*j,dec=1.2)
glass(147.6,880,0.07,att=0.6,dec=1.6)
n=int(3.2*sr); ir=rng.normal(0,1,(2,n))*np.exp(-np.arange(n)/sr/0.9)
sos=butter(2,[200,6000],'bp',fs=sr,output='sos')
out=np.vstack([L,R])
for c in (0,1):
    out[c]+=wet[c]*0.6+fftconvolve(wet[c],sosfilt(sos,ir[c]),mode='full')[:N]*0.035
if not RAW:
    out*=np.clip(t/4,0,1)**1.5*np.clip((D-t)/3.5,0,1)**1.5
out/=np.abs(out[:, :int(150*sr)]).max()/0.7
w=wave.open('audio2_raw.wav' if RAW else 'audio2.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out.T*32767).astype(np.int16).tobytes()); w.close()
print('ok')
