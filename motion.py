"""Periodic, shape-preserving joint interpolation and SVG track reduction."""
from bisect import bisect_right
from math import cos, pi, sin, tanh
from types import SimpleNamespace

class Channel:
    """Cyclic Hermite spline. Reverse or stop without overshooting a target."""
    def __init__(self, times, values):
        self.t = times
        self.y = values
        slope = [(b-a)/(v-u) for u,v,a,b in zip(times,times[1:],values,values[1:])]
        self.m = []
        for i in range(len(slope)):
            a,b = slope[i-1],slope[i]
            self.m.append(2*a*b/(a+b) if a*b>0 else 0)
        self.m.append(self.m[0])

    def at(self,t):
        t %= self.t[-1]
        i = bisect_right(self.t,t)-1
        h = self.t[i+1]-self.t[i]
        u = (t-self.t[i])/h
        return (self.y[i]+(self.y[i+1]-self.y[i])*u*u*(3-2*u)
                + h*u*(1-u)*((1-u)*self.m[i]-u*self.m[i+1]))

    def smooth(self,t,spread=0):
        if not spread:
            return self.at(t)
        # Compact, symmetric temporal filter, including across the loop seam.
        return sum(w*self.at(t+spread*k*.8) for k,w in
                   ((-3,1),(-2,6),(-1,15),(0,20),(1,15),(2,6),(3,1)))/64

class Sample(SimpleNamespace):
    def joint(self,name):
        return self.joints[name]

def inbetweens(keys,flight):
    times=[f.t for f in keys]
    finish=times[-1]
    def ch(fn):
        return Channel(times,[fn(f) for f in keys])
    joints={name:[ch(lambda f:f.joint(name)[i]) for i in (0,1)]
            for name in ('hip','chest','head','hind','hind2','paw','paw2')}
    root=ch(lambda f:f.x)
    ground=ch(lambda f:f.floor)
    lift=ch(lambda f:f.lift)
    facing=ch(lambda f:f.side)
    turn=ch(lambda f:f.pose.face*f.side)
    pitch=ch(lambda f:f.pose.tilt*f.side)
    eyelids=ch(lambda f:f.pose.eyes)
    lick=ch(lambda f:f.pose.tongue)
    hiss=ch(lambda f:f.pose.hiss)
    arch=ch(lambda f:f.pose.arch)
    nap=ch(lambda f:f.pose.nap)
    twitch=ch(lambda f:f.pose.ears)
    curl=ch(lambda f:f.pose.tail)
    wash=ch(lambda f:int(f.pose.paw[1]>29 and f.pose.face<.8))
    ft,fx,fy=zip(*flight)
    bx,by=Channel(ft,fx),Channel(ft,fy)
    n=round(finish*60)
    result=[]
    taps=[f.t for f in keys if f.pose.paw==(66,0)]
    # Retain exact contact times even between display refreshes.
    stamps=set(times)
    stamps.update(i*finish/n for i in range(1,n) if min(abs(i*finish/n-u) for u in times)>.003)
    for t in sorted(stamps):
        # Ease off the filter at impact, keeping the front paw on the exact cell.
        near=min(abs(t-u) for u in taps)
        paw_blur=.038*sin(min(1,near/.13)*pi/2)**2
        positions={}
        for name,amount in (('hip',.052),('chest',.053),('head',.066),
                            ('hind',.037),('hind2',.037),('paw',paw_blur),('paw2',.035)):
            positions[name]=tuple(c.smooth(t,amount) for c in joints[name])
        phase=2*pi*t/finish
        hx,hy=positions['head']
        hx+=.48*sin(17*phase)
        hy+=.86*cos(21*phase)
        positions['head']=(hx,hy)
        bug=(max(9,min(839,bx.smooth(t,.022)+1.4*sin(42*phase))),by.smooth(t,.022)+1.8*sin(58*phase))
        look=(tanh((bug[0]-hx)/21),tanh((bug[1]-hy)/24))
        sleep=nap.smooth(t,.06)
        yaw=turn.smooth(t,.084)*.70+.30*look[0]*(1-sleep)
        pose=SimpleNamespace(tilt=pitch.smooth(t-.022,.065)+1.3*sin(15*phase),
            ears=twitch.smooth(t-.05,.064)+1.8*sin(27*phase),
            eyes=eyelids.at(t),tongue=lick.at(t),face=yaw,
            tail=curl.smooth(t-.085,.106),nap=sleep,arch=arch.smooth(t,.045),
            hiss=hiss.smooth(t,.025))
        result.append(Sample(t=t,pose=pose,joints=positions,side=facing.smooth(t,.135),
            x=root.smooth(t,.06),floor=ground.smooth(t,.07),lift=lift.smooth(t,.06),
            tail_side=facing.smooth(t-.11,.18),tip=curl.smooth(t-.158,.127),
            wash=wash.at(t),look=look,bug=bug))
    return result

def simplify(times,data,tolerance,locked=()):
    """Keep only the keys needed to bound screen-space interpolation error."""
    keep={0,len(data)-1,*locked}
    points=sorted(keep)
    stack=list(zip(points,points[1:]))
    while stack:
        lo,hi=stack.pop()
        if hi<=lo+1:
            continue
        dt=times[hi]-times[lo]
        start=data[lo]
        speeds=[(b-a)/dt for a,b in zip(start,data[hi])]
        max_err=tolerance
        split=None
        for i in range(lo+1,hi):
            elapsed=times[i]-times[lo]
            for a,s,b in zip(start,speeds,data[i]):
                e=abs(a+s*elapsed-b)
                if e>max_err:
                    max_err=e
                    split=i
        if split is not None:
            keep.add(split)
            stack.extend(((lo,split),(split,hi)))
    return sorted(keep)
