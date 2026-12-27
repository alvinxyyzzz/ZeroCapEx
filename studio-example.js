/* Explicit fictional worked example. No storage, network or real-case inputs. */
(() => {
'use strict';
if(new URLSearchParams(location.search).get('example')!=='factory')return;
const action=(planId,title,system,energyKwh,emissionT,equipmentCapex,annualBenefit,recurringCost)=>({planId,title,system,energyKwh,emissionT,equipmentCapex,annualBenefit,recurringCost,otherCapex:0,life:5,currency:'USD',source:'Fictional teaching scenario',notes:'Illustrative only. No real site or public case.',include:true,overlapReview:true});
const rows=[action('example-air','Air leak repair','Compressed air',20000,10,1000,2000,200),action('example-light','Lighting schedule controls','Lighting',10000,5,5000,1000,0),action('example-pump','Pump speed control','Pumps',30000,15,12000,3000,900)];
window.ZCExample={rows,params:{base:'2026',end:'2030',reduction:'20',co2:'200',currency:'USD',boundaries:true},schedule:Object.fromEntries(rows.map((r,i)=>[r.planId,{start:String(2027+i),finish:String(2027+i),share:'100'}]))};
document.documentElement.classList.add('zc-example-mode');
})();
