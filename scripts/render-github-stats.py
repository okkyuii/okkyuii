import math, re, sys, json, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont
OUT=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/yui-stats')
OUT.mkdir(parents=True,exist_ok=True)
source=Path(sys.argv[2]) if len(sys.argv)>2 else None
if source:
    raw=source.read_bytes()
else:
    url='https://card.shiina.xyz/card/okkyuii?theme=sand&animate=false&lang_count=6'
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'YuiGitHubStats/1.0'}),timeout=25) as response: raw=response.read()
root=ET.fromstring(raw)
ns='{http://www.w3.org/2000/svg}'
desc=root.find(ns+'desc').text
m=re.search(r'Stars: ([\d,]+), Commits: ([\d,]+), Issues: ([\d,]+), Repos: ([\d,]+), PRs: ([\d,]+)',desc)
if not m: raise ValueError('Unexpected stats card format')
stars,commits,issues,repos,prs=map(lambda v:int(v.replace(',','')),m.groups())
langs=[]
for node in root.iter(ns+'text'):
    t=''.join(node.itertext()).strip()
    mm=re.fullmatch(r'(.+?)\s+([\d.]+)%',t)
    if mm: langs.append((mm[1],float(mm[2])))
if not langs or abs(sum(p for _,p in langs)-100)>1.5: raise ValueError('Incomplete language statistics')
langs=langs[:6]
print(stars,commits,repos,prs,issues,langs)
metrics={'year':datetime.now(timezone.utc).year,'stars':stars,'commits_ytd':commits,'repositories':repos,'pull_requests':prs,'issues':issues,'languages':[[n,p] for n,p in langs],'source':'https://github.com/ShiinaSaku/Github-Card'}
metrics_path=OUT/'github-stats-data.json'
output_names=['github-stats-bilingual-motion.gif','github-stats-japanese.png','github-stats-english.png']
if source is None and metrics_path.exists() and json.loads(metrics_path.read_text())==metrics and all((OUT/n).is_file() for n in output_names):
    print('Public metrics unchanged. No generated files modified.')
    sys.exit(0)

S=2; W=780; H=360
FONT=Path('/usr/share/fonts/opentype/noto')
def f(size,b=False):return ImageFont.truetype(str(FONT/('NotoSansCJK-Bold.ttc' if b else 'NotoSansCJK-Regular.ttc')),size*S,index=0)
def layer():
    return Image.new('RGBA',(W*S,H*S))
def rect(d,box,fill,r=0,outline=None,width=1):
    b=tuple(round(v*S) for v in box)
    if r: d.rounded_rectangle(b,r*S,fill=fill,outline=outline,width=width*S)
    else:d.rectangle(b,fill=fill,outline=outline,width=width*S)
def line(d,points,color,width=1):
    d.line([(round(x*S),round(y*S)) for x,y in points],fill=color,width=round(width*S),joint='curve')
def text(d,xy,txt,sz,color='#1f2522',bold=False,anchor=None):
    d.text(tuple(round(v*S) for v in xy),str(txt),font=f(sz,bold),fill=color,anchor=anchor)
def circle(d,x,y,r,fill):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=fill)
def paw(d,x,y,k=1,color='#baa06b'):
    circle(d,x,y+4*k,6.8*k,color)
    for dx,dy,rz in [(-8,-5,3),(-3.8,-10,3.1),(3.8,-10,3.1),(8,-5,3)]: circle(d,x+dx*k,y+dy*k,rz*k,color)
