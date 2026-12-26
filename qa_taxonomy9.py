from pathlib import Path
import json,re
D=Path(__file__).parent/'dist'
p=json.loads((D/'catalog.json').read_text());m=json.loads((D/'manifest.json').read_text());idx=json.loads((D/m['assets']['search-index.json']['filename']).read_text());extra=json.loads((D/m['assets']['extra-search.json']['filename']).read_text())
rows=p['cases'];allrows=idx['cases']+[dict((k,extra['dictionary'][k][r[i]] if k in extra['dictionary'] else r[i]) for i,k in enumerate(extra['columns'])) for r in extra['rows']]
assert len(allrows)==m['counts']['fullActions']==len(set(r['id'] for r in allrows));assert len(rows)==m['counts']['actions']
by={r['id']:r for r in rows}
assert all(r['industryGroup'] and r['systemFamilies'] and r['equipmentTags'] and r['resourceCarriers'] and r['recordType'] for r in allrows)
assert not any(re.search('[\u3400-\u9fff]',r['title']) for r in rows)
assert sum(bool(r.get('originalTitle')) for r in rows)==1074;assert by['TW-CCA-B9202664-D']['title']=='Retire the chiller'
assert 'Chiller' in by['TW-CCA-B9202664-D']['equipmentTags']
assert 'Chiller' not in by['IN-COND-CT01']['equipmentTags']
assert 'Air compressor' not in by['CN-FJ-PL-26']['equipmentTags'] and not any(k.startswith('air-') for k in by['CN-FJ-PL-26']['practices'])
assert 'HVAC & building envelope' not in by['CN62-N-M01-9']['systemFamilies']
assert 'boiler-operations' not in by['KR-INCHEON-EAF']['practices']
assert 'Fossil fuels' not in by['JP-CHUBU9-31-INS']['resourceCarriers']
for r in rows:
 if r.get('originalTitle'):
  page=(D/'cases'/r['slug']/'index.html').read_text()
  assert 'Original source title (Traditional Chinese)' in page and r['title']
new=[r for r in rows if r['id'].startswith('TW-EA9-')]
assert len(new)==47 and all(r['sourceUrl'].startswith('https://ea03.moeaea.gov.tw/') for r in new)
assert by['MY-BOILER19-PREHEAT']['investment'] is None and by['MY-BOILER19-PREHEAT']['investmentRange']['min']==300000
assert by['TH-CHILLER24-LOWLIFT']['paybackYears']==7.7
assert 'Chiller' in by['TH-CHILLER24-LOWLIFT']['equipmentTags']
assert by['TW-EA9-28']['investment']==0 and by['TW-EA9-28']['paybackYears']==0
audit=json.loads((D/'taxonomy-audit.json').read_text());print(json.dumps(audit,ensure_ascii=False,indent=1))
import subprocess
app=(D.parent/'app.js').read_text()
func=app[app.index('function cap('):app.index('const amount=')]
test="""
const assert=require('node:assert/strict'),el=()=>({value:'USD'});
const numeric=v=>typeof v==='number'?v:v&&typeof v.value==='number'?v.value:null;
const currency=r=>r.currency||'USD';
"""+func+"""
for(const [v,b] of [[0,'under1'],[.99,'under1'],[1,'1to3'],[2.99,'1to3'],[3,'3to5'],[5,'5to10'],[10,'10plus']]){
 const bins=['under1','1to3','3to5','5to10','10plus'];assert.deepEqual(bins.filter(x=>pb(x,{paybackYears:v})),[b]);
}
assert(pb('under1',{paybackUpperBoundYearsExclusive:1}));
assert(pb('range',{paybackYears:null,paybackRangeYears:{min:3,max:7}}));assert(!pb('unknown',{paybackYears:null,paybackRangeYears:{min:3,max:7}}));
assert(cap('low',{investment:5000,currency:'USD'}));assert(!cap('low',{investment:5000,currency:'TWD'}));assert(!cap('low',{investment:null}));assert(cap('zero',{investment:0,currency:'TWD'}));assert(!cap('unknown',{investment:null,investmentRange:{min:5,max:8}}));
"""
subprocess.run(['node','-e',test],check=True)

html=(D/'actions/index.html').read_text()
assert all(x not in html for x in ['Country coverage','Set a cost ceiling','Library edition','Featured edition','id="scopeToggle"','id="budget-limit"'])
assert 'id="library-total" data-total="'+str(m['counts']['fullActions'])+'"' in html
