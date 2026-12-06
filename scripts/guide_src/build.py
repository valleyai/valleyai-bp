# -*- coding: utf-8 -*-
import os, json, re, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import *
GOV_POSTS=json.load(open(os.path.join(os.path.dirname(__file__),"gov_posts.json")))
GOV_SLUGS={p[0] for p in GOV_POSTS}
POSTS=POSTS+GOV_POSTS
REPO=os.path.expanduser('~/Desktop/BUSINESS/Kmong/instagram/valleyai-bp-repo')
G=os.path.join(REPO,'guide'); os.makedirs(G,exist_ok=True)
SEO_OUT=os.path.expanduser('~/Desktop/BUSINESS/Kmong/instagram/growth/seo_posts'); os.makedirs(SEO_OUT,exist_ok=True)
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{font-family:"Pretendard",-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#1c1c1a;background:#fafaf7;line-height:1.7;word-break:keep-all;-webkit-text-size-adjust:100%}
a{color:inherit}.w{max-width:680px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid #e4e2dc;background:#fff}header .w{display:flex;justify-content:space-between;align-items:center;height:56px}
.logo{font-weight:800;font-size:16px;text-decoration:none;letter-spacing:-.02em}nav a{font-size:14px;margin-left:14px;text-decoration:none;color:#55534d}
.hero{padding:56px 0 40px}.eyebrow{font-size:13px;color:#7a776f;letter-spacing:.02em}h1{font-size:30px;line-height:1.3;letter-spacing:-.03em;margin:10px 0 14px;font-weight:800}
.lead{font-size:16px;color:#3d3b36}.btns{display:flex;gap:8px;margin-top:24px;flex-wrap:wrap}
.btn{display:inline-block;padding:13px 18px;border-radius:6px;font-weight:700;font-size:15px;text-decoration:none}.btn.p{background:#1c1c1a;color:#fff}.btn.s{border:1px solid #1c1c1a}
section{padding:28px 0;border-top:1px solid #e4e2dc}h2{font-size:20px;letter-spacing:-.02em;margin-bottom:12px}h3{font-size:16px;margin:18px 0 6px}
.list a{display:block;padding:14px 0;border-bottom:1px solid #ecebe6;text-decoration:none}.list a b{display:block;font-size:16px}.list a span{font-size:13px;color:#7a776f}
.num{font-weight:800;margin-right:8px;color:#9a5b2e}
article p,article li{font-size:16px;margin:8px 0}article ul,article ol{padding-left:20px}article h2{margin-top:30px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}td,th{border:1px solid #dddad2;padding:8px;text-align:left}th{background:#f1efe9}
.cta{background:#fff;border:1px solid #dddad2;border-radius:8px;padding:20px;margin:32px 0}.cta p{margin-bottom:12px}
footer{padding:32px 0 60px;font-size:13px;color:#7a776f;border-top:1px solid #e4e2dc;margin-top:40px}footer a{margin-right:14px}
.q{border-bottom:1px solid #ecebe6;padding:16px 0}.q b{display:block;font-size:16px;margin-bottom:4px}
label.c{display:flex;gap:10px;align-items:flex-start;padding:12px 0;border-bottom:1px solid #ecebe6;font-size:15px}label.c input{margin-top:5px;width:18px;height:18px}
.seg{display:flex;gap:6px;flex-wrap:wrap}.seg button{padding:10px 14px;border:1px solid #c9c6bd;background:#fff;border-radius:6px;font-size:14px;cursor:pointer}.seg button.on{background:#1c1c1a;color:#fff;border-color:#1c1c1a}
#res{background:#fff;border:1px solid #1c1c1a;border-radius:8px;padding:18px;margin-top:20px}#res .big{font-size:22px;font-weight:800;margin:4px 0}.muted{color:#7a776f;font-size:13px}
.note{background:#fff7ea;border:1px solid #ecd9b8;border-radius:6px;padding:12px 14px;font-size:15px;margin-top:16px}.tw{overflow-x:auto}.pg td:first-child{width:30%}.pg a,.muted a{color:#9a5b2e;word-break:break-all}.tpl td{height:40px}.fill{font-size:15px}
@media print{header,footer,.cta,.noprint{display:none}body{background:#fff}}"""
def page(path,title,desc,body,jsonld=None,canon=None,kmong="https://kmong.com/gig/788476"):
    url=BASE+'/'+path
    ld=''.join(f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script>' for j in (jsonld or []))
    h=f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{url}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"><style>{CSS}</style>{ld}</head><body>
<header><div class="w"><a class="logo" href="{BASE}/">밸리에이아이</a><nav><a href="{BASE}/estimate/">견적 계산기</a><a href="{BASE}/checklist/">체크리스트</a><a href="{BASE}/faq/">FAQ</a></nav></div></header>
<main class="w">{body}</main>
<footer><div class="w"><p>밸리에이아이 · 가게·병원 홈페이지와 AI 챗봇 · info@valleyai.kr</p><p style="margin-top:8px"><a href="{LITTLY}">무료 시안 신청</a><a href="{kmong}">크몽</a><a href="https://www.instagram.com/official.valleyai/">인스타 @official.valleyai</a></p></div></footer></body></html>"""
    if path == 'gov-mvp' or path.replace('posts/','') in GOV_SLUGS:
        h=re.sub(r'<footer>.*?</footer>', '<footer><div class="w">밸리에이아이 | 2026년 공고 기준</div></footer>', h, flags=re.S)
    d=os.path.join(G,path); os.makedirs(d,exist_ok=True); open(os.path.join(d,'index.html'),'w').write(h)
def md2html(md):
    out=[];inl=None;tbl=[]
    def flush():
        nonlocal inl,tbl
        if inl: out.append(f'</{inl}>'); inl=None
        if tbl:
            rows=[r for r in tbl if not re.match(r'^\|[-| ]+\|$',r)]
            t='<table>'+''.join('<tr>'+''.join((f'<th>{c.strip()}</th>' if i==0 else f'<td>{c.strip()}</td>') for c in r.strip('|').split('|'))+'</tr>' for i,r in enumerate(rows))+'</table>'
            out.append(t); tbl=[]
    for line in md.split('\n'):
        s=line.rstrip()
        if s.startswith('|'): tbl.append(s); continue
        elif tbl: flush()
        if not s: flush(); continue
        if s.startswith('## '): flush(); out.append(f'<h2>{html.escape(s[3:])}</h2>')
        elif re.match(r'^\d+\. ',s):
            if inl!='ol': flush(); out.append('<ol>'); inl='ol'
            out.append(f'<li>{html.escape(s[s.index(". ")+2:])}</li>')
        elif s.startswith('- '):
            if inl!='ul': flush(); out.append('<ul>'); inl='ul'
            out.append(f'<li>{html.escape(s[2:])}</li>')
        else: flush(); out.append(f'<p>{html.escape(s)}</p>')
    flush(); return '\n'.join(out)
CTA=f'<div class="cta"><p><b>우리 가게는 얼마나 들까요?</b><br>필요한 것만 체크하면 예상 범위와 맞는 패키지를 보여 드립니다.</p><div class="btns"><a class="btn p" href="{BASE}/estimate/">견적 계산기</a><a class="btn s" href="{LITTLY}">무료 시안 신청</a></div></div>'
# posts
GOV_CTA=f'<div class="cta"><p><b>맡길 범위를 먼저 정리해 보세요</b></p><div class="btns"><a class="btn p" href="{BASE}/gov-mvp/">범위표 양식</a><a class="btn s" href="https://kmong.com/gig/705017">크몽 개발 상담</a></div></div>'
for slug,t,d,md in POSTS:
    body=f'<article style="padding:40px 0"><p class="eyebrow">가이드</p><h1>{html.escape(t)}</h1><p class="lead">{html.escape(d)}</p>{md2html(md)}{CTA}</article>'
    if slug in GOV_SLUGS:
        sources='<h2>공식 원문</h2><ul><li><a href="https://www.kised.or.kr/attachedFileDownload.es?seq=1498">2026 예비창업패키지 세부관리기준 제21조·제22조 및 붙임2</a></li><li><a href="https://www.k-startup.go.kr/afile/fileDownload/1j9Ln">2026 예비창업패키지 수정공고</a></li></ul>'
        if slug == 'modoo-round2-mvp':
            sources='<h2>공식 원문</h2><ul><li><a href="https://www.k-startup.go.kr/afile/fileDownload/SMWLn">중기부 공고 제2026-511호, 10쪽</a></li><li><a href="https://www.modoo.or.kr/notice/G6AabkwgbP3z">2기 일반·기술 1라운드 안내, 첨부 창업활동자금 자료</a></li></ul>'
        notice='<p class="note">2026년 공고 기준, 2027 공고 나오면 갱신합니다. 신청과 집행 전에는 해당 연도 공고와 주관기관 안내를 확인해 주세요.</p>'
        body=f'<article style="padding:40px 0"><p class="eyebrow">지원사업 개발 가이드</p><h1>{html.escape(t)}</h1><p class="lead">{html.escape(d)}</p>{notice}{md2html(md)}{sources}{GOV_CTA}</article>'
    ld=[{"@context":"https://schema.org","@type":"Article","headline":t,"description":d,"inLanguage":"ko","datePublished":("2026-12-07" if slug in GOV_SLUGS else "2026-12-02"),"author":{"@type":"Organization","name":"밸리에이아이"},"publisher":{"@type":"Organization","name":"밸리에이아이"},"mainEntityOfPage":f"{BASE}/posts/{slug}/"}]
    page(f'posts/{slug}',t+' | 밸리에이아이',d,body,ld)
    plain=re.sub(r'^## ','■ ',md,flags=re.M)
    open(os.path.join(SEO_OUT,f'{slug}.txt'),'w').write(f"{t}\n\n{d}\n\n{plain}\n\n우리 가게 예상 비용: {BASE}/estimate/\n무료 모바일 시안 신청: {LITTLY}\n")
# home
lst=''.join(f'<a href="{BASE}/posts/{s}/"><b>{html.escape(t)}</b><span>{html.escape(d)}</span></a>' for s,t,d,_ in POSTS)
home=f"""<div class="hero"><p class="eyebrow">밸리에이아이 가이드</p><h1>가게·병원 홈페이지와 AI 챗봇,<br>1인 개발자가 처음부터 끝까지 직접</h1>
<p class="lead">상담한 사람이 그대로 만들고, 오픈 뒤 수정까지 답합니다. 맡기기 전에 알아야 할 비용, 계약, 유지보수 이야기를 정리해 두었습니다.</p>
<div class="btns"><a class="btn p" href="{BASE}/estimate/">3분 견적 계산기</a><a class="btn s" href="{BASE}/checklist/">외주 체크리스트 15문항</a></div></div>
<section><h2>먼저 이것부터</h2><div class="list"><a href="{BASE}/estimate/"><b>무료 견적 계산기</b><span>필요한 것만 체크하면 예상 범위와 맞는 패키지</span></a><a href="{BASE}/checklist/"><b>외주 맡기기 전 체크리스트 15문항</b><span>견적 비교, 계약 조항, 명의, 유지보수까지 (인쇄용 PDF)</span></a><a href="{BASE}/faq/"><b>자주 묻는 질문 8개</b><span>비용, 기간, 소유권, 수정, 챗봇 오답, 의료광고</span></a><a href="{BASE}/gov-mvp/"><b>지원사업 개발비로 MVP 맡기기 전에</b><span>개발비로 쓸 수 있는 사업 4개, 외주 서류 체크리스트, MVP 범위표 (2026년 공고 기준)</span></a></div></section>
<section><h2>가이드 글</h2><div class="list">{lst}</div></section>{CTA}"""
page('', '밸리에이아이 가이드 | 가게·병원 홈페이지와 AI 챗봇','가게·병원 홈페이지와 AI 챗봇을 맡기기 전에 알아야 할 비용, 계약, 유지보수를 정리했습니다. 무료 견적 계산기와 외주 체크리스트.',home,[{"@context":"https://schema.org","@type":"Organization","name":"밸리에이아이","url":BASE+"/","email":"info@valleyai.kr","sameAs":["https://www.instagram.com/official.valleyai/","https://www.youtube.com/@official.valleyai",LITTLY]}])
# faq
fq=''.join(f'<div class="q"><b>{html.escape(q)}</b><p>{html.escape(a)}</p></div>' for q,a in FAQ)
page('faq','자주 묻는 질문 | 밸리에이아이','홈페이지·AI 챗봇 외주 비용, 기간, 유지보수비, 소유권, 수정 횟수, 챗봇 오답, 의료광고, 결제 방법에 대한 답입니다.',f'<div class="hero"><h1>자주 묻는 질문</h1></div>{fq}{CTA}',[{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}])
# checklist
ck=''.join(f'<label class="c"><input type="checkbox"><span><span class="num">{i+1:02d}</span><span class="muted">{html.escape(c)}</span><br>{html.escape(q)}</span></label>' for i,(c,q) in enumerate(CHECK))
page('checklist','홈페이지·챗봇 외주 맡기기 전 체크리스트 15문항 | 밸리에이아이','견적 비교, 계약서 필수 조항, 도메인·호스팅·관리자 명의, 유지보수 범위, 수정 횟수, 의료광고 주의까지 15문항으로 확인하세요.',
 f'<div class="hero"><p class="eyebrow">무료 · 인쇄용 PDF</p><h1>홈페이지·챗봇 외주<br>맡기기 전 체크리스트 15문항</h1><p class="lead">계약서에 사인하기 전에 하나씩 체크해 보세요. 체크가 안 되는 항목은 업체에 그대로 물어보면 됩니다.</p><div class="btns noprint"><a class="btn p" href="checklist.pdf">PDF 받기</a><a class="btn s" href="#" onclick="window.print();return false">바로 인쇄</a></div></div>{ck}{CTA}')
# estimate
est=open(os.path.join(os.path.dirname(__file__),'estimate_body.html')).read()
page('estimate','무료 견적 계산기 | 가게·병원 홈페이지 예상 비용 | 밸리에이아이','업종과 필요한 기능만 체크하면 홈페이지·AI 챗봇·AI 검색 정비의 예상 범위와 맞는 패키지를 보여 드립니다. 개인정보를 받지 않습니다.',est)
# gov-mvp lead magnet
gov=open(os.path.join(os.path.dirname(__file__),"gov_mvp_body.html")).read()
page("gov-mvp","지원사업 개발비로 MVP 맡기기 전에: 사업 4개, 서류, 범위표 | 밸리에이아이","예비창업패키지, 초기창업패키지, 모두의 창업, 청년창업사관학교 2026년 공고 기준 개발비 정리와 외주용역 서류 체크리스트, MVP 범위표 템플릿.",gov,kmong="https://kmong.com/gig/705017")
# sitemap
urls=['', 'estimate/','checklist/','faq/','gov-mvp/']+[f'posts/{s}/' for s,*_ in POSTS]
open(os.path.join(G,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{u}</loc><lastmod>2026-12-02</lastmod></url>' for u in urls)+'</urlset>')
print('built',len(urls))

# Static channel redirects for GitHub Pages. Channel names are stable ref values.
for code,channel in {'i':'instagram','t':'threads','y':'youtube','x':'x','k':'kmong','b':'blog'}.items():
    target=f'{BASE}/gov-mvp/?ref={channel}&rp=bio'
    redir=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url={html.escape(target)}"><title>가이드로 이동</title><script>location.replace({json.dumps(target)});</script></head><body><a href="{html.escape(target)}">지원사업 MVP 가이드로 이동</a></body></html>'
    dest=os.path.join(REPO,'g',code);os.makedirs(dest,exist_ok=True);open(os.path.join(dest,'index.html'),'w').write(redir)
