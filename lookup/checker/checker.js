(()=>{
'use strict';
/* Supply risk checker (/checker/).
   Data: /data/checker.json, written by tools/build_pages.mjs from the lookup data at build time. Row columns:
   cas, name, makers, US making sites, large sites, top state, share %, other reporting sites, biocide,
   makers' sites (when 3 or fewer makers), aliases, sites that reported the chemical but kept secret whether they
   make or import it (any of those means we can't call it single-maker).
   PRIVACY: the whole file loads once; the check runs in this browser. Never put a CAS number, chemical name or typed
   quantity in an analytics event, a URL, a form or a log. The Tally form gets only the four counts (and whatever the visitor types into it).
   Analytics events carry no details: checker_run, checker_runway, checker_report. */

/* Tally form for the email step: https://tally.so/r/rDVMGN. It loads only once results exist, with the four counts
   as URL parameters, and reloads when the counts change. The PDF and CSV unlock only on Tally.FormSubmitted from
   https://tally.so for this form. Never pass chemical names, CAS numbers or quantities to it. */
const TALLY_FORM = 'rDVMGN';

const $=i=>document.getElementById(i);
let DB=[];
const byCas=new Map(),byName=new Map(),norm=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const track=ev=>{if(typeof gtag==='function')gtag('event',ev)};
function index(rows){DB=rows;
  for(const r of DB){byCas.set(r[0],r)}
  for(const r of DB)for(const n of r[10]){const k=norm(n);if(!byName.has(k))byName.set(k,new Set());byName.get(k).add(r)}
  for(const r of DB){const k=norm(r[1]);if(!byName.has(k))byName.set(k,new Set([r]))}}
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const MIN=new Set('471-34-1 1317-65-3 14807-96-6 1332-58-7 14808-60-7 7727-43-7 13462-86-7 12001-26-2 13983-17-0 37244-96-5 1302-78-9 61790-53-2 68855-54-9'.split(' '));
const SAMPLE=['13463-67-7','471-34-1','162881-26-7','9004-62-0','112945-52-5','141-32-2','80-62-6','100-42-5','25265-77-4','29911-28-2','57-55-6','124-68-5','822-06-0','110-43-0','2634-33-5'];
const NICE={'13463-67-7':'Titanium dioxide','471-34-1':'Calcium carbonate','162881-26-7':'BAPO photoinitiator (819)','9004-62-0':'Hydroxyethyl cellulose (HEC)','112945-52-5':'Fumed silica','141-32-2':'Butyl acrylate','80-62-6':'Methyl methacrylate','100-42-5':'Styrene','25265-77-4':'Texanol-type coalescent','29911-28-2':'DPnB glycol ether','57-55-6':'Propylene glycol','124-68-5':'AMP (amine neutralizer)','822-06-0':'HDI','110-43-0':'Methyl n-amyl ketone (MAK)','2634-33-5':'BIT (preservative)'};
const MAX=50;
let S={rows:[],miss:[],extra:0,unlocked:false,sample:false,view:'check',mats:[]};

const casOk=c=>{const d=c.replace(/-/g,''),k=+d.slice(-1);let t=0;for(let i=d.length-2,w=1;i>=0;i--,w++)t+=w*d[i];return t%10===k};
const casIn=t=>[...t.matchAll(/(?<![\d-])(\d{2,7}-\d{2}-\d)(?![\d-])/g)].map(m=>m[1].replace(/^0+/,''));
function judge(r){const [cas,name,mk,site,sig,st,sh,oth,bio]=r;
  if(bio||MIN.has(cas)||/polymer|cellulose|starch|siloxanes|silicones|rosin|resin/i.test(name))return'lim';
  return mk<2&&r[11]?'may':mk===1?'sole':mk===0?'imp':mk<4?'thin':'ok'}
const conc=r=>r[4]>=2&&r[6]>=60&&judge(r)!=='lim';
const ORDER={sole:0,imp:1,may:2,thin:3,none:4,lim:5,ok:6};
function parse(text){const ids=[],miss=[];let typo;
  for(const line of text.split(/[\n;\t]+/)){const l=line.trim().replace(/^["',]+|["',]+$/g,'');if(!l)continue;
    const c=casIn(l);if(c.length){for(const x of c)casOk(x)?ids.push(x):miss.push([x,'typo']);continue}
    for(const p of (byName.has(norm(l))?[l]:l.split(',')).map(x=>x.trim()).filter(Boolean)){const h=byName.get(norm(p));
      if(h&&h.size===1)ids.push([...h][0][0]);else miss.push([p.slice(0,60),h?'many':'name'])}}
  return{ids:[...new Set(ids)],miss}}
function say(id,t){$(id).textContent=t;$(id).hidden=!t}
function check(text,sample){say('msg','');const p=parse(text);
  if(!p.ids.length&&!p.miss.length)return say('msg','Add at least one CAS number or name first.');
  if(!p.ids.length&&p.miss.length>3)return say('msg','No valid CAS numbers found. Trade names need the CAS number from section 3 of the SDS.');
  S.extra=Math.max(0,p.ids.length-MAX);
  S.rows=p.ids.slice(0,MAX).map(c=>{const r=byCas.get(c);return r?{r,j:judge(r)}:{r:[c,'Not in the EPA data',0,0,0,'',0,0,0,[],[],0],j:'none'}})
   .sort((a,b)=>ORDER[a.j]-ORDER[b.j]||conc(b.r)-conc(a.r)||a.r[2]-b.r[2]||a.r[7]-b.r[7]);
  S.miss=p.miss;S.sample=sample;S.unlocked=false;S.mats=[];track('checker_run');show('results')}
const nm=r=>NICE[r[0]]||(r[10][0]&&r[10][0].length>3?r[10][0]:r[1]);
const title=s=>s.replace(/\b([A-Z])([A-Z]{3,})\b/g,(m,a,b)=>a+b.toLowerCase());
const label={sole:'One maker',imp:'None on record, imports only',thin:'',ok:'',lim:"EPA data can't say",none:'Not in EPA data'};
const makers=x=>x.j==='may'?(x.r[2]?'One confirmed':'None confirmed')+', '+x.r[11]+' undisclosed':x.j==='thin'||x.j==='ok'?x.r[2]+' makers':label[x.j];
function where(x){const r=x.r;if(x.j==='none')return'Could be a polymer, a small volume or a pesticide use';
  if(x.j==='lim')return r[8]?'Biocides register with a different EPA office':MIN.has(r[0])?'Natural minerals are exempt from this reporting':'Polymers are exempt from this reporting';
  if(x.j==='imp')return r[7]+' site'+(r[7]===1?'':'s')+' reported it, none as a US maker';
  if(x.j==='may')return(r[9].length?r[9].map(title).join('; ')+'. ':'')+'EPA withholds whether '+r[11]+' other site'+(r[11]===1?' makes':'s make')+' or import'+(r[11]===1?'s':'')+' it';
  let t=x.r[9].map(title).join('; ');if(conc(r)&&r[2]>1)t=(t?t+'. ':'')+r[6]+'% of larger sites are in '+r[5];else if(!t&&r[5])t='Largest share of sites: '+r[5]+' ('+r[6]+'%)';return t||'Sites withheld by EPA'}
const ask=x=>({may:'Who makes ours, and at which plant? The public record leaves this open.',sole:'Which plant does ours come from, and what is the backup if it goes down?',imp:'Which country and port does ours come through, and how much stock sits in the US?',thin:'Which of these makers is behind our material, and could you switch us to another?',ok:'Which of these makers do you buy from? Some may make it only for their own use.',lim:'Who makes this, and at which plant?',none:'Who makes this, and at which plant?'})[x.j];
function counts(){const c=j=>S.rows.filter(x=>x.j===j).length;return{sole:c('sole'),thin:c('thin'),state:S.rows.filter(x=>conc(x.r)&&x.r[2]>1).length,imports:c('imp')}}
function render(){const n=S.rows.length,c=j=>S.rows.filter(x=>x.j===j).length,{sole,thin,imports:imp,state:st}=counts(),un=c('lim')+c('none')+c('may');
  $('head').textContent=sole?sole+' of your '+n+' material'+(n===1?' has':'s ha'+(sole===1?'s':'ve'))+' one US maker on record':n?(thin||imp)?'No single-maker materials, but '+(thin+imp)+' to watch':'No thin spots found in the EPA data':"We couldn't match your list";
  $('sampnote').hidden=!S.sample;
  $('kpis').innerHTML=[[sole,'One US maker','No second US source on record',1],[thin,'Two or three makers','One outage tightens the market'],[st,'60%+ in one state','One storm or freeze hits most sites'],[imp,'No US maker','Reported as imports only']].map(k=>`<div class="${k[3]&&k[0]?'hot':''}"><b>${k[0]}</b><span>${k[1]}</span><i>${k[2]}</i></div>`).join('');
  $('kpinote').textContent=[un?un+" of "+n+" can't be settled from EPA data and aren't counted above.":'',S.extra?'Only the first '+MAX+' were checked; '+S.extra+' were left out.':''].join(' ');
  $('miss').innerHTML=S.miss.length?`<p><b>${S.miss.length} not matched:</b> ${S.miss.slice(0,12).map(m=>esc(m[0])+(m[1]==='typo'?' (not a valid CAS number, check for a typo)':m[1]==='many'?' (several chemicals share this name, use the CAS)':'')).join(', ')}. For trade names, use the CAS number in section 3 of the SDS.</p>`:'';
  $('rows').innerHTML=S.rows.map(x=>`<tr><td><b>${x.j!=='none'?`<a href="/chemical/${encodeURIComponent(x.r[0])}/" target="_blank" rel="noopener">${esc(nm(x.r))}</a>`:esc(x.r[1])}</b><small>CAS ${esc(x.r[0])}</small></td><td class="st ${x.j}">${esc(makers(x))}${x.r[7]&&['sole','thin','ok'].includes(x.j)?`<small>plus ${x.r[7]} importer or other site${x.r[7]===1?'':'s'}${x.r[11]?', '+x.r[11]+' undisclosed':''}</small>`:''}</td><td>${esc(where(x))}</td><td>${esc(ask(x))}</td></tr>`).join('');
  $('tabh').hidden=!n;
  $('gate').hidden=S.unlocked||!n;$('done').hidden=!S.unlocked;if(n&&!S.unlocked)tally();
  $('bridge').hidden=!S.rows.some(x=>['sole','imp','thin','may'].includes(x.j));
  $('pilot').hidden=!(S.unlocked&&(sole>=1||thin>=3));
  $('piloth').textContent=sole?'You have '+sole+' single-maker material'+(sole===1?'':'s')+'. Do you know your days on hand for '+(sole===1?'it':'each')+'?':'You have '+thin+' thinly supplied materials. Do you know your days on hand for each?'}
function show(v){S.view=v;for(const x of['check','results','runway'])$('v-'+x).hidden=x!==v;if(v==='results')render();if(v==='runway')runway();scrollTo(0,0);if(v!=='check')$(v==='results'?'head':'rhead').focus({preventScroll:true})}

const num=s=>{const n=parseFloat(String(s).replace(/[$,\s]/g,''));return isFinite(n)&&n>=0?n:NaN},fmt=n=>Math.round(n).toLocaleString('en-US');
const EX=[['8000','6000','90','250000'],['12000','15000','60','400000'],['20000','10000','45','150000']],F=[['On hand (lb)','oh'],['Use per month (lb)','use'],['Days to get it elsewhere','lead'],['Monthly sales that need it ($)','sales']];
function runway(){if(!S.mats.length)S.mats=S.rows.filter(x=>['sole','imp','thin','may'].includes(x.j)).slice(0,3).map((x,i)=>({n:nm(x.r),s:makers(x),v:[...EX[i]]}));
  $('mats').innerHTML=S.mats.map((m,i)=>`<div class="mat"><h2>${esc(m.n)}</h2><p class="sm">${esc(m.s)}</p><div class="flds">${F.map((f,j)=>`<div><label for="m${i}-${f[1]}">${f[0]}</label><input id="m${i}-${f[1]}" inputmode="decimal" autocomplete="off" data-i="${i}" data-j="${j}" value="${esc(m.v[j])}"></div>`).join('')}</div><div id="o${i}" aria-live="polite"></div></div>`).join('');S.mats.forEach((m,i)=>calc(i))}
function calc(i){const [oh,use,lead,sales]=S.mats[i].v.map(num),o=$('o'+i);
  if(!(use>0)||isNaN(oh)||isNaN(lead)){o.innerHTML='<p class="sm" style="margin-top:14px">Fill in stock, monthly use and days to see the answer.</p>';return}
  const d=oh/use*30,gap=lead-d,mx=Math.max(d,lead,1);
  o.innerHTML=`<div class="bar"><span>Stock lasts</span><div class="row" style="flex-wrap:nowrap"><u style="width:${d/mx*75}%"></u>${fmt(d)} days</div><span>Replacement takes</span><div class="row" style="flex-wrap:nowrap"><u class="r" style="width:${lead/mx*75}%"></u>${fmt(lead)} days</div></div><p class="ans ${gap>0?'sole':'ok'}">${gap>0?`Short by ${fmt(gap)} days`+(sales>0?`, with about $${fmt(sales/30*gap)} of sales exposed`:''):`Covered, with ${fmt(-gap)} days to spare`}</p>`+(gap>0?`<p class="sm">To close the gap, hold ${fmt(use/30*lead)} lb instead of ${fmt(oh)} lb.</p>`:'')}

/* Reads .xlsx in the browser with no library: unzip, then pull CAS numbers out of the cell text. */
async function xlsx(buf){const v=new DataView(buf),b=new Uint8Array(buf);let e=b.length-22;while(e>=0&&v.getUint32(e,true)!==0x06054b50)e--;if(e<0)throw 0;
  let p=v.getUint32(e+16,true),n=v.getUint16(e+10,true),out='',sz=0;
  while(n--){const m=v.getUint16(p+10,true),cs=v.getUint32(p+20,true),us=v.getUint32(p+24,true),nl=v.getUint16(p+28,true),x=v.getUint16(p+30,true),c=v.getUint16(p+32,true),lo=v.getUint32(p+42,true),name=new TextDecoder().decode(b.subarray(p+46,p+46+nl));
    if(/^xl\/(sharedStrings|worksheets\/[^/]+)\.xml$/.test(name)){if((sz+=us)>6e7)throw 1;const s=lo+30+v.getUint16(lo+26,true)+v.getUint16(lo+28,true),raw=b.subarray(s,s+cs);
      const t=m?await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text():new TextDecoder().decode(raw);
      out+='\n'+t.replace(/<\/(si|c|row)>/g,'\n').replace(/<[^>]+>/g,'')}
    p+=46+nl+x+c}return out}
async function load(f){if(!f)return;say('msg','');if(!DB.length)return say('msg','The EPA data is still loading. Try again in a moment.');if(f.size>1e7)return say('msg','That file is over 10 MB. Save just the CAS column and try again.');
  try{const t=/\.xlsx$/i.test(f.name)?await xlsx(await f.arrayBuffer()):/\.xls$/i.test(f.name)?null:await f.text();
    if(t===null)return say('msg','Old .xls files can\'t be read. Save it as .xlsx or CSV.');
    const c=[...new Set(casIn(t).filter(casOk))];if(!c.length)return say('msg','No CAS numbers found in that file. Check that it has a CAS column.');
    $('list').value=c.join('\n');check(c.join('\n'),false)}catch{say('msg',"That file couldn't be read. Save it as CSV and try again.")}}

const today=()=>new Date().toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'});
function csvText(){const q=s=>{s=String(s);if(/^[=+\-@]/.test(s))s="'"+s;return'"'+s.replace(/"/g,'""')+'"'};return'\ufeff'+[['Material','CAS','US makers on record','Other reporting sites','Where','Question for supplier'],...S.rows.map(x=>[x.j==='none'?x.r[1]:nm(x.r),x.r[0],makers(x),x.r[7],where(x),ask(x)])].map(r=>r.map(q).join(',')).join('\r\n')}
function pdfBlob(){const A=s=>s.normalize('NFKD').replace(/[^\x20-\x7e]/g,'').replace(/[\\()]/g,'\\$&'),wrap=(s,n)=>{const o=[''];for(const w of s.split(' '))(o[o.length-1]+' '+w).length>n&&o[o.length-1]?o.push(w):o[o.length-1]=(o[o.length-1]+' '+w).trim();return o};
  const pages=[];let y=0;const line=(t,z,f,x=50)=>{if(y<60){pages.push('');y=740}pages[pages.length-1]+=`BT /F${f} ${z} Tf ${x} ${y} Td (${A(t)}) Tj ET\n`;y-=z*1.4};
  line('Raw material supply check',20,2);line(today()+'  |  '+S.rows.length+' materials  |  cacho55.com',10,1);y-=6;for(const l of wrap($('head').textContent,70))line(l,13,2);y-=8;
  for(const x of S.rows){if(y<130)y=0;line((x.j==='none'?x.r[1]:nm(x.r)).slice(0,60)+'  (CAS '+x.r[0]+')',11,2);line('US makers on record: '+makers(x),10,1);for(const l of wrap('Where: '+where(x),98))line(l,10,1);for(const l of wrap('Ask: '+ask(x),98))line(l,10,1);y-=8}
  for(const l of wrap("Source: EPA 2024 Chemical Data Reporting, covering 2020 to 2023. A maker on record may not sell the chemical or still make it. Polymers, natural minerals, pesticide uses and small volumes are mostly not reported. Confirm with your supplier.",105))line(l,9,1);
  const o=['<</Type/Catalog/Pages 2 0 R>>',`<</Type/Pages/Count ${pages.length}/Kids[${pages.map((_,i)=>5+i*2+' 0 R').join(' ')}]>>`,'<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>','<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold>>'];
  pages.forEach((c,i)=>o.push(`<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>/Contents ${6+i*2} 0 R>>`,`<</Length ${c.length}>>stream\n${c}endstream`));
  let s='%PDF-1.4\n';const at=o.map((x,i)=>{const p=s.length;s+=`${i+1} 0 obj\n${x}\nendobj\n`;return p}),xr=s.length;
  s+=`xref\n0 ${o.length+1}\n0000000000 65535 f \n${at.map(p=>String(p).padStart(10,'0')+' 00000 n \n').join('')}trailer<</Size ${o.length+1}/Root 1 0 R>>\nstartxref\n${xr}\n%%EOF`;return new Blob([s],{type:'application/pdf'})}
async function save(name,blob){const m=$('dmsg');try{
    if(!S.unlocked)return;
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
    m.textContent=name+' is ready.'}catch{m.textContent='The download was cancelled or blocked.'}}

$('run').onclick=()=>check($('list').value,$('list').value.trim()===SAMPLE.join('\n'));
$('sample').onclick=()=>{$('list').value=SAMPLE.join('\n');check($('list').value,true)};
$('pick').onclick=()=>$('file').click();$('file').onchange=e=>{load(e.target.files[0]);e.target.value=''};
for(const t of['dragenter','dragover'])$('drop').addEventListener(t,e=>{e.preventDefault();$('drop').classList.add('drag')});
$('drop').addEventListener('dragleave',()=>$('drop').classList.remove('drag'));
$('drop').addEventListener('drop',e=>{e.preventDefault();$('drop').classList.remove('drag');load(e.dataTransfer.files[0])});
$('back').onclick=()=>show('check');$('back2').onclick=()=>show('results');$('go').onclick=()=>{track('checker_runway');show('runway')};
$('mats').addEventListener('input',e=>{const{i,j}=e.target.dataset;S.mats[i].v[j]=e.target.value;calc(+i)});
/* One embed, reloaded only when the counts change. Only the four counts go in the link. */
let tallySrc='';
function tally(){const k=counts();
  const q=new URLSearchParams({alignLeft:'1',hideTitle:'1',transparentBackground:'1',dynamicHeight:'1',
    one_maker:String(k.sole),two_three_makers:String(k.thin),one_state:String(k.state),no_us_maker:String(k.imports)});
  const src='https://tally.so/embed/'+TALLY_FORM+'?'+q.toString();
  let f=$('tallybox').querySelector('iframe');
  if(f&&tallySrc===src)return;
  if(!f){f=document.createElement('iframe');f.title='Get the report';f.loading='eager';f.height='300';$('tallybox').replaceChildren(f)}
  tallySrc=src;f.src=src}
function unlock(){if(S.unlocked||!S.rows.length)return;S.unlocked=true;track('checker_report');render();$('done').scrollIntoView({block:'center'})}
addEventListener('message',e=>{if(e.origin!=='https://tally.so'||typeof e.data!=='string')return;
  const f=$('tallybox').querySelector('iframe');if(!f||e.source!==f.contentWindow)return;
  let m;try{m=JSON.parse(e.data)}catch{return}
  if(m&&m.event==='Tally.Resize'&&m.payload&&m.payload.height>0)f.style.height=Math.ceil(m.payload.height)+'px';
  if(m&&m.event==='Tally.FormSubmitted'&&m.payload&&(m.payload.formId==null||m.payload.formId===TALLY_FORM))unlock()});
$('csv').onclick=()=>save('supply-check.csv',new Blob([csvText()],{type:'text/csv'}));$('pdf').onclick=()=>save('supply-check.pdf',pdfBlob());
fetch('/data/checker.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{index(d.rows);
  $('loading').hidden=true;$('run').disabled=false;$('sample').disabled=false})
 .catch(()=>{$('loading').textContent='The EPA data could not load. Please refresh the page.'});
})();
