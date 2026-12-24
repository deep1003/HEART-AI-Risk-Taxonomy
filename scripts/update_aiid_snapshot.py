"""Add newly published AIID records to the current AIID channel. The OECD AIM channel is never changed.

Usage: python scripts/update_aiid_snapshot.py MAPPING_JSON SNAPSHOT_INCIDENTS_CSV
MAPPING_JSON holds the top three cards of the frozen 622-card BGE-M3 vectors for each new or reworded record.
Links of all other records are kept. Old card IDs pass through data/id_migration.json, as in the 592-card release.
Without arguments the script rebuilds the current AIID network and checks that it is identical.
"""
import collections,copy,csv,itertools,json,math,re,sys
from pathlib import Path
import networkx as nx
R=Path(__file__).resolve().parents[1];D=R/'data';F=D/'incidents/channels';SNAP,VERSION='2026-12-21','final-592-aiid-20261221'
read=lambda p:json.loads(p.read_text());clean=lambda v:re.sub(r'\s+',' ',v or '').strip()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
C={c['L4_ID']:c for c in read(D/'heart_l4_risk_cards.json')};G=read(D/'id_migration.json')['mapping'];COL={p['id']:p['color'] for p in read(D/'semantic_space.json')['points']}
net=read(F/'networks.json');years=read(F/'years.json');src=read(F/'incidents-AIID.json');DOM=list(net['inventory']['domains'])
def view(indices,by):
 counts=collections.Counter();pairs=collections.Counter();cross=0;n=len(indices)
 for i in indices:
  ids=sorted(by[i]);counts.update(ids);pairs.update(itertools.combinations(ids,2));cross+=len({C[k]['L1_ID'] for k in ids})>1
 g=nx.Graph();g.add_nodes_from(counts);g.add_edges_from(pairs);dc=nx.degree_centrality(g);bc=nx.betweenness_centrality(g,normalized=True,weight=None);nodes=[]
 for k in sorted(g):
  c=C[k];nodes.append({'id':k,'name':c['L4_Name_en'],'name_ko':c['L4_Name_ko'],'definition':c['Risk_Definition_en'],'definition_ko':c['Risk_Definition_ko'],'domain':c['L1_ID'],'family':c['L3_Name_en'],'color':COL[k],'degree':g.degree(k),'degree_centrality':dc[k],'betweenness_centrality':bc[k],'degree_rank':1+sum(g.degree(j)>g.degree(k) for j in g),'betweenness_rank':1+sum(round(bc[j],12)>round(bc[k],12) for j in g),'activations':counts[k]})
 es=[{'source':a,'target':b,'count':v,'per_1000':v/n*1000,'cross_domain':C[a]['L1_ID']!=C[b]['L1_ID']} for (a,b),v in sorted(pairs.items())];cand=set()
 for d in DOM:cand.update(sorted((k for k in g if C[k]['L1_ID']==d),key=lambda k:(-counts[k],k))[:25])
 shown=sorted((p for p in pairs if set(p)<=cand),key=lambda p:(-pairs[p],p))[:240]
 nx.set_node_attributes(g,{k:C[k]['L1_ID'] for k in g},'d')
 return {'n':n,'nodes':nodes,'edges':es,'node_count':len(nodes),'edge_count':len(es),'cross_incidents':cross,'cross_rate':cross/n,'overview':{'ids':sorted({k for p in shown for k in p}),'edges':[list(p) for p in shown]},'domain_assignments':{d:sum(counts[k] for k in counts if C[k]['L1_ID']==d) for d in DOM},'cross_edge_rate':sum(z['cross_domain'] for z in es)/len(es) if es else 0,'assignment_count':sum(counts.values())},g
def build(records,by):
 v,g=view(range(len(records)),by);v['assortativity']=float(nx.attribute_assortativity_coefficient(g,'d'));t=v['assignment_count']
 v['revelation_ratios']={d:(v['domain_assignments'][d]/t)/(net['inventory']['domains'][d]/592) for d in DOM};yy=collections.defaultdict(list)
 for i,r in enumerate(records):yy[int(r['date'][:4])].append(i)
 v['year_min'],v['year_max']=min(yy),max(yy)
 return v,{'min_year':min(yy),'max_year':max(yy),'years':{str(y):view(q,by)[0] for y,q in sorted(yy.items())}}
def invert(d):
 o=collections.defaultdict(set)
 for k,q in d.items():
  for i in q:o[i].add(k)
 return o
def same(a,b,path=''):
 if isinstance(a,dict):
  for k in a:
   if k in b:same(a[k],b[k],path+'/'+k)
   else:assert False,path+'/'+k+' missing'
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(p,q) in enumerate(zip(a,b)):same(p,q,f'{path}/{i}')
 elif isinstance(a,float) or isinstance(b,float):assert b is not None and math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9),(path,a,b)
 else:assert a==b,(path,a,b)
records=src['records'];by=invert(src['by_card']);arch=invert(src['archived_assignments'])
if len(sys.argv)==1:
 v,y=build(records,by);[z.pop('assortativity',None) for z in y['years'].values()];same(v,net['channels']['AIID']);same(y,years['AIID']);print('rebuilt AIID network is identical',v['n'],v['node_count'],v['edge_count']);sys.exit()
