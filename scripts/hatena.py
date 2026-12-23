"""はてなブックマーク数。作品ページと各話ページのURLを集め、1つずつの件数を足す
使い方: hatena.py [urls|count] [--limit N]
  urls  … URLをまだ集めていない作品を読む（ふだんの追加は collect.py details が行う）
  count … 集めた全URLの件数を取り直す
"""
import sys
import urllib.parse as up
from collect import *

API = 'https://bookmark.hatenaapis.com/count/entries?'


def variants(u):
    """カドコミは ?episodeType= の違いで別のページとして数えられる"""
    if 'comic-walker.com' in u and '/episodes/' in u:
        b = u.split('?')[0]
        return [b, b + '?episodeType=latest', b + '?episodeType=first']
    return [u]


def add(urls, no, w, ups):
    """作品ページと更新履歴のURLを足す（15件より前の分も消さずに残す）"""
    L = urls.setdefault(str(no), [])
    for u in [w['url']] + [x['u'] for x in ups]:
        if u.startswith('http'):
            for v in variants(u):
                if v not in L:
                    L.append(v)
    return L


def older(w):
    """履歴が15件で切れている作品：掲載サイトの作品ページから、それより前の話のURLも集める"""
    u = w['url']
    try:
        h = get(u, 1.0, 1) or ''
        m = re.search(r'/(?:rss|atom)/series/(\d+)', h)
        if m:                                   # GigaViewer（ジャンプ+・うぇぶりなど）は全話の一覧がある
            host, out, off = '/'.join(u.split('/')[:3]), [], 0
            while off < 1000:
                r = json.loads(get(f'{host}/api/viewer/pagination_readable_products?type=episode&aggregate_id={m[1]}&sort_order=desc&offset={off}', 1.0, 1) or '[]')
                out += [x['viewer_uri'] for x in r if x.get('viewer_uri')]
                if len(r) < 20:
                    break
                off += len(r)
            return list(dict.fromkeys(out))
        if 'comic-walker.com' in u:
            return [f"{u.split('?')[0]}/episodes/{c}" for c in dict.fromkeys(re.findall(r'KC_\d+_E', h))]
        p = up.urlparse(u)
        return list(dict.fromkeys(x for x in (up.urljoin(u, html.unescape(y)) for y in re.findall(r'href="([^"#]+)"', h))
                                  if x.startswith(f'{p.scheme}://{p.netloc}{p.path.rstrip("/")}/') and re.search('episode|chapter|[0-9a-f]{16}', x)))
    except Exception:
        return []


def collect_urls(limit=None):
    now = dt.datetime.now(JST)
    works, urls = load('works.json', {}), load('urls.json', {})
    first, floor = load('first_seen.json', {}), load('config.json', {}).get('floor', 0)
    todo = sorted((n for n, w in works.items() if n not in urls and w.get('ups') and first.get(key(w['title']), floor) >= floor),
                  key=lambda n: -works[n]['star'])[:limit]
    for i, n in enumerate(todo, 1):
        w = works[n]
        d = detail(w['detail'], now)
        L = add(urls, n, w, d['ups'] if d else [])
        if w['ups'] >= 15:
            for x in older(w):
                L += [v for v in variants(x) if v not in L]
        if i % 100 == 0:
            save('urls.json', urls); print(i, '/', len(todo), flush=True)
    save('urls.json', urls)
    print('URLを集めた作品', len(todo), '全URL', sum(map(len, urls.values())), flush=True)
    return todo


def count(only=None):
    urls = load('urls.json', {})
    al = list(dict.fromkeys(u for n, L in urls.items() if only is None or n in only for u in L))
    got, i, fail = {}, 0, 0
    while i < len(al):
        q = []                                   # 1回50件まで。長いURLは件数を減らす
        while i < len(al) and len(q) < 50 and sum(map(len, q)) < 5500:
            q.append('url=' + up.quote(al[i], safe='')); i += 1
        try:
            got.update(json.loads(get(API + '&'.join(q), 0.5)))
        except Exception as e:
            fail += 1; print('失敗', repr(e)[:80], flush=True)
            if fail > 10:
                break
    old = load('hatena.json', {})
    for n, L in urls.items():
        if (only is None or n in only) and all(u in got for u in L):      # 取れなかったURLがある作品は前回の値のまま
            old[n] = sum(got[u] for u in L)
    save('hatena.json', old)
    print('件数を取ったURL', len(got), '/', len(al), '作品', len(old), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    lim = int(a[a.index('--limit') + 1]) if '--limit' in a else None
    if a[0] == 'urls':
        t = collect_urls(lim)
        if t:
            count(set(t))
    else:
        count()
