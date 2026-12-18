"""Turn Platane/snk's contribution path into a self-contained night skyline."""
from pathlib import Path
from random import Random
import re
import sys
import xml.etree.ElementTree as ET

folder = Path(sys.argv[1])
doc = ET.parse(folder / 'github-contribution-grid-snake.svg').getroot()
css = doc.find('{*}style').text
duration = re.search(r'(\d+ms) linear infinite', css)[1]
dots = [r for r in doc.findall('{*}rect') if r.get('class', '').startswith('c ')]
snake = [r for r in doc.findall('{*}rect') if r.get('class', '').startswith('s ')]
assert snake and len(dots) <= 371
rng = Random(140386372)
art = ['''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="224" viewBox="-16 -64 880 224">
<title>Rooftop Snake · Each star marks a day with GitHub contributions</title>
<desc>Animation path by https://github.com/Platane/snk</desc>
<defs>
<linearGradient id="sky" x2="0" y2="1">
 <stop stop-color="#131743"/><stop offset=".52" stop-color="#38379a"/>
 <stop offset=".79" stop-color="#a460be"/><stop offset=".94" stop-color="#ff927c"/>
</linearGradient>
<path id="gem" d="M4 0h4v3h2v2h2v3h-2v2H8v2H4v-2H2V8H0V5h2V3h2Z"/>
</defs>
<rect x="-16" y="-64" width="880" height="224" rx="12" fill="url(#sky)"/>''']
styles = [css[css.index('.s{'):], '''
:root{--cs:#ffcc58;--ce:transparent;--c1:#99fff3;--c2:#fff6a5;--c3:#ffaf63;--c4:#ff7ea7}
.s.s0{fill:#fff3ad}.s.s2{fill:#ff9957}.s.s3{fill:#ff648a}
.hud{font: bold 16px monospace;letter-spacing:2px;fill:#fff6d9}
@keyframes shimmer{to{opacity:.15}}.tw{animation:shimmer 2s ease-in-out infinite alternate}
''']
# Distant lights are much smaller than the collectible stars.
for n in range(118):
    x, y = rng.randrange(-8, 856), rng.randrange(-30, 113)
    pulse = ' class="tw"' if n % 4 == 0 else ''
    art.append(f'<path{pulse} fill="#e1ddff" opacity=".46" d="M{x} {y}h2v2h-2Z"/>')
for layer, color in enumerate(('#654b9a','#342e72','#181b49')):
    x = -16
    silhouettes, lights = [], []
    while x < 864:
        w = rng.randrange(8, 27, 2)
        y = rng.randrange(115 + layer*8, 143 + layer*6, 2)
        silhouettes.append(f'M{x} 160V{y}h{w}V160Z')
        if rng.random() < .19:
            silhouettes.append(f'M{x+4} {y}v-6h2v6Z')
        for row in range(y+4,158,5):
            for col in range(x+3,x+w-2,5):
                if rng.random() < .20:
                    lights.append(f'M{col} {row}h2v2h-2Z')
        x += w
    art.append(f'<path fill="{color}" d="{"".join(silhouettes)}"/>')
    art.append(f'<path fill="#ffd892" opacity=".8" d="{"".join(lights)}"/>')
art.append('''<path fill="#ff7896" d="M3-48h4v-3h6v3h3v-3h6v3h4v7h-3v3h-3v3h-3v3h-5v-3H9v-3H6v-3H3Z"/>
<text class="hud" x="38" y="-35">ROOFTOP SNAKE</text>
<use href="#gem" x="727" y="-48" fill="#ffdc78"/>''')
# Use the source keyframes for both the disappearance of each star and the score.
events = []
for dot in dots:
    name = dot.get('class').split()[1]
    rule = re.search(r'@keyframes '+re.escape(name)+r'\{([^@]+?\}\})', css)[0]
    events.append(float(re.search(r'([\d.]+)%,100%',rule)[1]))
    color = re.search(r'var\(--c[1-4]\)',rule)[0]
    styles.append(rule)
    art.append(f'<use href="#gem" x="{dot.get("x")}" y="{dot.get("y")}" fill="{color}" style="animation:{name} {duration} linear infinite"/>')
total = len(dots)
times = [0] + sorted(events) + [100]
for n, (start, end) in enumerate(zip(times, times[1:])):
    styles.append(f'@keyframes score{n}{{0%,100%{{opacity:0}}{start}%{{opacity:1}}{end}%{{opacity:0}}}}')
    art.append(f'<text class="hud" x="751" y="-35" opacity="{int(n==0)}" style="animation:score{n} {duration} step-end infinite">{n:03}/{total:03}</text>')
for part in reversed(snake):
    cls = part.get('class')
    art.append(f'<g class="{cls}"><rect x="{part.get("x")}" y="{part.get("y")}" width="{part.get("width")}" height="{part.get("height")}" rx="3"/>')
    if cls == 's s0':
        art.append('<path fill="#22204c" d="M4 5h2v4H4ZM10 5h2v4h-2Z"/>')
    art.append('</g>')
styles.append('@media(prefers-reduced-motion:reduce){*{animation:none!important}}')
art.insert(1, '<style>'+''.join(styles)+'</style>')
result = '\n'.join(art) + '</svg>\n'
ET.fromstring(result)
(folder / 'rooftop-snake.svg').write_text(result)
print('Contribution days:', total, 'Loop:', duration)