def icon(d,x,y,kind):
    c='#b92b39'
    if kind=='stars':
        pts=[]
        for i in range(10):
            a=math.pi/5*i-math.pi/2;r=10 if i%2==0 else 4.6;pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
        line(d,pts+[pts[0]],c,1.6)
    elif kind=='commits':
        line(d,[(x-11,y),(x+11,y)],c,1.8);circle(d,x,y,5,c);circle(d,x,y,2.4,'#f5f1e7')
    elif kind=='repos':
        rect(d,(x-8,y-9,x+8,y+8),None,2,c,2);line(d,[(x-5,y+3),(x+6,y+3)],c,1.5)
    elif kind=='prs':
        line(d,[(x-6,y-7),(x-6,y+6),(x+5,y+6),(x+5,y-4)],c,1.7);circle(d,x-6,y-7,2.7,c);circle(d,x+5,y-4,2.7,c);circle(d,x-6,y+6,2.7,c)
    else:
        circle(d,x,y,9,c);circle(d,x,y,7.2,'#f5f1e7');line(d,[(x,y-4),(x,y+1)],c,1.6);circle(d,x,y+4,1.2,c)
bg='#f6f0e4'; ink='#171613'; neutral='#75665a'; crimson='#b92b39'; gold='#c09a58'; border='#ddcfb7'
base=layer(); d=ImageDraw.Draw(base)
# Match the warm gradient, radius and understated edge of the profile header.
stops=[(0,(252,249,244)),(.32,(248,244,236)),(.55,(245,240,228)),(.77,(240,232,216)),(1,(235,228,214))]
for py in range(H*S):
    u=py/(H*S-1)
    for (a,c0),(b,c1) in zip(stops,stops[1:]):
        if a<=u<=b:
            q=(u-a)/(b-a);c=tuple(round(x+(y-x)*q) for x,y in zip(c0,c1))+(255,);break
    d.line((0,py,W*S,py),fill=c,width=1)
mask=Image.new('L',(W*S,H*S));md=ImageDraw.Draw(mask);md.rounded_rectangle((0,0,W*S-1,H*S-1),21*S,fill=255);base.putalpha(mask)
d=ImageDraw.Draw(base);d.rounded_rectangle((1*S,1*S,W*S-2,H*S-2),20*S,outline='#dfd1b8',width=1*S)
# Reuse the circular viewfinder and red paw rather than introducing a separate badge system.
for x,y,dx,dy in [(628,24,1,1),(746,24,-1,1),(628,109,1,-1),(746,109,-1,-1)]:
    line(d,[(x,y+dy*12),(x,y),(x+dx*12,y)],crimson,1.5)
d.ellipse(((687-37)*S,(66-37)*S,(687+37)*S,(66+37)*S),outline='#d7c4a0',width=S)
d.ellipse(((687-32)*S,(66-32)*S,(687+32)*S,(66+32)*S),outline='#e7dcc9',width=S)
paw(d,687,65,2.3,crimson)
# Stats: airy, typographic and unboxed, as in the photography banners.
items=[('stars',stars),('commits',commits),('repos',repos),('prs',prs),('issues',issues)]
for i,(k,val) in enumerate(items):
    x=37+i*142
    icon(d,x+9,139,k)
    text(d,(x,151),val,32,ink,True)
    if i: line(d,[(x-13,135),(x-13,208)],'#d8cbb7')
line(d,[(37,114),(743,114)],'#ddcfb7')
line(d,[(37,218),(743,218)],'#ddcfb7')
palette={'JavaScript':'#c6a45e','CSS':'#806c9d','HTML':'#b94b44','TypeScript':'#4b82ad','Python':'#678fab','Rust':'#b77756','Go':'#629cb9','Other':'#a5a19a'}
colors=[palette.get(n,['#b92b39','#bf9b60','#746c9e','#789e9a','#8e938a','#4e667b'][i%6]) for i,(n,p) in enumerate(langs)]
x0=37;y0=267;wid=706
bar=layer();bd=ImageDraw.Draw(bar);pos=x0
for (name,percent),col in zip(langs,colors):
    w=wid*percent/sum(p for _,p in langs);rect(bd,(pos,y0,pos+w,y0+9),col);pos+=w
