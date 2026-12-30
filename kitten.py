"""Key poses and choreography. Coordinates are in pixels above the ground.
All four contacts, hips, shoulder blades, head and gaze have independent tracks.
"""
from dataclasses import dataclass, replace
from math import sin, cos, pi

@dataclass(frozen=True)
class Pose:
    hip: tuple
    chest: tuple
    head: tuple
    hind: tuple
    hind2: tuple
    paw: tuple
    paw2: tuple
    tilt: float = 0
    gaze: float = 1
    eyes: float = 1
    ears: float = 0
    tail: float = 1
    tongue: float = 0
    face: float = 1
    hiss: float = 0
    arch: float = 0
    nap: float = 0

# Paw coordinates are centres, not the bottoms of the feet.
stand = Pose((-20,28),(15,28),(31,42),(-13,1),(-28,4),(17,1),(35,4),6)
alert = replace(stand,head=(27,45),chest=(14,28),tilt=-9,ears=5)
low = Pose((-21,17),(14,14),(30,26),(-10,1),(-27,4),(24,1),(45,4),8,tail=.6)
stalk = replace(low,hip=(-19,27),head=(30,21),chest=(12,12),ears=22,tail=.92)
coil = replace(stalk,hip=(-23,18),head=(24,23),chest=(8,14),tilt=-2,tail=.4)
wind = Pose((-21,18),(11,26),(18,39),(-12,1),(-25,4),(51,27),(32,4),-6,ears=9)
strike = Pose((-12,15),(26,12),(34,22),(-10,1),(-26,4),(66,0),(37,4),13,eyes=.84,ears=32,tail=.24)
peek = replace(strike,head=(36,28),tilt=4,eyes=1,ears=8,tail=.58)
sit = Pose((-13,13),(3,33),(9,50),(-5,1),(-18,4),(11,1),(24,4),-3,face=.38,tail=.35)
front = Pose((0,16),(0,27),(0,42),(-20,2),(20,2),(-10,1),(10,1),face=0)
reach = Pose((-26,29),(20,28),(36,34),(-57,13),(-39,6),(66,14),(43,7),-3,ears=35,tail=.12)
bound = Pose((-22,31),(17,33),(35,43),(-41,7),(-29,12),(38,22),(46,15),-9,ears=27,tail=.25)
land = Pose((-17,29),(18,19),(36,27),(-28,17),(-42,13),(39,1),(47,4),11,ears=28,tail=.32)
gather = Pose((-13,26),(12,23),(31,34),(-2,2),(7,6),(14,7),(24,4),2,ears=16,tail=.74)

@dataclass
class Frame:
    t: float
    x: float
    floor: float
    side: int
    pose: Pose
    lift: float = 0

    def xy(self, point):
        return (self.x + self.side * point[0], self.floor - self.lift - point[1])

    def joint(self, name):
        return self.xy(getattr(self.pose,name))

def targets(days, rng):
    active = [(x,y,l) for x,y,l in days if l]
    used = set()
    def pick(x,y,d):
        options = [(u,v,l) for u,v,l in active if (u,v) not in used and 85<=u-d*66<=760]
        if options:
            x,y,_ = min(options,key=lambda p:abs(p[0]-x)+abs(p[1]-y)*.65-5*p[2]+rng.random()*26)
            used.add((x,y))
        return (x,y,d,bool(options))
    return [pick(650,178,1),pick(838,184,1),pick(486,214,-1),
            (51,184,-1,False), (384,151,1,False),
            pick(528,200,1),pick(754,152,1),pick(492,175,-1)]

