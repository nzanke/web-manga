"""単行本の評価。マンガ注目度ランキング（nzanke/manga-ranking）のデータと題名・作者で突き合わせ、data/books.json に保存する
1作品につき、評価の数（Amazonのレビュー数＋読書メーターの登録数）がいちばん多い巻を使う"""
import collections
from collect import *

RAW = 'https://raw.githubusercontent.com/nzanke/manga-ranking/main/docs/data/{}.json'


def norm(t):
    t = unicodedata.normalize('NFKC', t).lower()
    t = re.sub(r'[(\[【〈](?:コミック|漫画|単行本|コミカライズ|連載|単話|分冊|タテ読み|お試し)[^)\]】〉]*[)\]】〉]|@comic|the comic|\(\d+\)$|第?\d+巻$', '', t)
    return re.sub(r'[\W_]+', '', t)


def bare(s):
    return re.sub(r'\W', '', unicodedata.normalize('NFKC', s or ''))


def names(a):
    a = re.sub(r'\([^)]*\)|(?:漫画|原作|作画|著者|キャラクター原案|原案|構成|ネーム|脚本|脚色)[:/]?', ' ', unicodedata.normalize('NFKC', a or ''))
    return {bare(x) for x in re.split(r'[/,、・:;]|\s(?=\S{3,})', a) if len(bare(x)) >= 2 and 'ほか' not in x}


def same(a, b):
    return any(x in bare(b) for x in names(a)) or any(x in bare(a) for x in names(b))


def subtitle(long, short):
    """長いほうの題名が「短い題名＋副題」か。区切りの記号があれば True、空白だけなら '空白'"""
    n, i = len(norm(short)), 0
    for i in range(1, len(long) + 1):
        if len(norm(long[:i])) >= n:
            break
    rest = long[i:]
    if re.match(r'\s*[~～〜\-–―─—『「【〈《<(（!！?？:：…]', rest) or re.search(r'[!！?？]$', long[:i]):
        return True
    return '空白' if re.match(r'\s', rest) else False


def vol(b):
    s = b.get('vs') or ''
    m = re.search(r'\d+', s)
    return int(m[0]) if m else {'上': 1, '中': 2, '下': 2}.get(s[:1], 0)


def main():
    now, books = dt.datetime.now(JST), []
    y, m = 2026, 1
    while (y, m) <= (now.year, now.month):
        h = get(RAW.format(f'{y}-{m:02}'), 0.3)
        books += json.loads(h)['books'] if h else []
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    if not books:
        return print('単行本のデータが取れませんでした')
    ix, pre = collections.defaultdict(list), collections.defaultdict(set)
    for b in books:
        ix[norm(b['t'])].append(b)
    for k in ix:
        pre[k[:6]].add(k)
    out, how = {}, collections.Counter()
    for no, w in load('works.json', {}).items():
        k, hit, h = norm(w['title']), None, ''
        if ix.get(k):
            c = [b for b in ix[k] if same(w.get('author'), b['a'])]
            hit, h = (c, '題名と作者') if c else (ix[k], '題名だけ') if len(k) >= 10 else (None, '')
        if not hit and len(k) >= 8:
            for q in pre.get(k[:6], ()):
                if len(q) >= 8 and q != k and (k.startswith(q) or q.startswith(k)):
                    c = [b for b in ix[q] if same(w.get('author'), b['a'])]
                    if not c:
                        continue
                    a, z = (w['title'], c[0]['t']) if len(k) > len(q) else (c[0]['t'], w['title'])
                    s = subtitle(a, z)
                    if s is True or s and max(map(vol, c)) <= 3:      # 空白だけの区切りは、本編と外伝の取り違えが起きるので新しい作品に限る
                        hit, h = c, '副題違い'
                        break
        if hit:
            b = max(hit, key=lambda b: ((b.get('ac') or 0) + (b.get('br') or 0), vol(b)))
            rel = [vol(x) for x in hit if (x.get('d') or '') <= now.date().isoformat()]      # 発売済みの巻だけ
            out[no] = {'n': max(max(rel), 1) if rel else 0, 't': b['t'], 'v': b.get('vs') or '', 'ac': b.get('ac') or 0, 'ar': b.get('ar'), 'br': b.get('br') or 0, 'asin': b.get('asin') or '', 'bid': b.get('bid') or ''}
            how[h] += 1
    save('books.json', out)
    print('本', len(books), '一致', len(out), dict(how))


if __name__ == '__main__':
    main()
