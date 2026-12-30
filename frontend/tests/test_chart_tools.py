"""Automated Playwright UI tests for P0 & P1 Chart Drawing Tools in the Left Rail.

Verifies across mobile inline widget (390x520), full workstation desktop (1440x900),
and full workstation mobile (390x844):
1. Left chart tool rail renders to the left of the K-line chart with all 5 P0+P1 tools.
2. Long Position (P0) & Short Position (P1) compute R/R, support TP/SL nudging and AI reset.
3. Anchored VWAP (P0) computes cumulative VWAP and updates anchor date when clicking a K-line.
4. Anchored Volume Profile (P1) & Fixed Range Volume Profile (P1) display POC + 日線估算.
5. Clear button turns off all active drawing tools cleanly with 0 console errors.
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

FRONTEND_DIR = Path(
    os.environ.get(
        "TRES_VIAE_ARTIFACT_DIR",
        str(Path(__file__).resolve().parent.parent),
    )
)


@pytest.fixture(scope="module")
def static_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(FRONTEND_DIR))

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
    ("filename", "viewport"),
    [
        ("tres_viae_mobile_embed.html", (390, 560)),
        ("tres_viae_frontend.html", (1440, 900)),
        ("tres_viae_frontend.html", (390, 844)),
    ],
    ids=["mobile_embed_390", "full_desktop_1440", "full_mobile_390"],
)
class TestLeftRailChartTools:
    def test_left_rail_positioned_left_of_chart_with_all_p0_p1_tools(
        self, browser, static_server, filename, viewport
    ):
        """圖表左側欄位包含全部 5 個 P0/P1 工具且位於畫布左側。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            rail = page.get_by_test_id("chart-left-rail")
            chart = page.locator("#m-chart, #superchart-canvas")
            expect(rail).to_be_visible()
            expect(chart).to_be_visible()

            for tid in ("tool-long", "tool-short", "tool-avwap", "tool-avp", "tool-frvp"):
                expect(rail.get_by_test_id(tid)).to_be_visible()

            rail_box = rail.bounding_box()
            chart_box = chart.bounding_box()
            assert rail_box is not None and chart_box is not None
            assert rail_box["x"] + rail_box["width"] <= chart_box["x"] + 2
            assert errors == []
        finally:
            page.context.close()

    def test_long_and_short_position_rr_and_nudge(
        self, browser, static_server, filename, viewport
    ):
        """P0 多頭倉位與 P1 空頭倉位自動帶入 AI 目標計算風報比，且支援微調與清除。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")

            # Activate Long Position (P0)
            page.get_by_test_id("tool-long").click()
            bar = page.get_by_test_id("tool-status-bar")
            expect(bar).to_be_visible()
            expect(bar).to_contain_text("多頭倉位")
            expect(bar).to_contain_text("R/R")

            before_text = bar.inner_text()
            bar.get_by_role("button", name="盈+").click()
            after_text = bar.inner_text()
            assert after_text != before_text

            # Reset to AI defaults
            bar.get_by_role("button", name="AI預設").click()
            assert bar.inner_text() == before_text

            # Switch to Short Position (P1)
            page.get_by_test_id("tool-short").click()
            expect(bar).to_contain_text("空頭倉位")
            expect(bar).to_contain_text("R/R")

            # Clear all tools
            page.get_by_test_id("tool-clear").click()
            expect(bar).to_be_hidden()
            assert errors == []
        finally:
            page.context.close()

    def test_anchored_vwap_renders_and_reanchors_on_kline_click(
        self, browser, static_server, filename, viewport
    ):
        """P0 錨定 VWAP 啟用後顯示均價，點擊圖表歷史 K 線可即時重設錨點日期。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")
            page.get_by_test_id("tool-avwap").click()

            bar = page.get_by_test_id("tool-status-bar")
            expect(bar).to_be_visible()
            expect(bar).to_contain_text("錨定 VWAP")

            # Click on an early historical candle on the left quarter of the canvas
            chart = page.locator("#m-chart, #superchart-canvas")
            box = chart.bounding_box()
            assert box is not None
            initial_text = bar.inner_text()
            page.mouse.click(box["x"] + box["width"] * 0.18, box["y"] + box["height"] * 0.5)
            updated_text = bar.inner_text()
            assert updated_text != initial_text
            assert errors == []
        finally:
            page.context.close()

    def test_anchored_and_fixed_range_volume_profiles(
        self, browser, static_server, filename, viewport
    ):
        """P1 錨定成交量分佈圖與固定範圍成交量分佈圖顯示 POC 與日線估算標註。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")

            # Anchored Volume Profile (P1)
            page.get_by_test_id("tool-avp").click()
            bar = page.get_by_test_id("tool-status-bar")
            expect(bar).to_be_visible()
            expect(bar).to_contain_text("POC")
            expect(bar).to_contain_text("日線估算")

            # Fixed Range Volume Profile (P1)
            page.get_by_test_id("tool-frvp").click()
            expect(bar).to_contain_text("POC")
            expect(bar).to_contain_text("日線估算")

            # Pick 2 candles on canvas to redefine fixed range
            chart = page.locator("#m-chart, #superchart-canvas")
            box = chart.bounding_box()
            assert box is not None
            page.mouse.click(box["x"] + box["width"] * 0.15, box["y"] + box["height"] * 0.5)
            expect(bar).to_contain_text("已選起點")
            page.mouse.click(box["x"] + box["width"] * 0.55, box["y"] + box["height"] * 0.5)
            expect(bar).to_contain_text("POC")

            # Clear cleanly
            page.get_by_test_id("tool-clear").click()
            expect(bar).to_be_hidden()
            assert errors == []
        finally:
            page.context.close()

    def test_major_holder_inflow_and_outflow_breakdown_sums_to_100(
        self, browser, static_server, filename, viewport
    ):
        """盤口資金預設即見大戶流入佔比且於手機視窗內不被裁切，可切換大戶流出與盤口總覽且佔比合計 100.0%。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")

            # Major-holder buy breakdown ("大戶買入") must be immediately visible on initial load
            expect(page.get_by_test_id("ob-view-inflow")).to_contain_text("大戶買入")
            panel = page.get_by_test_id("major-holders-panel")
            expect(panel).to_be_visible()
            expect(panel).to_contain_text("摩根大通")
            inflow_pcts = [
                float(t.replace("%", "").strip())
                for t in panel.get_by_test_id("holder-pct").all_inner_texts()
            ]
            assert len(inflow_pcts) == 5
            assert abs(sum(inflow_pcts) - 100.0) < 0.05

            # On mobile inline embed, verify entire widget + all 5 rows fit inside 450px height cap
            if filename == "tres_viae_mobile_embed.html":
                widget_box = page.locator("#widget").bounding_box()
                assert widget_box is not None
                assert widget_box["height"] <= 445, f"Mobile embed height {widget_box['height']}px exceeds 445px cap"
                for row in panel.get_by_test_id("holder-row").all():
                    rbox = row.bounding_box()
                    assert rbox is not None
                    assert rbox["y"] + rbox["height"] <= 450, f"Row bottom {rbox['y'] + rbox['height']}px clipped past 450px"
            elif viewport[0] < 768:
                # On full workstation mobile, major-holders panel must be surfaced at top within viewport
                for row in panel.get_by_test_id("holder-row").all():
                    rbox = row.bounding_box()
                    assert rbox is not None
                    assert rbox["y"] + rbox["height"] <= viewport[1], f"Mobile row bottom {rbox['y'] + rbox['height']}px below fold"

            # Check Large Outflow breakdown (2330.TW)
            page.get_by_test_id("ob-view-outflow").click()
            expect(panel).to_be_visible()
            expect(panel).to_contain_text("瑞銀證券")
            outflow_pcts = [
                float(t.replace("%", "").strip())
                for t in panel.get_by_test_id("holder-pct").all_inner_texts()
            ]
            assert len(outflow_pcts) == 5
            assert abs(sum(outflow_pcts) - 100.0) < 0.05

            if filename == "tres_viae_mobile_embed.html":
                widget_box = page.locator("#widget").bounding_box()
                assert widget_box is not None and widget_box["height"] <= 445

            # Switch back to overview/book cleanly
            page.get_by_test_id("ob-view-book").click()
            expect(panel).to_be_hidden()
            assert errors == []
        finally:
            page.context.close()

    def test_rsi_macd_kd_indicators_and_subpane_switching(
        self, browser, static_server, filename, viewport
    ):
        """RSI／MACD／KD 獨立成下方常駐小橫幅圖表，與主圖 X 軸對齊不重疊且不受下方分頁切換影響。"""
        page, errors = _new_page(browser, *viewport)
        try:
            page.goto(f"{static_server}/{filename}", wait_until="domcontentloaded")

            main_chart = page.locator("#m-chart, #superchart-canvas")
            ind_banner = page.get_by_test_id("pinned-indicator-banner")
            ind_chart = page.get_by_test_id("pinned-indicator-canvas")
            expect(main_chart).to_be_visible()
            expect(ind_banner).to_be_visible()
            expect(ind_chart).to_be_visible()

            # Verify two separate non-overlapping charts aligned on horizontal X-axis
            mbox = main_chart.bounding_box()
            ibox = ind_chart.bounding_box()
            assert mbox is not None and ibox is not None
            assert mbox["y"] + mbox["height"] <= ibox["y"] + 1, "Main chart and indicator chart overlap!"
            assert abs(mbox["x"] - ibox["x"]) <= 2, "Main chart and indicator chart X origin misaligned!"
            assert abs(mbox["width"] - ibox["width"]) <= 2, "Main chart and indicator chart widths misaligned!"
            assert mbox["height"] > ibox["height"], "Main chart should be larger than bottom indicator banner"

            # Verify chart sub-pane quick toggle buttons (MACD / RSI / KD) are visible & interactive
            for sp in ("subpane-macd", "subpane-rsi", "subpane-kd"):
                btn = page.get_by_test_id(sp)
                expect(btn).to_be_visible()
            page.get_by_test_id("subpane-rsi").click()
            page.get_by_test_id("subpane-kd").click()
            page.get_by_test_id("subpane-macd").click()

            # Verify bottom indicator banner stays pinned when switching lower judgment tabs
            if filename == "tres_viae_mobile_embed.html" or viewport[0] < 768:
                for tab_id in ("judge-tab-ai", "judge-tab-chips", "judge-tab-orderbook"):
                    page.get_by_test_id(tab_id).click()
                    expect(ind_banner).to_be_visible()
                    expect(ind_chart).to_be_visible()

            # On mobile embed, also check dedicated 技術指標 tab
            if filename == "tres_viae_mobile_embed.html":
                page.get_by_test_id("judge-tab-tech").click()

            tech_panel = page.get_by_test_id("tech-indicators-panel")
            expect(tech_panel).to_be_visible()
            expect(tech_panel).to_contain_text("MACD (12, 26, 9)")
            expect(tech_panel).to_contain_text("RSI (14) Wilder")
            expect(tech_panel).to_contain_text("KD (9, 3, 3)")

            page.get_by_test_id("tech-card-rsi").click()
            expect(ind_chart).to_be_visible()

            if filename == "tres_viae_mobile_embed.html":
                widget_box = page.locator("#widget").bounding_box()
                assert widget_box is not None
                assert widget_box["height"] <= 445, f"Mobile embed tech tab height {widget_box['height']}px exceeds 445px"

            assert errors == []
        finally:
            page.context.close()


