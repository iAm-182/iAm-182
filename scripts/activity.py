"""Generate public profile artwork using GitHub's contribution and repository data."""
import collections, datetime as dt, html, json, pathlib, subprocess

def query(fields, cursor=None):
    q = 'query($after:String){user(login:"iAm-182"){'+fields+''' repositories(first:50,after:$after,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){
    pageInfo{endCursor hasNextPage} nodes{stargazerCount languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}'''
    args = ['gh','api','graphql','-f','query='+q]
    if cursor:
        args.extend(['-f','after='+cursor])
    return json.loads(subprocess.check_output(args))['data']['user']

user=query('contributionsCollection{contributionCalendar{weeks{contributionDays{date weekday contributionCount contributionLevel}}}}')
days=[d for w in user['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']][-365:]
sizes=collections.Counter()
stars=repos=0
while True:
    page=user['repositories']
    for repo in page['nodes']:
        repos+=1
        stars+=repo['stargazerCount']
        for e in repo['languages']['edges']:
            sizes[e['node']['name']]+=e['size']
    if not page['pageInfo']['hasNextPage']:
        break
    user=query('',page['pageInfo']['endCursor'])

assert len(days)==365 and sizes
best=run=0
for d in days:
    run=run+1 if d['contributionCount'] else 0
    best=max(run,best)
current=run
if not days[-1]['contributionCount']:
    for d in reversed(days[:-1]):
        if not d['contributionCount']: break
        current+=1
