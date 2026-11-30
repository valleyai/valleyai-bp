#!/usr/bin/env python3
"""우리궁합 클라우드 예약 게시기 (GitHub Actions에서 20분마다 실행).
schedule.json(맥북이 씀) 의 항목 중 시각이 된 것을 채널별로 1회차에 1개씩 올리고 결과를 status.json(여기서만 씀)에 기록한다.
- 인스타: 공식 API, KST 하루 4개·직전 게시 후 120분 이상 (계정의 실제 게시 목록으로 검사 → 맥북에서 올린 것도 포함)
- 스레드: 공식 API, 직전 글 후 40분 이상
- 게시 API가 오류를 내면 절대 재시도하지 않는다(실제로 올라간 경우가 있었음). 'error'로 남기고 사람 확인.
- 게시 전에 최근 게시물에 같은 첫 줄이 있으면 다시 올리지 않고 그 링크를 기록(중간 끊김 대비 중복 방지).
- 예정 시각에서 maxLateH(기본 6시간) 넘게 지나면 'missed'로 남기고 건너뛴다.
"""
import os, json, time, datetime, urllib.request, urllib.parse
KST = datetime.timezone(datetime.timedelta(hours=9))
HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = 'https://valleyai.github.io/valleyai-bp/ug/q'
IGT, IGU, THT = os.environ.get('IG_TOKEN', ''), os.environ.get('IG_USER_ID', ''), os.environ.get('THREADS_TOKEN', '')
IGB, THB = 'https://graph.facebook.com/v23.0', 'https://graph.threads.net/v1.0'
IG_DAILY, IG_GAP, TH_GAP = 4, 120, 40
DRY = os.environ.get('DRY') == '1'
FORCE = os.environ.get('FORCE_ID', '')  # 시험용: 이 항목을 지금 예정인 것처럼 취급(DRY와 함께만)
now = datetime.datetime.now(KST)
log = []
def say(*a): s = ' '.join(str(x) for x in a); print(s); log.append(s)

def call(base, tok, method, path, **p):
    p['access_token'] = tok; q = urllib.parse.urlencode(p)
    url = f'{base}/{path}' if method == 'POST' else f'{base}/{path}?{q}'
    r = urllib.request.Request(url, data=q.encode() if method == 'POST' else None, method=method)
    try: return json.load(urllib.request.urlopen(r, timeout=120))
    except urllib.error.HTTPError as e:
        try: return {'error': json.load(e)}
        except Exception: return {'error': str(e)}
ig = lambda m, p, **k: call(IGB, IGT, m, p, **k)
th = lambda m, p, **k: call(THB, THT, m, p, **k)
def ts(s): return datetime.datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=datetime.timezone.utc).astimezone(KST)
def at_of(it): return datetime.datetime.strptime(it['at'], '%Y-%m-%dT%H:%M').replace(tzinfo=KST)
def first_line(s): return next((l.strip() for l in (s or '').splitlines() if l.strip()), '')[:40]
def url_ok(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=30).status == 200
    except Exception: return False
def media_urls(it): return [f"{PAGES}/{it['id']}/{f}" for f in it['media']]
def read(it, f): return open(os.path.join(HERE, it['id'], f), encoding='utf-8').read().strip()
def th_text(cap):
    keep = [l for l in cap.splitlines() if not l.strip().startswith('#')]
    return '\n'.join(keep).strip()[:500]

# ---------- 인스타 ----------
def ig_recent():
    d = ig('GET', f'{IGU}/media', fields='id,timestamp,permalink,caption', limit=10).get('data', [])
    return [(ts(m['timestamp']), m) for m in d]
def ig_wait(cid, tries=60):
    s = {}
    for _ in range(tries):
        s = ig('GET', cid, fields='status_code')
        if s.get('status_code') in ('FINISHED', 'ERROR', 'EXPIRED'): break
        time.sleep(6)
    return s
