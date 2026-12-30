"""Hand-drawn pixel type and desktop vignette, rendered as self-contained SVGs."""
from pathlib import Path
from collections import defaultdict

GLYPHS = {
    "H": "11 11 11 1f 11 11 11",
    "i": "04 00 0c 04 04 04 0e",
    ",": "00 00 00 00 00 06 06 04 08",
    "I": "0e 04 04 04 04 04 0e",
    "'": "06 06 04 00 00 00 00",
    "m": "00 00 1a 15 15 15 15",
    "B": "1e 11 11 1e 11 11 1e",
    "e": "00 00 0e 11 1f 10 0e",
    "f": "06 09 08 1c 08 08 08",
    "n": "00 00 1e 11 11 11 11",
    "g": "00 00 0f 11 11 11 0f 01 0e",
    "!": "04 04 04 04 04 00 04",
}

def title():
    x, paths = 0, []
    for c in "Hi, I'm Beifeng!":
        if c == " ":
            x += 3
            continue
        rows = [int(r, 16) for r in GLYPHS[c].split()]
        left = max(r.bit_length() for r in rows) - 1
        right = min((r & -r).bit_length() - 1 for r in rows if r)
        for y, row in enumerate(rows):
            for bit in range(right, left + 1):
                if row >> bit & 1:
                    paths.append(f'M{x+left-bit} {y}h1v1h-1z')
        x += left - right + 2
    return "".join(paths), x

def desktop(dark):
    palette = dict(zip('kabcdeuvwxyzPGHMrsjtioFBLWQ',
        '#111422 #27263d #42405a #696580 #9c91aa #d7c5c2 #fbe7be #fff1da #d49a70 #ad6960 #754654 #483448 #215358 #328879 #62c398 #a2efba #ba5368 #fa8480 #ffc3a1 #ffce70 #fff9b5 #f59f60 #97bfff #7891c8 #575587 #ffffff #efac99'.split()))
    pixels = {}
    def box(x,y,w,h,c):
        for i in range(x,x+w):
            for j in range(y,y+h):
                pixels[i,j] = palette[c]
    def sprite(x,y,rows):
        for j,row in enumerate(rows.split('/')):
            for i,c in enumerate(row):
                if c != '.':
                    box(x+i,y+j,1,1,c)
    def rounded(x,y,w,h,c):
        box(x+1,y,w-2,h,c)
        box(x,y+1,w,h-2,c)
    box(26,48,58,1,'b')
    # CRT computer.
    rounded(36,15,37,29,'k')
    rounded(37,16,35,26,'x')
    rounded(37,16,31,25,'u')
    box(38,17,27,1,'v')
    box(68,18,3,21,'w')
    box(68,33,3,6,'x')
    for y in range(21,29,2):
        box(69,y,2,1,'y')
    rounded(39,19,26,19,'w')
    rounded(40,20,24,17,'a')
    rounded(41,21,22,15,'P')
    rounded(42,22,20,13,'k')
    box(43,23,3,1,'P')
    box(43,24,1,1,'P')
    sprite(47,24,'.HHH...HHH./HMMMH.HMMMH/HMWMMHMMMMH/HMMMMMMMMMH/.HMMMMMMMH./..HMMMMMH../...HMMMH.../....HMH..../.....H.....')
    box(40,39,6,1,'x')
    box(60,39,2,1,'G')
    box(63,39,2,1,'r')
    box(39,42,29,2,'y')
    rounded(33,44,33,4,'k')
    box(34,45,30,2,'w')
    box(34,45,28,1,'u')
    for x in range(36,62,3):
        box(x,45,1,1,'y')
    box(34,47,31,1,'x')
    # Black cat with its chin and two paws hanging over the screen.
    palette.update(a='#000000',k='#080808',b='#101010',s='#000000',c='#515762')
    sprite(36,4,'..cc..........cc............/..cak........kac............/..kaak......kaak............/..kaskkkkkkkasak..cccccc..../..kakaaaaaaaakakccbaaaaacc../.kaaaaaaaaaaaaaakaaaaaaaabck/.kaaaaaaaaaaaaaaakaaaaaaaaak/kaaaaaaaaaaaaaaaakaaaaaaaaak/kaattktkaaatktkaakaaaaaaaaak/kaatiatiaaattatiaakaaaaaaaaak/kaasaaaassaaaaasakaaaaaaaaak/.kaaaaaakkaaaaaakaaaaaaaaaak/..kkkkkkkkkkkkkkkkkkkkkkkkk.')
    box(37,11,15,4,'a')
    sprite(39,12,'ttt.....ttt/tit..s..tit/...kk.kk...')
    sprite(39,15,'.aaaa..../kaaaak.../kaaaak.../kaaaak.../kakakk.../.kkk.....')
    sprite(49,15,'.aaa./kaaak/kaaak/kakak/.kkk.')
    sprite(63,11,'aaaaaac.../aaaaaaac../kkkkkaaac./....ckaaak/.....kaaak/.....kbaak/.....kaaak/.....kaaak/.....kaaak/.....kbaak/.....kaaak/.....kaaak/.....kaaak/.....kaaak/.....kaaak/.....kaaak/.....kaaak/.....kaaak/......kaak/.......kk.')
    paths = defaultdict(list)
    for (x,y),color in pixels.items():
        if (x-1,y) in pixels and pixels[x-1,y] == color:
            continue
        w = 1
        while pixels.get((x+w,y)) == color:
            w += 1
        paths[color].append(f'M{x} {y}h{w}v1h-{w}z')
    return ''.join(f'<path fill="{c}" d="{"".join(p)}"/>' for c,p in paths.items())

def make(dark):
    path, end = title()
    ink,shade,sub,caret = ('#ffcc80','#683c39','#aab7c6','#82e6bf') if dark else ('#ae511a','#ffdbab','#4b5766','#188260')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="848" height="156" viewBox="0 0 848 156">
<title>Hi, I'm Beifeng!</title>
<style>@media(max-width:520px){{text{{font-size:25px}}}}</style>
<g shape-rendering="crispEdges">
<g transform="translate(1 39) scale(5)">
<path fill="{shade}" transform="translate(0 .6)" d="{path}"/>
<path fill="{ink}" d="{path}"/>
<path class="cursor" fill="{caret}" d="M{end+1} 6h5v1h-5z"/>
</g>
<g transform="translate(579 0) scale(3)">{desktop(dark)}</g>
</g>
<text x="1" y="118" font-family="system-ui,sans-serif" font-size="18" fill="{sub}">北风　/　写写代码，拍拍照片，偶尔发呆。</text>
</svg>"""

if __name__ == '__main__':
    folder = Path(__file__).parent / 'assets'
    folder.mkdir(exist_ok=True)
    for mode in ('dark','light'):
        (folder / f'hello-{mode}.svg').write_text(make(mode=='dark'), encoding='utf8')
