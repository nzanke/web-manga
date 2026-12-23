"""毎日の取得。
1) 新作一覧 … 登録日  2) サイト別の人気順 … ☆(マイリスト人数)  3) 作品ページ … 作者・タグ・更新の履歴
4) 話数が一覧に無い作品だけ、掲載サイトの最新話のページを1回見る
使い方: collect.py [stars|details|all] [--limit N]
"""
import json, os, sys
from antenna import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
MIN_STAR = 3
# 単行本の紹介・ニュース・雑誌まとめ・ユーザー投稿など、連載作品の一覧にならないところ
SKIP = {'ddnavi', 'mynavi-news', 'konomanga', 'bookwalker', 'pixiv-comic-magazine', 'getnavi', 'hjweb', 'dengeki-hobby',
        'newscrunch', 'webmanga', 'manga100', 'etc', 'jump-rookie', 'neetsha', 'mangabox2', 'line-manga2', 'manga-no',
        'daysneo', 'waros', 'youngwaros', 'medibang', 'manga-meets', 'gamespark', 'voce', 'p-town', 'pachiseven', 'kidsna',
        'nekonavi', 'm-nerds', 'web-tan-manga', 'joshi-spa'}
GENRES = {'total', 'book', 'laid-back', 'serious', 'comicalize', '4koma', 'essay', 'love', 'girl', 'expart', 'magazine',
          'user', 'info', 'closed', 'mylist', 'ranking', 'new-comment', 'login', 'site', 'tag', 'hot', 'recommend', 'random', 'qa', 'rising'}


def load(n, default):
    p = os.path.join(D, n)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def save(n, v):
    os.makedirs(D, exist_ok=True)
    p = os.path.join(D, n)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(v, f, ensure_ascii=False, indent=0, separators=(',', ':'), sort_keys=True)
    os.replace(p + '.tmp', p)


def sites():
    h = get(BASE + '/site')
    h = h[h.find('id="page"'):] if 'id="page"' in h else h
    ids = re.findall(r'href="' + BASE + r'/([a-z0-9\-]+)"', h)
    if 'closed' in ids:
        ids = ids[:ids.index('closed')]
    return [s for s in dict.fromkeys(ids) if s not in SKIP | GENRES]


def key(t):
    t = unicodedata.normalize('NFKC', t).lower()
    t = re.sub(r'[(（【\[](?:コミック|漫画|単話|分冊|連載)版?[)）】\]]|@comic|the comic$', '', t)
    return re.sub(r'[\W_]+', '', t)[:24]


def stars(limit=None):
    now = dt.datetime.now(JST)
    conf, reg, first = load('config.json', {}), load('registered.json', {}), load('first_seen.json', {})
    # 新作一覧：登録日（前回までに見た番号に当たるまで）
    known = max(map(int, reg), default=0)
    for p in range(1, 101):
        es = entries(get(f'{BASE}/?type=new-comic&p={p}'))
        for e in es:
            if e['ts']:
                reg.setdefault(str(e['no']), dt.datetime.fromtimestamp(e['ts'], JST).date().isoformat())
        if not es or min(e['no'] for e in es) <= known or (limit and p >= 2):
            break
    save('registered.json', reg)
    got, pages, S = {}, 0, sites()
    for s in S[:limit]:
        for p in range(1, 53):
            h = get(f'{BASE}/search?site={s}&order=popular' + (f'&p={p}' if p > 1 else ''))
            es = entries(h); pages += 1
            for e in es:
                if (e['star'] or 0) >= MIN_STAR:
                    got[e['no']] = e
            if not es or (es[-1]['star'] or 0) < MIN_STAR or f'p={p + 1}"' not in h:
                break
        print(s, p, len(got), flush=True)
    # 題名ごとの最初の番号（別サイトへの再掲載を「新作」に数えないため）
    for e in got.values():
        k = key(e['title'])
        first[k] = min(first.get(k, 10**9), e['no'])
    save('first_seen.json', first)
    works, floor = load('works.json', {}), conf.get('floor', 0)
    for n, e in got.items():
        if n < floor:
            continue
        w = works.setdefault(str(n), {})
        w.update({k: e[k] for k in ('url', 'site', 'site_name', 'detail', 'star')})
        w.setdefault('title', e['title'])
        w['seen'] = now.date().isoformat()
    save('works.json', works)
    save(f'stars/{now:%Y-%m-%d}.json', {n: w['star'] for n, w in works.items() if w.get('seen') == now.date().isoformat()})
    print('ページ', pages, '作品', len(got), '対象', len(works), flush=True)


