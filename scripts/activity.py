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
green='#58e6ac'
cyan='#66cddd'
white='#e2efef'
muted='#97aebb'
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="496" viewBox="0 0 1200 496" font-family="Consolas, monospace"><rect width="1200" height="496" rx="16" fill="#060e15"/>']
def label(x,y,s,t,c=muted):
    out.append(f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}">{html.escape(str(t))}</text>')
def rect(x,y,w,h,c):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}"/>')
for x,title in [(38,'GITHUB STATS'),(443,'STREAK / DAYS'),(820,'TOP LANGUAGES')]:
    label(x,49,22,title,green)
for x in (400,776):
    rect(x,33,1,146,'#22404a')
label(38,112,48,total,white)
label(38+len(str(total))*30+12,110,21,'contributions')
label(38,161,21,f'{repos} repos  /  {stars} stars')
for x,num,t in [(443,current,'current'),(615,best,'longest')]:
    label(x,112,48,num,white)
    label(x,161,21,t)
for i,(lang,num) in enumerate(sizes.most_common(3)):
    y=86+37*i
    rect(820,y-14,11,11,[green,cyan,'#8399ba'][i])
    label(846,y,21,lang,white)
    label(1080,y,21,f'{num/sum(sizes.values()):.1%}')
rect(38,203,1124,1,'#22404a')
label(38,247,22,'CONTRIBUTIONS  /  365 DAYS',green)
label(888,247,19,'UPDATED  '+days[-1]['date'])
palette=dict(zip(['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE'],['#11232d','#10483f','#16705b','#28a878','#51df9b']))
cells={}
for i,d in enumerate(days,days[0]['weekday']):
    cells[i//7,i%7]=d
coords=sorted(cells,key=lambda p:(p[0],p[1] if p[0]%2==0 else -p[1]))
coords.reverse()
start=600-(coords[-1][0]*21+17)//2
points=[]
for i,(col,row) in enumerate(coords):
    x,y=start+col*21,310+row*21
    d=cells[col,row]
    if d['date'].endswith('-01') and 0<=col<=49:
        label(x,290,17,dt.date.fromisoformat(d['date']).strftime('%b'))
    points.append(f'{x},{y}')
    color=palette[d['contributionLevel']]
    t=(i+1)/400
    out.append(f'<rect x="{x}" y="{y}" width="17" height="17" rx="4" fill="{color}">')
    if d['contributionCount']:
        out.append(f'<animate attributeName="opacity" values="1;0.23;0.23;1;1" keyTimes="0;{t};0.935;0.97;1" calcMode="discrete" dur="32s" repeatCount="indefinite"/>')
    out.append('</rect>')
for n in reversed(range(9)):
    # Each segment follows the same route one frame later.
    out.append(f'<g opacity="{1-n*.085}" fill="{white if not n else cyan}"><rect width="17" height="17" x="0" y="0" rx="5" transform="translate(-30 -30)"><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="'+';'.join(['-30,-30']*n+points+['-30,-30']*(35-n))+'" dur="32s" repeatCount="indefinite"/></rect></g>')
out.append('</svg>')
pathlib.Path('assets/activity.svg').write_text(''.join(out),encoding='utf8')
print(total,stars,repos,current,best,sizes.most_common(3),days[-1]['date'])