total=sum(d['contributionCount'] for d in days)
grid=pathlib.Path('scripts/smile.grid').read_text().splitlines()
assert len(grid)==80 and all(len(row)==80 for row in grid)
cells={}
for i,d in enumerate(days,days[0]['weekday']):
    cells[i//7,i%7]=d
width=max(x for x,y in cells)+1
left=(1166-width*22)//2+2
coords=sorted(cells,key=lambda p:(-p[0],p[1] if (width-p[0])%2==0 else -p[1]))

def draw(dark):
    ink,sub,accent,empty=('#e6edf3','#99a6b4','#63d6a1','#1c252e') if dark else ('#1f2328','#57606a','#157849','#e9edf1')
    tones=[empty,'#145338','#207646','#35a953','#68ce74'] if dark else [empty,'#aceebb','#4ac26b','#2da44e','#116329']
    palette=dict(zip(['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE'],tones))
    out=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1166" height="532" viewBox="0 0 1166 532" font-family="Arial, sans-serif">']
    add=out.append
    add('<style>@media(prefers-reduced-motion:reduce){.motion{display:none}}</style>')
    def label(x,y,s,t,c=sub,weight=400):
        add(f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" font-weight="{weight}">{html.escape(str(t))}</text>')
    # A single grid of square marks for the handle, portrait and calendar.
    letters={'M':[65,99,119,107,99,99,99],'J':[63,3,3,3,99,99,62],'1':[12,28,60,12,12,12,63],'3':[126,3,3,62,3,3,126],'7':[127,3,6,12,24,24,24]}
    for n,ch in enumerate('MJ1337'):
        for y,row in enumerate(letters[ch]):
            for x in range(7):
                if row&(64>>x):
                    add(f'<rect x="{4+n*92+x*11}" y="{49+y*11}" width="10" height="10" rx="1" fill="{ink}"/>')
    add(f'<rect x="565" y="115" width="49" height="10" rx="1" fill="{accent}"><animate attributeName="opacity" values="1;1;.25;1" dur="3.6s" repeatCount="indefinite"/></rect>')
    label(4,184,26,'@iAm-182   /   0x0539')
    # Partition the portrait into fragments. Each has a real active day as its origin.
    active=[p for p in coords if cells[p]['contributionCount']]
    groups=collections.defaultdict(list)
    for y,row in enumerate(grid):
        for x,b in enumerate(row):
            l=int(b,16)/15
            fade=min(1,(x/14)**2,((79-x)/14)**2,y/9,(79-y)/16)
            value=l**1.65*fade
            if value<.045: continue
            r=round(.55+1.28*value,1)
            px=944+(x-40)*4.9
            py=4+y*3.8
            col=accent if y<22 and value>.43 else sub
            dot=f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}" opacity="{min(1,value*1.4):.2f}"/>'
            groups[(x*13+y*37+x*y*7)%97].append(dot)
    add('<defs>')
    for k,dots in groups.items():
        add(f'<g id="dust{k}">'+''.join(dots)+'</g>')
    add('</defs>')
    for k in groups:
        add(f'<use xlink:href="#dust{k}" opacity=".19" class="still"/>')
    add('<style>@media(prefers-reduced-motion:reduce){.still{opacity:1}}</style>')
    # Scale about the source cell. The timings are deterministic and loop seamlessly.
    for k in groups:
        if not active:
            add(f'<use xlink:href="#dust{k}"/>')
            continue
        col,row=active[k*43%min(40,len(active))]
        sx,sy=left+col*22+9,328+row*22
        offset=(k*31%97)/970
        times=';'.join(f'{v:.4f}' for v in [0,.09+offset,.14+offset,.31+offset,.64+offset,.82+offset,.86+offset,1])
        add(f'<g class="motion" transform="translate({sx} {sy})"><g opacity=".91">')
        add(f'<animate attributeName="opacity" values="0;0;.22;.94;.94;.22;0;0" keyTimes="{times}" dur="17s" begin="-8s" repeatCount="indefinite"/>')
        add('<g>')
        add(f'<animateTransform attributeName="transform" type="scale" values=".006;.006;.11;1;1;.11;.006;.006" keyTimes="{times}" dur="17s" begin="-8s" repeatCount="indefinite"/>')
        add(f'<use xlink:href="#dust{k}" transform="translate({-sx} {-sy})"/></g></g></g>')
    label(4,294,25,f'{total:,} contributions in the last year',ink,600)
    for col,row in coords:
        x,y=left+col*22,319+row*22
        assert 0<=x<=1148
        d=cells[col,row]
        color=palette[d['contributionLevel']]
        add(f'<rect x="{x}" y="{y}" width="18" height="18" rx="4" fill="{color}"/>')
    # A face made of calendar cells. The rows briefly drift apart at each jump.
    stops=[11,26,36,18,5,31]
    add(f'<g class="motion" transform="translate({left+22*stops[0]} 319)">')
    shifts=';'.join(f'{left+22*n} 319' for n in stops)
    add(f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{shifts}" dur="24s" repeatCount="indefinite"/>')
    add('<g opacity=".92"><animate attributeName="opacity" values="0;.98;.98;0;0" keyTimes="0;.045;.81;.92;1" dur="4s" repeatCount="indefinite"/>')
    for row,columns in [(1,[1,5]),(2,[1,5]),(3,[0,6]),(4,[1,5]),(5,[2,3,4])]:
        delta=[0,-22,22,44,-44,22][row]
        add(f'<g><animateTransform attributeName="transform" type="translate" values="{delta} 0;0 0;0 0;{-delta} 0;0 0" keyTimes="0;.045;.81;.87;1" calcMode="discrete" dur="4s" repeatCount="indefinite"/>')
        for col in columns:
            color=ink if row<3 else accent
            add(f'<rect x="{22*col}" y="{22*row}" width="18" height="18" rx="4" fill="{color}">')
            if row==1 and col==5:
                add('<animate attributeName="opacity" values="1;0;1;1" keyTimes="0;.48;.54;1" calcMode="discrete" dur="4s" repeatCount="indefinite"/>')
            add('</rect>')
        add('</g>')
    add('</g></g>')
    label(4,514,23,f'{repos} repos   ·   {stars} stars')
    label(275,514,23,f'Streak  {current}d   ·   Best  {best}d')
    x=575
    for i,(lang,num) in enumerate(sizes.most_common(3)):
        add(f'<circle cx="{x}" cy="506" r="7" fill="{[accent,"#629ab3","#9293a7"][i]}"/>')
        label(x+16,514,22,f'{lang} {num/sum(sizes.values()):.0%}')
        x+=101+len(lang)*12
    add('</svg>')
    return ''.join(out)

for theme in ('dark','light'):
    pathlib.Path(f'assets/{theme}.svg').write_text(draw(theme=='dark'),encoding='utf8')