def ig_publish(cid):
    r = ig('POST', f'{IGU}/media_publish', creation_id=cid)
    if 'id' not in r:
        time.sleep(20); st = ig('GET', cid, fields='status_code')
        if st.get('status_code') == 'PUBLISHED':
            rec = ig_recent(); return {'ok': True, 'url': rec[0][1]['permalink'] if rec else '', 'note': 'publish API error but PUBLISHED'}
        return {'ok': False, 'error': str(r.get('error'))[:300], 'container': st.get('status_code')}
    p = ig('GET', r['id'], fields='permalink'); return {'ok': True, 'url': p.get('permalink', ''), 'id': r['id']}
def ig_post(it):
    cap = read(it, it['caption'])
    if it['kind'] == 'reel':
        c = ig('POST', f'{IGU}/media', media_type='REELS', video_url=media_urls(it)[0], caption=cap, share_to_feed='true',
               **({'cover_url': f"{PAGES}/{it['id']}/{it['cover']}"} if it.get('cover') else {}))
        if 'id' not in c: return {'ok': False, 'error': 'container: ' + str(c)[:300]}
        s = ig_wait(c['id'])
        if s.get('status_code') != 'FINISHED': return {'ok': False, 'error': f'processing {s}'}
        return {'ok': True, 'dry': c['id']} if DRY else ig_publish(c['id'])
    if it['kind'] == 'carousel':
        kids = []
        for u in media_urls(it)[:10]:
            k = ig('POST', f'{IGU}/media', image_url=u, is_carousel_item='true')
            if 'id' not in k: return {'ok': False, 'error': 'child: ' + str(k)[:300]}
            kids.append(k['id'])
        c = ig('POST', f'{IGU}/media', media_type='CAROUSEL', children=','.join(kids), caption=cap)
        if 'id' not in c: return {'ok': False, 'error': 'carousel: ' + str(c)[:300]}
        s = ig_wait(c['id'])
        if s.get('status_code') != 'FINISHED': return {'ok': False, 'error': f'processing {s}'}
        return {'ok': True, 'dry': c['id']} if DRY else ig_publish(c['id'])
    return {'ok': False, 'error': 'kind not for instagram'}

# ---------- 스레드 ----------
def th_recent():
    d = th('GET', 'me/threads', fields='id,timestamp,permalink,text', limit=12).get('data', [])
    return [(ts(m['timestamp']), m) for m in d]
def th_wait(cid, tries=60):
    s = {}
    for _ in range(tries):
        s = th('GET', cid, fields='status,error_message')
        if s.get('status') in ('FINISHED', 'ERROR', 'EXPIRED'): break
        time.sleep(5)
    return s
def th_publish(cid):
    r = th('POST', 'me/threads_publish', creation_id=cid)
    if 'id' not in r: return {'ok': False, 'error': str(r.get('error'))[:300]}
    p = th('GET', r['id'], fields='permalink'); return {'ok': True, 'url': p.get('permalink', ''), 'id': r['id']}
def th_post(it):
    t = it.get('threads', {})
    text = t.get('text') or th_text(read(it, it['caption']))
    topic = t.get('topic', '사주')
    if it['kind'] == 'reel':
        c = th('POST', 'me/threads', media_type='VIDEO', video_url=media_urls(it)[0], text=text, topic_tag=topic)
    elif it['kind'] in ('carousel', 'images'):
        kids = []
        for u in media_urls(it)[:20]:
            k = th('POST', 'me/threads', media_type='IMAGE', image_url=u, is_carousel_item='true')
            if 'id' not in k: return {'ok': False, 'error': 'child: ' + str(k)[:300]}
            kids.append(k['id'])
        time.sleep(8); c = th('POST', 'me/threads', media_type='CAROUSEL', children=','.join(kids), text=text, topic_tag=topic)
    else:
        c = th('POST', 'me/threads', media_type='TEXT', text=text, topic_tag=topic)
    if 'id' not in c: return {'ok': False, 'error': 'container: ' + str(c)[:300]}
    s = th_wait(c['id'])
    if s.get('status') != 'FINISHED': return {'ok': False, 'error': f'processing {s}'}
    if DRY: return {'ok': True, 'dry': c['id']}
    r = th_publish(c['id'])
    if r.get('ok') and t.get('reply'):
        time.sleep(5); rc = th('POST', 'me/threads', media_type='TEXT', text=t['reply'][:500], reply_to_id=r['id'])
        if 'id' in rc:
            time.sleep(3); rr = th('POST', 'me/threads_publish', creation_id=rc['id']); r['reply'] = rr.get('id') or str(rr)[:200]
    return r

