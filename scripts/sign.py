"""Render a cascading text flip for both themes. Run from the repo root with Arial installed."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import sin,cos,pi
import random

glyphs={'M':[65,99,119,107,99,99,99],'J':[63,3,3,3,99,99,62],'1':[12,28,60,12,12,12,63],
        '3':[126,3,3,62,3,3,126],'7':[127,3,6,12,24,24,24],
        'R':[126,99,99,126,108,102,99],'0':[62,99,103,107,115,99,62]}
grid=Path('scripts/smile.grid').read_text().splitlines()
for theme in ['dark','light']:
    dark=theme=='dark'
    palette=['000000','101b22','263940','526770','82949d','eaf4f1','6be8af','f6ae83','20493d','553e37',
             '9daebc' if dark else '465767','66dca6' if dark else '11734b',
             '354552' if dark else 'c7d2da','667887' if dark else '80939f']
    base=Image.new('P',(1166,330),0)
    base.putpalette(bytes.fromhex(''.join(palette)))
    pen=ImageDraw.Draw(base)
    def text(x,y,value,size,color):
        pen.text((x,y),value,fill=color,font=ImageFont.truetype('arial.ttf',size),anchor='lt')
    text(14,199,'@iAm-182    /    0x0539',24,10)
    text(320,199,'Δ   Σ   Ω',24,11)
    text(14,258,'“All warfare is based on deception.”  — Sun Tzu',25,10)
    rng=random.Random(1337)
    groups=[[] for _ in range(97)]
    paths=[(rng.uniform(665,1130),rng.uniform(295,325),rng.uniform(-112,98),
            rng.uniform(-138,64),rng.uniform(-.115,.115)) for _ in groups]
    for y,row in enumerate(grid):
        for x,b in enumerate(row):
            level=(int(b,16)/15)**1.65*min(1,(x/14)**2,((79-x)/14)**2,y/9,(79-y)/16)
            if level<.07: continue
            px=945+(x-40)*5
            py=9+y*3.9
            r=1 if level<.55 else 1.8
            color=11 if y<22 and level>.43 else 10 if level>.55 else 13 if level>.24 else 12
            groups[(x*13+y*37+x*y*7)%97].append((px,py,r,color))
    def portrait(draw,phase):
        # The two flips scatter and reassemble the same 97 groups of dots.
        for dots,(tx,ty,bend,lift,offset) in zip(groups,paths):
            u=min(1,max(0,(phase-.15+offset)/.70))
            t=(1-cos(pi*u))/2
            arc=sin(pi*t)
            for px,py,r,color in dots:
                x=px*(1-t)+tx*t+bend*arc+(px-945)*.26*arc
                y=py*(1-t)+ty*t+lift*arc
                if not (640<x<1162 and 3<y<327): continue
                radius=r*(1-.66*t)
                tint=11 if t>.48 and color==10 else color
                draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=tint)
    frames=[]
    delays=[]
    # Each glyph turns around its own horizontal axis four frames after its neighbour.
    words=('MJ1337','3RR0R ')
    for half in range(2):
        for f in range(36):
            im=base.copy()
            d=ImageDraw.Draw(im)
            for i in range(6):
                u=min(1,max(0,(f-i*4)/16))
                angle=pi*(1-cos(pi*u))/2
                side=half if u<.5 else 1-half
                ch=words[side][i]
                if ch==' ': continue
                cx,cy=57+i*102,108
                ink=(5 if dark else 1) if not side and i<2 else (11 if not side else (7 if dark else 9))
                if abs(cos(angle))<.08:
                    d.line((cx-40,cy,cx+40,cy),fill=13,width=2)
                    continue
                def project(x,y):
                    z=y*sin(angle)*(1 if u<.5 else -1)
                    scale=285/(285+z)
                    return round(cx+x*scale),round(cy+y*abs(cos(angle))*scale)
                for row,bits in enumerate(glyphs[ch]):
                    for k in range(7):
                        if bits&(64>>k):
                            x,y=(k-3)*12-5,(row-3)*14-6
                            color=ink if abs(cos(angle))>.4 else 13
                            d.polygon([project(x,y),project(x+10,y),project(x+10,y+12),project(x,y+12)],fill=color)
            # Subdivide the text holds so the particle cloud keeps moving.
            for step in range(9 if f==0 else 1):
                elapsed=step*60 if f==0 else 540+(f-1)*40
                phase=elapsed/1940
                layer=im.copy()
                portrait(ImageDraw.Draw(layer),phase if half==0 else 1-phase)
                frames.append(layer)
                delays.append(60 if f==0 else 40)
    frames[0].save(f'assets/{theme}-cascade.gif',save_all=True,append_images=frames[1:],duration=delays,
                   transparency=0,loop=0,disposal=2,optimize=False)
