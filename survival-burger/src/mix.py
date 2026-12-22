import wave,numpy as np
from scipy.signal import butter,sosfilt,stft,istft
SR=48000;D=10.2;N=int(SR*D);rng=np.random.default_rng(0)
def rd(i): return np.frombuffer(wave.open(f'au/{i}.wav').readframes(10**9),'i2').astype('f8')/32768
def dn(a,k=1.6,fl=.08):
    f,t,Z=stft(a,SR,nperseg=2048);n=np.quantile(abs(Z),.25,axis=1,keepdims=True)
    G=np.clip(1-k*n/(abs(Z)+1e-9),fl,1);return istft(Z*G,SR,nperseg=2048)[1]
def bp(a,lo,hi): return sosfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),a)
C={i:bp(dn(rd(i)),160,15000) for i in [8005,8007,8008,8009,8011,8015,8018,8023,8006]}
g=.298;t0=1.19;ev=lambda n:t0+n*g
A=np.zeros(N+SR*3)
def seg(i,lo,hi,L):
    """el golpe con más ataque dentro del rango (rangos sin voces)"""
    a=C[i];s,e=int(lo*SR),int(hi*SR);h=480;x=a[s:e];E=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))
    fut=np.convolve(E,np.ones(4)/4,'full')[3:3+len(E)];pre=np.r_[np.full(6,E.mean()),np.convolve(E,np.ones(6)/6,'valid')][:len(E)]
    p=int(np.argmax((fut/(pre+1e-4))*fut**.5)[()]);q=max(s+p*h-240,0);return a[q:q+int(L*SR)].copy()
def add(x,t,pk,dec):
    n=len(x);env=np.minimum(np.arange(n)/96,1)*np.exp(-np.arange(n)/SR/dec);env*=np.clip((n-np.arange(n))/960,0,1)
    x=x*env;x=x/(abs(x).max()+1e-9)*pk;s=int(t*SR);A[s:s+n]+=x
#            toma, rango, etapa
for n,(i,lo,hi),pk,dec in [(0,(8007,9,10.4),.5,.16),(1,(8008,2.6,4.6),.5,.2),(2,(8009,1,4),.5,.2),(3,(8005,2.8,4.5),.7,.45),(4,(8011,.2,2.5),.55,.2),(5,(8011,2.5,3.7),.55,.2),(6,(8007,5,9),.5,.2),(7,(8023,2,3.5),.55,.25),(8,(8015,.1,1.7),.45,.18),(8.5,(8009,2,4),.45,.15),(9,(8018,5.3,5.8),.5,.2),(10,(8018,5.8,6.5),.6,.6)]:
    add(seg(i,lo,hi,.9),ev(n),pk,dec)
# plancha chisporroteando
z=C[8005][int(3.1*SR):int(8.9*SR)];z=bp(z,900,14000);z/=np.sqrt((z**2).mean());L=N;zz=np.zeros(L);k=len(z);f=SR//2
p=0
while p<L:
    w=np.ones(k);w[:f]=np.sin(np.linspace(0,np.pi/2,f));w[-f:]=np.cos(np.linspace(0,np.pi/2,f));m=min(k,L-p);zz[p:p+m]+=(z*w)[:m];p+=k-f
t=np.arange(N)/SR
A[:N]+=zz*np.interp(t,[0,.3,1.1,2.0,2.2,3.2,4.2,6.1,6.3,9,10.2],[0,.03,.05,.045,.085,.06,.055,.055,.022,.018,0])
# ritmo suave propio (golpe de mesa + shaker)
def kick(v=1):
    n=int(.22*SR);u=np.arange(n)/SR;return v*np.sin(2*np.pi*(52*u+18*(1-np.exp(-u*38))/38*4))*np.exp(-u*17)
def shk(v): n=int(.05*SR);return v*bp(rng.normal(size=n),6000,13000)*np.exp(-np.arange(n)/SR/.013)
for j in range(17):
    s=int(ev(j)*SR);
    if j%2==0:
        q=kick(.26);A[s:s+len(q)]+=q
    q=shk(.10 if j%2 else .06);A[s:s+len(q)]+=q
    s+=int(g/2*SR);q=shk(.04);A[s:s+len(q)]+=q
q=kick(.4);s=int(6.17*SR);A[s:s+len(q)]+=q
A=A[:N];A=np.tanh(A*1.15);A*=.8/abs(A).max()
wave_o=wave.open('mix.wav','wb');wave_o.setparams((1,2,SR,0,'NONE',''));wave_o.writeframes((A*32767).astype('i2').tobytes());wave_o.close()
n=int(.05*SR);E=20*np.log10(np.sqrt((A[:N//n*n].reshape(-1,n)**2).mean(1))+1e-6);print(' '.join('%d'%x for x in E))
