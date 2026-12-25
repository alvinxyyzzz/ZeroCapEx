"""Source-located province coverage. Never infer physical site from a company name."""
from html import escape
from urllib.parse import urlencode,urlsplit
from collections import Counter
PROVINCES=tuple("Anhui,Beijing,Chongqing,Fujian,Gansu,Guangdong,Guangxi,Guizhou,Hainan,Hebei,Heilongjiang,Henan,Hubei,Hunan,Inner Mongolia,Jiangsu,Jiangxi,Jilin,Liaoning,Ningxia,Qinghai,Shaanxi,Shandong,Shanghai,Shanxi,Sichuan,Tianjin,Tibet,Xinjiang,Yunnan,Zhejiang".split(","))
def explicit_province(r,legacy=None):
    if r.get('country')!='China':return ''
    for v in (r.get('province'),r.get('region'),(legacy or {}).get(r['id'],{}).get('province')):
        if v in PROVINCES:return v
    return 'Not established'
def province_panel(d,pre):
    c=Counter(explicit_province(r,d.get('legacyProvinceEvidence')) for r in d['cases'] if r['country']=='China')
    out='<section class="panel" id="china-provinces"><p class="kicker">Mainland China · provincial search audit</p><h2>Which provincial-level jurisdictions did we review?</h2><p>All 31 provincial-level mainland jurisdictions are listed. A reviewed province is not a census or guarantee of full data. Costs and savings absent from individual source records remain unknown. We use published physical-site evidence; corporate names and headquarters alone do not establish location. Earlier records without confirmed location remain under Not established.</p>'
    out+='<p><b>'+str(sum(c.values()))+' China records</b> · '+str(sum(1 for p in PROVINCES if c[p]))+' jurisdictions with admitted evidence · <a href="'+pre+'actions/?country=China&amp;province=Not+established">'+str(c['Not established'])+' without established province</a>.</p>'
    for a in sorted(d['provinceReview'],key=lambda x:x['province']):
        p=a['province']; link=pre+'actions/?'+escape(urlencode({'country':'China','province':p}),quote=True)
        sources=a.get('sources',[]); included=set(a.get('includedIds',[])); notes=a.get('notes') or ''
        out+='<details><summary><b>'+escape(p)+'</b> — '+str(c[p])+' records · '+str(len(included))+' newly admitted</summary><p><a href="'+link+'">Browse site evidence ↗</a></p>'
        q=a.get('queries') or []
        if q:out+='<p><b>Searches:</b> '+escape(' · '.join(map(str,q)))+'</p>'
        if notes:out+='<p>'+escape(str(notes))+'</p>'
        if sources:
            out+='<ul>'
            for src in sources:
                url=str(src.get('url') or '');txt=escape(str(src.get('title') or url or 'Source'))
                ref='<a href="'+escape(url,quote=True)+'" target="_blank" rel="noopener noreferrer">'+txt+' ↗</a>' if urlsplit(url).scheme=='https' else txt
                desc=' · '.join(escape(str(src.get(k,''))) for k in ('locator','status','note') if src.get(k))
                out+='<li>'+ref+(' — '+desc if desc else '')+'</li>'
            out+='</ul>'
        out+='</details>'
    return out+'</section>'
