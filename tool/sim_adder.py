# encoding: utf-8
"""Circuit simulation of cards BI6 and BI7 (5 transistors): LED currents for all sums, battery voltages and 5 % parts.
Takes a few minutes. Reuse the solver for other small transistor circuits."""
import numpy as np, random
VT=.02585
def ex(x): return np.exp(x) if x<44 else np.exp(44)*(x-43)
def solve(a,b,V,tol,beta,seed):
    rnd=random.Random(seed); R=lambda r:r*(1+tol*rnd.uniform(-1,1)); Vf=1.9+rnd.uniform(-.1,.1)*(tol>0)   # red LED at 10 mA
    Is=1.8e-14*(10**(rnd.uniform(-.3,.3)) if tol else 1); n=1.9; Il=.01/np.exp(Vf/(n*VT))
    N={}; 
    def k(x): return N.setdefault(x,len(N))
    res=[];q=[];d=[]
    fixed={'+':V,'0':0.}
    for i,x in enumerate((a&1,b&1,a>>1,b>>1)): fixed['in%d'%i]=V if x else 0.
    def stage(s,ins):
        for x in ins: res.append((x,s+'b1',R(10e3))); res.append((x,s+'b2',R(10e3)))
        res.extend([(s+'b1','0',R(1500)),('+',s+'b2',R(22e3)),(s+'b2',s+'n',R(4700)),('+',s+'n',R(1e3)),('+',s+'c2',R(470)),('+',s+'l',R(470))])
        q.append((s+'b1',s+'n','0')); q.append((s+'b2',s+'c2',s+'e')); d.append((s+'e','0')); d.append((s+'l',s+'n'))
    stage('x',['in0','in1','0']); res.extend([('xn','ib',R(10e3)),('+','C',R(1e3))]); q.append(('ib','C','0')); stage('y',['in2','in3','C'])
    for t in res+q+d:
        for x in t:
            if isinstance(x,str) and x not in fixed: k(x)
    v=np.full(len(N),.3); g=lambda x:fixed[x] if x in fixed else v[N[x]]
    def F():
        f=np.zeros(len(N))
        def add(x,i):
            if x in N: f[N[x]]+=i
        for p,m,r in res: i=(g(p)-g(m))/r; add(p,i); add(m,-i)
        for p,m in d: i=Il*(ex((g(p)-g(m))/(n*VT))-1); add(p,i); add(m,-i)
        for B,C,E in q:
            f1=Is*(ex((g(B)-g(E))/VT)-1); r1=Is*(ex((g(B)-g(C))/VT)-1); ib=f1/beta+r1/4; ic=f1-r1-r1/4
            add(B,ib); add(C,ic); add(E,-ib-ic)
        return f+1e-9*v
    for it in range(400):
        f=F(); J=np.zeros((len(v),)*2)
        for j in range(len(v)): v[j]+=1e-6; J[:,j]=(F()-f)/1e-6; v[j]-=1e-6
        dx=np.linalg.solve(J,-f); m=abs(dx).max(); v+=dx*min(1,(.1 if it<250 else .004)/m if m>(.1 if it<250 else .004) else 1)
        if m<1e-5: break
    else: return None
    led=lambda p,m:1e3*Il*(ex((g(p)-g(m))/(n*VT))-1)
    return led('xe','0'),led('ye','0'),led('yl','yn'),led('xl','xn')
if __name__=='__main__':
    def run(V,tol,beta,seed):
        on,off=99,0
        for a in range(4):
            for b in range(4):
                r=solve(a,b,V,tol,beta,seed)
                if r is None: return None
                want=[(a+b)&1,(a+b)>>1&1,(a+b)>>2&1,a&b&1]
                for i,w in zip(r,want):
                    if w: on=min(on,i)
                    else: off=max(off,i)
        return on,off
    for V in (4.8,4.5,4.2,3.9,3.6):
        for beta in (120,300): print(V,beta,'nominal: weakest ON %.2f mA, strongest OFF %.4f mA'%run(V,0,beta,0))
    for V in (4.8,4.2,3.9):
        rs=[run(V,.05,random.Random(s).choice((150,200,300,400)),s) for s in range(12)]
        ok=[r for r in rs if r]; print(V,'12 builds, 5%% parts: solved %d, weakest ON %.2f mA, strongest OFF %.4f mA'%(len(ok),min(r[0] for r in ok),max(r[1] for r in ok)))
