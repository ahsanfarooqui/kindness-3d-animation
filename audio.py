import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=53.0; N=int(SR*D); dry=np.zeros((N+SR*4,2)); wet=np.zeros_like(dry); rng=np.random.default_rng(1)
def add(x,t,g,p=0,w=.35):
    i=int(t*SR); n=min(len(x),len(dry)-i); st=np.stack([x[:n]*np.cos((p+1)*np.pi/4),x[:n]*np.sin((p+1)*np.pi/4)],1)*g; dry[i:i+n]+=st; wet[i:i+n]+=st*w
f=lambda m:440*2**((m-69)/12); T=lambda d:np.arange(int(SR*d))/SR
def pluck(m,d=1.6): t=T(d);h=f(m);return (np.sin(2*np.pi*h*t)*np.exp(-3.2*t)+.35*np.sin(4*np.pi*h*t)*np.exp(-6*t)+.12*np.sin(2*np.pi*h*5.4*t)*np.exp(-22*t))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.05)
def pad(m,d):
    t=T(d);h=f(m);x=sum(np.sin(2*np.pi*h*k*(1+e)*t+k)/k**1.8 for k in(1,2,3,4) for e in(-.0025,.0025)); return x*np.clip(t/.6,0,1)*np.clip((d-t)/.7,0,1)
def bell(m,d=2.5): t=T(d);h=f(m);return (np.sin(2*np.pi*h*t)+.5*np.sin(2*np.pi*2.76*h*t)*np.exp(-4*t)+.25*np.sin(2*np.pi*5.4*h*t)*np.exp(-9*t))*np.exp(-2.4*t)*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.1)
def nz(d,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.standard_normal(int(SR*d)))
def sweep(a,b,d): t=T(d);h=a*(b/a)**(t/d);return np.sin(2*np.pi*np.cumsum(h)/SR)*np.sin(np.pi*t/d)
C=dict(C=(48,60,64,67),G=(43,59,62,67),Am=(45,60,64,69),F=(41,60,65,69),Em=(40,59,64,67))
P='C G Am F C G F G C Am F C Em Am F G C F G C'.split(); B=2/3; BAR=4*B
mel={0:[(0,79),(1.5,76),(2,79),(3,84)],1:[(0,83),(1.5,79),(3,74)],2:[(0,76),(1.5,72),(2,76),(3,81)],3:[(0,79),(1,77),(2,72)],4:[(0,79),(1.5,76),(2,79),(3,84)],5:[(0,86),(1.5,83),(3,79)],6:[(0,81),(1,84),(2,81),(3,77)],7:[(0,79),(2,83)],8:[(0,84)],
9:[(0,76),(2,72)],10:[(0,69),(2,72)],11:[(0,67)],12:[(0,71),(2,67)],13:[(0,69)],14:[(0,72),(1,77),(2,81)],15:[(0,79),(1,83),(2,86),(3,83)],16:[(0,84),(1,79),(1.5,84),(2,88),(3,86)],17:[(0,84),(1,81),(1.5,84),(2,89),(3,88)],18:[(0,86),(1,83),(2,79),(3,83)],19:[(0,84)]}
for i,ch in enumerate(P):
    t0=i*BAR; n=C[ch]; low=9<=i<=13; fin=i>=14; last=i==19
    for m in n[1:]: add(pad(m,BAR+.7),t0,.024 if low else .017 if not fin else .026,0,.5)
    add(pad(n[0],BAR+.3),t0,.05 if not low else .04)
    if not low and not last:
        for k in range(8): add(pluck(n[1+[0,1,2,1,0,2,1,2][k]]+0),t0+k*B/2,.085 if k%2==0 else .06,(-.4,.4)[k%2])
        for k in range(8): x=nz(.07,6000,12000); add(x*np.exp(-T(.07)*60),t0+k*B/2,.035 if k%2 else .016,.3,.1)
        for k in(0,2): t=T(.25); add(np.sin(2*np.pi*(55*t+5*(1-np.exp(-30*t))))*np.exp(-14*t),t0+k*B,.2,0,.05)
    elif low:
        for k in(0,2,4,6): add(pluck(n[1+(k//2)%3]),t0+k*B/2,.05,.2)
    for b,m in mel[i]:
        add(pluck(m,2.2),t0+b*B,.13 if not low else .1,.1,.6)
        if fin: add(bell(m+0),t0+b*B,.03,-.2,.8)
for t0 in(13.4,21.7,29.1):
    for k,m in enumerate((84,88,91,96)): add(bell(m),t0+k*.075,.07,(-.3,-.1,.1,.3)[k],.9)
for k in range(3): add(sweep(780,1050,.28),15.7+k*1.55,.05,-.3,.3)         # mews
add(nz(.35,500,3000)*np.exp(-T(.35)*9),18.3,.25)                               # umbrella
add(sweep(400,900,.3),19.2,.05); add(sweep(260,150,.18),19.75,.2); add(sweep(900,500,.45),19.8,.035); add(sweep(500,820,.3),20.7,.05)
for k in range(2): add(sweep(520,300,.11),28.7+k*.24,.12,.2)                    # pup
r=nz(18,900,9000); rl=sosfilt(butter(2,500,'low',fs=SR,output='sos'),rng.standard_normal(len(r)))*2; t=T(18)
env=np.interp(t+23.6,[23.6,26.5,37.5,39.6,41],[0,1,1,.25,0]); add((r*.7+rl)*env,23.6,.042,-.5,.1); add(np.roll(r*.7+rl,9999)*env,23.6,.042,.5,.1)
for k,m in enumerate((72,76,79,84)): add(bell(m),36.75+k*.11,.05,0,.9)
for k in range(8): add(bell(84+[0,2,4,7,9,12,14,16][k],1.6),40.95+k*.22,.035,(-1)**k*(k/10),.9)
x=nz(1.1,1500,9000)*(T(1.1)/1.1)**2; add(x,43.6,.07,0,.5)
for k,m in enumerate((72,79,84,88,91)): add(bell(m,3.5),44.65+k*.06,.07,0,.9)
for k,m in enumerate((84,91)): add(bell(m),46.0+k*.09,.07,0,.9)
for t0,p in((46.3,0),(47.9,-.6)):
    q=nz(.3,300,6000)*np.exp(-T(.3)*22); add(q,t0,.32,p,.5)
for k in range(260):                                                          # applause
    t0=46.4+rng.random()*3.2; d=.03; add(nz(d,900,3500)*np.exp(-T(d)*130),t0,.09*rng.random()*(1-max(0,t0-48)/1.8),rng.uniform(-.8,.8),.5)
L=int(2.2*SR); ir=rng.standard_normal((L,2))*np.exp(-np.arange(L)/SR*3.1)[:,None]; ir=sosfilt(butter(1,[250,5500],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1); m=dry[:N]+rv*.8
m*=np.interp(np.arange(N)/SR,[0,.05,51.6,53],[0,1,1,0])[:,None]; m=np.tanh(m/np.abs(m).max()*1.5); m*=.85/np.abs(m).max()
from scipy.io import wavfile; wavfile.write('a.wav',SR,(m*32767).astype(np.int16))