# ---------- 실행 ----------
sched = json.load(open(os.path.join(HERE, 'schedule.json'), encoding='utf-8'))
sp = os.path.join(HERE, 'status.json')
status = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
CH = {'instagram': (ig_recent, ig_post, bool(IGT and IGU)), 'threads': (th_recent, th_post, bool(THT))}
for ch, (recent_f, post_f, ready) in CH.items():
    if not ready: say(ch, '토큰 없음 → 건너뜀'); continue
    todo = []
    for it in sched['items']:
        if ch not in it.get('channels', []) or status.get(it['id'], {}).get(ch): continue
        a = at_of(it)
        if DRY and FORCE and it['id'] == FORCE: todo.append(it); continue
        if DRY and FORCE: continue
        if a > now: continue
        if (now - a).total_seconds() / 3600 > it.get('maxLateH', 6):
            status.setdefault(it['id'], {})[ch] = {'state': 'missed', 'at': now.strftime('%m-%d %H:%M')}; say(ch, it['id'], 'missed'); continue
        todo.append(it)
    if not todo: continue
    it = sorted(todo, key=at_of)[0]
    rec = recent_f()
    fl = first_line(read(it, it['caption'])) if ch == 'instagram' else first_line(it.get('threads', {}).get('text') or th_text(read(it, it['caption'])))
    dup = next((m for t, m in rec if fl and first_line(m.get('caption') or m.get('text')) == fl), None)
    if dup:
        status.setdefault(it['id'], {})[ch] = {'state': 'done', 'url': dup.get('permalink', ''), 'note': '이미 올라가 있음(중복 방지)', 'at': now.strftime('%m-%d %H:%M')}; say(ch, it['id'], 'already posted'); continue
    if DRY: pass
    elif ch == 'instagram':
        today = [t for t, m in rec if t.date() == now.date()]
        if len(today) >= IG_DAILY: say(ch, it['id'], f'오늘 {len(today)}개 → 상한'); continue
        if rec and (now - rec[0][0]).total_seconds() / 60 < IG_GAP: say(ch, it['id'], f'직전 {rec[0][0]:%H:%M} → 간격 대기'); continue
    else:
        if rec and (now - rec[0][0]).total_seconds() / 60 < TH_GAP: say(ch, it['id'], f'직전 {rec[0][0]:%H:%M} → 간격 대기'); continue
    if not all(url_ok(u) for u in media_urls(it)): say(ch, it['id'], '미디어 주소 아직 안 열림 → 다음 회차'); continue
    r = post_f(it)
    st = {'state': 'done' if r.get('ok') and not r.get('dry') else ('dry' if r.get('dry') else 'error'), 'at': now.strftime('%m-%d %H:%M'), **{k: v for k, v in r.items() if k != 'ok'}}
    if DRY: say(ch, it['id'], 'DRY', r); continue
    status.setdefault(it['id'], {})[ch] = st; say(ch, it['id'], st['state'], r.get('url') or r.get('error', ''))
if not DRY:
    status['_last_run'] = now.strftime('%Y-%m-%d %H:%M KST'); status['_log'] = log[-12:]
    json.dump(status, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
