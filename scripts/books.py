"""単行本の評価。マンガ注目度ランキング（nzanke/manga-ranking）のデータと題名・作者で突き合わせ、data/books.json に保存する
Amazonのレビュー数と読書メーターの登録数は第1巻のものだけを使い、第1巻がデータに無い作品は空欄にする"""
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


# 題名の末尾にある副題・続編の番号
TAIL = re.compile(r'(?:\s*(?:第?[2-9二三四五]\s*(?:期|部|章)?|season\s*\d+|シーズン\s*\d+|続編|新章|II|III|\s*[~～〜\-－].{0,30}[~～〜\-－]))$', re.I)


def by_base(w, ix):
    """副題や番号を外した題名がぴったり同じ本。短い題名は取り違えやすいので、作者の一致か十分な長さを求める"""
    t = re.sub(r'[（(][^）)]*[)）]$', '', w['title']).strip()
    u = TAIL.sub('', t).strip()
    c = ix.get(norm(u)) if u != t else None
    if not c or re.search('外伝|スピンオフ|番外', t):
        return None
    m = [b for b in c if same(w.get('author'), b['a'])]
    n = re.search(r'(\d+)$', unicodedata.normalize('NFKC', t))
    if m and n:                                  # 「夜逃げ屋日記6」のように番号が巻数と同じもの
        return [b for b in m if vol(b) == int(n[1])] or None
    if max(map(vol, c)) > 3:                     # 巻数の多い本編と、副題つきの別作品の取り違えを防ぐ
        return None
    return m or (c if len(norm(u)) >= 10 else None)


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
        if not hit:
            hit, h = by_base(w, ix), '副題・番号を外して一致'
        if hit:
            one = [x for x in hit if vol(x) == 1] or [x for x in hit if not (x.get('vs') or '').strip()]      # 巻の番号が無い本は全1巻とみなす
            b = max(one, key=lambda b: (b.get('ac') or 0) + (b.get('br') or 0), default=None)      # 第1巻が複数あれば（特装版など）数の多い方
            rel = [vol(x) for x in hit if (x.get('d') or '') <= now.date().isoformat()]      # 発売済みの巻だけ
            out[no] = {'n': max(max(rel), 1) if rel else 0, 't': hit[0]['t'], 'v': '', 'ac': None, 'ar': None, 'br': None, 'asin': '', 'bid': ''}
            if b:
                out[no].update(t=b['t'], v=b.get('vs') or '', ac=b.get('ac') or 0, ar=b.get('ar'), br=b.get('br') or 0, asin=b.get('asin') or '', bid=b.get('bid') or '')
            how[h] += 1
    # 元のデータに無い本（ISBNの無い個人出版など）は books_manual.json に手で書く：{"題名": {"n": 巻数, "asin": …}}
    man = load('books_manual.json', {})
    for no, w in load('works.json', {}).items():
        if w['title'] in man:
            out[no] = {'t': '', 'v': '', 'ac': None, 'ar': None, 'br': None, 'asin': '', 'bid': '', **man[w['title']]}
    save('books.json', out)
    print('本', len(books), '一致', len(out), dict(how))


if __name__ == '__main__':
    main()
