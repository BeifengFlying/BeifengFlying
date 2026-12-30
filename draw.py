"""Generate script-free SVG images for the GitHub profile. No third-party packages."""
import json
import random
from kitten import sequence
from ink import svg_cat
from motion import inbetweens
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
QUERY = """query { user(login:"BeifengFlying") {
  contributionsCollection { contributionCalendar {
    totalContributions weeks { contributionDays { date weekday contributionLevel } }
  } }
} }"""
LEVELS = ['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
STRIDE, TOP = 16, 132

def calendar():
    if len(sys.argv) > 1:
        return json.loads(Path(sys.argv[1]).read_text())
    result = subprocess.check_output(['gh','api','graphql','-f',f'query={QUERY}'])
    return json.loads(result)['data']['user']['contributionsCollection']['contributionCalendar']

def number(val):
    return str(round(val,2)).removesuffix('.0')

def track(frames, duration, kind='translate', attribute=None):
    times = ';'.join(str(round(t/duration,6)) for t,v in frames)
    vals = ';'.join(' '.join(map(number,v)) if isinstance(v,tuple) else number(v) for t,v in frames)
    cmd = f'animate attributeName="{attribute}"' if attribute else f'animateTransform attributeName="transform" type="{kind}"'
    return f'<{cmd} values="{vals}" keyTimes="{times}" dur="{duration}s" repeatCount="indefinite"/>'

def group(body, transform, anim=''):
    return f'<g transform="{transform}">{anim}{body}</g>'

def render(cal,dark,static=False):
    colors = ['#1c252f','#06452f','#087740','#19af57','#48df78'] if dark else ['#e9edf1','#a0e6ae','#48c366','#2ca44e','#186f38']
    label, muted = ('#d2dbe6','#98a4b2') if dark else ('#24292f','#57606a')
    weeks = cal['weeks']
    if not 52 <= len(weeks) <= 54:
        raise ValueError('Unexpected calendar size')
    days = [(i*STRIDE+8,TOP+d['weekday']*STRIDE,LEVELS.index(d['contributionLevel']))
            for i,w in enumerate(weeks) for d in w['contributionDays']]
    rng = random.Random(weeks[-1]['contributionDays'][-1]['date'])
    keys,hits,flight = sequence(days,rng)
    frames = inbetweens(keys,flight)
    width,duration = STRIDE*len(weeks),frames[-1].t
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="250" viewBox="0 0 {width} 250">',
             '<title>BeifengFlying · GitHub contributions</title>',
             '<style>.still{display:none}@media(prefers-reduced-motion:reduce){.moving{display:none}.still{display:inline}}@media(max-width:520px){text:first-of-type{font-size:23px}text:not(:first-of-type){display:none}}</style>',
             '<g font-family="system-ui,sans-serif" font-size="14">',
             f'<text x="2" y="33" fill="{label}" font-weight="500">{cal["totalContributions"]:,} contributions in the last year</text>',
             f'<text x="{width-171}" y="33" fill="{muted}" font-size="13">Less</text><text x="{width-35}" y="33" fill="{muted}" font-size="13">More</text></g>']
    def tile(x,y,color,extra=''):
        return group(f'<rect x="-6" y="-6" rx="2.5" width="12" height="12" fill="{color}">{extra}</rect>',f'translate({x} {y})')
    for i,c in enumerate(colors):
        parts.append(tile(width-129+i*18,28,c))
    for x,y,level in days:
        parts.append(tile(x,y,colors[level]))
    moving = []
    for t,x,y in hits:
        size = track([(0,1),(t-.04,1),(t,.68),(t+.31,1.28),(t+.49,.96),(t+.62,1),(duration,1)],duration,'scale')
        light = track([(0,0),(t-.07,0),(t,1),(t+.45,1),(t+.95,0),(duration,0)],duration,attribute='opacity')
        moving.append(tile(x,y,'#65ef96',size+light))
    kitty = svg_cat(frames,dark,static,hits)
    if static:
        parts.append(kitty)
    else:
        parts.append('<g class="moving">'+''.join(moving)+kitty+'</g>')
        portrait = svg_cat(frames,dark,True).replace('id="','id="rest-').replace('href="#','href="#rest-')
        parts.append('<g class="still">'+portrait+'</g>')
    parts.append('</svg>')
    return ''.join(parts)

if __name__ == '__main__':
    data = calendar()
    (BASE / 'assets').mkdir(exist_ok=True)
    for theme in ('dark','light'):
        for suffix in ('','-still'):
            svg = render(data,theme=='dark',static=bool(suffix))
            (BASE/'assets'/f'paws-{theme}{suffix}.svg').write_text(svg, encoding='utf8')
