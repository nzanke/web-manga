(async()=>{
const $=s=>document.getElementById(s),STEP=200,SORT={n:'人気順',b:'始まりが新しい順',l:'更新が新しい順'};
const D=await(await fetch('data.json',{cache:'no-cache'})).json();
const S={q:D.seasons[0][0],sort:'n',find:'',max:STEP,sel:new Set(),hid:false};
let HID=new Set();try{HID=new Set(JSON.parse(localStorage.getItem('wm-hid')||'[]'))}catch{}
const H=new URLSearchParams(location.hash.slice(1));
if(H.get('q')==='all'||D.seasons.some(s=>s[0]===H.get('q')))S.q=H.get('q');
if(SORT[H.get('sort')])S.sort=H.get('sort');
if(H.get('site'))H.get('site').split('|').forEach(s=>S.sel.add(s));
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const btn=(x,on,f,c)=>{const b=el('button',c,x);b.type='button';if(on)b.classList.add('on');b.onclick=f;return b};
const link=(c,u,x)=>{const a=el('a',c,x);if(/^https?:/.test(u))a.href=u;a.target='_blank';a.rel='noopener';return a};
const nk=s=>s.normalize('NFKC').toLowerCase(),NOW=new Date(Date.now()+324e5).toISOString().slice(0,10),
 md=s=>(s.slice(0,4)===NOW.slice(0,4)?'':s.slice(2,4)+'/')+`${+s.slice(5,7)}/${+s.slice(8,10)}`,
 ago=s=>{const d=Math.round((Date.parse(NOW)-Date.parse(s))/864e5);return d<1?'今日':d<=7?`${d}日前`:d<=30?`${Math.floor(d/7)}週前`:md(s)};
const host=u=>{try{return new URL(u).hostname}catch{return''}};
D.works.forEach(w=>w.k=nk([w.t,w.a,w.s,...w.g,...w.o.map(o=>o[0])].join(' ')));
$('at').textContent=`最終更新 ${D.at}`;
const inQ=q=>q==='all'?D.works:D.works.filter(w=>w.q===q);
const go=o=>{Object.assign(S,o,{max:STEP});draw()};
const tog=s=>{S.sel.has(s)?S.sel.delete(s):S.sel.add(s);go({})};
function head(){
 $('seg').replaceChildren(...[...D.seasons,['all','すべて']].map(([q,n])=>{const b=btn(n,q===S.q,()=>go({q}));b.setAttribute('aria-pressed',q===S.q);b.append(el('span','n',inQ(q).length.toLocaleString()));return b}));
 const c={};inQ(S.q).forEach(w=>c[w.s]=(c[w.s]||0)+1);S.sel.forEach(s=>c[s]=c[s]||0);
 const p=el('div','ph'),g=el('div','segc'),x=el('section'),h=el('h3','','掲載サイト'),k=el('div','chips');
 Object.entries(SORT).forEach(([s,n])=>g.append(btn(n,s===S.sort,()=>go({sort:s}))));
 p.append(el('b','','並び順'),g);
 Object.entries(c).sort((a,b)=>b[1]-a[1]).forEach(([s,n])=>{const b=btn(s,S.sel.has(s),()=>tog(s));b.append(el('span','n',n));k.append(b)});
 x.append(h,k);const y=$('sitepanel').scrollTop;$('sitepanel').replaceChildren(p,x);$('sitepanel').scrollTop=y;
 const n=S.sel.size+(S.sort!=='n');
 $('sitelbl').textContent=n||'';$('sitebtn').classList.toggle('on',n>0);$('siterow').hidden=!n;
 $('siterow').replaceChildren(...(S.sort!=='n'?[btn(SORT[S.sort]+' ×',0,()=>go({sort:'n'}))]:[]),...[...S.sel].map(s=>btn(s+' ×',0,()=>tog(s))),btn('すべて外す',0,()=>{S.sel.clear();go({sort:'n'})}));
}
function row(w){
 const li=el('li','ur'),h=HID.has(w.u);if(h)li.classList.add('hid');
 const i=el('img','fav');i.src=`https://www.google.com/s2/favicons?domain=${host(w.u)}&sz=32`;i.alt=w.s;i.title=[w.s,...w.o.map(o=>o[0])].join('・');i.width=i.height=14;i.loading='lazy';
 const sb=el('span','sb'),ln=el('span','ln'),t=link('un',w.u,w.t),m=el('span','meta');
 t.title=`${w.t}（${w.s}）\n${w.a}\n${w.b} 開始・${w.l} 更新${w.g.length?'\n'+w.g.join('・'):''}`;
 const x=btn('×',0,()=>{h?HID.delete(w.u):HID.add(w.u);try{localStorage.setItem('wm-hid',JSON.stringify([...HID]))}catch{}draw()},'hx');
 x.title=h?'一覧に戻す':'この作品を隠す';x.setAttribute('aria-label',x.title);
 m.append(x);ln.append(t,m);sb.append(ln);
 const a=el('span','au',w.a);a.title=w.a;
 const e=link('ep',w.v,w.e||`第${w.c}回${w.c>=15?'+':''}`);e.title=`${e.textContent}（${w.l} 更新）`;
 const n=el('span','st p'+[50,150,300,500].filter(x=>w.n>=x).length,w.n),c=document.createElement('span');n.title='マイリストに入れている人の数';c.append(i);
 const u=el('span','up',ago(w.l)),g=el('span','bg',md(w.b));u.title=`${w.l} 更新`;g.title=`${w.b} 開始`;
 li.append(c,sb,a,u,g,e,n);return li}
function draw(){
 head();
 const all=inQ(S.q),f=nk(S.find).split(/\s+/).filter(Boolean);
 const M=all.filter(w=>(!S.sel.size||S.sel.has(w.s)||w.o.some(o=>S.sel.has(o[0])))&&f.every(x=>w.k.includes(x)));
 const hn=M.filter(w=>HID.has(w.u)).length;if(!hn)S.hid=false;
 let L=M.filter(w=>HID.has(w.u)===S.hid);
 if(S.sort!=='n')L.sort((a,b)=>b[S.sort].localeCompare(a[S.sort])||b.n-a.n);
 $('count').textContent=`${L.length.toLocaleString()} 作品 / 全 ${all.length.toLocaleString()} 作品`;
 $('hidbtn').hidden=!hn;$('hidbtn').textContent=S.hid?'一覧に戻る':`隠した作品 ${hn}`;
 $('list').replaceChildren(...L.slice(0,S.max).map(row));$('more').hidden=L.length<=S.max;
 const u=new URLSearchParams({q:S.q});if(S.sort!=='n')u.set('sort',S.sort);if(S.sel.size)u.set('site',[...S.sel].join('|'));history.replaceState(null,'','#'+u)}
$('q').oninput=e=>go({find:e.target.value});
$('sitebtn').onclick=()=>{const o=$('sitepanel').hidden;$('sitepanel').hidden=!o;$('sitebtn').setAttribute('aria-expanded',o)};
$('hidbtn').onclick=()=>go({hid:!S.hid});
$('more').onclick=()=>{S.max+=STEP;draw()};
draw();
})().catch(()=>{document.getElementById('count').textContent='一覧を読み込めませんでした。時間をおいて開き直してください。'});