def interlude(action, rng, key, fly):
    """A local timeline. Root shifts are in the direction the kitten faces."""
    if action=='hiss':
        # One warning, then a shorter hiss if the insect comes back.
        warning=replace(stand,head=(27,35),chest=(11,25),hip=(-20,29),
                        eyes=.7,ears=62,tail=.42,face=.54,tilt=2)
        snarl=replace(warning,head=(36,32),chest=(17,21),ears=81,eyes=.58,
                      paw=(29,1),paw2=(38,4),tail=.18,hiss=1,tilt=-5)
        fly(.16,65,62)
        key(.16,replace(alert,eyes=1.09))
        key(.36,warning,shift=-5)
        end=.36
        for i in range(rng.choice((1,2,2))):
            fly(end+.02,63,45)
            key(end+.15,snarl)
            key(end+.26,replace(snarl,head=(38,31),hiss=.89,tilt=2))
            fly(end+.28,78,55)
            key(end+.39,replace(snarl,head=(36,33),tail=.49))
            fly(end+.53,70,56)
            key(end+.63,warning,shift=-3)
            end+=.63
        key(end+.22,replace(alert,eyes=.1,ears=20))
        key(end+.46,stand)
        return end+.46
    if action=='arch':
        # Sideways kitten hops, with straightened limbs and a raised ridge.
        crab=Pose((-24,33),(19,31),(37,29),(-28,1),(-13,4),(28,1),(16,4),
                  ears=28,tilt=4,tail=1,face=.36,arch=1,eyes=1.08)
        squat=replace(crab,hip=(-23,25),chest=(19,23),head=(38,24),arch=.7,tail=.64)
        fly(.15,74,48)
        key(.17,replace(coil,eyes=1.08,ears=24))
        key(.39,crab)
        key(.58,replace(crab,tilt=-9,ears=38))
        end=.58
        offset=0
        for target in (-rng.randint(12,22),rng.randint(3,11)):
            key(end+.13,squat,shift=offset)
            key(end+.30,replace(crab,paw=(32,6),hind=(-31,5),tilt=-5),
                lift=9,shift=(offset+target)/2)
            fly(end+.33,76+target,48)
            key(end+.45,squat,shift=target)
            key(end+.6,crab,shift=target)
            end+=.6
            offset=target
        key(end+.25,replace(crab,tilt=10,arch=.91),shift=offset)
        fly(end+.34,77,57)
        key(end+.55,replace(stand,arch=.22,ears=13))
        key(end+.76,stand)
        return end+.76
    # Settle nose on paws. The tail wraps around the toes as the eyes close.
    doze=Pose((-14,14),(5,13),(17,18),(-7,1),(-21,4),(21,1),(31,3),
              tilt=8,eyes=.005,ears=12,tail=.06,face=.02,nap=1)
    key(.28,replace(sit,eyes=.58,tilt=9))
    fly(.36,65,54)
    key(.54,replace(sit,eyes=.1,head=(13,38),ears=13,nap=.16))
    key(.82,replace(doze,head=(20,24),eyes=.33,nap=.65))
    key(1,doze)
    period=rng.uniform(1.24,1.6)
    for i in range(rng.choice((2,3))):
        t=1+i*period
        key(t+.42*period,replace(doze,hip=(-14,17),chest=(5,16),head=(17,19.5),
                                 ears=3 if i==1 else 11))
        key(t+period,doze)
        fly(t+.28*period,25-i*16,73)
        fly(t+.86*period,7-i*13,62)
    end=t+period
    fly(end+.32,60,55)
    key(end+.19,replace(doze,eyes=.36,ears=1))
    key(end+.42,replace(doze,eyes=.98,nap=.69,head=(23,29),tilt=-6))
    key(end+.71,replace(stalk,hip=(-18,32),paw=(37,1),paw2=(49,4),eyes=.08,nap=.08))
    key(end+.9,replace(stalk,hip=(-20,34),paw=(37,1),paw2=(49,4),eyes=.4))
    fly(end+.95,73,44)
    key(end+1.2,stand)
    return end+1.2

