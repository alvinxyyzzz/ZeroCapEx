"""Versioned engineering facets. Source labels remain evidence, never UI facets.
Conservative aliases and explicit equipment mentions, not presumed applicability.
"""
import re, collections
from pathlib import Path
import json
B=Path(__file__).parent
def norm(x):return str(x or '').lower().replace('–','-').replace('—','-')
def match(p,s):return bool(re.search(p,s,re.I))
INDUSTRIES=[
 ('Electronics & electrical equipment',r'electronic|semicon|display|electrical equipment|cable|battery|solar (?:equipment|materials)|silicon'),
 ('Textiles, apparel & leather',r'textil|garment|apparel|leather|(?<!carbon )fiber|nonwoven|launder'),
 ('Food, beverage & tobacco',r'food|dairy|beverage|brew|animal feed|meat|rice milling|sugar|tobacco|palm oil|ice manufacturing|condiment'),
 ('Metals & metal products',r'(?<!non)(?<!non-)(?<!non )metal|steel|alumin|copper|zinc|ferroalloy|iron ore'),
 ('Machinery & transport equipment',r'automotive(?! glass)|transportation equipment|machiner|machine tool|heavy equipment|industrial equipment|industrial components|instrument|equipment manufactur|parts manufactur'),
 ('Pharmaceuticals & medical',r'pharma|medical|biotech'),
 ('Chemicals, plastics & fuel products',r'chemical|plastic|rubber|petroleum|petrochem|oil and gas|industrial gases|oleochem|carbon fiber|carbon products'),
 ('Paper, wood, printing & packaging',r'paper|pulp|wood|timber|furniture|printing|packaging'),
 ('Minerals, cement & glass',r'cement|glass|ceramic|brick|refractor|mineral|aggregat|construction material|building material|salt|mining'),
 ('Utilities & industrial services',r'utilit|water treatment|wastewater|electric supply|cold chain|cold storage|data center|fuel storage|industrial park|environmental services'),
]
# Order is engineering-specific and not tied to industry's observed sector.
# An explicit secondary equipment mention is retained as another tag.
EQUIPMENT=[
 ('Compressed air, gas & vacuum','Air compressor',r'\b(?:air compressors?|compressor (?:discharge|intake|unload|sequenc)|cda compressors?)\b|空[壓压](?:機|机)'),
 ('Compressed air, gas & vacuum','Compressed-air distribution & end use',r'\b(?:compressed[- ]air|pneumatics?|air leaks?|air distribution|cda)\b|壓縮空氣|压缩空气|空壓系統'),
 ('Compressed air, gas & vacuum','Air dryer & treatment',r'\b(?:air dryers?|compressed[- ]air dryers?|regenerative dryers?|refrigerated dryers?|desiccant dryers?|air receiver|air separator)\b|乾燥機|乾燥設備'),
 ('Compressed air, gas & vacuum','Vacuum equipment',r'\b(?:vacuum pumps?|vacuum systems?|vacuum units?|vacuum equipment|vacuum)\b|真空'),
 ('Cooling & refrigeration','Chiller',r'\b(?:chillers?|chilling units?)\b|冰[機机]|[冰冷]水主機|冰水機|冷凍主機|磁浮冰機'),
 ('Cooling & refrigeration','Chilled-water loop',r'\b(?:chilled[- ]water|chilled water system)\b|冰水系統|冰水泵|冰水供水|冰水溫度'),
 ('Cooling & refrigeration','Cooling tower',r'\bcooling towers?\b|冷卻水塔|冷却塔|冷卻塔'),
 ('Cooling & refrigeration','Refrigeration equipment',r'\b(?:refrigeration|refrigerants?|refrigerators?|cold rooms?|refrigerating|cold storage)\b|冷凍|冷藏|冷媒'),
 ('Boilers, steam & condensate','Boiler',r'\b(?:boilers?|burners?|boiler[- ]fuel|blowdown)\b|鍋爐|锅炉'),
 ('Boilers, steam & condensate','Steam distribution & traps',r'\b(?:steam traps?|steam (?:leaks?|lines?|distribution|pipes?|piping|headers?|network|pressure|supply))\b|蒸汽管|蒸氣管|疏水閥|袪水器'),
 ('Boilers, steam & condensate','Condensate return',r'\b(?:steam condensate|condensate (?:return|recovery|heat|collection)|recover (?:hot )?condensate|flash steam)\b|凝結水|冷凝水回收|凝結水回收'),
 ('Motors, pumps, fans & drives','Motor / VFD',r'\b(?:motors?|variable[- ](?:frequency|speed) drives?|vfds?|vsds?)\b|馬達|电机|電機|變頻器'),
 ('Motors, pumps, fans & drives','Pump',r'\b(?:pumps?|pumping)\b|水泵|泵浦|幫浦|泵'),
 ('Motors, pumps, fans & drives','Fan / blower',r'\b(?:fans?|blowers?)\b|風機|風車|風扇|鼓風機'),
 ('HVAC & building envelope','Air-handling & HVAC',r'\b(?:ahu|ma[u]|hvac|air[- ]handl\w+|make[- ]?up air|air[- ]condition\w+|ventilation)\b|空調|空调|外氣箱|排氣系統'),
 ('HVAC & building envelope','Building envelope / insulation',r'\b(?:building envelope|windows?|doors?|roof insulation|wall insulation)\b|屋頂隔熱|門窗'),
 ('Lighting','Lighting',r'\b(?:light(?:ing| fixtures?)|luminaires?|lamps?|leds?|fluorescent tubes?)\b|照明|燈具|燈管|燈泡'),
 ('Heat recovery & integration','Heat exchanger / waste heat recovery',r'\b(?:heat exchangers?|waste[- ]heat|heat[- ]recovery|recovered heat|recover.{0,30}heat|economizers?|recuperat\w+)\b|廢熱|餘熱|熱回收|熱交換'),
 ('Process heat & drying','Furnace / kiln / oven',r'\b(?:furnaces?|kilns?|ovens?|calciner|calcination|stoves?)\b|窯|高爐|加熱爐|燒結爐|烤箱|烘箱'),
 ('Process heat & drying','Dryer / evaporator',r'\b(?:drying|dryers?|evaporators?|evaporation|mvr|stenters?)\b|乾燥|烘乾|烘燥|蒸發|定型機'),
 ('Fuel transition & electrification','Heat pump',r'\bheat[- ]pumps?\b|熱泵|热泵'),
 ('Fuel transition & electrification','Fuel switching / electrification',r'\b(?:fuel switch\w*|fuel substitut\w*|electrification|electrify|switch.{0,30}(?:natural gas|biomass)|replace.{0,30}coal)\b|燃料轉換|改燒|改燃|燃煤改|燃氣替代|電氣化'),
 ('Power distribution & demand','Transformer / electrical distribution',r'\b(?:transformers?|power factor|power distribution|electrical distribution|capacitor bank)\b|變壓器|變電站|電力盤'),
 ('Renewable power & storage','Solar PV',r'\b(?:solar (?:pv|photovoltaic|power|panels?)|photovoltaic|rooftop pv)\b|太陽能|光電'),
 ('Renewable power & storage','Renewable electricity procurement',r'\b(?:renewable electricity|renewable power|green electricity|green power|power purchase agreement|ppa)\b|綠電|再生能源'),
 ('Renewable power & storage','Storage / batteries',r'\b(?:battery storage|energy storage|storage battery|bess)\b|儲能'),
 ('Water & wastewater','Water reuse / wastewater treatment',r'\b(?:wastewater|water treatment|water recycling|water reuse|recycle water|reuse water)\b|廢水|污水|回收水|水回收'),
 ('Controls, monitoring & maintenance','Metering / energy management',r'\b(?:submeter\w*|metering|energy monitoring|energy management|energy management system|energy dashboard)\b|能源管理|能源監控|電表'),
 ('Process & material efficiency','Process production equipment',r'\b(?:production line|process equipment|machine tools?|milling|grinding|extrud\w+|molding|moulding|presses|dyeing)\b|製程|加工|產線|研磨|擠出|射出'),
 ('Process & material efficiency','Process GHG abatement',r'\b(?:n2o|cf4|sf6|pfcs?|greenhouse gas abatement|process gas)\b|含[氟氟]氣體|氧化亞氮'),
]
FAMILY_LABELS={
 'compressed air, gas & vacuum':r'compressed air|compressed gases|vacuum',
 'boilers, steam & condensate':r'steam|boiler',
 'cooling & refrigeration':r'cooling|refriger|chiller',
 'lighting':r'lighting',
 'motors, pumps, fans & drives':r'motor|pump|fan|blower',
 'hvac & building envelope':r'hvac|space heating|heating and ventilation|building envelope|insulation|ventilation',
 'heat recovery & integration':r'heat recovery|industrial symbiosis',
 'process heat & drying':r'process heat|drying|flue.gas',
 'fuel transition & electrification':r'fuel switch|fuel sub|electrification|heat pump|by.product gas|cogeneration',
 'renewable power & storage':r'renewable|storage',
 'water & wastewater':r'water|wastewater',
 'power distribution & demand':r'electrical|power distribution|demand management|energy purchasing',
 'controls, monitoring & maintenance':r'control|schedul|monitor|energy management|maintenance',
 'process & material efficiency':r'process|production equipment|dyeing|grinding|material|on.site transport'
}
FAMILY_LABELS={next((x for x,_,_ in EQUIPMENT if x.lower()==k),k):v for k,v in FAMILY_LABELS.items()}
# Explicit energy stream only; equivalent is an accounting basis rather than a fuel.
def carrier(e):
 t=norm(e.get('type'))
 if match(r'equivalent|equiv\b|standard coal|combined energy|primary energy|not disaggregated|unspecified|other energy|reported energy.use',t):return 'Mixed / unspecified energy'
 if match(r'electric|power generation',t):return 'Electricity'
 if match(r'natural gas|lpg|fuel gas|other gas|gas \(as reported\)|boiler fuel|coal|diesel|oil|petroleum|fossil',t):return 'Fossil fuels'
 if match(r'biomass|wood|briquette|biofuel|biogas',t):return 'Biomass / biofuel'
 if match(r'steam|thermal|heat|cooling and heating',t):return 'Steam / thermal energy'
 if match(r'water|wastewater',t):return 'Water'
 if match(r'material|pulp',t):return 'Materials / other resources'
 return 'Mixed / unspecified energy'
