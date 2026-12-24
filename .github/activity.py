"""Render the public GitHub contribution calendar as a self-contained SVG."""
import re
import sys
from pathlib import Path
from itertools import groupby
from urllib.request import urlopen
from xml.etree import ElementTree

url = 'https://github.com/users/Jrdoublem/contributions'
html = Path(sys.argv[1]).read_text() if len(sys.argv)>1 else urlopen(url, timeout=30).read().decode()
total = int(re.search(r'([\d,]+)\s+contributions?\s+in the last year',html)[1].replace(',',''))
days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="([0-4])"',html))
if not 360 <= len(days) <= 380:
    raise ValueError("Incomplete calendar")
levels = [int(v) for _,v in days]
active = sum(bool(v) for v in levels)
streak = max((len(list(g)) for k,g in groupby(levels,bool) if k),default=0)
print(days[-1][0], total, active, streak)
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="258" viewBox="0 0 840 258">
<rect width="840" height="258" rx="21" fill="#f7f3ff"/>
<g text-anchor="middle" font-family="Arial,sans-serif" fill="#583780">''']
for x,value,label in [(150,total,'Contributions'),(420,active,'Active days'),(690,streak,'Best streak (days)')]:
    parts.append(f'<text x="{x}" y="48" font-size="36" font-weight="bold">{value}</text><text x="{x}" y="73" font-size="18">{label}</text>')
parts.append(f'''<path stroke="#ddcff2" d="M285 24v50M555 24v50"/>
<text x="420" y="239" font-size="15">GitHub activity · Last year through {days[-1][0]}</text></g>''')
# Visit every active cell, alternating direction in successive active weeks.
route = [(-2,3)]
def go(x,y):
    a,b = route[-1]
    while (a,b)!=(x,y):
        if a!=x: a+=1 if x>a else -1
        else: b+=1 if y>b else -1
        route.append((a,b))
reverse=False
cols=(len(days)+6)//7
for i in range(cols):
    rows=[j for j,v in enumerate(levels[i*7:i*7+7]) if v]
    if rows:
        for j in sorted(rows,reverse=reverse): go(i,j)
        reverse=not reverse
go(cols+2,route[-1][1])
def xy(i,j): return (420+(i-(cols-1)/2)*15,105+j*15)
steps=len(route)+16
style=['@media (prefers-reduced-motion:no-preference){','.snake{opacity:1}', '@keyframes run{']
for t,pos in enumerate(route):
    x,y=xy(*pos)
    style.append(f'{100*t/steps:.3f}%{{transform:translate({x}px,{y}px)}}')
style.append('100%{transform:translate(910px,150px)}}')
colors=['#e6dcf6','#cfb4fb','#b183eb','#8851c5','#5b2794']
for n,v in enumerate(levels):
    pos=divmod(n,7)
    x,y=xy(*pos)
    parts.append(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="{colors[0]}"/>')
    if v:
        t=route.index(pos)*100/steps
        style.append(f'@keyframes eat{n}{{0%,{t:.3f}%{{opacity:1}}{t+0.3:.3f}%,92%{{opacity:0}}100%{{opacity:1}}}}#d{n}{{animation:eat{n} 16s linear infinite}}')
        parts.append(f'<rect id="d{n}" x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="{colors[v]}"/>')
parts.append('<g class="snake" opacity="0">')
for i,color in reversed(list(enumerate(['#492662','#704194','#9058bb','#af78d0','#cc90d8','#e8a6d3']))):
    style.append(f'#s{i}{{animation:run 16s linear {16*i/steps:.4f}s infinite}}')
    parts.append(f'<g id="s{i}" transform="translate(-40 0)"><circle r="{8-i*.6}" fill="{color}"/>')
    if not i:
        parts.append('<circle cx="3" cy="-3" r="1.6" fill="white"/><circle cx="3" cy="3" r="1.6" fill="white"/>')
    parts.append('</g>')
parts.append('</g><style>'+''.join(style)+'}</style></svg>')
svg='\n'.join(parts)
ElementTree.fromstring(svg)
Path('activity.svg').write_text(svg)
