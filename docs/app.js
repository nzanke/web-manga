(async()=>{
const $=s=>document.getElementById(s),STEP=100;
const r=await fetch('data.json',{cache:'no-cache'}),D=await r.json();
const st={q:D.seasons[0][0],sort:'n',site:'',find:'',max:STEP};
const h=new URLSearchParams(location.hash.slice(1));
for(const k of['q','sort','site'])if(h.get(k))st[k]=h.get(k);
if(!D.seasons.some(s=>s[0]===st.q))st.q=D.seasons[0][0];
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const link=(u,x)=>{const a=el('a','',x);a.href=/^https?:/.test(u)?u:'#';a.target='_blank';a.rel='noopener';return a};
const nk=s=>s.normalize('NFKC').toLowerCase();
const md=s=>`${+s.slice(5,7)}/${+s.slice(8,10)}`;
$('at').textContent=`${D.at} 更新`;
for(const[q,n]of D.seasons){const b=el('button','num',n);b.type='button';b.onclick=()=>{st.q=q;st.site='';st.max=STEP;draw()};b.dataset.q=q;$('seasons').append(b)}
function draw(){
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.q===st.q));
 const all=D.works.filter(w=>w.q===st.q),c={};
 all.forEach(w=>c[w.s]=(c[w.s]||0)+1);
 if(!c[st.site])st.site='';
 $('site').replaceChildren(...[['','すべて'],...Object.entries(c).sort((a,b)=>b[1]-a[1]).map(([s,n])=>[s,`${s}（${n}）`])].map(([v,x])=>{const o=el('option','',x);o.value=v;return o}));
 $('site').value=st.site;$('sort').value=st.sort;
 const f=nk(st.find.trim());
 let L=all.filter(w=>(!st.site||w.s===st.site)&&(!f||nk([w.t,w.a,w.s,...w.g].join(' ')).includes(f)));
 if(st.sort!=='n')L=[...L].sort((a,b)=>b[st.sort].localeCompare(a[st.sort])||b.n-a.n);
 $('count').textContent=`${L.length}作品`;
 $('list').replaceChildren(...L.slice(0,st.max).map((w,i)=>{
  const li=el('li'),m=el('div'),t=el('div','t'),e=el('div','e'),n=el('div','n num',w.n);
  t.append(link(w.u,w.t));t.title=w.t;
  const s=el('div','m',w.s);w.o.forEach(([x,u])=>s.append('・',link(u,x)));
  m.append(t,el('div','m',w.a),s);
  const ep=link(w.v,w.e||`更新${w.c}回${w.c>=15?'以上':''}`);ep.className='num';
  e.append(ep,el('div','d num',`${md(w.l)} 更新`),el('div','d num',`${md(w.b)} 開始`));
  n.title='マイリストに入れている人の数';
  li.append(el('div','rank num',i+1),m,e,n);return li}));
 $('more').hidden=L.length<=st.max;
 history.replaceState(null,'','#'+new URLSearchParams({q:st.q,sort:st.sort,site:st.site}));
}
$('sort').onchange=e=>{st.sort=e.target.value;st.max=STEP;draw()};
$('site').onchange=e=>{st.site=e.target.value;st.max=STEP;draw()};
$('q').oninput=e=>{st.find=e.target.value;st.max=STEP;draw()};
$('more').onclick=()=>{st.max+=STEP;draw()};
draw();
})().catch(()=>{document.getElementById('count').textContent='一覧を読み込めませんでした。時間をおいて開き直してください。'});