def classify(r):
 source=norm(r.get('system')); title=norm(r.get('title'))+' '+norm(r.get('originalTitle'))
 sector=norm(r.get('sector')); industry='Minerals, cement & glass' if match(r'non[- ]?metallic mineral|automotive glass',sector) else next((x for x,p in INDUSTRIES if match(p,sector)),'Other / unspecified manufacturing')
 tags=[]; systems=[]
 for fam,tag,pattern in EQUIPMENT:
  if match(pattern,title):
   # A vacuum or refrigeration compressor is not an air compressor without explicit air.
   if tag=='Air compressor' and match(r'vacuum compressor|refrigeration compressor',title) and not match(r'air compressor|compressed.air|pneumatic|cda|空壓',title):continue
   if tag=='Dryer / evaporator' and match(r'(?:air|refrigerated air|desiccant|regenerative) dryers?',title):continue
   if tag=='Air dryer & treatment' and not match(r'air|compress|desiccant|receiver|空[壓压]|吸附',title):continue
   # Condensate dripping from an AHU is not automatically steam-system condensate.
   if tag=='Condensate return' and match(r'ahu|air.handl|外氣空調箱|空調',title) and not match(r'steam|蒸汽|蒸氣',title):continue
   tags.append(tag);systems.append(fam)
 # Literal system labels supply a family, except extremely generic labels and
 # misleading mixed labels where the title contains engineering-specific evidence.
 for fam,pattern in FAMILY_LABELS.items():
  if match(pattern,source):
   if fam=='HVAC & building envelope' and source=='insulation' and any(x in systems for x in ['Process heat & drying','Boilers, steam & condensate']):break
   if fam=='Process heat & drying' and 'Air dryer & treatment' in tags:break
   if fam=='Compressed air, gas & vacuum' and match(r'hydrogen|nitrogen|process gas|natural gas',title) and not match(r'compressed.air|air compressor|vacuum',title):tags.append('Process-gas compressor');systems.append(fam);break
   systems.append(fam);break
 systems=list(dict.fromkeys(systems)) or ['Other / multi-system']
 if not tags:
  explicit={'boilers':'Boiler','chiller efficiency':'Chiller','cooling towers':'Cooling tower','lighting':'Lighting','pumps':'Pump','pumping':'Pump','motors':'Motor / VFD','motor systems':'Motor / VFD','vacuum':'Vacuum equipment','vacuum systems':'Vacuum equipment','heat pumps':'Heat pump','refrigerants':'Refrigeration equipment','fans':'Fan / blower','fans and blowers':'Fan / blower'}
  tags=[explicit[source]] if source in explicit else ['Equipment not specified']
 # A plan or package with no particular equipment remains traceable; it is not a
 # confirmed, individual engineering action even when a source calls it one.
 boundary=r.get('scope','')
 if boundary in ('Facility action','Assessment recommendation'):
  vague=match(r'^(?:improve (?:energy efficiency|energy.using equipment)|upgrade equipment|replace equipment|process retrofit|energy (?:saving|conservation)(?: measures?)?|energy efficiency improvement|equipment replacement|能源使用設備之改善|設備汰舊換新|製程改造工程)\s*$',norm(r.get('title'))) or (tags==['Equipment not specified'] and systems==['Other / multi-system'])
  specificity='Site plan – limited technical detail' if vague else 'Individual action / audit recommendation'
 else:specificity='Site package / scenario / programme'
 reported=list(dict.fromkeys(carrier(e) for e in r.get('energy',[]) if e.get('type')))
 if not reported:reported=['Not reported']
 return dict(industryGroup=industry,systemFamilies=systems,equipmentTags=list(dict.fromkeys(tags)),resourceCarriers=reported,recordType=specificity)
if __name__=='__main__':
 data=json.loads((B/'dist/catalog.json').read_text())['cases']
 print(collections.Counter(classify(r)['recordType'] for r in data))