def sequence(days,rng):
    stops = targets(days,rng)
    # The daily calendar seed gives both themes the same behaviour. Draw
    # without replacement so a rare pose never disappears for a whole day.
    events=dict(zip(rng.sample([0,1,2,4,5,6,7],3),('hiss','arch','nap')))
    frames, hits, flight = [],[],[]
    time = 0
    def key(dt,pose,lift=0,shift=0):
        frames.append(Frame(round(time+dt,4),x+d*shift,y,d,pose,lift))
    def contact(dt):
        if hit:
            hits.append((round(time+dt,4),tx,ty))
    def fly(dt,bx,by):
        flight.append((round(time+dt,4),min(840,max(8,bx)),max(58,min(228,by))))
    for i,(tx,ty,d,hit) in enumerate(stops):
        x,y = tx-d*66,ty
        nx,ny,nd,_ = stops[(i+1)%len(stops)]
        endx = nx-nd*66
        start = time
        key(0,low)
        fly(0,tx+4*d,ty-18)
        if i == 3:
            # Sit back, lick a paw, then rub behind the ear.
            fly(.33,tx-6,ty-46)
            fly(.75,tx+14,ty-75)
            fly(1.32,tx+72,ty-98)
            fly(1.98,tx+116,ty-72)
            fly(2.7,tx+57,ty-90)
            key(.15,stand)
            key(.36,sit)
            key(.56,replace(sit,tilt=-19,gaze=-.8,face=.05,ears=13))
            key(.8,replace(sit,tilt=-14,face=0,eyes=.04))
            key(.91,replace(sit,tilt=2,face=.14))
            for k in (1,1.43):
                key(k,replace(sit,paw=(22,19),head=(10,46),tilt=10))
                key(k+.14,replace(sit,paw=(12,21),head=(11,43),tilt=9,eyes=.01,tongue=1))
                key(k+.25,replace(sit,paw=(12,22),head=(11,44),tilt=8,eyes=.01,tongue=.75))
            key(1.82,replace(sit,paw=(33,41),head=(7,45),tilt=17,eyes=.01))
            key(2.02,replace(sit,paw=(24,56),head=(5,44),tilt=11,eyes=.01,ears=18))
            key(2.29,replace(sit,paw=(18,24),head=(8,45),tilt=-6,eyes=.01))
            key(2.54,replace(sit,tilt=7,face=-.35,gaze=-1))
            key(2.83,replace(sit,tilt=13,face=-.57,gaze=-1))
            key(3.12,replace(stand,head=(13,44),face=-.52))
            fly(3.1,x+63,y-67)
            time += 3.12
        elif i == 4:
            # A false start: wriggle the hindquarters while the chin stays down.
            fly(.35,tx-13,ty-66)
            fly(.76,tx+18,ty-29)
            fly(1.04,tx+31,ty-24)
            key(.22,alert)
            key(.4,replace(alert,tilt=-18,face=.42))
            key(.59,stalk)
            key(.74,replace(stalk,hip=(-24,31),tail=.62))
            key(.87,replace(stalk,hip=(-15,29),tail=1))
            key(1.02,replace(stalk,hip=(-23,31),tail=.71))
            key(1.19,coil)
            time += 1.19
        else:
            # Alternate a quick seated swat with a low, full-body pounce.
            fly(.31,tx+10*d,ty-9)
            key(.16,replace(stalk,hip=(-21,24)))
            key(.30,replace(stalk,hip=(-17,27),head=(32,22),tail=.72))
            key(.48,coil)
            if i in (1,5,7):
                key(.65,replace(bound,paw=(45,20),hip=(-20,22),head=(32,33),hind=(-22,1)),3)
                key(.77,replace(reach,hip=(-13,24),paw=(55,14),paw2=(43,11),hind=(-31,6)),3)
            else:
                key(.63,replace(wind,head=(21,33),paw=(40,17)))
                key(.82,replace(wind,head=(20,39),tilt=-5,paw=(53,36)))
                key(.93,replace(peek,head=(28,32),paw=(63,21),ears=19))
            tap = .91 if i in (1,5,7) else 1.03
            fly(tap-.14,tx,ty-3)
            fly(tap,tx+8*d,ty-11)
            key(tap,strike)
            contact(tap)
            key(tap+.09,replace(strike,head=(38,20),eyes=.53))
            key(tap+.22,peek)
            if i in (0,6):
                # A second short jab while the weight stays on the far foreleg.
                fly(tap+.18,tx+18*d,ty-24)
                fly(tap+.51,tx,ty-5)
                fly(tap+.66,tx+11*d,ty-13)
                key(tap+.44,replace(wind,hip=(-12,17),chest=(21,21),head=(28,34),paw=(55,28)))
                key(tap+.56,replace(peek,head=(33,29),paw=(62,19)))
                key(tap+.66,strike)
                contact(tap+.66)
                key(tap+.81,peek)
                tap += .66
            fly(tap+.24,tx+16*d,ty-37)
            fly(tap+.60,tx+(3 if nd==d else -33)*d,ty-58)
            key(tap+.40,replace(low,head=(35,28),tilt=8,paw=(46,10)))
            key(tap+.55,replace(stand,eyes=.06,head=(32,34),chest=(15,21),paw=(24,1)))
            key(tap+.73,stand if nd!=d else replace(stand,head=(31,38),chest=(15,24)))
            key(tap+.88,replace(stand,head=(28,43),tilt=-5) if nd!=d else replace(low,head=(33,36),chest=(14,21),hip=(-18,24)))
            time += tap+.88
        if i in events:
            span=interlude(events[i],rng,key,lambda u,a,b:fly(u,x+d*a,y-b))
            time=round(time+span,4)
        # Pivot in depth: the head looks back first, then shoulders and hips follow.
        if nd != d:
            fly(.16,x+nd*34,y-75)
            fly(.57,x+nd*64,y-41)
            key(.17,replace(stand,face=-.28,gaze=-1,head=(21,44),tilt=-9))
            key(.31,replace(front,hip=(-16,22),head=(9,45),paw=(6,13),paw2=(26,4),face=-.5,hind2=(-9,4)))
            key(.45,replace(front,face=-.68,tilt=4,paw=(-10,1),paw2=(17,8),hind2=(6,9)))
            d = nd
            key(.63,replace(front,hip=(-8,19),chest=(6,26),head=(16,42),paw=(10,1),paw2=(7,13),face=.86,hind=(8,9),hind2=(-24,4)))
            key(.84,replace(stand,head=(28,38),chest=(14,24),hip=(-19,23)))
            time += .84
        dist = (endx-x)*d
        x0,y0 = x,y
        fly(.17,x+d*83,y-29)
        key(.24,coil if i!=5 else stand)
        time += .24
        # Short approaches: a single leap. Long runs: successive gathered and
        # extended strides. Every stride finishes in a low landing.
        if abs(dist)<48:
            # Stay planted for a nearby target instead of leaping in place.
            length=.52
            x,y=(x+endx)*.5,(y+ny)*.5
            key(.14,replace(stalk,paw=(20,9),paw2=(42,4)))
            key(.32,replace(stalk,paw=(32,1),hind=(-10,9),tail=.6))
            key(.44,replace(low,head=(33,24),tilt=-3))
        elif i == 5:
            # Measured four-beat walk. Feet remain planted for half a cycle.
            count = max(1,round(abs(dist)/54))
            stride = dist/count
            length = .66*count
            for j in range(1,8*count):
                u = j/(8*count)
                x,y = x0+(endx-x0)*u,y0+(ny-y0)*u
                def step(base,phase,offset):
                    f=(j/8+phase)%1
                    if f<=.5:
                        return (base+stride*(.25-f),offset)
                    return (base-stride*.25*cos(2*pi*(f-.5)),offset+12*sin(2*pi*(f-.5)))
                bob = 2*cos(j*pi/2)
                key(u*length,Pose((-17,24+bob),(16,25-bob),(31,37-bob*.55),
                                  step(-16,.25,1),step(-18,.75,4),step(20,0,1),step(21,.5,4),
                                  tilt=5+bob,tail=.98))
        else:
            count = max(1,round(abs(dist)/116))
            stride = dist/count
            period = .54+min(.21,abs(stride)/850)
            length = count*period
            for k in range(count):
                # Plant, push from the hocks, sail, catch with forepaws, gather.
                for u,pose,h in [(.10,gather,0),(.23,replace(bound,head=(33,36)),5),
                                 (.40,reach,13),(.54,replace(reach,paw=(53,6),head=(38,31)),9),
                                 (.67,land,0),(.8,low,0),(.92,coil,0)]:
                    f=(k+u)/count
                    x,y = x0+(endx-x0)*f,y0+(ny-y0)*f
                    if i in (0,4):
                        h *= 1.4
                    if u in (.8,.92):
                        planted=39-stride*(u-.67)
                        pose = replace(pose,paw=(planted,1),paw2=(planted+8,4),
                            head=(34,24) if u==.8 else (29,26),hip=(-15,21),chest=(13,15))
                    if u==.23:
                        pose = replace(pose,hind=(-2-stride*.13,0),hind2=(6-stride*.13,3))
                    if k==count-1:
                        # Brake before landing, not after the paws have touched.
                        # Both forefeet stay on the same cells during compression.
                        remaining=stride*(1-u)**1.45
                        x=endx-d*remaining
                        y=ny+(y0-ny)*max(0,.67-u)/count
                        if u>=.67:
                            pose=replace(pose,paw=(24+remaining,1),paw2=(45+remaining,4))
                    key((k+u)*period,pose,h)
        for j in range(1,max(3,round(length*3))):
            u=j/max(3,round(length*3))
            lead=sin(pi*u)
            fly(length*u,x0+(endx-x0)*u+d*(75+lead*24),
                y0+(ny-y0)*u-21-24*lead+13*sin(4*pi*u))
        time = round(time+length,4)
        assert time>start
    frames.append(replace(frames[0],t=time))
    flight.append((time,*flight[0][1:]))
    assert all(a.t<b.t for a,b in zip(frames,frames[1:]))
    return frames,hits,flight
