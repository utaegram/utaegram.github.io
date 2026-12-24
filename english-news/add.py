#!/usr/bin/env python3
"""새 기사를 검사해 feed.json 에 더한다.  사용법: python3 -I english-news/add.py 새기사.json
새기사.json: {"date": "2026-12-25", "articles": [{"section", "title", "deck", "body": [[["영어 문장", "해석"], ...], ...],
  "summary": [한국어 3줄], "expressions": [{"en", "find", "ko", "ex", "exko"}], "source": {"name", "url"}}]}
잘못된 곳이 있으면 이유를 적고, feed.json 은 바꾸지 않는다."""
import json, os, re, sys

KEEP_DAYS = 30
FEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'feed.json')
bad = []

def text(v, where, most, hangul=None):
    if not isinstance(v, str) or not v.strip(): bad.append(where + ': 비어 있음'); return ''
    v = re.sub(r'\s+', ' ', v).strip()
    if len(v) > most: bad.append(f'{where}: {len(v)}자, {most}자까지')
    if hangul is not None and bool(re.search('[가-힣]', v)) != hangul: bad.append(where + (': 한국어가 아님' if hangul else ': 한글이 섞임'))
    return v

def items(v, where, low, high):
    if not isinstance(v, list) or not low <= len(v) <= high: bad.append(f'{where}: {low}~{high}개여야 함'); return []
    return v

def main():
    new = json.load(open(sys.argv[1], encoding='utf-8')); date = new.get('date', '')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', date): sys.exit('date 형식이 잘못됨')
    out = []
    for n, a in enumerate(items(new.get('articles'), 'articles', 1, 3), 1):
        w = f'기사 {n}'; body = []
        for i, p in enumerate(items(a.get('body'), w + ' body', 3, 6), 1):
            s = []
            for j, x in enumerate(items(p, f'{w} 문단 {i}', 1, 5), 1):
                if not isinstance(x, list) or len(x) != 2: bad.append(f'{w} 문단 {i} 문장 {j}: [영어, 해석] 이어야 함'); continue
                s.append([text(x[0], f'{w} 문단 {i} 문장 {j} 영어', 320, False), text(x[1], f'{w} 문단 {i} 문장 {j} 해석', 320, True)])
            body.append({'en': ' '.join(x[0] for x in s), 'ko': ' '.join(x[1] for x in s), 's': s})
        whole = ' '.join(p['en'] for p in body); ex = []
        for i, e in enumerate(items(a.get('expressions'), w + ' expressions', 4, 6), 1):
            t = f'{w} 표현 {i}'; e = {'en': text(e.get('en'), t + ' en', 60, False), 'find': text(e.get('find') or e.get('en'), t + ' find', 80, False), 'ko': text(e.get('ko'), t + ' ko', 120, True), 'ex': text(e.get('ex'), t + ' ex', 160, False), 'exko': text(e.get('exko'), t + ' exko', 160, True)}
            if e['find'].lower() not in whole.lower(): bad.append(f"{t}: find '{e['find']}' 이 본문에 없음")
            ex.append(e)
        src = a.get('source') or {}
        if not re.fullmatch(r'https://\S{5,400}', str(src.get('url', ''))): bad.append(w + ' source.url: https 주소여야 함')
        out.append({'id': f'{date}-{n}', 'date': date, 'n': n, 'section': text(a.get('section'), w + ' section', 20, False), 'title': text(a.get('title'), w + ' title', 90, False), 'deck': text(a.get('deck'), w + ' deck', 180, False), 'body': body,
                    'summary': [text(s, w + ' summary', 160, True) for s in items(a.get('summary'), w + ' summary', 3, 3)], 'expressions': ex, 'source': {'name': text(src.get('name'), w + ' source.name', 40), 'url': src.get('url')}})
    if bad: sys.exit('고칠 곳:\n- ' + '\n- '.join(bad))
    old = json.load(open(FEED, encoding='utf-8'))['articles'] if os.path.exists(FEED) else []
    all_ = [a for a in old if a['date'] != date] + out
    days = sorted({a['date'] for a in all_}, reverse=True)[:KEEP_DAYS]
    all_ = sorted((a for a in all_ if a['date'] in days), key=lambda a: (a['date'], -a['n']), reverse=True)
    with open(FEED, 'w', encoding='utf-8') as f: json.dump({'v': 1, 'articles': all_}, f, ensure_ascii=False, indent=1)
    print(f'좋음: {date} 기사 {len(out)}개를 넣음. 모두 {len(all_)}개, {len(days)}일치')

main()
