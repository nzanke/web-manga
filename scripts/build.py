"""data/ から docs/data.json を作り、index.html の CSS・JS に版を付ける"""
import re, datetime as dt
from collect import D, ROOT, key, load
import json, os

Q = {1: '冬', 2: '春', 3: '夏', 4: '秋'}


def season(d):
    y, m = int(d[:4]), int(d[5:7])
    return f'{y}-{(m - 1) // 3 + 1}'


KAN = {c: i for i, c in enumerate('〇一二三四五六七八九')}


def kan(t):
    """漢数字（百の位まで）を数にする"""
    n = cur = 0
    for c in t:
        if c in '十百':
            n += (cur or 1) * (10 if c == '十' else 100)
            cur = 0
        else:
            cur = KAN[c]
    return n + cur


def number(ep, ups):
    """話数の表記をすべて数字だけにする。「第6-1話」→6-1、「第十五話」→15、読切→1、最終話→完結、不明→更新の回数に「回」を付ける"""
    if m := re.search(r'(\d+)([-.]\d+)?', ep):
        return str(int(m[1])) + (m[2] or '')
    if m := re.search(r'第([一二三四五六七八九十百]+)', ep):
        return str(kan(m[1]))
    if re.match('最終|エピローグ', ep):
        return '完結'
    if re.match('読切|読み切り', ep):
        return '1'
    if ep.startswith('プロローグ'):
        return '0'
    return f'{ups}回' + ('+' if ups >= 15 else '')


def main():
    works, first, reg = load('works.json', {}), load('first_seen.json', {}), load('registered.json', {})
    conf, hb = load('config.json', {}), load('hatena.json', {})
    bk = load('books.json', {})
    n0 = min(map(int, reg))
    pts = sorted(conf['bounds'] + [[n0, reg[str(n0)]]])      # [[番号, 登録日], …]

    def by_no(n):
        d = dt.date.fromisoformat
        for (a, x), (b, y) in zip(pts, pts[1:]):
            if a <= n < b:
                return (d(x) + (d(y) - d(x)) * ((n - a) / (b - a))).isoformat()
        return pts[-1][1] if n >= pts[-1][0] else pts[0][1]

    groups, skipped = {}, 0
    for n, w in works.items():
        if not w.get('last'):
            continue
        n = int(n)
        # 登録日：新作一覧にあればその日。それより古い作品は番号から割り出す（番号は登録順）
        r = reg.get(str(n)) or by_no(n)
        # 更新履歴は15件までしか残らない。全部残っているときだけ、最も古い更新日を使う
        start = min(r, w['start']) if w['ups'] < 15 else r
        k = key(w['title'])
        if first.get(k, n) < conf.get('floor', 0):   # 対象期間より前に別サイトで始まっていた作品
            skipped += 1
            continue
        groups.setdefault(k, []).append((w['star'], n, start, w))
    out = []
    for g in groups.values():
        g.sort(key=lambda x: -x[0])
        star, n, _, w = g[0]
        start = min(x[2] for x in g)
        start = max(start, conf['from'])
        if not w.get('ep'):                    # 話数が読めないサイトなら、同じ作品を載せている別サイトの話数を使う
            near = (dt.date.fromisoformat(w['last']) - dt.timedelta(days=10)).isoformat()     # 更新が止まったサイトの話数は使わない
            alt = max((x[3] for x in g if x[3].get('ep') and x[3]['last'] >= near), key=lambda x: x['last'], default=None)
            if alt:
                w = {**w, 'ep': alt['ep'], 'ep_url': alt['ep_url'], 'last': alt['last']}
        k = next((bk[str(x[1])] for x in g if str(x[1]) in bk), None)      # 単行本：[評価の数, ★, Amazon件数, 読書メーター登録数, 巻, ASIN]
        h = [hb[str(x[1])] for x in g if str(x[1]) in hb]      # 同じ作品を載せている全サイトの合計。未集計は None
        ep = number(w.get('ep', ''), w.get('ups', 0))
        out.append({'t': w['title'], 'a': w.get('author', ''), 's': w['site_name'], 'q': season(start), 'b': start, 'l': w['last'],
                    'e': ep, 'n': star, 'h': sum(h) if h else None, 'm': k and [k['ac'] + k['br'], k['ar'] if k['ac'] >= 10 else None, k['ac'], k['br'], k['v'], k['asin']], 'u': w['url'], 'v': w.get('ep_url') or w['url'], 'g': w.get('tags', [])[:6],
                    'o': [[x[3]['site_name'], x[3]['url']] for x in g[1:]]})
    out.sort(key=lambda x: (-x['n'], x['b']))
    qs = sorted({x['q'] for x in out}, reverse=True)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9)))
    json.dump({'at': now.strftime('%Y-%m-%d %H:%M'), 'seasons': [[q, f'{q[2:4]}年{Q[int(q[-1])]}'] for q in qs], 'works': out},
              open(os.path.join(ROOT, 'docs/data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    p = os.path.join(ROOT, 'docs/index.html')
    h = open(p, encoding='utf-8').read()
    v = now.strftime('%Y%m%d%H%M')
    open(p, 'w', encoding='utf-8').write(re.sub(r'(app\.js|style\.css)(\?v=\d+)?', rf'\1?v={v}', h))
    print('掲載', len(out), '再掲載で除外', skipped, {q: sum(x['q'] == q for x in out) for q in qs})


if __name__ == '__main__':
    main()
