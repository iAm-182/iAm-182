"""Build the two transparent shop signs once. Run from the repo root with Arial installed."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
from math import sin,cos,pi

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
    text(14,240,'@iAm-182    /    0x0539',24,10)
    text(320,240,'Δ   Σ   Ω',24,11)
    text(14,287,'“All warfare is based on deception.”  — Sun Tzu',25,10)
    for y,row in enumerate(grid):
        for x,b in enumerate(row):
            level=(int(b,16)/15)**1.65*min(1,(x/14)**2,((79-x)/14)**2,y/9,(79-y)/16)
            if level<.07: continue
            px=945+(x-40)*5
            py=9+y*3.9
            r=1 if level<.55 else 1.8
            color=11 if y<22 and level>.43 else 10 if level>.55 else 13 if level>.24 else 12
            pen.ellipse((px-r,py-r,px+r,py+r),fill=color)
    frames=[]
    delays=[]
    for half in [0,1]:
        for frame in range(31):
            t=min(frame/23,1)
            bounce=max(0,frame-23)
            yaw=pi*(half+(1-cos(pi*t))/2)+.095*sin(bounce*.7854)*math.exp(-bounce*.29)
            tilt=.043*sin(2*pi*t)+.019*sin(bounce*.7854)*math.exp(-bounce*.24)
            if half: tilt=-tilt
            front=cos(yaw)>=0
            word='MJ1337' if front else '3RR0R'
            neon=6 if front else 7
            im=base.copy()
            d=ImageDraw.Draw(im)
            def pt(x,y,z=0):
                # Perspective projection around the vertical spindle.
                u=x*abs(cos(yaw))+z*sin(yaw)
                depth=x*sin(yaw)*(1 if front else -1)-z*abs(cos(yaw))
                scale=1450/(1450+depth)
                return (round(316+scale*(u*cos(tilt)-y*sin(tilt))),
                        round(134+scale*(u*sin(tilt)+y*cos(tilt))))
            def quad(x,y,w,h,c,z=0):
                d.polygon([pt(x,y,z),pt(x+w,y,z),pt(x+w,y+h,z),pt(x,y+h,z)],fill=c)
            for side in [-1,1]:
                d.line([(316,10),pt(side*216,-62)],fill=4,width=3)
            d.ellipse((309,3,323,17),fill=4)
            d.ellipse((312,5,318,10),fill=5)
            edge=1 if sin(yaw)>0 else -1
            d.polygon([pt(-edge*292,y,z) for y,z in [(-68,-6),(68,-6),(68,6),(-68,6)]],fill=3)
            quad(-292,-68,584,136,3,6)
            quad(-289,-65,578,130,1,6)
            quad(-281,-57,562,114,8 if front else 9,6)
            quad(-279,-55,558,110,1,6)
            for side in [-1,1]:
                for sy in [-1,1]:
                    quad(side*269-2,sy*46-2,5,5,4,6)
            pitch=87 if front else 98
            if abs(cos(yaw))>.04:
                for i,ch in enumerate(word):
                    for j,bits in enumerate(glyphs[ch]):
                        for k in range(7):
                            if bits&(64>>k):
                                quad((i-(len(word)-1)/2)*pitch+(k-3)*10-4,(j-3)*11-5,8,9,5 if front and i<2 else neon,6)
            frames.append(im)
            delays.append((3100 if half==0 else 1900) if frame==0 else 40)
    frames[0].save(f'assets/{theme}-flip.gif',save_all=True,append_images=frames[1:],duration=delays,
                   transparency=0,loop=0,disposal=2,optimize=False)
