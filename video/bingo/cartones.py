import json,sys,datetime as dt
d=json.load(open(sys.argv[1],encoding='utf8'))
r=[c for c in d['challenges'] if c['type']=='bingo'][0]
o={}
for s in r['standings']:
    n=sum(1 for c in s['cells'] if c['k'] and c['t']); print(s['name'],n)
    o[s['name']]=[dict(ico=c['ico'],txt=c['txt'],t=c['t'],k=c['k']) for c in s['cells']]
json.dump(o,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False)
for q in('ArNOOBal','xALOzZ'):
  for i,c in sorted(enumerate(o[q]),key=lambda x:x[1]['t'] or 9e15):
    print(q,i,c['k'],c['ico'],c['txt'],dt.datetime.fromtimestamp(c['t']/1000).strftime('%d %H:%M') if c['t'] else '-')
