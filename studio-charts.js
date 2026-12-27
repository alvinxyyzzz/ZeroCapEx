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
 let w=0;function activate(i){if(i<0||i>=rows.length)return;picker.value=i;previous[kind]=key(rows[i],i);read.textContent=detail(rows[i],i);svg.querySelectorAll('[data-zc-index]').forEach(el=>{el.classList.toggle('zc94-picked',+el.dataset.zcIndex===i)});}
 svg.addEventListener('click',ev=>{const hit=ev.target.closest('[data-zc-index]');if(hit)activate(+hit.dataset.zcIndex)});
 svg.addEventListener('pointerover',ev=>{if(ev.pointerType!=='mouse')return;const hit=ev.target.closest('[data-zc-index]');if(hit)read.textContent=detail(rows[+hit.dataset.zcIndex],+hit.dataset.zcIndex);});
 svg.addEventListener('pointerleave',()=>{const i=+picker.value;read.textContent=detail(rows[i],i);});
 picker.addEventListener('change',()=>activate(+picker.value));
 function render(width){if(width<80)return;const widthPx=Math.floor(width);if(w===widthPx)return;w=widthPx;const h=kind==='macc'?224:214;svg.setAttribute('viewBox','0 0 '+w+' '+h);svg.replaceChildren();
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
function roadmap(rows,unit){
 const values=rows.flatMap(r=>[r.value,r.target,r.bau]).filter(v=>v!=null&&Number.isFinite(v));if(!values.length)return null;
 return chart('roadmap',rows,r=>String(r.y),'Annual modeled pathway, target and business as usual. Select a year for its exact values.',unit,({svg,w,L,R,T,B,line,txt})=>{
 const max=Math.max(...values,1e-9),min=Math.min(0,...values),X=i=>L+(R-L)*i/(rows.length-1),Y=v=>B-(v-min)/(max-min)*(B-T);
 for(const v of [min,(min+max)/2,max]){line(L,Y(v),R,Y(v));txt(L-5,Y(v)+4,short(v),'end');}txt(L,15,unit.length>24?unit.slice(0,23)+'…':unit,'start','unit');
 for(const [k,c,dash] of [['bau','#636879','2 5'],['target','#b44f24','7 4'],['value','#414bc4','none']]){let path='',cont=false;for(let i=0;i<rows.length;i++){const v=rows[i][k];if(!Number.isFinite(v)){cont=false;continue;}path+=(cont?' L':' M')+X(i)+' '+Y(v);cont=true;}svg.append(S('path',{d:path,fill:'none',stroke:c,'stroke-width':k==='value'?2.8:1.8,'stroke-dasharray':dash,class:'zc94-series'}));}
 const maxTicks=Math.max(2,Math.floor((R-L)/47)+1),step=Math.ceil((rows.length-1)/(maxTicks-1));
 for(let i=0;i<rows.length;i++){const r=rows[i],x=X(i),next=i===rows.length-1,first=i===0;
 if(first||next||(i%step===0&&(R-x)>40))txt(x,B+20,String(r.y),first?'start':next?'end':'middle');
 const half=(R-L)/(2*(rows.length-1)),g=S('g',{'data-zc-index':i,class:'zc94-mark'});g.append(S('line',{x1:x,x2:x,y1:T,y2:B,class:'zc94-guide'}));if(Number.isFinite(r.value))g.append(S('circle',{cx:x,cy:Y(r.value),r:3,class:'zc94-point'}));g.append(S('rect',{x:Math.max(L,x-half),y:T-4,width:(first||next?half:2*half),height:B-T+8,fill:'transparent',class:'zc94-hit'}));svg.append(g);}
 txt((L+R)/2,B+38,'Calendar year','middle','unit');
 },r=>'Modeled '+fmt(r.value)+' · Target '+fmt(r.target)+' · BAU '+fmt(r.bau)+' ('+unit+')');
}
window.ZCCharts={macc,roadmap};
})();