M=read(Path(sys.argv[1]));new=M['mapped'];assert M['reproduction']['links_reproduced']==M['reproduction']['links']
rows={r['incident_id']:r for r in csv.DictReader(open(sys.argv[2],encoding='utf8'))}
old={r['id'][5:]:(r,by[i],arch.get(i,set())) for i,r in enumerate(records)};assert set(old)<=set(rows);out=[];links=[]
for i,r in rows.items():
 rec={'id':'AIID:'+i,'title':clean(r['title']),'description':clean(r['description']),'date':clean(r['date']),'url':'https://incidentdatabase.ai/cite/'+i};assert rec['title'] and rec['description'] and re.match(r'\d{4}-\d\d-\d\d',rec['date'])
 if i in new:
  cur,gone=set(),set()
  for rank,(a,s) in enumerate(new[i]['top3'],1):
   b=G.get({'A_INT_OVERSIGHT_003':'P_SYS_CONTROL_003'}.get(a,a));(cur.add(b) if b else gone.add(a));links.append({'incident_id':rec['id'],'status':'reworded' if i in old else 'new','rank':rank,'cosine_similarity':round(s,6),'retrieved_card_id':a,'current_card_id':b or '','current_card':C[b]['L4_Name_en'] if b else ''})
  assert cur,i
 else:
  assert rec==old[i][0],i;cur,gone=old[i][1:]
 out.append((rec,cur,gone))
assert set(new)==({i for i in rows if i not in old}|{i for i in old if rows[i] and clean(rows[i]['title'])!=old[i][0]['title'] or clean(rows[i]['description'])!=old[i][0]['description']})
out.sort(key=lambda z:z[0]['id']);out.sort(key=lambda z:z[0]['date'],reverse=True);records=[z[0] for z in out];by={i:z[1] for i,z in enumerate(out)}
def index(j):
 o=collections.defaultdict(list)
 for i,z in enumerate(out):
  for k in z[j]:o[k].append(i)
 return dict(sorted(o.items()))
before=net['channels']['AIID'];v,y=build(records,by);v['snapshot']=SNAP;v['embodied_n']=None
src.update(version=VERSION,n=len(records),records=records,by_card=index(1),archived_assignments=index(2),mapping_note=f'Links of the 1,751 records from the 19 October 2026 snapshot are unchanged, except one reworded record. New and reworded records were linked with the same method: BGE-M3 cosine similarity of title, description and AI system, top three of the frozen 622-card vectors, then the reviewed ID correspondence to the 592 cards.')
aim=copy.deepcopy((net['channels']['AIM'],years['AIM']));net['channels']['AIID']=v;years['AIID']=y;net['version']=VERSION
# cards seen for the first time get a free place near the cards they appear with; all existing positions stay
P=net['layouts']['all'];added=sorted({n['id'] for n in v['nodes']}-set(P));nb=collections.defaultdict(list)
for e in v['edges']:nb[e['source']].append(e['target']);nb[e['target']].append(e['source'])
for k in added:
 q=[P[j] for j in nb[k] if j in P] or [[600,340]];cx,cy=(sum(z[t] for z in q)/len(q) for t in (0,1));best=None
 for ring in range(0,60):
  for a in range(24):
   x,z=cx+ring*8*math.cos(a*math.pi/12),cy+ring*8*math.sin(a*math.pi/12)
   if 35<=x<=1165 and 35<=z<=645 and min(math.hypot(x-p[0],z-p[1]) for p in P.values())>=20:best=[round(x,3),round(z,3)];break
  if best:break
 assert best,k
 for m in net['layouts'].values():m[k]=best
net['max_degree']=max(n['degree'] for c in net['channels'].values() for n in c['nodes']);net['max_activations']=max(n['activations'] for c in net['channels'].values() for n in c['nodes']);net['max_edge_rate']=max(e['per_1000'] for c in net['channels'].values() for e in c['edges'])
tot=3*len(records);a={'records':len(records),'original_assignments':tot,'active_assignments':v['assignment_count'],'archived_unmatched_assignments':sum(len(z[2]) for z in out)};a['deduplicated_assignments']=tot-a['active_assignments']-a['archived_unmatched_assignments'];a['incidents_with_active_cards']=sum(bool(z[1]) for z in out)
net['provenance']['assignment_audit']['AIID']=a;net['provenance']['aiid_update']={'snapshot':SNAP,'new_records':len(set(rows)-set(old)),'reworded_records':len(set(new)&set(old)),'model_digest':M['model_digest'],'reproduced_links_of_previous_release':f"{M['reproduction']['links_reproduced']} of {M['reproduction']['links']}",'prior_release':'archive/20261112/data/incidents/channels'}
assert (net['channels']['AIM'],years['AIM'])==aim
write(F/'incidents-AIID.json',src);write(F/'networks.json',net);write(F/'years.json',years)
for name,key in (('nodes.csv','nodes'),('edges.csv','edges')):
 q=[{'channel':ch,**n} for ch in ('AIM','AIID') for n in net['channels'][ch][key]];f=list(csv.DictReader((F/name).open(encoding='utf-8-sig')).fieldnames)
 with (F/name).open('w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,fieldnames=f,lineterminator='\n');w.writeheader();w.writerows(q)
with (F/'aiid-links-20261221.csv').open('w',encoding='utf-8-sig',newline='') as h:w=csv.DictWriter(h,fieldnames=list(links[0]),lineterminator='\n');w.writeheader();w.writerows(links)
val=read(F/'validation.json');val['channels']['AIID']=a;val['aiid_update']=net['provenance']['aiid_update'];val['model_rerun']='AIID records added on 21 December 2026 only';write(F/'validation.json',val)
ids=lambda c:{n['id'] for n in c['nodes']}
print(json.dumps({'n':[before['n'],v['n']],'cards':[before['node_count'],v['node_count']],'edges':[before['edge_count'],v['edge_count']],'overview':[len(before['overview']['ids']),len(v['overview']['ids'])],'newly_linked':[(k,C[k]['L4_Name_en']) for k in sorted(ids(v)-ids(before))],'no_longer':sorted(ids(before)-ids(v)),'placed':added,'audit':a},ensure_ascii=False,indent=1))
