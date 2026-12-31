#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""모두의 도구함(허브) 정적 페이지 빌더.

index.html (한국어 기본) · en/index.html (English) · sitemap.xml 을 이 스크립트 하나로
다시 만든다. 사이트를 추가·수정하려면 아래 SITES / CATS / UI 를 고치고

    python3 tools/build.py

를 실행한다. 생성 파일은 work/hub-1yeol/ 루트에 떨어진다.
"""
import html
import json
import os
from urllib.parse import quote, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://hub.1yeol.com"  # 배포 도메인 확정 시 이 값만 바꾸면 된다
TODAY = "2026-12-31"


def e(s):
    return html.escape(s, quote=True)


# --------------------------------------------------------------------------
# 카테고리
# --------------------------------------------------------------------------
CATS = [
    {
        "id": "money", "icon": "💰",
        "name_ko": "돈·금융·복지", "name_en": "Money & Benefits",
        "sub_ko": "세금·대출·청약·지원금 — 돈이 걸린 계산부터.",
        "sub_en": "Taxes, loans, housing and grants — start with the money.",
    },
    {
        "id": "fun", "icon": "🎮",
        "name_ko": "커뮤니티·테스트", "name_en": "Community & Fun",
        "sub_ko": "투표·티어표·성향 테스트로 놀고 공유하기.",
        "sub_en": "Vote, rank and test yourself — then share the result.",
    },
    {
        "id": "tools", "icon": "🧰",
        "name_ko": "생활·업무 도구", "name_en": "Daily Tools",
        "sub_ko": "환율·변환·집중·검색·PDF — 매일 쓰는 무료 도구.",
        "sub_en": "Convert, focus, count, compress — free tools for every day.",
    },
    {
        "id": "blog", "icon": "📝",
        "name_ko": "도움이 되는 블로그", "name_en": "Helpful Blogs",
        "sub_ko": "금융·생활·이슈·먹거리, 읽어두면 도움이 되는 블로그를 모았어요.",
        "sub_en": "Finance, daily life, issues and food — helpful blogs worth a read.",
    },
]


def S(id, cat, icon, url, name_ko, name_en, desc_ko, desc_en, kw,
      badge_ko=None, badge_en=None, badge_new=False):
    return dict(id=id, cat=cat, icon=icon, url=url, name_ko=name_ko, name_en=name_en,
                desc_ko=desc_ko, desc_en=desc_en, kw=kw,
                badge_ko=badge_ko, badge_en=badge_en, badge_new=badge_new)


# --------------------------------------------------------------------------
# 사이트 목록 — 2026-12-27 curl 로 전부 HTTP 200 확인
# --------------------------------------------------------------------------
SITES = [
    # ---------------- 돈·금융·복지 ----------------
    S("tax", "money", "🧾", "https://tax.1yeol.com/",
      "연말정산 계산기", "Year-End Tax Refund Calculator",
      "2026년 귀속 환급액·카드 황금비율·월세·연금저축 공제까지 한 번에",
      "Estimate your 2026 refund, card-spending golden ratio, rent and pension credits in one go",
      "연말정산 세금 환급 카드 소득공제 월세 연금저축 irp 고향사랑기부 13월의월급 tax refund year-end settlement deduction",
      "추천", "TOP PICK"),
    S("cheongyak", "money", "🏠", "https://cheongyak.1yeol.com/",
      "청약·내집마련 진단기", "Housing Subscription Check",
      "청약 가점·예치금·취득세·LTV/DSR 대출 한도까지 한 페이지",
      "Subscription score, deposit, acquisition tax and LTV/DSR loan limit on one page",
      "청약 가점 예치금 취득세 ltv dsr 대출 한도 내집마련 housing subscription score"),
    S("salary", "money", "💼", "https://salary.1yeol.com/",
      "연봉 실수령액 계산기", "Salary Take-Home Calculator",
      "연봉 실수령액·퇴직금·실업급여를 2026년 요율로 계산",
      "Take-home pay, severance and unemployment benefits at 2026 rates",
      "연봉 실수령액 퇴직금 실업급여 월급 4대보험 salary take home severance unemployment"),
    S("rent", "money", "🔑", "https://rent.1yeol.com/",
      "전월세 전환율·전세안심 진단", "Jeonse & Rent Conversion Check",
      "전월세 전환율·중개보수·전세보증 가입 가능 여부 진단",
      "Rent-to-jeonse conversion rate, broker fees and deposit-guarantee eligibility",
      "전세 월세 전환율 중개보수 복비 전세보증금 반환 jeonse rent conversion broker fee deposit"),
    S("car", "money", "🚗", "https://car.1yeol.com/",
      "자동차 세금 계산기", "Car Tax Calculator",
      "취등록세·자동차세 연납·할부금, 2026년 세율 기준",
      "Registration tax, annual car tax prepay and installments at 2026 rates",
      "자동차세 취등록세 취득세 할부 자동차 car tax registration installment"),
    S("apt", "money", "🏢", "https://apt.1yeol.com/",
      "아파트 실거래가·전세가율", "Apartment Prices & Jeonse Ratio",
      "국토부 실거래가로 매매·전월세 시세와 전세가율 신호등 확인",
      "Real sale and rent prices from official data with a jeonse-ratio safety light",
      "아파트 실거래가 전세가율 매매 전월세 시세 apartment real price jeonse ratio"),
    S("welfare", "money", "🎁", "https://welfare.1yeol.com/",
      "숨은 지원금·복지 찾기", "Hidden Grants & Benefits Finder",
      "나이·지역·가구·직업만 고르면 받을 수 있는 지원금 1만여 건 매칭",
      "Pick your age, region, household and job to match 10,000+ government grants",
      "지원금 복지 보조금24 정부지원금 숨은돈 benefits grants welfare subsidy"),
    S("biz", "money", "🏪", "https://biz.1yeol.com/",
      "사업자 안심조회·지원금", "Business Lookup & Grant Match",
      "국세청 사업자 진위 조회와 소상공인·창업 지원금 매칭",
      "Check a business against NTS records and match small-business grants",
      "사업자등록 국세청 진위 조회 소상공인 지원금 business registration lookup grant"),
    S("lotto", "money", "🍀", "https://lotto.1yeol.com/",
      "로또 번호 생성기", "Lotto Number Generator",
      "클릭 한 번으로 6/45 행운의 번호 뽑기",
      "One click to draw your lucky 6/45 numbers",
      "로또 번호 생성기 6/45 행운 lotto lottery numbers"),
    S("med", "money", "🏥", "https://med.1yeol.com/",
      "병원비노트", "Hospital Cost Note",
      "병원명 없이 증상·치료·본인부담금만 익명 공유, 진료과별 평균 비교",
      "Anonymous Korean clinic & treatment cost sharing with average comparisons",
      "병원비 진료비 본인부담금 치료비 실손 진료과 익명 hospital cost clinic treatment anonymous",
      "NEW", "NEW", badge_new=True),

    # ---------------- 커뮤니티·테스트 ----------------
    S("sajang", "fun", "🗣️", "https://sajang.1yeol.com/",
      "사장톡", "SajangTalk",
      "자영업자·소상공인 익명 커뮤니티 — 수수료·세금·장사 고민",
      "Anonymous community for small business owners — fees, tax and shop talk",
      "사장톡 자영업자 소상공인 커뮤니티 익명 배달 수수료 세금 community small business owners anonymous",
      "NEW", "NEW", badge_new=True),
    S("pick", "fun", "⚖️", "https://pick.1yeol.com/",
      "픽! 결정소", "Pick! Decision Hub",
      "A vs B 고민을 1초 투표로 사람들에게 물어보기",
      "Post an A-vs-B dilemma and let real people vote in a second",
      "픽 결정소 a vs b 투표 고민 결정장애 community vote decide"),
    S("rank", "fun", "🏆", "https://rank.1yeol.com/",
      "티어 메이커", "Tier Maker",
      "드래그로 S~D 티어표 만들고 실시간 평균과 비교·PNG 저장",
      "Drag into S–D tiers, compare with the live average and save as PNG",
      "티어 메이커 티어표 s d 랭킹 tier maker ranking tier list"),
    S("room", "fun", "🛋️", "https://room.1yeol.com/",
      "핀룸", "Pinroom",
      "인테리어 사진 속 가구를 + 핀으로 눌러 쿠팡 상품 찾기",
      "Tap + pins on interior photos to find the furniture on Coupang",
      "핀룸 인테리어 가구 쿠팡 핀 쇼핑 room interior furniture coupang"),
    S("type", "fun", "🎭", "https://type.1yeol.com/",
      "현실 밸런스 테스트", "Reality Balance Test",
      "직장인·소비·연애 현실 10문항으로 보는 내 캐릭터 8유형",
      "Ten Korean office and spending dilemmas reveal one of 8 reality types",
      "현실 밸런스 테스트 성향 테스트 mbti 연차 직장인 소비 quiz personality test"),
    S("play", "fun", "🎯", "https://play.1yeol.com/",
      "미니게임 허브", "Mini Game Hub",
      "반응속도·1~25 터치·기억력 게임 3종 + 실시간 TOP 10",
      "Reaction speed, 1–25 tap and memory games with a live top-10 board",
      "미니게임 반응속도 기억력 숫자 터치 게임 game reaction memory"),
    S("grade", "fun", "📊", "https://grade.1yeol.com/",
      "당신의 순위는?", "What's Your Rank?",
      "연봉·자산 10단계 티어와 결혼 등급 재미 지수 (USD 지원)",
      "Salary and wealth tiers plus a marriage-grade index (USD supported)",
      "순위 연봉 자산 티어 결혼 등급 수저 salary wealth rank marriage"),
    S("spell", "fun", "✏️", "https://spell.1yeol.com/",
      "맞춤법·단어 퀴즈", "Spelling & Korean Quiz",
      "한국어 맞춤법 · English Spelling · Learn Korean 퀴즈 & 랭킹",
      "Korean spelling, English spelling & Learn Korean quiz with streaks and TTS",
      "맞춤법 단어 퀴즈 스펠링 영어 철자 한국어 학습 spelling quiz korean learn streak tts",
      "NEW", "NEW", badge_new=True),

    S("saju", "fun", "🔮", "https://saju.1yeol.com/",
      "사주 1열 — 2027 신년운세", "Saju — 2027 New Year Fortune",
      "만세력 사주팔자·2027 정미년 신년운세·오늘의 부적 PNG·2~5인 궁합",
      "Four Pillars chart, 2027 New Year fortune, daily talisman PNG and 2–5 person compatibility",
      "사주 만세력 사주팔자 2027 신년운세 정미년 토정비결 운세 오늘의 운세 일진 부적 궁합 오행 십신 삼재 saju four pillars fortune 2027 talisman compatibility",
      "NEW", "NEW", badge_new=True),

    # ---------------- 생활·업무 도구 ----------------
    S("unit", "tools", "🔄", "https://unit.1yeol.com/",
      "올인원 변환기", "All-in-One Converter",
      "환율·직구 사이즈·평수·요리 계량·시차까지 한 화면 변환",
      "Currency, clothing sizes, area, cooking measures and time zones in one screen",
      "환율 변환기 직구 사이즈 평수 계량 시차 단위 변환 currency converter size area timezone"),
    S("focus", "tools", "⏱️", "https://focus.1yeol.com/",
      "몰입 타이머", "Focus Timer",
      "뽀모도로·백색소음 4종·오늘의 할 일 3줄 보드",
      "Pomodoro timer, four white-noise mixes and a daily to-do board",
      "몰입 타이머 뽀모도로 백색소음 할일 focus timer pomodoro white noise todo"),
    S("kw", "tools", "🔎", "https://kw.1yeol.com/",
      "키워드 황금비율 판독기", "Keyword Golden-Ratio Finder",
      "월검색량·문서수·포화도 등급으로 틈새 키워드 1초 판독",
      "Judge low-competition keywords from search volume and document counts",
      "키워드 황금비율 검색량 틈새 블로그 keyword golden ratio search volume"),
    S("pill", "tools", "💊", "https://pill.1yeol.com/",
      "약궁합 체크", "Pill Interaction Check",
      "약·영양제를 담으면 병용금기·복용 간격을 신호등으로 판정",
      "Add your meds and supplements to flag interactions and dose spacing",
      "약 영양제 병용금기 궁합 약궁합 식약처 dur pill drug supplement interaction"),
    S("trend", "tools", "📈", "https://trend.1yeol.com/",
      "유튜브 떡상 레이더", "YouTube Rising Radar",
      "조회수÷구독자 떡상 지수로 지금 터지는 한국 유튜브 영상 포착",
      "Spot Korean YouTube videos taking off, scored by views per subscriber",
      "유튜브 떡상 급상승 쇼츠 트렌드 youtube trending rising shorts"),
    S("text", "tools", "🔤", "https://text.1yeol.com/",
      "글자수 세기", "Character & Byte Counter",
      "글자수·EUC-KR/UTF-8 바이트·원고지 매수·읽기 시간 1초 계산",
      "Count characters, EUC-KR/UTF-8 bytes, manuscript pages and reading time",
      "글자수 세기 바이트 원고지 자소서 character count byte"),
    S("qr", "tools", "📱", "https://qr.1yeol.com/",
      "QR 코드 생성기", "QR Code Generator",
      "광고 리다이렉트 없는 만료 없는 QR — PNG·SVG·인쇄용",
      "Static QR codes that never expire — PNG, SVG and print sheets",
      "qr 코드 생성기 큐알 와이파이 명함 qr code generator wifi"),
    S("file", "tools", "🗂️", "https://file.1yeol.com/",
      "파일다이어트", "File Diet",
      "사진 용량 줄이기·PNG↔JPG 변환·PDF 합치기, 서버 전송 0",
      "Shrink photos, convert PNG/JPG/WebP and merge PDFs without uploading",
      "사진 용량 줄이기 pdf 합치기 변환 압축 이미지 resize compress pdf convert image"),
    S("say", "tools", "💬", "https://say.1yeol.com/",
      "딱말해 — 해지·거절 문장 조립기", "Ddakmalhae — Cancel & Refusal Messages",
      "무료체험 해지·구독 환불·광고 수신거부·정중한 거절 문장을 골라 복사하는 조립기",
      "Build copy-ready Korean messages for cancellations, refunds, spam opt-outs and polite refusals",
      "해지 거절 문장 구독 환불 청약철회 수신거부 스팸 거절 문장 조립기 무료체험 cancel refund refusal message builder",
      "NEW", "NEW", badge_new=True),
    S("docs", "tools", "📄", "https://docs.1yeol.com/",
      "플레인닥스 — 무료 문서 생성기", "PlainDocs — Free Document Generator",
      "청구서·사직서·ATS 이력서·임대차 부속서류를 PDF·워드로, 서버 전송 0",
      "Invoice, resignation letter, ATS resume and lease addendum as PDF or Word — nothing uploaded",
      "청구서 인보이스 사직서 이력서 ats 임대차 부속서류 영수증 pdf 워드 무료 양식 invoice resignation letter resume lease receipt template generator",
      "NEW", "NEW", badge_new=True),

    # ---------------- 도움이 되는 블로그 ----------------
    S("krfinanceman", "blog", "📰", "https://krfinanceman.com/",
      "유용한 정보", "Useful Info",
      "대출·세금·보험·지원금, 돈 되는 금융 정보를 쉽게",
      "Korean finance made easy: loans, tax, insurance and grants",
      "krfinanceman 금융맨 유용한 정보 대출 세금 보험 지원금 finance blog",
      "추천", "PICK"),
    S("b01", "blog", "🧭", "https://01.1yeol.com/",
      "생활정보", "Living Tips",
      "생활 속 유용한 정보를 모아 정리한 블로그",
      "A blog collecting handy everyday life information",
      "01 생활정보 블로그 생활 팁 living tips"),
    S("b02", "blog", "💡", "https://02.1yeol.com/",
      "나만 아는 지식", "Knowledge Worth Knowing",
      "알아두면 쓸모 있는 지식과 팁",
      "Useful knowledge and tips you'll be glad to know",
      "02 나만 아는 지식 블로그 지식 팁 knowledge"),
    S("mukgomukgo", "blog", "🍳", "https://mukgomukgo.1yeol.com/",
      "오늘도 먹고먹고", "Today's Eats",
      "먹거리·요리·맛집 이야기",
      "Food, recipes and eating out",
      "먹고먹고 먹거리 요리 레시피 맛집 food recipe"),
    S("likelihood", "blog", "✍️", "https://likelihood.tistory.com/",
      "경험과시간", "Experience & Time",
      "자영업·구글·경제 경험을 기록하는 티스토리",
      "A Tistory blog on small business, Google and the economy",
      "경험과시간 티스토리 자영업 구글 경제 tistory"),
    S("v", "blog", "📣", "https://v.1yeol.com/",
      "이슈충", "IssueChung",
      "세상의 사건사고와 이슈 소식을 빠르게",
      "Fast takes on daily issues and breaking stories",
      "이슈충 사건사고 이슈 뉴스 issue news"),
    S("b", "blog", "💹", "https://b.1yeol.com/",
      "금융맨", "FinanceMan",
      "주식·대출·금융·지원금 소식을 빠르게",
      "Quick news on stocks, loans, finance and grants",
      "금융맨 주식 대출 금융 지원금 stock loan finance"),
]

# krfinanceman.com RSS(/feed/)에서 2026-12-26 확인한 최신 글 2편 + 시즌 글 1편
FEATURED = [
    {
        "tag_ko": "최신 글", "tag_en": "Latest post",
        "date": "2026-12-25", "date_ko": "2026.12.25", "date_en": "Dec 25, 2026",
        "url": "https://krfinanceman.com/2027%eb%85%84-1%ec%9b%94%eb%b6%80%ed%84%b0-%eb%8c%80%ec%b6%9c-%eb%98%90-%eb%a7%89%ed%9e%88%eb%82%98-dsr-%ec%86%8c%eb%93%9d%ec%82%b0%ec%a0%95%c2%b7%ec%a0%84%ec%84%b8%eb%8c%80%ec%b6%9c-%eb%b3%b4/",
        "title_ko": "2027년 1월부터 대출 또 막히나? DSR 소득산정·전세대출 보증 축소 총정리",
        "title_en": "Korea's loan rules tighten again in Jan 2027? DSR income rules and jeonse loan guarantee cuts explained",
        "desc_ko": "2027년 1월부터 바뀌는 DSR 소득산정 기준과 전세대출 보증 축소. 대출이 막히기 전에 미리 챙길 것만 골라 정리했어요.",
        "desc_en": "What changes in Korea's DSR income calculation from January 2027 — and how the jeonse loan guarantee shrinks. The points to check before your loan gets tighter.",
        "cta_ko": "핵심만 읽어보기", "cta_en": "Read the key points",
    },
    {
        "tag_ko": "핵심 글", "tag_en": "Key post",
        "date": "2026-12-21", "date_ko": "2026.12.21", "date_en": "Dec 21, 2026",
        "url": "https://krfinanceman.com/%ec%8b%a4%ec%86%90%eb%b3%b4%ed%97%98-%eb%98%90-%ec%9d%b8%ec%83%81-%ec%a0%81%ec%9e%90-%ea%b5%ac%ec%a1%b0-%eb%88%84%ea%b0%80-%eb%a7%8c%eb%93%a4%ec%97%88%eb%82%98/",
        "title_ko": "실손보험 또 인상? 적자 구조 누가 만들었나?",
        "title_en": "Indemnity insurance rising again — who built the deficit?",
        "desc_ko": "실손보험료가 계속 오르는 이유와 내 보험료에 미치는 영향, 갈아탈지 판단 기준을 짚었어요.",
        "desc_en": "Why Korean indemnity (silson) insurance keeps getting pricier, what it means for your premium and how to judge whether to switch.",
        "cta_ko": "읽어보기", "cta_en": "Read more",
    },
]
SEASON_LINK = {
    "url": "https://krfinanceman.com/%ec%97%b0%eb%a7%90%ec%a0%95%ec%82%b0-%ea%b0%84%ec%86%8c%ed%99%94-%ec%9e%90%eb%a3%8c-%ec%a0%9c%ec%b6%9c-%eb%aa%a8%eb%a5%b4%eb%a9%b4-%ec%86%90%ed%95%b4/",
    "ko": "연말정산 간소화 자료 제출 모르면 손해!",
    "en": "Year-end tax settlement: don't miss the simplified document submission",
}
THREADS_URL = "https://www.threads.com/@o_fast82"

# --------------------------------------------------------------------------
# 화면 문구
# --------------------------------------------------------------------------
UI = {
    "ko": {
        "brandName": "모두의 도구함",
        "siteName": "모두의 도구함",
        "metaTitle": "모두의 도구함 — 무료 도구 & 돈 되는 금융 정보 | @o_fast82",
        "metaDesc": "연말정산·청약·대출 계산기부터 커뮤니티·게임·업무 도구까지, 직접 만든 무료 웹서비스 29종과 krfinanceman 금융 정보를 한 화면에 모았어요. 가입·설치 없이 무료.",
        "ogTitle": "모두의 도구함 — 무료 도구 & 돈 되는 금융 정보",
        "ogDesc": "무료 계산기·커뮤니티·업무 도구 29종과 돈 되는 금융 정보를 한 곳에. @o_fast82가 직접 만든 무료 서비스 모음.",
        "ogLocale": "ko_KR", "ogLocaleAlt": "en_US",
        "skip": "본문 바로가기",
        "brandAria": "모두의 도구함 홈",
        "langAria": "언어 선택",
        "tabsAria": "카테고리 선택",
        "themeDark": "다크 모드로 전환",
        "themeLight": "라이트 모드로 전환",
        "threadsCta": "Threads @o_fast82 팔로우",
        "threadsAria": "Threads @o_fast82 프로필 열기 (새 창)",
        "heroEyebrow": "Threads @o_fast82",
        "heroTitle": "무료 도구 & 돈 되는 금융 정보",
        "heroSub": "세금·대출·청약 계산기부터 커뮤니티·게임·업무 도구까지, 직접 만든 무료 웹서비스 29종과 금융 정보를 한 곳에 모았어요. 가입·설치 없이 바로 쓸 수 있어요.",
        "finLabel": "1순위 추천 · 돈 되는 금융 정보",
        "finAllTitle": "금융 정보 전체 보기",
        "finAllSub": "대출·세금·보험·지원금 — krfinanceman.com",
        "finAllBtn": "바로가기 →",
        "finAllAria": "krfinanceman.com 금융 정보 전체 보기 (새 창)",
        "finQuickLabel": "함께 보면 좋은 글",
        "dirTitle": "무료 웹서비스 29종 + 도움이 되는 블로그 7곳",
        "dirSub": "검색하거나 카테고리로 골라보세요. 전부 무료로 바로 쓸 수 있어요.",
        "searchPlaceholder": "검색: 세금, 청약, 로또, QR…",
        "searchAria": "웹서비스 검색",
        "searchClearAria": "검색어 지우기",
        "emptyTitle": "검색 결과가 없어요",
        "emptyDesc": "다른 키워드로 검색하거나 ‘전체’ 탭으로 돌아가 보세요.",
        "emptyReset": "전체 보기",
        "footerTagline": "매일 쓰는 무료 도구와 도움이 되는 블로그를 모았어요.",
        "footerNote": "모든 도구는 무료이며 회원가입 없이 바로 쓸 수 있어요. 일부 서비스에는 쿠팡파트너스 등 제휴 링크가 포함될 수 있습니다.",
        "footerLinksAria": "바로가기 링크",
        "footerThreads": "Threads @o_fast82",
        "footerBlog": "krfinanceman.com",
        "footerCopy": "© 2026 모두의 도구함",
        "catAll": "전체",
    },
    "en": {
        "brandName": "Tool Hub",
        "siteName": "Tool Hub",
        "metaTitle": "Tool Hub — Free Tools & Money-Smart Finance | @o_fast82",
        "metaDesc": "29 free web tools — tax, loan and housing calculators, communities, mini games and everyday utilities — plus money guides for Korea, all in one place. No sign-up needed.",
        "ogTitle": "Tool Hub — Free Tools & Money-Smart Finance",
        "ogDesc": "29 free web tools and money guides for Korea in one place — calculators, communities, games and everyday utilities built by @o_fast82.",
        "ogLocale": "en_US", "ogLocaleAlt": "ko_KR",
        "skip": "Skip to content",
        "brandAria": "Tool Hub home",
        "langAria": "Choose language",
        "tabsAria": "Choose category",
        "themeDark": "Switch to dark mode",
        "themeLight": "Switch to light mode",
        "threadsCta": "Follow @o_fast82 on Threads",
        "threadsAria": "Open the Threads profile @o_fast82 (new window)",
        "heroEyebrow": "Threads @o_fast82",
        "heroTitle": "Free Tools & Money-Smart Finance",
        "heroSub": "29 free web tools I built myself — tax, loan and housing calculators, communities, mini games and everyday utilities — plus Korea's money guides, all in one place. No sign-up, no install.",
        "finLabel": "Top pick · Money-smart finance",
        "finAllTitle": "Browse all finance guides",
        "finAllSub": "Loans, taxes, insurance, grants — krfinanceman.com",
        "finAllBtn": "Open →",
        "finAllAria": "Browse all finance guides on krfinanceman.com (new window)",
        "finQuickLabel": "Worth a read",
        "dirTitle": "29 free web tools + 7 helpful blogs",
        "dirSub": "Search or browse by category. Everything is free and ready to use.",
        "searchPlaceholder": "Search: tax, lottery, QR…",
        "searchAria": "Search web services",
        "searchClearAria": "Clear search",
        "emptyTitle": "No results found",
        "emptyDesc": "Try another keyword or go back to the All tab.",
        "emptyReset": "Show all",
        "footerTagline": "Free tools you'll use every day — plus helpful blogs.",
        "footerNote": "Every tool is free and needs no sign-up. Some services may include affiliate links such as the Coupang Partners program.",
        "footerLinksAria": "Quick links",
        "footerThreads": "Threads @o_fast82",
        "footerBlog": "krfinanceman.com",
        "footerCopy": "© 2026 Tool Hub",
        "catAll": "All",
    },
}

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
    "<stop offset='0' stop-color='#0d9488'/><stop offset='1' stop-color='#0b1f3a'/>"
    "</linearGradient></defs>"
    "<rect width='64' height='64' rx='16' fill='url(#g)'/>"
    "<rect x='17' y='17' width='13' height='13' rx='4' fill='#ffffff'/>"
    "<rect x='34' y='17' width='13' height='13' rx='4' fill='#ffffff' fill-opacity='.85'/>"
    "<rect x='17' y='34' width='13' height='13' rx='4' fill='#ffffff' fill-opacity='.85'/>"
    "<rect x='34' y='34' width='13' height='13' rx='4' fill='#ffffff' fill-opacity='.7'/></svg>"
)

# 카드 하단 문구(도메인 대신 중립 라벨 — 화면에 1yeol 미노출)
FOOT_LABEL = {
    "blog": {"ko": "블로그 보기", "en": "Read blog"},
    "default": {"ko": "바로가기", "en": "Visit"},
}
FAVICON = "data:image/svg+xml," + quote(FAVICON_SVG, safe="()*!'-._~")


def domain(url):
    host = urlparse(url).netloc
    return host[4:] if host.startswith("www.") else host


def counts():
    c = {"all": len(SITES)}
    for cat in CATS:
        c[cat["id"]] = sum(1 for s in SITES if s["cat"] == cat["id"])
    return c


def card_html(s, lang):
    other = "en" if lang == "ko" else "ko"
    badge = ""
    if s["badge_ko"]:
        cls = "badge badge-new" if s["badge_new"] else "badge"
        badge = ('<span class="%s" data-ko="%s" data-en="%s">%s</span>'
                 % (cls, e(s["badge_ko"]), e(s["badge_en"]), e(s["badge_" + lang])))
    search = e(" ".join([s["id"], s["name_ko"], s["name_en"], s["desc_ko"], s["desc_en"], s["kw"]]).lower())
    fl = FOOT_LABEL["blog" if s["cat"] == "blog" else "default"]
    return (
        '<a class="card cat-{cat}" href="{url}" target="_blank" rel="noopener" '
        'data-cat="{cat}" data-id="{id}" data-search="{search}">\n'
        '        <span class="card-icon" aria-hidden="true">{icon}</span>\n'
        '        <span class="card-body">\n'
        '          <span class="card-name-row"><span class="card-name" data-ko="{nko}" data-en="{nen}">{name}</span>{badge}</span>\n'
        '          <span class="card-desc" data-ko="{dko}" data-en="{den}">{desc}</span>\n'
        '          <span class="card-foot"><span class="card-foot-label" data-ko="{fko}" data-en="{fen}">{flabel}</span><span class="card-arrow" aria-hidden="true">↗</span></span>\n'
        '        </span>\n'
        '      </a>'
    ).format(cat=s["cat"], url=e(s["url"]), id=s["id"], search=search, icon=s["icon"],
             nko=e(s["name_ko"]), nen=e(s["name_en"]), name=e(s["name_" + lang]),
             badge=badge, dko=e(s["desc_ko"]), den=e(s["desc_en"]), desc=e(s["desc_" + lang]),
             fko=e(fl["ko"]), fen=e(fl["en"]), flabel=e(fl[lang]))


def group_html(cat, lang, cnt):
    other = "en" if lang == "ko" else "ko"
    cards = "\n      ".join(card_html(s, lang) for s in SITES if s["cat"] == cat["id"])
    unit = (str(cnt) + "개") if lang == "ko" else (str(cnt) + (" blogs" if cat["id"] == "blog" else " sites"))
    return (
        '<section class="group" data-cat="{cid}" aria-labelledby="g-{cid}">\n'
        '    <div class="group-head">\n'
        '      <h3 class="group-title" id="g-{cid}"><span class="group-icon" aria-hidden="true">{icon}</span> '
        '<span data-ko="{nko}" data-en="{nen}">{name}</span></h3>\n'
        '      <span class="group-count">{unit}</span>\n'
        '    </div>\n'
        '    <p class="group-sub" data-ko="{sko}" data-en="{sen}">{sub}</p>\n'
        '    <div class="grid">\n'
        '      {cards}\n'
        '    </div>\n'
        '  </section>'
    ).format(cid=cat["id"], icon=cat["icon"], nko=e(cat["name_ko"]), nen=e(cat["name_en"]),
             name=e(cat["name_" + lang]), unit=unit, sko=e(cat["sub_ko"]), sen=e(cat["sub_en"]),
             sub=e(cat["sub_" + lang]), cards=cards)


def featured_html(lang):
    out = []
    for i, f in enumerate(FEATURED):
        cls = "fin-card fin-primary" if i == 0 else "fin-card"
        out.append(
            '<a class="{cls}" href="{url}" target="_blank" rel="noopener">\n'
            '        <span class="fin-kicker"><span class="fin-tag">{tag}</span><time datetime="{date}">{date_s}</time></span>\n'
            '        <span class="fin-title" data-ko="{tko}" data-en="{ten}">{title}</span>\n'
            '        <span class="fin-desc" data-ko="{dko}" data-en="{den}">{desc}</span>\n'
            '        <span class="fin-cta"><span data-ko="{cko}" data-en="{cen}">{cta}</span> <span aria-hidden="true">→</span></span>\n'
            '      </a>'.format(
                cls=cls, url=e(f["url"]), tag=e(f["tag_" + lang]), date=f["date"],
                date_s=e(f["date_" + lang]), tko=e(f["title_ko"]), ten=e(f["title_en"]),
                title=e(f["title_" + lang]), dko=e(f["desc_ko"]), den=e(f["desc_en"]),
                desc=e(f["desc_" + lang]), cko=e(f["cta_ko"]), cen=e(f["cta_en"]),
                cta=e(f["cta_" + lang])))
    return "\n      ".join(out)


def jsonld(lang):
    u = UI[lang]
    items = []
    for i, s in enumerate(SITES, 1):
        items.append({"@type": "ListItem", "position": i, "name": s["name_" + lang], "url": s["url"]})
    base = BASE + ("/" if lang == "ko" else "/en/")
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": BASE + "/#website", "name": u["ogTitle"],
             "url": BASE + "/", "inLanguage": ["ko", "en"], "description": u["metaDesc"]},
            {"@type": "CollectionPage", "url": base, "name": u["metaTitle"],
             "description": u["metaDesc"], "inLanguage": lang, "isPartOf": {"@id": BASE + "/#website"},
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}},
        ],
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def page(lang):
    u = UI[lang]
    other = "en" if lang == "ko" else "ko"
    prefix = "" if lang == "ko" else "../"
    canonical = BASE + ("/" if lang == "ko" else "/en/")
    c = counts()
    ko_url = BASE + "/"
    en_url = BASE + "/en/"

    tabs = ['<button type="button" class="tab" role="tab" data-filter="all" data-total="%d" aria-selected="true" aria-controls="cards"><span data-ko="전체" data-en="All">%s</span><span class="tab-count">%d</span></button>' % (c["all"], e(u["catAll"]), c["all"])]
    for cat in CATS:
        tabs.append('<button type="button" class="tab" role="tab" data-filter="%s" data-total="%d" aria-selected="false" aria-controls="cards" tabindex="-1"><span data-ko="%s" data-en="%s">%s</span><span class="tab-count">%d</span></button>'
                    % (cat["id"], c[cat["id"]], e(cat["name_ko"]), e(cat["name_en"]), e(cat["name_" + lang]), c[cat["id"]]))
    tabs_html = "\n        ".join(tabs)

    groups_html = "\n  ".join(group_html(cat, lang, c[cat["id"]]) for cat in CATS)
    f = FEATURED

    return f'''<!doctype html>
<html lang="{lang}" data-default-lang="{lang}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(u["metaTitle"])}</title>
<meta name="description" content="{e(u["metaDesc"])}">
<meta name="theme-color" content="#0b1f3a">
<meta name="google-adsense-account" content="ca-pub-3132562341790872">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="ko" href="{ko_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{ko_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(u["siteName"])}">
<meta property="og:title" content="{e(u["ogTitle"])}">
<meta property="og:description" content="{e(u["ogDesc"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(u["ogTitle"])}">
<meta property="og:locale" content="{u["ogLocale"]}">
<meta property="og:locale:alternate" content="{u["ogLocaleAlt"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(u["ogTitle"])}">
<meta name="twitter:description" content="{e(u["ogDesc"])}">
<meta name="twitter:image" content="{BASE}/og-image.png">
<link rel="icon" href="{FAVICON}">
<script>(function(){{try{{var t=localStorage.getItem('hub_theme');if(t!=='light'&&t!=='dark'){{t=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}}document.documentElement.setAttribute('data-theme',t);}}catch(e){{document.documentElement.setAttribute('data-theme','light');}}}})();</script>
<link rel="stylesheet" href="{prefix}styles.css">
<script src="{prefix}app.js" defer></script>
<script type="application/ld+json">{jsonld(lang)}</script>
</head>
<body>
<a class="skip-link" href="#directory" data-ko="{e(UI["ko"]["skip"])}" data-en="{e(UI["en"]["skip"])}">{e(u["skip"])}</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{prefix if lang == "en" else "./"}" aria-label="{e(u["brandAria"])}">
      <span class="brand-mark" aria-hidden="true">🧰</span>
      <span class="brand-name" data-ko="{e(UI["ko"]["brandName"])}" data-en="{e(UI["en"]["brandName"])}">{e(u["brandName"])}</span>
    </a>
    <div class="header-actions">
      <div class="lang-toggle" role="group" aria-label="{e(u["langAria"])}" data-ko-aria="{e(UI["ko"]["langAria"])}" data-en-aria="{e(UI["en"]["langAria"])}">
        <button type="button" class="lang-btn" data-lang="ko" aria-pressed="false">KR</button>
        <button type="button" class="lang-btn" data-lang="en" aria-pressed="false">EN</button>
      </div>
      <button type="button" class="theme-btn" id="themeToggle" aria-label="{e(u["themeDark"])}" aria-pressed="false"><span class="theme-icon" aria-hidden="true">🌙</span></button>
    </div>
  </div>
</header>

<main class="wrap">
  <section class="hero" aria-labelledby="heroTitle">
    <div class="hero-top">
      <div class="hero-profile">
        <span class="avatar" aria-hidden="true">🧰</span>
        <div class="hero-heading">
          <p class="hero-eyebrow" data-ko="{e(UI["ko"]["heroEyebrow"])}" data-en="{e(UI["en"]["heroEyebrow"])}">{e(u["heroEyebrow"])}</p>
          <h1 id="heroTitle" data-ko="{e(UI["ko"]["heroTitle"])}" data-en="{e(UI["en"]["heroTitle"])}">{e(u["heroTitle"])}</h1>
        </div>
      </div>
      <a class="threads-link" href="{THREADS_URL}" target="_blank" rel="noopener" aria-label="{e(u["threadsAria"])}" data-ko-aria="{e(UI["ko"]["threadsAria"])}" data-en-aria="{e(UI["en"]["threadsAria"])}">
        <span class="threads-mark" aria-hidden="true">@</span><span data-ko="{e(UI["ko"]["threadsCta"])}" data-en="{e(UI["en"]["threadsCta"])}">{e(u["threadsCta"])}</span><span aria-hidden="true">↗</span>
      </a>
    </div>
    <p class="hero-sub" data-ko="{e(UI["ko"]["heroSub"])}" data-en="{e(UI["en"]["heroSub"])}">{e(u["heroSub"])}</p>

    <div class="fin-head"><span class="fin-label" data-ko="{e(UI["ko"]["finLabel"])}" data-en="{e(UI["en"]["finLabel"])}">{e(u["finLabel"])}</span></div>
    <div class="fin-grid">
      {featured_html(lang)}
    </div>

    <a class="fin-all" href="https://krfinanceman.com/" target="_blank" rel="noopener" aria-label="{e(u["finAllAria"])}" data-ko-aria="{e(UI["ko"]["finAllAria"])}" data-en-aria="{e(UI["en"]["finAllAria"])}">
      <span class="fin-all-left"><strong data-ko="{e(UI["ko"]["finAllTitle"])}" data-en="{e(UI["en"]["finAllTitle"])}">{e(u["finAllTitle"])}</strong><span data-ko="{e(UI["ko"]["finAllSub"])}" data-en="{e(UI["en"]["finAllSub"])}">{e(u["finAllSub"])}</span></span>
      <span class="fin-all-btn" data-ko="{e(UI["ko"]["finAllBtn"])}" data-en="{e(UI["en"]["finAllBtn"])}">{e(u["finAllBtn"])}</span>
    </a>
    <p class="fin-quick"><span data-ko="{e(UI["ko"]["finQuickLabel"])}" data-en="{e(UI["en"]["finQuickLabel"])}">{e(u["finQuickLabel"])}</span><span aria-hidden="true"> · </span><a href="{SEASON_LINK["url"]}" target="_blank" rel="noopener" data-ko="{e(SEASON_LINK["ko"])}" data-en="{e(SEASON_LINK["en"])}">{e(SEASON_LINK[lang])}</a></p>
  </section>

  <section class="directory" id="directory" aria-labelledby="dirTitle">
    <div class="dir-head">
      <div>
        <h2 id="dirTitle" data-ko="{e(UI["ko"]["dirTitle"])}" data-en="{e(UI["en"]["dirTitle"])}">{e(u["dirTitle"])}</h2>
        <p class="dir-sub" data-ko="{e(UI["ko"]["dirSub"])}" data-en="{e(UI["en"]["dirSub"])}">{e(u["dirSub"])}</p>
      </div>
      <p class="result-count" id="resultCount" aria-live="polite">{c["all"]}{"개" if lang == "ko" else " results"}</p>
    </div>

    <div class="toolbar">
      <div class="search">
        <span class="search-icon" aria-hidden="true">🔍</span>
        <input id="searchInput" type="search" inputmode="search" autocomplete="off" enterkeyhint="search" placeholder="{e(u["searchPlaceholder"])}" aria-label="{e(u["searchAria"])}" data-ko-placeholder="{e(UI["ko"]["searchPlaceholder"])}" data-en-placeholder="{e(UI["en"]["searchPlaceholder"])}" data-ko-aria="{e(UI["ko"]["searchAria"])}" data-en-aria="{e(UI["en"]["searchAria"])}">
        <button type="button" class="search-clear" id="searchClear" hidden aria-label="{e(u["searchClearAria"])}" data-ko-aria="{e(UI["ko"]["searchClearAria"])}" data-en-aria="{e(UI["en"]["searchClearAria"])}">✕</button>
      </div>
      <div class="tabs" role="tablist" aria-label="{e(u["tabsAria"])}" data-ko-aria="{e(UI["ko"]["tabsAria"])}" data-en-aria="{e(UI["en"]["tabsAria"])}">
        {tabs_html}
      </div>
    </div>

    <div id="cards">
  {groups_html}
    </div>

    <div class="empty" id="empty" hidden>
      <div class="empty-icon" aria-hidden="true">🔍</div>
      <p class="empty-title" data-ko="{e(UI["ko"]["emptyTitle"])}" data-en="{e(UI["en"]["emptyTitle"])}">{e(u["emptyTitle"])}</p>
      <p class="empty-desc" data-ko="{e(UI["ko"]["emptyDesc"])}" data-en="{e(UI["en"]["emptyDesc"])}">{e(u["emptyDesc"])}</p>
      <button type="button" class="btn" id="emptyReset" data-ko="{e(UI["ko"]["emptyReset"])}" data-en="{e(UI["en"]["emptyReset"])}">{e(u["emptyReset"])}</button>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-top">
      <div class="footer-brand">
        <span class="brand-mark brand-mark-sm" aria-hidden="true">🧰</span>
        <span class="footer-tagline" data-ko="{e(UI["ko"]["footerTagline"])}" data-en="{e(UI["en"]["footerTagline"])}">{e(u["footerTagline"])}</span>
      </div>
      <nav class="footer-links" aria-label="{e(u["footerLinksAria"])}" data-ko-aria="{e(UI["ko"]["footerLinksAria"])}" data-en-aria="{e(UI["en"]["footerLinksAria"])}">
        <a href="{THREADS_URL}" target="_blank" rel="noopener">Threads @o_fast82 ↗</a>
        <a href="https://krfinanceman.com/" target="_blank" rel="noopener">krfinanceman.com ↗</a>
      </nav>
    </div>
    <p class="footer-note" data-ko="{e(UI["ko"]["footerNote"])}" data-en="{e(UI["en"]["footerNote"])}">{e(u["footerNote"])}</p>
    <p class="footer-copy">{e(u["footerCopy"])}</p>
  </div>
  <!--
    [AdSense 자리 안내] 2026-12-26 · pub-3132562341790872
    이 허브는 프로필 링크 클릭 전환율을 지키기 위해 링크 버튼 사이에 광고를 두지 않습니다.
    푸터 하단에만 선택적으로 광고를 붙일 경우, 새 슬롯 발급 후 아래 주석을 풀고
    SLOT_ID 를 실제 data-ad-slot 값으로 바꾸세요. (스크립트는 1회만 로드)

    <div class="footer-ad" aria-label="광고">
      <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-3132562341790872" data-ad-slot="SLOT_ID" data-ad-format="auto" data-full-width-responsive="true"></ins>
      <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
    </div>
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3132562341790872" crossorigin="anonymous"></script>
  -->
</footer>
</body>
</html>
'''


def sitemap():
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{BASE}/</loc>
    <lastmod>{TODAY}</lastmod>
    <xhtml:link rel="alternate" hreflang="ko" href="{BASE}/"/>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>{BASE}/en/</loc>
    <lastmod>{TODAY}</lastmod>
    <xhtml:link rel="alternate" hreflang="ko" href="{BASE}/"/>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
</urlset>
'''


def main():
    os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("ko"))
    with open(os.path.join(ROOT, "en", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page("en"))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(sitemap())
    c = counts()
    print("built: index.html, en/index.html, sitemap.xml")
    print("counts:", c)


if __name__ == "__main__":
    main()