def updated_since(since):
    """公式の更新一覧をさかのぼり、前回以降に更新された作品番号を集める"""
    out = set()
    for p in range(1, 41):
        es = entries(get(f'{BASE}/?type=official' + (f'&p={p}' if p > 1 else '')))
        out |= {e['no'] for e in es if (e['ts'] or 0) >= since}
        if not es or min(e['ts'] or 0 for e in es) < since:
            break
    return out


def ep_num(l):
    m = re.search(r'\d+(?:[-.]\d+)?', l)
    if m:
        a = re.split('[-.]', m[0])
        return (int(a[0]), int(a[1]) if len(a) > 1 else 0)
    m = re.search('第([一二三四五六七八九十百]+)', l)
    if m:
        from build import kan
        return (kan(m[1]), 0)
    return (0, 0)


def ep_from_updates(ups):
    """更新の履歴から最新話を読む。過去の話の再公開に惑わされないよう、いちばん大きい話数を採る"""
    L = []
    for i, v in enumerate(ups):
        l = ep_label(v['t'])
        if not l and re.fullmatch(r'\d{1,3}(?:\.\d|-[①-⑳\d])?', v['t']):     # 「11-①」のような表記
            l = '第' + unicodedata.normalize('NFKC', v['t']) + '話'
        if l and not l.endswith('巻'):       # 単行本の発売告知は話数ではない
            L.append((ep_num(l), -i, l, v))
    if not L:
        return '', '', None
    if L[0][1] == 0 and L[0][2].startswith(('最終', 'エピローグ')):
        return L[0][2], 'a', L[0][3]
    n, _, l, v = max(L, key=lambda x: x[:2])
    if len(ups) >= 6 and len(L) <= 3 and n[0] <= 3:      # ほとんどが「更新」だけで、古い話の番号しか無い
        return '', 'skip', None
    return l, 'a', v


def details(limit=None):
    now = dt.datetime.now(JST)
    works, st = load('works.json', {}), load('state.json', {})
    from hatena import add
    urls = load('urls.json', {})
    redo = set(load('redo.json', []))             # 読み方を直したときに、もう一度読む作品
    fresh = updated_since(st['details'] - 7200) if st.get('details') and not limit else set()
    first, floor = load('first_seen.json', {}), load('config.json', {}).get('floor', 0)
    todo = [n for n, w in works.items() if ('ups' not in w or int(n) in fresh or n in redo)
            and first.get(key(w['title']), floor) >= floor]      # 以前に別サイトで始まっていた作品は見ない
    todo.sort(key=lambda n: -works[n]['star'])
    if limit:
        todo = todo[:limit]
    ok = {}
    for i, n in enumerate(todo, 1):
        w = works[n]
        d = detail(w['detail'], now)
        if not d or not d['ups']:
            w['ups'] = w.get('ups', 0)
            continue
        if n in urls:                    # はてなブックマークを数えるため、新しい話のURLを足す（初めての作品は hatena.py urls が集める）
            add(urls, n, w, d['ups'])
        dates = [u['d'] for u in d['ups'] if u['d']]
        u = d['ups'][0]
        w.update(title=d['title'] or w['title'], author=d['author'], tags=d['tags'], ups=len(d['ups']),
                 start=min(dates + [w['start']] if w.get('start') else dates), last=max(dates))
        l, src, v = ep_from_updates(d['ups'])
        if v:
            u = v
        if not l and src != 'skip':
            c = ok.setdefault(w['site'], [0, 0])
            if c[0] or c[1] < 4:          # 4回続けて読めないサイトは、その日はもう見に行かない
                l = ep_from_site(u['u'], w['title'])[0] if u['u'].startswith('http') and 'nicovideo' not in w['url'] else ep_from_work(w['url'])
                src = 's'
                c[0 if l else 1] += 1
                if l.startswith(('読切', '読み切り')) and len(d['ups']) >= 4:      # 何度も更新されているなら読切ではない
                    l = ''
        w.update(ep=l, ep_src=src if l else '', ep_url=u['u'] if u['u'].startswith('http') else w['url'])
        if i % 50 == 0:
            save('works.json', works); print(i, '/', len(todo), flush=True)
    save('works.json', works)
    if not limit or 'details' not in st:      # 次回は、ここより後に更新された作品を見直す
        st['details'] = int(now.timestamp()); save('state.json', st)
    save('urls.json', urls)
    if redo and not limit:
        save('redo.json', [])
    print('作品ページ', len(todo), '話数が読めた/読めない', ok, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    lim = int(a[a.index('--limit') + 1]) if '--limit' in a else None
    if a[0] in ('stars', 'all'):
        stars(lim)
    if a[0] in ('details', 'all'):
        details(lim)
