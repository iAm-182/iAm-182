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
cells={}
for i,d in enumerate(days,days[0]['weekday']):
    cells[i//7,i%7]=d

def draw(dark):
    sub,accent=('#99a6b4','#63d6a1') if dark else ('#57606a','#157849')
    out=[]
    add=out.append
    def label(x,y,s,t,c=sub):
        add(f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}">{html.escape(str(t))}</text>')
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1166" height="54" viewBox="0 480 1166 54" font-family="Arial, sans-serif">')
    label(4,514,20,f'{total:,} contributions  ·  {repos} repos  ·  {stars} stars')
    label(389,514,20,f'Streak  {current}d   ·   Best  {best}d')
    x=647
    for i,(lang,num) in enumerate(sizes.most_common(3)):
        add(f'<circle cx="{x}" cy="506" r="7" fill="{[accent,"#629ab3","#9293a7"][i]}"/>')
        label(x+14,514,20,f'{lang} {num/sum(sizes.values()):.0%}')
        x+=91+len(lang)*10
    add('</svg>')
    return ''.join(out)

from signal_render import render
for theme in ('dark','light'):
    footer=draw(theme=='dark')
    pathlib.Path(f'assets/{theme}-stats.svg').write_text(footer,encoding='utf8')
    render(cells,theme)
