"""Validate current taxonomy, inherited relationships, and incident indices."""
from pathlib import Path
import json,csv,hashlib,collections,itertools,zipfile,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];D=R/'data'
def load(p):return json.loads(p.read_text())
master=load(D/'taxonomy.json');expected={v['L4_ID']:v for rows in master['domains'].values() for v in rows};cards=load(D/'heart_l4_risk_cards.json');C={c['L4_ID']:c for c in cards};ids=set(C)
assert len(cards)==len(C)==len(expected)==592;assert len({c['L3_ID'] for c in cards})==55
assert collections.Counter(c['L1_ID'] for c in cards)=={'L1_G':481,'L1_A':58,'L1_P':53}
for c in cards:
 v=expected[c['L4_ID']]
 for level in [1,2,3]:
  assert c[f'L{level}_ID']==v[f'L{level}_ID']
  for lang in ['ko','en']:assert c[f'L{level}_Name_{lang}']==v[f'L{level}_Title_{lang}']
 for lang in ['ko','en']:assert c[f'L4_Name_{lang}']==v[f'L4_Title_{lang}'];assert c[f'Risk_Definition_{lang}']==v[f'L4_Description_{lang}']
l3=load(D/'heart_l3_categories.json');assert len(l3)==55
for c in l3:
 v=next(v for v in expected.values() if v['L3_ID']==c['L3_ID'])
 for lang in ['ko','en']:assert c[f'L3_Definition_{lang}']==v[f'L3_Description_{lang}'];assert c[f'L3_Name_{lang}']==v[f'L3_Title_{lang}']
for fn in ['heart_l4_risk_cards.csv','taxonomy.csv']:
 rows=list(csv.DictReader((D/fn).open(encoding='utf-8-sig')));assert len(rows)==592;assert {v['L4_ID'] for v in rows}==ids
history=load(D/'card_history.json')['mapping'];assert len(history)==622
assert all(not z['current_id'] or z['current_id'] in ids for z in history)
assert next(z['current_id'] for z in history if z['old_id']=='P_SYS_CONTROL_003')=='P_SYS_SAFESTATE_003'
assert next(z['current_id'] for z in history if z['old_id']=='P_SYS_CONTROL_015')=='P_SYS_CONTROL_003'
s=load(D/'semantic_space.json');assert len(s['points'])==592;assert {z['id'] for z in s['points']}==ids
assert s['source_sha256']==hashlib.sha256((D/'heart_l4_risk_cards.json').read_bytes()).hexdigest()
assert all(a in ids and b in ids and a!=b for a,b,w in s['edges'])
for collection in ['scenarios','keywords','clusters','graph_communities']:
 for z in s[collection]:assert set(z.get('ids',[]))<=ids
net=load(D/'incidents/channels/networks.json');years=load(D/'incidents/channels/years.json');audit={}
for ch,c in net['channels'].items():
 src=load(D/f'incidents/channels/incidents-{ch}.json');before=load(R/f'archive/20261026/data/incidents/channels/incidents-{ch}.json');old={r['id']:r for r in before['records']};now={r['id']:r for r in src['records']};assert len(now)==len(src['records']) and set(old)<=set(now);assert ch=='AIID' or src['records']==before['records'];assert sum(old[i]!=now[i] for i in old)<=1;assert set(src['by_card'])<=ids
 counts=collections.Counter();pairs=collections.Counter();by=collections.defaultdict(set)
 for id,indices in src['by_card'].items():
  assert len(indices)==len(set(indices));counts[id]=len(indices)
  for i in indices:assert 0<=i<len(src['records']);by[i].add(id)
 for subset in by.values():pairs.update(itertools.combinations(sorted(subset),2))
 assert sum(y['n'] for y in years[ch]['years'].values())==c['n']==len(src['records'])
 assert {z['id']:z['activations'] for z in c['nodes']}==dict(counts)
 assert {(e['source'],e['target']):e['count'] for e in c['edges']}==dict(pairs)
 assert set(counts)<=set(net['layouts']['all'])
 for z in c['nodes']:assert z['name']==C[z['id']]['L4_Name_en'];assert z['domain']==C[z['id']]['L1_ID']
 for y in years[ch]['years'].values():assert {n['id'] for n in y['nodes']}<=ids;assert all(e['source']!=e['target'] for e in y['edges'])
 audit[ch]={'incidents':c['n'],'active_cards':c['node_count'],'edges':c['edge_count'],'assignments':sum(counts.values())}
# Read exported workbooks without modifying them and verify exact ID sets.
from openpyxl import load_workbook
wb=load_workbook(D/'HEART_L4_Risk_Cards.xlsx',read_only=True,data_only=True);xlsx_ids=set()
for name in ['General','Agentic','Physical']:
 rows=wb[name].iter_rows(values_only=True);header=next(rows);idx=header.index('L4_ID');xlsx_ids.update(row[idx] for row in rows)
assert xlsx_ids==ids
wb=load_workbook(D/'HEART_L3_Definitions.xlsx',read_only=True,data_only=True);assert len(list(wb.active.iter_rows(values_only=True)))==56
for name,entry in load(D/'manifest.json')['files'].items():assert hashlib.sha256((D/entry['path']).read_bytes()).hexdigest()==entry['sha256'],name
result={'status':'passed','cards':592,'categories':55,'core_field_mismatches':0,'downloads_match':True,'history_records':622,'semantic_points':592,'channels':audit}
(D/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result))