bm=Image.new('L',(W*S,H*S));m2=ImageDraw.Draw(bm);m2.rounded_rectangle((x0*S,y0*S,(x0+wid)*S,(y0+9)*S),4*S,fill=255);bar.putalpha(bm);base.alpha_composite(bar)
d=ImageDraw.Draw(base)
for i,((name,pc),col) in enumerate(zip(langs,colors)):
    x=37+(i%3)*235;y=283+(i//3)*21
    circle(d,x+4,y+7,4,col);text(d,(x+14,y),name,12,ink,True);text(d,(x+220,y),f'{pc:.1f}%',12,neutral,False,anchor='ra')

def language(ja):
    im=layer();d=ImageDraw.Draw(im)
    text(d,(37,27),'GITHUB の活動' if ja else 'GITHUB FIELD NOTES',12,'#9e8069',True)
    heading='一歩ずつ、つくる' if ja else 'Little paws. Steady progress'
    sz=32 if ja else 31
    text(d,(35,49),heading,sz,ink,True)
    x=35+d.textlength(heading,font=f(sz,True))/S
    if x+8<620: circle(d,x+5,85,3.8,crimson)
    text(d,(37,88),'光を追いかけながら、つくり続ける。' if ja else 'Always chasing the light, always creating.',13,neutral)
    labels=['スター','コミット（今年）','公開リポジトリ','プルリクエスト','Issue'] if ja else ['Stars','Commits (YTD)','Repositories','Pull requests','Issues']
    for i,label in enumerate(labels):text(d,(37+i*142,193),label,11,neutral,False)
    text(d,(37,231),'よく使う言語' if ja else 'Most used languages',20,ink,True)
    text(d,(743,244),'コード量の割合' if ja else 'BY CODE SIZE',10,neutral,False,anchor='ra')
    ds=datetime.now(timezone.utc).strftime('%Y-%m-%d')
    text(d,(37,323),('公開データ  ·  '+ds+'  ·  椎名 朔 / GitHub') if ja else ('PUBLIC DATA  ·  '+ds+'  ·  Saku Shiina / GitHub'),10,neutral)
    return im
en=language(False);ja=language(True)
def compose(p,t=None):
    im=base.copy()
    # A quiet light sweep preserves the real proportions of the language bar.
    if t is not None:
        phase=(t%3.84)/3.84
        cx=x0-75+(wid+150)*phase
        sheen=layer()
        sd=ImageDraw.Draw(sheen)
        for px in range(max(x0*S,int((cx-75)*S)),min((x0+wid)*S,int((cx+75)*S))):
            strength=round(72*max(0,1-abs(px/S-cx)/75)**2)
            sd.line((px,y0*S,px,(y0+9)*S),fill=(255,247,226,strength))
        from PIL import ImageChops
        sheen.putalpha(ImageChops.multiply(sheen.getchannel('A'),bm))
        im.alpha_composite(sheen)
    pd=ImageDraw.Draw(im)
    for i in range(3):
        rise=0 if t is None else 3.5*max(0,math.sin(2*math.pi*((t/3.84)-i*.12)))**2
        paw(pd,681+i*23,333+(-1)**i*2-rise,.52,gold)
    im.alpha_composite(Image.blend(ja,en,p))
    return im
# Still preview large, Japanese on left and English on right in separate stacked panels.
compose(0).save(OUT/'github-stats-japanese.png')
compose(1).save(OUT/'github-stats-english.png')
frames=[]; durations=[]
for index in range(64):
    # Identical 64 × 120 ms phase schedule to the original three bilingual cards.
    p=1 if index<28 else {28:.75,29:.5,30:.25,60:.25,61:.5,62:.75,63:1}.get(index,0)
    delay=120
    im=compose(p,index*.12).resize((W,H),Image.Resampling.LANCZOS)
    # Reserve palette index 255 for real transparent corners.
    rgb=im.convert('RGB').quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    alpha=im.getchannel('A')
    rgb.paste(255,mask=alpha.point(lambda a:255 if a<90 else 0))
    rgb.info['transparency']=255
    frames.append(rgb);durations.append(delay)
frames[0].save(OUT/'github-stats-bilingual-motion.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=1,transparency=255,optimize=False)
print('Rendered',len(frames),'frames')

metrics_path.write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
