"""Automated Playwright UI tests for Tres Viae search interaction.

Verifies across both the mobile inline widget and full workstation (desktop & mobile):
1. Search input can be clicked, focused, and typed into (English ticker & Chinese name)
   without losing DOM focus during typing.
2. Selecting a quick keyword chip or submitting a keyword (Enter / submit button)
   switches to the matched stock and closes the search modal.
3. Clicking a single target row in the search results switches to that stock
   and closes the search modal.
"""

from __future__ import annotations

import functools
import http.server
import os
import socketserver
import threading
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect, sync_playwright

ARTIFACT_DIR = Path(
    os.environ.get(
        "TRES_VIAE_ARTIFACT_DIR",
        str(Path(__file__).resolve().parent.parent),
    )
)


@pytest.fixture(scope="module")
def static_server():
    """Serve the HTML frontend artifacts over local HTTP for Playwright."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ARTIFACT_DIR))

    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

    with QuietServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        yield f"http://127.0.0.1:{port}"
        httpd.shutdown()


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        yield b
        b.close()


def _new_page(browser, width: int, height: int) -> tuple[Page, list[str]]:
    context = browser.new_context(viewport={"width": width, "height": height})
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
    page.on(
        "console",
        lambda msg: errors.append(f"console.{msg.type}: {msg.text}")
        if msg.type == "error"
        else None,
    )
    return page, errors


@pytest.mark.parametrize(
    ("filename", "viewport", "open_selector"),
    [
        ("tres_viae_mobile_embed.html", (390, 520), '[data-act="open-search"]'),
        ("tres_viae_frontend.html", (1440, 900), '[data-action="open-search"]'),
        ("tres_viae_frontend.html", (390, 844), '[data-action="open-search"]'),
    ],
    ids=["mobile_embed_390", "full_desktop_1440", "full_mobile_390"],
)
class TestSearchInteraction:
    def test_search_input_clickable_and_typeable_without_losing_focus(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """搜尋欄位能點擊、能輸入中英文，且輸入過程不重建 input 導致焦點遺失。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.locator(open_selector).first.click()

            modal = page.get_by_test_id("search-modal")
            search_input = page.get_by_test_id("search-input")
            expect(modal).to_be_visible()
            expect(search_input).to_be_visible()

            # Explicitly click into the search field and verify focus + typing
            search_input.click()
            expect(search_input).to_be_focused()

            # Mark the exact input DOM node to verify live filtering never destroys it
            page.evaluate(
                "document.querySelector('[data-testid=\"search-input\"]').__sameNode = true"
            )
            search_input.type("NVDA")
            expect(search_input).to_have_value("NVDA")
            expect(search_input).to_be_focused()
            assert page.evaluate(
                "document.querySelector('[data-testid=\"search-input\"]').__sameNode === true"
            )

            # Clear and verify Traditional Chinese keyword input works smoothly
            search_input.fill("聯發科")
            expect(search_input).to_have_value("聯發科")
            expect(modal).to_contain_text("2454.TW")
            assert errors == []
        finally:
            page.context.close()

    def test_click_keyword_chip_closes_search_modal(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """按下熱門關鍵詞後，切換標的並立即關閉搜尋視窗。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.locator(open_selector).first.click()

            modal = page.get_by_test_id("search-modal")
            expect(modal).to_be_visible()

            page.get_by_test_id("keyword-AAPL").click()

            expect(modal).to_be_hidden()
            expect(page.locator("body")).to_contain_text("AAPL")
            expect(page.locator("body")).to_contain_text("蘋果")
            assert errors == []
        finally:
            page.context.close()

    def test_press_enter_after_keyword_closes_search_modal(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """輸入關鍵字後按下 Enter（或點擊前往），切換至符合標的並關閉搜尋視窗。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.locator(open_selector).first.click()

            modal = page.get_by_test_id("search-modal")
            search_input = page.get_by_test_id("search-input")
            search_input.click()
            search_input.fill("輝達")
            search_input.press("Enter")

            expect(modal).to_be_hidden()
            expect(page.locator("body")).to_contain_text("NVDA")
            expect(page.locator("body")).to_contain_text("輝達")
            assert errors == []
        finally:
            page.context.close()

    def test_click_single_target_result_closes_search_modal(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """輸入篩選後點擊單一目標項目，切換至該標的並立即關閉搜尋視窗。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.locator(open_selector).first.click()

            modal = page.get_by_test_id("search-modal")
            search_input = page.get_by_test_id("search-input")
            search_input.click()
            search_input.fill("2454")

            # Click the single matched target row inside search results (not the star button)
            target_row = modal.locator(
                '#stock-search-results [data-action="select-symbol"][data-symbol="2454.TW"], '
                '#m-search-results [data-act="pick-sym"][data-val="2454.TW"]'
            )
            expect(target_row).to_have_count(1)
            target_row.click()

            expect(modal).to_be_hidden()
            expect(page.locator("body")).to_contain_text("2454.TW")
            expect(page.locator("body")).to_contain_text("聯發科")
            assert errors == []
        finally:
            page.context.close()

    def test_click_star_in_search_toggles_watchlist_without_closing(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """點擊搜尋結果左側 ★ 收藏星號應同步自選狀態，不誤關搜尋視窗。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.locator(open_selector).first.click()

            modal = page.get_by_test_id("search-modal")
            search_input = page.get_by_test_id("search-input")
            search_input.click()
            search_input.fill("2454")

            star_btn = modal.locator(
                '#stock-search-results [data-action="toggle-watch"][data-symbol="2454.TW"], '
                '#m-search-results [data-act="star-sym"][data-val="2454.TW"]'
            )
            expect(star_btn).to_have_count(1)
            star_btn.click()

            expect(modal).to_be_visible()
            assert errors == []
        finally:
            page.context.close()

    def test_only_single_search_button_on_page(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """頁面上只保留單一搜尋按鈕，不可出現雙搜尋入口。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            expect(page.locator(open_selector)).to_have_count(1)
            expect(page.locator(open_selector)).to_be_visible()
            assert errors == []
        finally:
            page.context.close()

    def test_chart_remains_pinned_across_judgment_tab_switches(
        self, browser, static_server, filename, viewport, open_selector
    ):
        """切換下方判斷分頁（AI 決策 / 五檔資金 / 籌碼）時，K 線圖表必須持續釘選可見。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            chart = page.locator("#m-chart, #superchart-canvas")
            expect(chart).to_be_visible()

            if filename == "tres_viae_mobile_embed.html":
                tab_selectors = [
                    '[data-testid="judge-tab-orderbook"]',
                    '[data-testid="judge-tab-chips"]',
                    '[data-testid="judge-tab-ai"]',
                ]
            elif viewport[0] < 768:
                tab_selectors = [
                    '[data-testid="judge-tab-orderbook"]',
                    '[data-testid="judge-tab-chips"]',
                    '[data-testid="judge-tab-ai"]',
                ]
            else:
                tab_selectors = [
                    '[data-action="set-bottom-tab"][data-tab="news"]',
                    '[data-action="set-bottom-tab"][data-tab="company"]',
                    '[data-action="set-right-tab"][data-tab="chips"]',
                    '[data-action="set-right-tab"][data-tab="ai"]',
                ]

            ind_chart = page.get_by_test_id("pinned-indicator-canvas")
            expect(ind_chart).to_be_visible()

            for sel in tab_selectors:
                page.locator(sel).first.click()
                expect(chart).to_be_visible()
                expect(ind_chart).to_be_visible()
                box = chart.bounding_box()
                ibox = ind_chart.bounding_box()
                assert box is not None and ibox is not None
                assert box["width"] >= 200 and box["height"] >= 90
                assert ibox["width"] >= 200 and ibox["height"] >= 30
                assert box["y"] + box["height"] <= ibox["y"] + 1

            assert errors == []
        finally:
            page.context.close()
