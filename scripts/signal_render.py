"""Render the contribution calendar as indexed, animated pixel art."""
import math, random
from PIL import Image, ImageDraw

def render(cells, theme):
    dark=theme=="dark"
    colors=(['000000','1e2933','153c34','14573e','17744b','21955d','39ba75','62de99','8cf7bf','daf9ea','4ac8c2','8eacbc']
            if dark else ['000000','e8edf1','cfeadd','a4e2bf','71cd99','44b77b','269d65','147849','115a3e','162932','168487','55748a'])
    pal=bytes.fromhex(''.join(colors))
    levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    rng=random.Random(1337)
    baseline={(x,y):[1,3,4,5,6][levels.index(cells.get((x,y),{}).get('contributionLevel','NONE'))]
              for x in range(53) for y in range(7)}
    sparks=[(rng.choice((-1,1))*rng.randrange(6,27),rng.randrange(7),rng.randrange(160),rng.randrange(5,15)) for _ in range(125)]
    frames=[]
    for f in range(160):
        im=Image.new('P',(1166,154),0)
        im.putpalette(pal)
        pen=ImageDraw.Draw(im)
        grid=baseline.copy()
        def light(dx,y,value):
            if abs(dx)<=26 and 0<=y<=6:
                grid[26+dx,y]=max(grid[26+dx,y],value)
        # Pairs of expanding wavefronts scatter across the active cells.
        for dx,y,birth,life in sparks:
            age=(f-birth)%160
            if age<life:
                light(dx,y,round(2+4*math.sin(math.pi*age/life)))
        for side in (-1,1):
            for a in range(5,27):
                for y in range(7):
                    dist=math.hypot(a,(y-3)*3)
                    phase=(f+9-dist*1.68)%80
                    if phase<13:
                        light(side*a,y,round(7-5*phase/13))
                # Fold and unfold the two veined wings from the smile.
                wing=(f-33)%80
                reach=round(21*max(0,math.sin(math.pi*wing/44))) if wing<44 else 0
                if a<=5+reach:
                    t=(a-5)/21
                    flap=.68+.32*math.sin(wing*.42)
                    edge=3-round((3*math.sin(t*2.6)+t)*flap)
                    light(side*a,edge,7 if a==5+reach else 6)
                    light(side*a,3+round(2.7*math.sin(t*3.2)*flap),5)
                    light(side*a,3,4)
                    if (a+wing//2)%5==0:
                        for j in range(edge+1,4): light(side*a,j,3)
        # Short, asymmetric glitches split the eyes and the corners of the mouth.
        glitch=f%40 in (8,9,11)
        for side in (-1,1):
            blink=(f+(3 if side==1 else 0))%80 in (22,23,24,25)
            if not blink: grid[26+side*2,1]=9
            grid[26+side*2+(1 if glitch else 0),2]=10 if glitch else 9
            grid[26+side*4,3]=8
            grid[26+side*3-(1 if glitch else 0),4]=7
        for x in range(24,29): grid[x,5]=8 if (x+f//2)%5==0 else 7
        for (x,y),v in grid.items():
            px,py=2+x*22,2+y*22
            pen.rounded_rectangle((px,py,px+17,py+17),radius=4,fill=v)
        # A pair of small, luminous scan lines traces the wing tips.
        for s in (-1,1):
            a=(f+2)%40
            x=583+s*int(116+439*a/40)
            y=76+int(45*math.sin(a*.22))
            for n in range(6):
                u=x-s*n*9
                pen.rectangle((u-3,y,u+3,y+2),fill=[9,8,7,6,4,3][n])
        frames.append(im)
    frames[0].save('assets/'+theme+'-signal.gif',save_all=True,append_images=frames[1:],
                   duration=70,loop=0,transparency=0,disposal=2,optimize=False)
