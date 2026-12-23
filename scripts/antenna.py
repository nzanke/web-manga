"""Web漫画アンテナ(webcomics.jp)のページを読む共通部分"""
import datetime as dt, html, re, time, unicodedata, urllib.error, urllib.request

BASE = 'https://webcomics.jp'
JST = dt.timezone(dt.timedelta(hours=9))
UA = 'Mozilla/5.0 (compatible; web-manga-list; +https://github.com/nzanke/web-manga)'
WAIT = 1.5
_last = {}


def get(url, wait=WAIT, tries=2):
    """同じサイトへは wait 秒以上あけて取りに行く。404・410 は None"""
    host = url.split('/')[2]
    for i in range(tries):
        gap = _last.get(host, 0) + wait - time.time()
        if gap > 0:
            time.sleep(gap)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ja'})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode('utf-8', 'ignore')
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return None
            err = e
        except Exception as e:
            err = e
        finally:
            _last[host] = time.time()
        time.sleep(3 * (i + 1))
    raise err


def text(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def day(s, now):
    """「3時間前」「12月16日」「2025年3月1日」を日付にする"""
    s = s.strip()
    if m := re.match(r'(\d+)(分|時間|秒)前', s):
        sec = {'秒': 1, '分': 60, '時間': 3600}[m[2]] * int(m[1])
        return (now - dt.timedelta(seconds=sec)).date().isoformat()
    if m := re.match(r'(?:(\d{4})年)?(\d+)月(\d+)日', s):
        y = int(m[1]) if m[1] else now.year
        d = dt.date(y, int(m[2]), int(m[3]))
        if not m[1] and d > now.date():
            d = d.replace(year=y - 1)
        return d.isoformat()
    return None


def entries(h):
    """一覧ページの作品カードを読む"""
    out = []
    body = (h or '').split('<div class="entry"')[1:]
    for e in body:
        e = e.split('class="entry-footer"')[0] + e.split('class="entry-footer"')[-1][:6000]
        no = re.search(r'data-comic-no="(\d+)"', e)
        t = re.search(r'entry-title[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', e, re.S)
        s = re.search(r'entry-site[^>]*>\s*<a href="' + BASE + r'/([^"]+)"[^>]*>(.*?)</a>', e, re.S)
        d = re.search(r'entry-detail">\s*<a href="' + BASE + r'/([^"]+)"', e)
        if not (no and t and s and d):
            continue
        ts = re.search(r'data-ts="(\d+)"', e)
        dd = re.search(r'entry-date[^>]*>(.*?)</div>', e, re.S)
        dd = text(dd[1]) if dd else ''
        star = re.search(r'☆(\d+)', dd) or re.search(r'#\d+ (\d+)', dd)
        out.append({'no': int(no[1]), 'title': text(t[2]), 'url': html.unescape(t[1]), 'site': s[1],
                    'site_name': clean(text(s[2])), 'detail': d[1],
                    'ts': int(ts[1]) if ts else None, 'star': int(star[1]) if star else None})
    return out


def clean(s):
    return ''.join(c for c in s if unicodedata.category(c) != 'Cf').strip()


def detail(path, now):
    """作品ページ：正式な題名・作者・タグ・更新の履歴（新しい順）"""
    h = get(f'{BASE}/{path}')
    if h is None:
        return None
    t = re.search(r'comic-title">\s*<h2>(.*?)</h2>', h, re.S)
    a = re.search(r'comic-author">(.*?)</div>', h, re.S)
    tags = [text(x) for x in re.findall(r'comic-tag-name">(.*?)</span>', h, re.S)]
    ups = []
    for d, x in re.findall(r'comic-update-date">(.*?)</div>\s*<div class="comic-update-text">(.*?)</div>', h, re.S):
        u = re.search(r'href="([^"]+)"', x)
        ups.append({'d': day(text(d), now), 't': text(x), 'u': html.unescape(u[1]) if u else ''})
    return {'title': clean(text(t[1])) if t else '', 'author': re.sub(r'^作者[:：]\s*', '', text(a[1])) if a else '',
            'tags': tags, 'ups': ups}


NUM = r'[0-9０-９]+(?:[.．\-－][0-9０-９]+)?'
EP = re.compile(r'(?:第\s*' + NUM + r'\s*(?:話|回|章|夜|幕|杯|怪|本|歩|局|戦|羽|匹|膳|限|節|品|服|球|輪|談|日|廻|筆|皿|湯|曲|頁|噺|席|罪|件|譚|撃|射|斬|着|滴|食|巻)'
                r'|' + NUM + r'\s*(?:話|本目|杯目|日目|限目|匹目|皿目|時間目|人目|回目)'
                r'|(?:#|＃|♯|[Nn][Oo][.．]?|[Ee][Pp](?:isode|ISODE)?[.．]?|EPISODE|[Cc]hapter|CHAPTER|[Vv]ol[.．]?|[Ll]og|LOG|[Ss]cene|[Ll]esson|Case[.．]?|CASE[.．]?|[Ss]tage|[Pp]age[.．]?)\s*' + NUM + r')'
                r'|第[一二三四五六七八九十百]+(?:話|回|章|夜|幕)|(?:プロローグ|最終話|最終回|エピローグ|読切|読み切り)')


def ep_label(s):
    m = EP.search(s or '')
    return unicodedata.normalize('NFKC', re.sub(r'\s+', '', m[0])) if m else ''


def ep_from_site(url, title):
    """掲載サイトの話のページの題名から話数を読む"""
    try:
        h = get(url, wait=1.5, tries=1)
    except Exception:
        return '', '取得失敗'
    if not h:
        return '', '404'
    c = [m for p in (r'<h1[^>]*class="[^"]*episode[^"]*"[^>]*>(.*?)</h1>', r'property="og:title"[^>]*content="([^"]*)"',
                     r'content="([^"]*)"[^>]*property="og:title"', r'<title[^>]*>(.*?)</title>') for m in re.findall(p, h, re.S)]
    c = [text(x).replace(title, ' ') for x in c]
    for x in c:
        if ep_label(x):
            return ep_label(x), x[:80]
    return '', ' / '.join(c)[:120]


def ep_from_work(url):
    """話ごとのリンクが無いサイト：作品ページの本文から最新話を読む"""
    try:
        h = get(url, wait=1.5, tries=1)
    except Exception:
        return ''
    t = text(re.sub(r'(?s)<(script|style|head)[ >].*?</\1>', ' ', h or ''))
    t = re.sub(r'第\s*[0-9０-９]+\s*話(?:を|から)読む', ' ', t)      # 「第1話を読む」ボタンは最新話ではない
    pat = r'第\s*[0-9０-９]+(?:[.．\-－][0-9０-９]+)?\s*話|Episode\s*[0-9]+'
    if 'manga.nicovideo.jp' in url or 'manga-park.com' in url:                    # 古い順に並ぶので、いちばん大きい話数
        n = [int(unicodedata.normalize('NFKC', re.search(r'[0-9０-９]+', x)[0])) for x in re.findall(pat, t)]
        return f'第{max(n)}話' if n and max(n) > 1 else ''
    t = t.split('公開終了した話は')[0]                  # ガンガンONLINE：この後ろに残るのは第1話だけ
    m = re.search(pat, t)                              # ほかは新しい順なので、最初に出てくる話数
    return ep_label(m[0]) if m else ''
