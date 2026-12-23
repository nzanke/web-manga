(async()=>{
// 運営会社ごとの掲載サイト（2つ以上ある会社だけ）。APP は出版社以外が運営するもの。どちらにもないサイトは「その他」
const CO=[["講談社",["コミックDAYS","マガポケ","ヤンマガWeb"]],["集英社",["少年ジャンプ+","となりのヤングジャンプ","ヤンジャン+","リマコミ+"]],["小学館",["ビッコミ","サンデーうぇぶり","マンガワン","裏サンデー","コロコロオンライン","フラコミlike!","やわらかスピリッツ","てれびくんヒーローコミックス"]],["KADOKAWA",["カドコミ","ニコニコ漫画","コミックエッセイ劇場"]],["秋田書店",["チャンピオンクロス","ヤンチャンWeb","Souffle","日刊月チャン"]],["白泉社",["ヤングアニマルWeb","花とゆめ+","マンガPark"]],["双葉社",["webアクション","がうがうモンスター"]],["芳文社",["COMIC FUZ","まんがタイムSquare","コミックトレイル"]],["一迅社",["一迅プラス","ゼロサムオンライン"]],["アルファポリス",["アルファポリス","ゼウスコミックス"]],["一二三書房",["コミックノヴァ","コミックポルカ"]],["スターツ出版",["comicグラスト","ベリーズカフェ","マンガゼグラ","noicomi"]],["マッグガーデン",["MAGCOMI","MAGKAN"]],["リイド社",["トーチweb","コミックボーダー","マンガルト"]],["文藝春秋",["BUNCOMI","Seasons","コミックエッセイルーム"]],["Gakken",["コミックノーラ","ガッコミ"]]],
 APP=["pixivコミック","マンガボックス","マンガBANGコミックス","COMIC ROOM BASE","なみコミ","ドリコミ+","ビビビコミック","MANGABU!","よすみ","Letter"],
 // 1社1サイト。1年の新作が MID 作品以上なら会社名の行に、足りなければ「その他」に出す
 SOLO={"ガンガンONLINE":"スクウェア・エニックス","COMIC Y-OURS":"少年画報社","きら星ポータル":"BookLive","竹コミ":"竹書房","コロナEX":"TOブックス","くらげバンチ":"新潮社","コミックグロウル":"ブシロードワークス","Gコミ":"ジーオーティー","コミックガルド":"オーバーラップ","キミコミ":"キルタイム","ライコミ":"マイクロマガジン社","マンガよもんが":"ぶんか社","コミック アース・スター":"アース・スター エンターテイメント","コミックPASH! neo":"主婦と生活社","ファイアCROSS":"ホビージャパン","COMICリュウライブ":"徳間書店","ゼノン編集部":"コアミックス","comicブースト":"幻冬舎コミックス","COMICリュエル":"実業之日本社","HERO'S Web":"ヒーローズ","マンガSPA!":"扶桑社","COMIC OGYAAA!!":"ホーム社","アサコミ":"朝日新聞出版","COMIC熱帯":"光文社","COMIC ポルタ":"イースト・プレス","ぴあコミック":"ぴあ","OUR FEEL":"シュークリーム","FEEL web":"祥伝社","SHURO":"マガジンハウス","パイコミックス":"パイ インターナショナル","ハヤコミ":"早川書房","栞":"大洋図書","ツイ4":"星海社"},MID=20,
 // 一覧に出す5文字以内の略称（ここに無いサイトは名前のまま。長ければ「コミック」などを除いた頭5文字）
 AB={"コミックDAYS":"デイズ","pixivコミック":"ピクシブ","ニコニコ漫画":"ニコニコ","少年ジャンプ+":"ジャンプ+","アルファポリス":"アルファ","ガンガンONLINE":"ガンガン","ヤンマガWeb":"ヤンマガ","COMIC Y-OURS":"ユアーズ","きら星ポータル":"きら星","チャンピオンクロス":"ﾁｬﾝﾋﾟｵﾝ","コミックノヴァ":"ノヴァ","webアクション":"アクション","サンデーうぇぶり":"サンデー","がうがうモンスター":"がうがう","くらげバンチ":"バンチ","ヤンチャンWeb":"ヤンチャン","マンガボックス":"ボックス","ヤンジャン+":"ヤンジャ+","コミックエッセイ劇場":"エッセイ","コミックエッセイルーム":"クレア","コミックグロウル":"グロウル","となりのヤングジャンプ":"ヤンジャン","ヤングアニマルWeb":"アニマル","コミックガルド":"ガルド","ゼロサムオンライン":"ゼロサム","MAGCOMI":"マグコミ","花とゆめ+":"花ゆめ+","ビビビコミック":"ビビビ","COMIC ROOM BASE":"ルーム","COMICリュウライブ":"リュウ","ゼノン編集部":"ゼノン","マンガゼグラ":"ゼグラ","コロコロオンライン":"コロコロ","コミック アース・スター":"アース","マンガよもんが":"よもんが","MANGABU!":"マンガブ","コミックPASH! neo":"パッシュ","COMIC FUZ":"ファズ","comicグラスト":"グラスト","ファイアCROSS":"ファイア","フラコミlike!":"フラコミ","マンガBANGコミックス":"バン","ベリーズカフェ":"ベリーズ","comicブースト":"ブースト","まんがタイムSquare":"まんタイ","COMICリュエル":"リュエル","HERO'S Web":"ヒーローズ","マンガSPA!":"スパ","COMIC OGYAAA!!":"オギャー","やわらかスピリッツ":"やわスピ","ゼウスコミックス":"ゼウス","COMIC熱帯":"熱帯","COMIC ポルタ":"ポルタ","ぴあコミック":"ぴあ","コミックノーラ":"ノーラ","OUR FEEL":"アワフィル","FEEL web":"フィール","MAGKAN":"マグカン","トーチweb":"トーチ","コミックボーダー":"ボーダー","コミックポルカ":"ポルカ","コミックトレイル":"トレイル","マンガPark":"パーク","Seasons":"シーズンズ","Letter":"レター","ゴラクエッグ":"ゴラク","パイコミックス":"パイ","BUNCOMI":"ブンコミ","Souffle":"スフレ","てれびくんヒーローコミックス":"てれびくん","noicomi":"ノイコミ","日刊月チャン":"月チャン","SHURO":"シュロ"},
 ab=s=>AB[s]||(s.length<=5?s:(s.replace(/^(コミック|マンガ|まんが|comic|manga)\s*|(コミックス?|web|オンライン)$/gi,'')||s).slice(0,5));
const $=s=>document.getElementById(s),STEP=200,SORT={n:'人気順',h:'はてブ順',b:'始まりが新しい順',l:'更新が新しい順',e:'話数が多い順',v:'巻数が多い順',k:'Amazon順',r:'読メ順'},ASC={n:'人気が低い順',h:'はてブが少ない順',b:'始まりが古い順',l:'更新が古い順',e:'話数が少ない順',v:'巻数が少ない順',k:'Amazonが少ない順',r:'読メが少ない順'};
const D=await(await fetch('data.json',{cache:'no-cache'})).json();
// 列：[クラス, 名前, PCの幅, スマホの幅（0は出せない）, PCで最初から出す, スマホで最初から出す, 並び替えの記号]
const COL=[['au','作者',180,0,1,0,''],['ep','話数',43,41,1,1,'e'],['up','更新',40,38,1,0,'l'],['bg','開始',40,38,1,1,'b'],['st','人気',38,34,1,1,'n'],['hb','はてブ',40,38,1,0,'h'],['vn','巻数',36,34,1,0,'v'],['bk','Amazon',42,40,1,0,'k'],['rt','読メ',38,34,1,0,'r']];
const mq=matchMedia('(max-width:600px)'),ck=()=>mq.matches?'wm-cols-sp':'wm-cols-pc';
const shown=()=>{let v=null;try{v=JSON.parse(localStorage.getItem(ck()))}catch{}return new Set(Array.isArray(v)?v:COL.filter(c=>c[mq.matches?5:4]).map(c=>c[0]))};
function cols(){ // 選んだ列に、並び替えに使っている列を足して出す
 const on=shown(),sp=mq.matches,w=[sp?'24px':'84px','minmax(0,1fr)'];
 COL.forEach(c=>{const v=c[sp?3:2]&&(on.has(c[0])||c[6]===S.sort);document.body.classList.toggle('x-'+c[0],!v);if(v)w.push(c[sp?3:2]+'px')});
 document.body.style.setProperty('--cols',w.join(' '))}
const S={q:D.seasons[0][0],sort:'n',asc:false,find:'',max:STEP,sel:new Set()};
const H=new URLSearchParams(location.hash.slice(1));
if(H.get('q')==='all'||D.seasons.some(s=>s[0]===H.get('q')))S.q=H.get('q');
if(SORT[H.get('sort')])S.sort=H.get('sort');S.asc=H.get('asc')==='1';
if(H.get('site'))H.get('site').split('|').forEach(s=>S.sel.add(s));
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const btn=(x,on,f,c)=>{const b=el('button',c,x);b.type='button';if(on)b.classList.add('on');b.onclick=f;return b};
const link=(c,u,x)=>{const a=el('a',c,x);if(/^https?:/.test(u))a.href=u;a.target='_blank';a.rel='noopener';return a};
const nk=s=>s.normalize('NFKC').toLowerCase(),NOW=new Date(Date.now()+324e5).toISOString().slice(0,10),
 md=s=>s.slice(5,7)+'/'+s.slice(8,10),old=s=>s.slice(0,4)===NOW.slice(0,4)?md(s):s.slice(2,4)+'/'+s.slice(5,7),
 ago=s=>{const d=Math.round((Date.parse(NOW)-Date.parse(s))/864e5);return d<1?'今日':d<=7?`${d}日前`:d<=30?`${Math.floor(d/7)}週前`:old(s)};
const host=u=>{try{return new URL(u).hostname}catch{return''}};
D.works.forEach(w=>w.k=nk([w.t,w.a,w.s,...w.g,...w.o.map(o=>o[0])].join(' ')));
$('at').textContent=`最終更新 ${D.at}`;
const YC={};D.works.forEach(w=>[w.s,...w.o.map(o=>o[0])].forEach(x=>{const k=x+w.b.slice(0,4);YC[k]=(YC[k]||0)+1;YC[x]=Math.max(YC[x]||0,YC[k])}));
const inQ=q=>q==='all'?D.works:D.works.filter(w=>w.q===q);
const go=o=>{Object.assign(S,o,{max:STEP});draw()};
const tog=s=>{S.sel.has(s)?S.sel.delete(s):S.sel.add(s);go({})};
function head(){
 $('seg').replaceChildren(...[...D.seasons,['all','すべて']].map(([q,n])=>{const b=btn(n,q===S.q,()=>go({q}));b.setAttribute('aria-pressed',q===S.q);b.append(el('span','n',inQ(q).length.toLocaleString()));return b}));
 const c={};inQ(S.q).forEach(w=>c[w.s]=(c[w.s]||0)+1);S.sel.forEach(s=>c[s]=c[s]||0);
 const p=el('div','ph'),g=el('div','segc'),x=el('section'),h=el('h3','','掲載サイト');
 Object.entries(SORT).forEach(([s,n])=>g.append(btn(n,s===S.sort&&!S.asc,()=>go({sort:s,asc:false}))));
 p.append(el('b','','並び順'),g);
 const cp=el('div','ph'),cg=el('div','colp'),on=shown();cp.append(el('b','','表示する列'),cg);
 COL.filter(c=>c[mq.matches?3:2]).forEach(c=>{const lb=el('label'),cb=el('input');cb.type='checkbox';cb.checked=on.has(c[0]);cb.dataset.col=c[0];
  cb.onchange=()=>{cb.checked?on.add(c[0]):on.delete(c[0]);try{localStorage.setItem(ck(),JSON.stringify([...on]))}catch{}cols();fit()};lb.append(cb,c[1]);cg.append(lb)});
 const R=Object.keys(c).sort((a,b)=>c[b]-c[a]||a.localeCompare(b,'ja')),done=new Set();
 const g2=el('div','cos'),TG=[],line=(co,L,wide)=>{if(L.length>1&&L.every(s=>S.sel.has(s)))TG.push([co,L]);const r=el('div','co'+(wide?' wide':'')),k=el('div','chips'),lb=el('label','cn0'),cb=el('input'),on=L.filter(s=>S.sel.has(s)).length;
  cb.type='checkbox';cb.checked=on===L.length;cb.indeterminate=on>0&&on<L.length;cb.dataset.co=co;
  cb.onchange=()=>{L.forEach(s=>on===L.length?S.sel.delete(s):S.sel.add(s));go({});document.querySelector(`#sitepanel input[data-co="${co}"]`)?.focus()};
  lb.append(cb,co);L.forEach(s=>{const b=btn(s,S.sel.has(s),()=>tog(s));b.append(el('span','n',c[s]));k.append(b)});r.append(lb,k);g2.append(r)};
 const rows=CO.map(([co,L])=>[co,R.filter(s=>L.includes(s))]).filter(r=>r[1].length);
 Object.keys(SOLO).filter(s=>c[s]&&YC[s]>=MID).sort((a,b)=>YC[b]-YC[a]).forEach(s=>rows.push([SOLO[s],[s]]));
 rows.forEach(([,L])=>L.forEach(s=>done.add(s)));
 rows.filter(r=>r[1].length>2).forEach(r=>line(...r,true));rows.filter(r=>r[1].length<=2).forEach(r=>line(...r,false));
 const ap=R.filter(s=>APP.includes(s)),ot=R.filter(s=>!done.has(s)&&!APP.includes(s));
 if(ap.length)line('アプリ系',ap,true);if(ot.length)line('その他',ot,true);x.append(h,g2);
 const y=$('sitepanel').scrollTop;$('sitepanel').replaceChildren(p,cp,x);$('sitepanel').scrollTop=y;
 const so=S.sort!=='n'||S.asc,n=S.sel.size+so;
 $('sitelbl').textContent=n||'';$('sitebtn').classList.toggle('on',n>0);$('siterow').hidden=!n;
 $('siterow').replaceChildren(...(so?[btn((S.asc?ASC:SORT)[S.sort]+' ×',0,()=>go({sort:'n',asc:false}))]:[]),...TG.map(([co,L])=>btn(co+' ×',0,()=>{L.forEach(s=>S.sel.delete(s));go({})})),...[...S.sel].filter(s=>!TG.some(t=>t[1].includes(s))).map(s=>btn(s+' ×',0,()=>tog(s))),btn('すべて外す',0,()=>{S.sel.clear();go({sort:'n',asc:false})}));
}
function row(w){
 const li=el('li','ur');
 const i=el('img','fav');i.src=`https://www.google.com/s2/favicons?domain=${host(w.u)}&sz=32`;i.alt=w.s;i.title=[w.s,...w.o.map(o=>o[0])].join('・');i.width=i.height=14;i.loading='lazy';
 const sb=el('span','sb'),ln=el('span','ln'),t=link('un',w.u,w.t);
 t.title=`${w.t}（${w.s}）\n${w.a}\n${w.b} 開始・${w.l} 更新${w.g.length?'\n'+w.g.join('・'):''}`;
 ln.append(t);sb.append(ln);
 const a=el('span','au');a.append(el('span','',w.a));a.title=w.a;
 const e=link('ep',w.v,''),k=/^(\d+)([-.]\d+)?(回)?(\+)?$/.exec(w.e);
 e.append(k?k[1]+(k[3]||'話'):w.e);if(k&&k[4])e.append(el('span','ex','+'));
 e.title=`最新話を開く（${k&&!k[3]?`${k[1]}${k[2]||''}話`:w.e}・${w.l} 更新）`;
 const n=el('span','st p'+[50,150,300,500].filter(x=>w.n>=x).length,w.n),c=document.createElement('span');n.title='マイリストに入れている人の数';c.className='sn';c.title=i.title;const nm=ab(w.s).replace(/[!-~]/g,x=>String.fromCharCode(x.charCodeAt(0)+0xFEE0)),sp=el('span');
 sp.textContent=nm;
 c.append(i,sp);
 const u=el('span','up',ago(w.l)),g=el('span','bg',md(w.b));u.title=`${w.l} 更新`;g.title=`${w.b} 開始`;
 const hb=el('span','hb'+(w.h?'':' z'),w.h??'');hb.title=w.h==null?'集計前':'はてなブックマークの合計（作品ページと各話）';
 const K=w.m,vl=K&&K[2]?`${K[2]}巻`:'単行本',num=(c,u,v)=>{const x=K?link(c+(v?'':' z'),u,v):el('span',c);return x},
  bk=num('bk',K&&K[3]?'https://www.amazon.co.jp/dp/'+K[3]:'',K&&K[0]),rt=num('rt',K&&K[4]?'https://bookmeter.com/books/'+K[4]:'',K&&K[1]);
 if(K){bk.title=`Amazonのレビュー数（${vl}）`;rt.title=`読書メーターの登録数（${vl}）`}
 const vn=el('span','vn',K&&K[5]?K[5]+'巻':'');if(K&&K[5])vn.title=`単行本は${K[5]}巻まで発売`;
 li.append(c,sb,a,e,u,g,n,hb,vn,bk,rt);return li}
// PC：作者を題名と同じ行数まで折り返す（題名が1行なら1行のまま）
function fit(){
 const R=[...document.querySelectorAll('.ur')].map(r=>[r.querySelector('.au'),Math.round(r.querySelector('.un').getBoundingClientRect().height/18)]);
 R.forEach(([a,n])=>{a.classList.toggle('ml',n>1);a.style.setProperty('--n',n)})}
mq.addEventListener('change',()=>draw());
let ft;addEventListener('resize',()=>{clearTimeout(ft);ft=setTimeout(fit,150)});document.fonts?.ready.then(fit);
function draw(){
 head();
 const all=inQ(S.q),f=nk(S.find).split(/\s+/).filter(Boolean);
 const M=all.filter(w=>(!S.sel.size||S.sel.has(w.s)||w.o.some(o=>S.sel.has(o[0])))&&f.every(x=>w.k.includes(x)));
 const L=[...M];
 // 値のないもの（話数が「完結」、はてブ未集計）は、どちら向きでも最後に置く
 const V={n:w=>w.n,h:w=>w.h,v:w=>w.m&&w.m[5]||null,k:w=>w.m&&w.m[0],r:w=>w.m&&w.m[1],b:w=>w.b,l:w=>w.l,e:w=>{const m=/^(\d+)(?:[-.](\d+))?.*?(\+)?$/.exec(w.e);return m?+m[1]+(m[2]?+m[2]/100:0)+(m[3]?.5:0):null}}[S.sort],dir=S.asc?1:-1;
 L.sort((a,b)=>{const x=V(a),y=V(b);return x==null||y==null?(x==null)-(y==null)||b.n-a.n:x<y?-dir:x>y?dir:b.n-a.n});
 $('count').textContent=(L.length<all.length?L.length.toLocaleString()+' / ':'')+all.length.toLocaleString()+'作品';
 cols();document.querySelectorAll('.hs').forEach(x=>{const on=x.dataset.k===S.sort;x.classList.toggle('on',on);x.classList.toggle('asc',on&&S.asc);x.title=(on&&!S.asc?ASC:SORT)[x.dataset.k]+'にする'});$('list').replaceChildren(...L.slice(0,S.max).map(row));$('more').hidden=L.length<=S.max;fit();
 const u=new URLSearchParams({q:S.q});if(S.sort!=='n')u.set('sort',S.sort);if(S.asc)u.set('asc','1');if(S.sel.size)u.set('site',[...S.sel].join('|'));history.replaceState(null,'','#'+u)}
document.querySelectorAll('.hs').forEach(x=>x.onclick=()=>go({sort:x.dataset.k,asc:x.dataset.k===S.sort&&!S.asc}));
$('q').oninput=e=>go({find:e.target.value});
$('sitebtn').onclick=()=>{const o=$('sitepanel').hidden;$('sitepanel').hidden=!o;$('sitebtn').setAttribute('aria-expanded',o)};
$('more').onclick=()=>{S.max+=STEP;draw()};
draw();
})().catch(()=>{document.getElementById('count').textContent='一覧を読み込めませんでした。時間をおいて開き直してください。'});
