"""Deform the kitten's silhouette in SVG. No raster frames, JS, or whole-cat scaling."""
from math import sin, pi
import re
from motion import simplify

def fmt(x):
    return str(round(x,2)).removesuffix('.0')

def pt(x,y):
    return f'{fmt(round(x,1))} {fmt(round(y,1))}'

def svg_cat(frames,dark,still=False,hits=()):
    if still:
        frames=[frames[0]]
    duration=frames[-1].t
    ts=[f.t for f in frames]
    contact={t for t,x,y in hits}
    locked=[i for i,t in enumerate(ts) if t in contact]
    cache={}
    def animate(attr,fn,kind=''):
        seq=tuple(fn(f) for f in frames)
        if len(set(seq))==1:
            return ''
        if (attr,kind,seq) in cache:
            return cache[attr,kind,seq]
        nums=[tuple(map(float,re.findall(r'-?\d+(?:\.\d+)?',s))) for s in seq]
        tolerance=.012 if attr=='opacity' or kind=='scale' else .17
        indexes=simplify(ts,nums,tolerance,locked)
        times=';'.join(str(round(frames[i].t/duration,6)) for i in indexes)
        vals=';'.join(seq[i] for i in indexes)
        prop=f'animateTransform type="{kind}"' if kind else 'animate'
        cache[attr,kind,seq]=f'<{prop} attributeName="{attr}" dur="{duration}s" repeatCount="indefinite" keyTimes="{times}" values="{vals}"/>'
        return cache[attr,kind,seq]
    def transform(kind,fn,body):
        return f'<g transform="{kind}({fn(frames[0])})">{animate("transform",fn,kind)}{body}</g>'
    def move(fn,body):
        return transform('translate',lambda f:pt(*fn(f)),body)
    def rotate(fn,body):
        return transform('rotate',lambda f:fmt(fn(f)),body)
    def opacity(fn,body):
        get=lambda f:fmt(fn(f))
        return f'<g opacity="{get(frames[0])}">{animate("opacity",get)}{body}</g>'
    def dpath(fn,attrs=''):
        return f'<path {attrs} d="{fn(frames[0])}">{animate("d",fn)}</path>'
    def tail(f):
        hx,hy=f.joint('hip')
        q=f.pose.tail
        phase=f.t*2*pi*5/duration if duration else 0
        wave=sin(phase*2)
        up=sin(phase*3+.8)
        # Tip trails the root: curl upright, stream behind in flight, flick on a tap.
        # The six controls bend down and around the sleeping kitten, or up
        # into a bottlebrush just before it springs sideways.
        curled=iter([(3,0),(33,1),(32,-20),(14,-18),(-3,-17),(-14,-14),(-29,-16)])
        bristled=iter([(4,0),(23,1),(14,21),(24,27),(31,32),(41,32),(45,24)])
        def a(x,y):
            cx,cy=next(curled)
            ax,ay=next(bristled)
            x+=(cx-x)*f.pose.nap+(ax-x)*f.pose.arch
            y+=(cy-y)*f.pose.nap+(ay-y)*f.pose.arch
            w=min(x/48,1)
            side=f.side*(1-w)+f.tail_side*w
            return pt(hx-side*x,hy-y-(1-side**2)*w*22)
        # Tangent follows the raised or lowered base without a sharp elbow.
        bend=30+7*(1-q)+wave*3
        height=28*q+wave*5
        return (f'M{a(4,0)}C{a(31,0)} {a(bend-6,height-13*q)} {a(bend,height)}'
                f'C{a(bend+6,height+13*q)} {a(bend+21, height+f.tip*13+up*7)} '
                f'{a(bend+20+wave*5, 19*f.tip+up*9+wave*5+8*(1-q))}')
    def spine(f):
        h,k=f.joint('hip'),f.joint('chest')
        x,y=h
        a,b=k
        bow=5+(.5-f.pose.tail)*8+40*f.pose.arch+9*f.pose.nap
        return f'M{pt(*h)}Q{pt((x+a)/2,(y+b)/2-bow)} {pt(*k)}L{pt(*f.joint("head"))}'
    def leg(f,j):
        hind='hind' in j
        sx,sy=f.joint('hip' if hind else 'chest')
        ex,ey=f.joint(j)
        d=f.side
        if hind:
            # A projecting stifle, then a backwards hock and a short metatarsus.
            kx,ky=sx+11*d+(ex-sx)*.22,sy+(ey-sy)*.34
            ax,ay=ex-8*d,ey-6
            return f'M{pt(sx,sy)}Q{pt(kx,ky)} {pt(ax,ay)}Q{pt(ax,ey)} {pt(ex,ey)}'
        wrist=(ex-d*5,ey-2)
        cx,cy=(sx+ex)*.5-8*d,sy+10+.21*(ey-sy)
        return f'M{pt(sx,sy)}Q{pt(cx,cy)} {pt(*wrist)}L{pt(ex,ey)}'
    # One geometry for the outside line and the coat. No seams at the joints.
    fur=near='#000000'
    far='#0b0c0e'
    edge='#747c87' if dark else '#000000'
    defs=[]
    outlines=[]
    layers=[]
    def stroke(name,fn,w,color,extra=2):
        defs.append(dpath(fn,f'id="{name}" fill="none"'))
        for stack,tint,width in [(outlines,edge,w+extra),(layers,color,w)]:
            stack.append(f'<use href="#{name}" stroke="{tint}" stroke-width="{width}"/>')
    def foot(j,nearby):
        hind='hind' in j
        color=near if nearby else far
        stroke(j,lambda f:leg(f,j),12 if nearby else 10,color)
        # Toes are in front of the muzzle during grooming and wind-up.
        paw='<ellipse rx="8" ry="6" fill="'+color+'"/>'
        if nearby:
            paw+='<path d="M-3 4v1.5M1 4v1.5" stroke="#343538" stroke-width="1"/>'
        outlines.append(move(lambda f:f.joint(j),f'<ellipse rx="9" ry="7" fill="{edge}"/>'))
        layers.append(move(lambda f:f.joint(j),paw))
    stroke('sway',tail,10,near)
    # Reuse the tail geometry instead of animating a second disconnected tip.
    outlines.append(opacity(lambda f:f.pose.arch,
        f'<use href="#sway" stroke="{edge}" stroke-width="19"/>'))
    layers.append(opacity(lambda f:f.pose.arch,
        '<use href="#sway" stroke="#000" stroke-width="17"/>'))
    foot('hind2',False)
    foot('paw2',False)
    stroke('back',spine,29,fur,3)
    # A scalloped ridge grows directly out of the bowed back.
    def relative(fn,show,body):
        # No off-screen motion data for hidden details.
        anchor=None
        positions={}
        for frame in frames:
            if show(frame)>.001:
                anchor=fn(frame)
            positions[frame.t]=anchor
        if not anchor:
            return ''
        first=next(v for v in positions.values() if v)
        positions[frames[-1].t]=first
        return opacity(show,move(lambda f:positions[f.t] or first,body))
    ridge=('M-11 -3Q-10 -16 -5 -22L-5 -29L1 -26L4 -38L10 -32'
           'L15 -46L21 -35L28 -49L32 -34L40 -43L40 -30L50 -36'
           'L47 -22L55 -22L49 -7L40 0Z')
    def ruff(f):
        return f'{fmt(f.side if f.pose.arch>.001 else 0)} {fmt(f.pose.arch)}'
    for stack,tint,width in [(outlines,edge,2.4),(layers,fur,0)]:
        stack.append(relative(lambda f:f.joint('hip'),lambda f:min(1,f.pose.arch*2),
            transform('scale',ruff,f'<path d="{ridge}" fill="{fur}" stroke="{tint}" stroke-width="{width}"/>')))
    # Round haunches rotate independently of the line of the back.
    def thigh(f):
        hx,hy=f.joint('hip')
        kx,ky=f.joint('hind')
        return f'M{pt(hx,hy)}L{pt(hx+f.side*6+(kx-hx)*.12,hy+(ky-hy)*.34)}'
    stroke('thigh',thigh,26,near)
    foot('hind',True)
    foot('paw',True)
    # Draw only the near arm over the cheek when the kitten rubs its face.
    grooming = opacity(lambda f:f.wash,
        '<use href="#paw" stroke="#303338" stroke-width="14"/>'+
        '<use href="#paw" stroke="black" stroke-width="12"/>'+
        move(lambda f:f.joint('paw'),'<ellipse rx="8" ry="6" fill="black" stroke="#303338"/>'))

    # The head is never mirrored. Facial features cross the centre during a turn.
    ears=''
    for s in (-1,1):
        outer='M-11 3Q-9 -9 -4 -17Q-2 -21 1 -18Q10 -10 12 3Z'
        ear=f'<g transform="scale({s} 1)"><path fill="{fur}" stroke="{edge}" stroke-width="1.2" d="{outer}"/></g>'
        ear=rotate(lambda f:s*(20+f.pose.ears*.63+3*f.pose.face*s),ear)
        ears+=f'<g transform="translate({s*14} -12)">{ear}</g>'
    face='M-24 -6Q-21 -20 0 -20Q21 -20 24 -6Q26 0 25 4L27 7L23 7L24 10Q18 19 0 19Q-18 19 -24 10L-23 7L-27 7L-25 3Q-26 -1 -24 -6Z'
    head=ears+f'<path d="{face}" fill="{fur}"/>'
    head+=f'<path d="M-23 -8Q-27 -1 -25 3L-27 7L-23 7L-24 10Q-19 19 0 19Q19 19 24 10L23 7L27 7L25 4Q26 -1 23 -8" fill="none" stroke="#35383b" stroke-width=".9"/>'
    head+=f'<path d="M-8 -19Q0 -21 8 -19" stroke="{edge}" fill="none" stroke-width="1.1"/>'
    eyes=''
    for s in (-1,1):
        iris='<ellipse rx="6.6" ry="7.3" fill="#ffce61"/>'
        pupil='<ellipse rx="3.45" ry="5.65" fill="black"/><circle cx="-1.1" cy="-2.9" r="1" fill="white"/>'
        iris+=move(lambda f:(1.85*f.look[0],1.3*f.look[1]),pupil)
        eyes+=f'<g transform="translate({s*10} 1)">{iris}</g>'
    eye_group=transform('scale',lambda f:'1 '+str(round(f.pose.eyes,2)),eyes)
    shut=opacity(lambda f:max(0,1-f.pose.eyes*4),
        '<path d="M-15 2q5 4 10 0M5 2q5 4 10 0" stroke="#b59d6b" stroke-width="1.4" fill="none"/>')
    smile='<path d="M-2 8Q0 7 2 8L0 10Z" fill="#66676a"/>'
    smile+=opacity(lambda f:f.pose.tongue,'<path d="M-2 11Q-3 20 1 20T3 11Z" fill="#ae7874"/>')
    snarl=('<path d="M-8 0Q0 -4 8 0Q6 10 0 10Q-6 10 -8 0" fill="#8e3745"/>'
           '<path d="M-5 8Q0 3 5 8Q0 12 -5 8" fill="#ff9692"/>'
           '<path d="M-7 0L-5 5L-3 -1M3 -1L5 5L7 0" fill="#fff8e7"/>')
    smile+=opacity(lambda f:f.pose.hiss,
        '<g transform="translate(0 8)">'+transform('scale',lambda f:'1 '+fmt(.05+.95*f.pose.hiss),snarl)+'</g>'+
        '<path fill="#000" d="M-19 -10L-1 -3L-1 1L-20 -5ZM19 -10L1 -3L1 1L20 -5Z"/>')
    head+=move(lambda f:(5*f.pose.face,0),eye_group+shut+smile)
    layers.append(move(lambda f:f.joint('head'),rotate(lambda f:f.pose.tilt,head)))
    layers.append(grooming)
    layers.append(opacity(lambda f:max(0,3*f.pose.nap-2),
        '<use href="#sway" stroke="#363841" stroke-width="12"/><use href="#sway" stroke="#000" stroke-width="10"/>'))
    layers.append(relative(lambda f:(f.joint('head')[0]+f.side*(25+12*f.pose.hiss),f.joint('head')[1]+7),
        lambda f:f.pose.hiss,transform('scale',lambda f:fmt(f.side*f.pose.hiss)+' '+fmt(f.pose.hiss),
        '<path d="M0 0l10 -3M3 4h12M0 8l8 3" fill="none" stroke="#9aa8b3" stroke-width="1.8"/>')))
    layers.append(relative(lambda f:(f.joint('head')[0]+33*f.side-9,f.joint('head')[1]-34+2*sin(f.t*4)),
        lambda f:max(0,5*f.pose.nap-4),
        '<path d="M0 0h6l-6 7h6M9 -13h9l-9 10h9" fill="none" stroke="#8e9aaf" stroke-width="1.9"/>'))
    shadow=move(lambda f:(f.x,f.floor+5),opacity(lambda f:.75-.02*f.lift,'<ellipse rx="41" ry="4.5" fill="#080b19" opacity=".48"/>'))
    insect=''
    if not still:
        wing='<path d="M-1 -2C-10 -3 -7 -11 -3 -7ZM1 -2C9 -4 8 -10 4 -8Z" fill="#fff2c7"/>'
        insect=move(lambda f:f.bug,
            '<circle r="10" fill="#ffd154" opacity=".12"/><circle r="6" fill="#ffce53" opacity=".22"/>'+
            '<g>'+wing+f'<animateTransform attributeName="transform" type="scale" values="1 1;1.15 .28;1 1" dur="{duration/round(duration/.16):.9f}s" repeatCount="indefinite"/></g>'+
            '<circle r="3.5" fill="#ffcb4c"/><circle r="2" fill="#fffac2"/>')
    return ('<defs>'+''.join(defs)+'</defs>'+shadow+
            '<g stroke-linecap="round" stroke-linejoin="round">'+''.join(outlines+layers)+'</g>'+insect)
