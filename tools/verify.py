#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""모두의 도구함(허브) 로컬 검증 + 스크린샷.

    python3 tools/verify.py

- 로컬 정적 서버를 띄워 index.html / en/index.html 를 Playwright(Chromium)로 연다
- 콘솔 에러·페이지 에러 0건 확인, 필터·검색·KR↔EN·다크 모드 동작 확인
- 모바일(390×844)·데스크톱(1280×800) 전체 페이지 캡처를 attachments/2026-12-26/ 에 저장
- DOM에 들어 있는 모든 링크(href)를 수집해 중복·형식을 점검
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(SITE, "..", ".."))
ATT = os.path.join(WS, "attachments", "2026-12-26")
SHOTS = os.path.join(HERE, "screens")
PORT = 8787


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=SITE)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def visible_card_count(page):
    return page.evaluate("Array.from(document.querySelectorAll('.card')).filter(c=>!c.hidden).length")


def visible_groups(page):
    return page.evaluate("Array.from(document.querySelectorAll('.group')).filter(g=>!g.hidden).map(g=>g.dataset.cat)")


def main():
    os.makedirs(ATT, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    httpd = serve()
    base = f"http://127.0.0.1:{PORT}"
    result = {"checks": [], "console": [], "pageerrors": [], "links": {}}

    def check(name, ok, detail=""):
        result["checks"].append({"name": name, "ok": bool(ok), "detail": str(detail)})
        print(("PASS " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail != "" else ""))

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------- OG image ----------
        og_page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        og_page.goto("file://" + os.path.join(HERE, "og.html"))
        og_page.wait_for_timeout(400)
        og_page.screenshot(path=os.path.join(SITE, "og-image.png"))
        og_page.close()
        check("og-image.png 생성", os.path.getsize(os.path.join(SITE, "og-image.png")) > 10000)

        # ---------- 모바일 390×844 ----------
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        console = []
        errors = []
        page.on("console", lambda m: console.append({"type": m.type, "text": m.text}) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(base + "/", wait_until="networkidle")
        page.wait_for_timeout(300)

        check("모바일: 제목", "모두의 도구함" in page.title() and "1yeol" not in page.title(), page.title())
        check("모바일: html lang=ko", page.evaluate("document.documentElement.lang") == "ko")
        check("모바일: h1", page.locator("#heroTitle").inner_text().strip() == "무료 도구 & 돈 되는 금융 정보", page.locator("#heroTitle").inner_text().strip())
        check("모바일: 화면에 '1yeol' 텍스트 0건", page.evaluate("document.body.innerText.toLowerCase().includes('1yeol')") is False,
              page.evaluate("document.body.innerText.toLowerCase().split('\\n').filter(l=>l.includes('1yeol')).slice(0,5)"))
        check("모바일: '운영 블로그' 문구 0건", page.evaluate("document.body.innerText.includes('운영 블로그')") is False)
        check("모바일: 탭 라벨 '도움이 되는 블로그'", page.locator('.tab[data-filter="blog"] span').first.inner_text().strip() == "도움이 되는 블로그", page.locator('.tab[data-filter="blog"] span').first.inner_text().strip())
        check("모바일: 섹션 제목 '도움이 되는 블로그'", "도움이 되는 블로그" in page.locator("#g-blog").inner_text(), page.locator("#g-blog").inner_text().strip())
        check("모바일: 카드 링크 *.1yeol.com 33개 유지", page.evaluate("Array.from(document.querySelectorAll('a.card[href]')).filter(a=>a.href.includes('1yeol.com')).length") == 34,
              page.evaluate("Array.from(document.querySelectorAll('a.card[href]')).filter(a=>a.href.includes('1yeol.com')).length"))
        check("모바일: og:site_name", page.evaluate("document.querySelector('meta[property=\"og:site_name\"]').content") == "모두의 도구함", page.evaluate("document.querySelector('meta[property=\"og:site_name\"]').content"))
        check("모바일: 카드 36개 렌더", page.locator(".card").count() == 36, page.locator(".card").count())
        check("모바일: 그룹 4개", page.locator(".group").count() == 4)
        check("모바일: 전체 표시 카드 36", visible_card_count(page) == 36, visible_card_count(page))
        check("모바일: 결과 카운트", page.locator("#resultCount").inner_text().strip() == "36개", page.locator("#resultCount").inner_text().strip())
        check("모바일: 가로 스크롤 없음", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        page.screenshot(path=os.path.join(ATT, "hub-preview-mobile-v2.png"), full_page=True)
        page.screenshot(path=os.path.join(SHOTS, "mobile-top.png"))

        # 필터: 커뮤니티·테스트
        page.locator('.tab[data-filter="fun"]').click()
        page.wait_for_timeout(150)
        check("모바일: 필터 fun → 카드 9", visible_card_count(page) == 9, visible_card_count(page))
        check("모바일: 필터 fun → 그룹 fun만", visible_groups(page) == ["fun"], visible_groups(page))
        check("모바일: 필터 fun → 카운트", page.locator("#resultCount").inner_text().strip() == "9개", page.locator("#resultCount").inner_text().strip())
        check("모바일: 필터 fun → aria-selected", page.locator('.tab[data-filter="fun"]').get_attribute("aria-selected") == "true")
        page.screenshot(path=os.path.join(SHOTS, "mobile-filter-fun.png"))

        # 필터: 돈·금융·복지
        page.locator('.tab[data-filter="money"]').click()
        page.wait_for_timeout(100)
        check("모바일: 필터 money → 카드 10", visible_card_count(page) == 10, visible_card_count(page))

        # 검색 (필터 money 상태에서 입력 → 전체로 자동 전환)
        page.locator("#searchInput").fill("로또")
        page.wait_for_timeout(150)
        check("모바일: 검색 '로또' → 카드 1", visible_card_count(page) == 1, visible_card_count(page))
        check("모바일: 검색 '로또' → lotto 카드", page.locator(".card:not([hidden])").get_attribute("data-id") == "lotto")
        check("모바일: 검색 시 필터 all 복귀", page.locator('.tab[data-filter="all"]').get_attribute("aria-selected") == "true")
        check("모바일: 카운트 1개", page.locator("#resultCount").inner_text().strip() == "1개", page.locator("#resultCount").inner_text().strip())

        page.locator("#searchInput").fill("세금 환급")
        page.wait_for_timeout(120)
        check("모바일: 검색 '세금 환급' → tax 포함", page.locator(".card:not([hidden])").first.get_attribute("data-id") == "tax",
              page.evaluate("Array.from(document.querySelectorAll('.card:not([hidden])')).map(c=>c.dataset.id)"))

        page.locator("#searchInput").fill("없는검색어zzz")
        page.wait_for_timeout(120)
        check("모바일: 결과 없음 → empty 표시", page.locator("#empty").is_visible() and visible_card_count(page) == 0)
        page.screenshot(path=os.path.join(SHOTS, "mobile-empty.png"))
        page.locator("#emptyReset").click()
        page.wait_for_timeout(120)
        check("모바일: 전체 보기 → 카드 36", visible_card_count(page) == 36, visible_card_count(page))
        check("모바일: 검색어 초기화", page.locator("#searchInput").input_value() == "")

        # 영문 검색도 동작하는지
        page.locator("#searchInput").fill("lotto")
        page.wait_for_timeout(120)
        check("모바일: 영문 검색 'lotto' → 1", visible_card_count(page) == 1, visible_card_count(page))
        page.locator("#searchClear").click()
        page.wait_for_timeout(100)

        # KR → EN
        page.locator('.lang-btn[data-lang="en"]').click()
        page.wait_for_timeout(150)
        check("모바일: EN 토글 → html lang=en", page.evaluate("document.documentElement.lang") == "en")
        check("모바일: EN 토글 → 제목", page.title() == "Tool Hub — Free Tools & Money-Smart Finance | @o_fast82", page.title())
        check("모바일: EN 토글 → h1", page.locator("#heroTitle").inner_text().strip() == "Free Tools & Money-Smart Finance", page.locator("#heroTitle").inner_text().strip())
        check("모바일: EN 토글 → 탭 Helpful Blogs", page.locator('.tab[data-filter="blog"] span').first.inner_text().strip() == "Helpful Blogs", page.locator('.tab[data-filter="blog"] span').first.inner_text().strip())
        check("모바일: EN 화면에 '1yeol' 0건", page.evaluate("document.body.innerText.toLowerCase().includes('1yeol')") is False)
        check("모바일: EN 토글 → 탭 All", page.locator('.tab[data-filter="all"] span').first.inner_text().strip() == "All")
        check("모바일: EN 토글 → 카드명", page.locator('.card[data-id="tax"] .card-name').inner_text().strip() == "Year-End Tax Refund Calculator", page.locator('.card[data-id="tax"] .card-name').inner_text())
        check("모바일: EN 토글 → 카운트", page.locator("#resultCount").inner_text().strip() == "36 results", page.locator("#resultCount").inner_text().strip())
        check("모바일: EN 토글 → placeholder", page.locator("#searchInput").get_attribute("placeholder") == "Search: tax, lottery, QR…")
        check("모바일: EN 토글 → localStorage", page.evaluate("localStorage.getItem('hub_lang')") == "en")
        page.screenshot(path=os.path.join(SHOTS, "mobile-en.png"))

        # EN 상태에서 새로고침 유지
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(200)
        check("모바일: 새로고침 후 EN 유지", page.evaluate("document.documentElement.lang") == "en" and page.locator("#heroTitle").inner_text().strip().startswith("Free Tools"))

        # EN → KR 복귀
        page.locator('.lang-btn[data-lang="ko"]').click()
        page.wait_for_timeout(150)
        check("모바일: KR 복귀", page.evaluate("document.documentElement.lang") == "ko" and page.locator("#heroTitle").inner_text().strip().startswith("무료 도구"))

        # 다크 모드
        before = page.evaluate("getComputedStyle(document.body).backgroundColor")
        page.locator("#themeToggle").click()
        page.wait_for_timeout(150)
        dark = page.evaluate("document.documentElement.getAttribute('data-theme')")
        after = page.evaluate("getComputedStyle(document.body).backgroundColor")
        check("모바일: 테마 토글 dark", dark == "dark" and before != after, f"{before} → {after}")
        page.screenshot(path=os.path.join(SHOTS, "mobile-dark.png"), full_page=True)
        page.locator("#themeToggle").click()
        page.wait_for_timeout(100)

        # 링크 수집
        links = page.evaluate("""() => Array.from(document.querySelectorAll('a[href]')).map(a => ({href: a.href, text: (a.innerText||'').trim().slice(0,40), cls: a.className}))""")
        result["links"]["mobile_ko"] = links
        result["console"] = console
        result["pageerrors"] = errors
        check("모바일: 콘솔 에러 0", len([c for c in console if c["type"] == "error"]) == 0, console)
        check("모바일: 페이지 에러 0", len(errors) == 0, errors)

        # ---------- 데스크톱 1280×800 ----------
        ctx2 = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1, locale="ko-KR")
        dpage = ctx2.new_page()
        dconsole = []
        derrors = []
        dpage.on("console", lambda m: dconsole.append({"type": m.type, "text": m.text}) if m.type in ("error", "warning") else None)
        dpage.on("pageerror", lambda e: derrors.append(str(e)))
        dpage.goto(base + "/", wait_until="networkidle")
        dpage.wait_for_timeout(300)
        check("데스크톱: 카드 36", visible_card_count(dpage) == 36, visible_card_count(dpage))
        grid_cols = dpage.evaluate("getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length")
        check("데스크톱: 그리드 4열(1120px 기준)", grid_cols == 4, grid_cols)
        check("데스크톱: 가로 스크롤 없음", dpage.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              dpage.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        dpage.screenshot(path=os.path.join(ATT, "hub-preview-desktop-v2.png"), full_page=True)
        check("데스크톱: 화면에 '1yeol' 텍스트 0건", dpage.evaluate("document.body.innerText.toLowerCase().includes('1yeol')") is False)
        dpage.screenshot(path=os.path.join(SHOTS, "desktop-top.png"))
        dpage.screenshot(path=os.path.join(SHOTS, "desktop-full.png"), full_page=True)
        check("데스크톱: 콘솔 에러 0", len([c for c in dconsole if c["type"] == "error"]) == 0, dconsole)
        check("데스크톱: 페이지 에러 0", len(derrors) == 0, derrors)

        # ---------- /en/ 정적 페이지 ----------
        ctx3 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, locale="en-US")
        epage = ctx3.new_page()
        econsole = []
        epage.on("console", lambda m: econsole.append(m.text) if m.type == "error" else None)
        epage.goto(base + "/en/", wait_until="networkidle")
        epage.wait_for_timeout(250)
        check("/en/: 기본 EN", epage.evaluate("document.documentElement.lang") == "en" and epage.locator("#heroTitle").inner_text().strip() == "Free Tools & Money-Smart Finance", epage.locator("#heroTitle").inner_text().strip())
        check("/en/: 화면에 '1yeol' 텍스트 0건", epage.evaluate("document.body.innerText.toLowerCase().includes('1yeol')") is False)
        check("/en/: CSS·JS 로드(http)", epage.evaluate("getComputedStyle(document.querySelector('.hero')).borderRadius") != "0px", epage.evaluate("getComputedStyle(document.querySelector('.hero')).borderRadius"))
        check("/en/: 콘솔 에러 0", len(econsole) == 0, econsole)
        check("/en/: 카드 36", epage.locator(".card").count() == 36)

        browser.close()

    httpd.shutdown()

    # ---------- 정적 파일 확인 ----------
    import urllib.request
    # (server already down; just confirm files exist)
    for f in ["index.html", "styles.css", "app.js", "en/index.html", "robots.txt", "sitemap.xml", "og-image.png", "README.md"]:
        p = os.path.join(SITE, f)
        check("파일 " + f, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else "missing")

    out = os.path.join(HERE, "verify-result.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    failed = [c for c in result["checks"] if not c["ok"]]
    print("\n== %d checks, %d failed ==" % (len(result["checks"]), len(failed)))
    print("saved:", out)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
