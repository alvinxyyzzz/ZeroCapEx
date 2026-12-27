/* Screen-space chart layout: true data geometry with an accessible exact-value inspector. */
(() => {
'use strict';
const D=document, NS='http://www.w3.org/2000/svg', fmt=(v)=>v==null||!Number.isFinite(v)?'Not established':new Intl.NumberFormat('en-US',v!==0&&Math.abs(v)<0.001?{notation:'scientific',maximumSignificantDigits:3}:{maximumFractionDigits:3}).format(v),
 short=v=>new Intl.NumberFormat('en-US',Math.abs(v)>=10000?{notation:'compact',maximumFractionDigits:1}:v!==0&&Math.abs(v)<0.01?{notation:'scientific',maximumSignificantDigits:2}:{maximumFractionDigits:2}).format(v),
 E=(t,text,cl)=>{const el=D.createElement(t);if(text!=null)el.textContent=text;if(cl)el.className=cl;return el},
 S=(t,a={},text)=>{const x=D.createElementNS(NS,t);for(const [k,v] of Object.entries(a))x.setAttribute(k,String(v));if(text!=null)x.textContent=text;return x;};
const names={macc:'Select measure',roadmap:'Inspect year'},previous={},watched={};
function chart(kind,rows,key,label,unit,paint,detail){
 const fig=E('figure',null,'zc94-plot'),svg=S('svg',{role:'img','aria-label':label,class:kind==='macc'?'zp-macc-svg':'zr-chart'}),controls=E('div',null,'zc94-inspector'),lab=E('label',names[kind]),picker=E('select'),read=E('output');read.setAttribute('aria-live','polite');
 picker.id='zc94-'+kind;lab.htmlFor=picker.id;picker.setAttribute('aria-label',names[kind]);rows.forEach((r,i)=>{const o=E('option',key(r,i));o.value=String(i);picker.append(o)});
 const matched=rows.findIndex((r,i)=>key(r,i)===previous[kind]);picker.value=String(matched>=0?matched:kind==='roadmap'?rows.length-1:0);
 lab.append(picker);controls.append(lab,read);fig.append(svg,controls);
 let w=0;function inspect(i){if(!rows[i])return;const v=detail(rows[i],i);if(read.textContent!==v)read.textContent=v;svg.querySelectorAll('[data-zc-index]').forEach(el=>el.classList.toggle('zc94-picked',+el.dataset.zcIndex===i));}
 function activate(i){if(i<0||i>=rows.length)return;picker.value=i;previous[kind]=key(rows[i],i);inspect(i);}
 svg.addEventListener('click',ev=>{const hit=ev.target.closest('[data-zc-index]');if(hit)activate(+hit.dataset.zcIndex)});
 svg.addEventListener('pointerover',ev=>{if(ev.pointerType!=='mouse')return;const hit=ev.target.closest('[data-zc-index]');if(hit){const i=+hit.dataset.zcIndex;if(kind==='roadmap')inspect(i);else read.textContent=detail(rows[i],i);}});
 svg.addEventListener('pointerleave',()=>{const i=+picker.value;if(kind==='roadmap')inspect(i);else read.textContent=detail(rows[i],i);});
 picker.addEventListener('change',()=>activate(+picker.value));
 function render(width){if(width<80)return;const widthPx=Math.floor(width);if(w===widthPx)return;w=widthPx;const h=kind==='macc'?224:w<420?236:278;svg.setAttribute('viewBox','0 0 '+w+' '+h);svg.replaceChildren();
  const left=w<390?48:66,right=w-15,top=30,bottom=h-45;
  const line=(x1,y1,x2,y2,cls='grid')=>svg.append(S('line',{x1,y1,x2,y2,class:'zc94-'+cls}));
  const txt=(x,y,text,anchor='middle',cls='tick')=>svg.append(S('text',{x,y,'text-anchor':anchor,class:'zc94-'+cls},text));
  paint({svg,w,h,L:left,R:right,T:top,B:bottom,line,txt});activate(+picker.value);
 }
 if(watched[kind])watched[kind].disconnect();if(typeof ResizeObserver!=='undefined'){const obs=new ResizeObserver(items=>{for(const v of items)render(v.contentRect.width)});obs.observe(fig);watched[kind]=obs;}
 render(Math.max(190,Math.min(760,window.innerWidth-76)));requestAnimationFrame(()=>render(fig.getBoundingClientRect().width));
 return fig;
}
function macc(rows,ccy,total){
 return chart('macc',rows,(r,i)=>(i+1)+'. '+r.r.title,'Marginal abatement costs; widths show annual tonnes and heights show cost per tonne. Choose a measure for exact values.',ccy,({svg,w,L,R,T,B,line,txt})=>{
 const rawlo=Math.min(0,...rows.map(x=>x.macc)),rawhi=Math.max(0,...rows.map(x=>x.macc)),allZero=rawlo===0&&rawhi===0,scale=Math.max(1,Math.abs(rawlo),Math.abs(rawhi)),lo=allZero?-1:rawlo/scale,hi=allZero?1:rawhi/scale,X=v=>L+(v/total)*(R-L),Y=v=>B-(v/scale-lo)/(hi-lo)*(B-T),zero=Y(0);
 const ticks=allZero?[0]:[...new Set([rawlo,0,rawhi])];for(const v of ticks){line(L,Y(v),R,Y(v),v===0?'axis':'grid');txt(L-5,Y(v)+4,short(v),'end');}
 txt(L,15,ccy+' / tCO₂e','start','unit');
 let cum=0;rows.forEach((x,i)=>{const x0=X(cum);cum+=x.r.emissionT;const x1=X(cum),y=Y(x.macc),col=x.macc<0?'#4650bb':x.macc>0?'#bd522c':'#314450',g=S('g',{'data-zc-index':i,class:'zc94-mark'});g.append(S('title',{},x.r.title+' · '+ccy+' '+fmt(x.macc)+'/tCO₂e'));
 if(x.macc===0)g.append(S('line',{x1:x0,x2:x1,y1:zero,y2:zero,stroke:col,'stroke-width':3,'stroke-linecap':'butt',class:'zc94-zero-marker'}));
 else g.append(S('rect',{x:x0,y:Math.min(zero,y),width:x1-x0,height:Math.abs(zero-y),fill:col,stroke:'#fff','stroke-width':0.5,class:'zc94-bar'}));
 if(x1-x0>29&&Math.abs(y-zero)>20)g.append(S('text',{x:(x0+x1)/2,y:(y+zero)/2+4,'text-anchor':'middle',class:'zc94-rank'},i+1));
 g.append(S('rect',{x:x0,y:T-4,width:x1-x0,height:B-T+8,fill:'transparent',class:'zc94-hit'}));svg.append(g);});
 [0,.5,1].forEach(f=>txt(X(total*f),B+19,short(total*f),f===0?'start':f===1?'end':'middle'));
 txt((L+R)/2,B+38,'Cumulative reduction · tCO₂e/year','middle','unit');
 },x=>fmt(x.r.emissionT)+' tCO₂e/year · '+ccy+' '+fmt(x.macc)+'/tCO₂e · '+(x.macc<0?'Net saving':x.macc===0?'Break-even':'Net cost'));
}
// Keep only the last visible plot geometry. Transitions move between annual estimates;
// the inspector and table always show final model results, never animation-frame values.
let lastRoad=null, plotSeq=0;
function roadmap(rows,unit,metric=unit){
 const columns=['bau','target','value'],values=rows.flatMap(r=>columns.map(k=>r[k])).filter(Number.isFinite);
 if(!values.length||!rows.length){lastRoad=null;return null;}
 const yr=rows.map(r=>r.y),from=lastRoad&&lastRoad.unit===unit&&lastRoad.metric===metric&&lastRoad.yr.length===yr.length&&yr.every((y,i)=>lastRoad.yr[i]===y)?lastRoad.frame:null;
 const ticket=++plotSeq,memo={yr,unit,metric,frame:null};lastRoad=memo;
 const reduced=()=>typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 const startTime=performance.now(),duration=240;let painting=0;
 // Bound the axis using round steps and leave a little headroom for a flat portfolio.
 const low=Math.min(...values),high=Math.max(...values);
 const span=high-low||Math.abs(high)*0.20||1,base=10**Math.floor(Math.log10(span/4));
 const step=([1,2,2.5,5,10].find(f=>f*base>=span/4)||10)*base;
 let floor=Math.floor((low-(low===high?span/2:0))/step)*step, ceiling=Math.ceil((high+(low===high?span/2:0))/step)*step;
 if(low>=0)floor=Math.max(0,floor);if(!(ceiling>floor))ceiling=floor+step;
 const grid=Array.from({length:Math.round((ceiling-floor)/step)+1},(_,j)=>floor+j*step);
 const exponent=Math.max(Math.abs(floor),Math.abs(ceiling)),power=exponent>=1e6||exponent>0&&exponent<0.001?3*Math.floor(Math.log10(exponent)/3):0;
 const div=10**power, dp=Math.max(0,Math.min(15,Math.ceil(-Math.log10(step/div))+1));
 const tick=v=>Number((v/div).toFixed(dp)).toLocaleString('en-US',{maximumFractionDigits:dp});
 const norm=v=>Number.isFinite(v)?(v-floor)/(ceiling-floor):null;
 const target=rows.map(r=>columns.map(k=>norm(r[k])));
 const fig=chart('roadmap',rows,r=>String(r.y),'Annual modeled pathway, target and business as usual. Shading is the difference between modeled and business-as-usual values. Select a year for its values.',unit,({svg,w,L,R,T,B,line,txt})=>{
  const id=++painting, X=i=>yr.length===1?(L+R)/2:L+(R-L)*(yr[i]-yr[0])/(yr.at(-1)-yr[0]),Y=q=>B-q*(B-T);
  const ticks=grid.map(tick),longest=Math.max(...ticks.map(v=>v.length));L=Math.min(Math.max(L,8+longest*7.5),w*.46);
  grid.forEach((v,j)=>{line(L,Y(norm(v)),R,Y(norm(v)),v===0?'axis':'grid');txt(L-7,Y(norm(v))+4,ticks[j],'end');});
  const axis=(power?'×10^'+power+' · ':'')+unit;
  txt(L,16,axis.length>32?axis.slice(0,31)+'…':axis,'start','unit');line(L,B,R,B,'axis');
  const defs=S('defs'),clip=S('clipPath',{id:'zc-road-clip'});clip.append(S('rect',{x:L-2,y:T-2,width:R-L+4,height:B-T+4}));defs.append(clip);svg.append(defs);
  const data=S('g',{'clip-path':'url(#zc-road-clip)'}),band=S('path',{class:'zc95-delta','aria-hidden':'true'});data.append(band);svg.append(data);
  const paths=columns.map((k,i)=>{const el=S('path',{class:'zc94-series zc95-line zc95-'+k,fill:'none',stroke:['#606675','#b44f24','#414bc4'][i],'stroke-width':k==='value'?3:1.9,'stroke-dasharray':['2 5','7 4','none'][i]});data.append(el);return el;});
  const maxTicks=Math.max(2,Math.floor((R-L)/52)+1),interval=Math.max(1,Math.ceil((yr.length-1)/(maxTicks-1))),marks=[];
  rows.forEach((r,i)=>{const x=X(i),last=i===rows.length-1,first=i===0;
   if(first||last||(i%interval===0&&R-x>42))txt(x,B+20,String(r.y),first?'start':last?'end':'middle');
   const g=S('g',{'data-zc-index':i,class:'zc94-mark'});g.append(S('line',{x1:x,x2:x,y1:T,y2:B,class:'zc94-guide'}));let pt=null;
   if(Number.isFinite(r.value)){pt=S('circle',{cx:x,r:yr.length>18?2:3.4,class:'zc94-point'});g.append(pt);}
   marks.push(pt);const left=first?L:(X(i-1)+x)/2,right=last?R:(x+X(i+1))/2;
   g.append(S('rect',{x:left,y:T-4,width:right-left,height:B-T+8,fill:'transparent',class:'zc94-hit'}));svg.append(g);
  });
  const coord=(i,q)=>X(i).toFixed(2)+' '+Y(q).toFixed(2);
  function paintFrame(frame){
   // Break shading at missing data; never bridge an unknown year with an invented value.
   let shade='',run=[];function endRun(){if(run.length>1){shade+='M'+run.map(i=>coord(i,frame[i][0])).join('L')+'L'+run.slice().reverse().map(i=>coord(i,frame[i][2])).join('L')+'Z';}run=[];}
   frame.forEach((v,i)=>{if(v[0]!==null&&v[2]!==null)run.push(i);else endRun();});endRun();band.setAttribute('d',shade);
   paths.forEach((path,j)=>{let d='',cont=false;frame.forEach((vals,i)=>{const v=vals[j];if(v===null){cont=false;return;}d+=(cont?'L':'M')+coord(i,v);cont=true;});path.setAttribute('d',d);});
   marks.forEach((pt,i)=>{if(pt)pt.setAttribute('cy',Y(frame[i][2]).toFixed(2));});memo.frame=frame;
  }
  const changed=from&&target.some((vals,i)=>vals.some((v,j)=>v!==null&&from[i][j]!==null&&Math.abs(from[i][j]-v)>1e-5));
  function stepFrame(){if(ticket!==plotSeq||id!==painting)return;const t=Math.min(1,(performance.now()-startTime)/duration);if(!changed||t>=1||reduced()){paintFrame(target);return;}
   const eased=1-(1-t)**3;paintFrame(target.map((vals,i)=>vals.map((v,j)=>v===null?null:from[i][j]===null?v:from[i][j]+(v-from[i][j])*eased)));requestAnimationFrame(stepFrame);}
  stepFrame();txt((L+R)/2,B+38,'Calendar year','middle','unit');
 },r=>{const delta=Number.isFinite(r.bau)&&Number.isFinite(r.value)?r.bau-r.value:null;
  return r.y+' · Modeled '+fmt(r.value)+' · Target '+fmt(r.target)+' · BAU '+fmt(r.bau)+' ('+unit+')'+(delta===null?'':' · '+(delta===0?'Matches BAU':fmt(Math.abs(delta))+' '+unit+(delta>0?' below BAU':' above BAU')));});
 fig.classList.add('zc95-roadplot');
 const legend=E('div',null,'zc95-key');for(const [k,label] of [['value','Modeled'],['target','Target'],['bau','Without action (BAU)']])legend.append(E('span',label,'zc95-key-'+k));fig.prepend(legend);
 const caption=E('figcaption','The shaded area is the difference from the no-action pathway, not an uncertainty range. Lines connect annual estimates; missing values are left blank.','zc95-foot');fig.append(caption);
 return fig;
}
window.ZCCharts={macc,roadmap};
})();
