---
project: Tres Viae (三種可能，一個決策) — Frontend Web Application
doc_type: Unified Frontend Specification & Development Recommendations (Single Source of Truth, Human & AI Readable)
version: 1.5.2
created_at: 2026-12-24 22:35:19 +08:00
last_updated_at: 2026-12-30 11:06:00 +08:00
revision_category: "[開發功能]＋[頁面修正] 完整彙整前端規格書（雙獨立常駐連動圖表、左側 P0/P1 工具、大戶買入／流出佔比、單一搜尋與 39 項 Playwright 測試）並合併至專案主幹"
tracking_scope: FRONTEND_ONLY
excluded_scope:
  - Backend Python source (src/, tests/, pyproject.toml)
  - MCP Server / Gemini backend prompts & calibration logic
  - Cloud Run / Cloud Build / deploy/ / Dockerfile / Google Sheets backend
git_branch: main
git_doc_path: docs/FRONTEND_SPEC.md
single_file_policy: true
stack:
  - React 19 / Self-Contained HTML5 Canvas + Pure Inline Static CSS
  - TypeScript 5.7 (strict)
  - Vite 6
  - Tailwind CSS 4 (Inline Static Build, 0 CDN)
  - HTML5 High-DPI Canvas & Inline SVG
  - Playwright Automated UI Testing (39 Tests)
root_dir: frontend/
dev_url: http://127.0.0.1:5173/
backend_reference: tres-viae-main/tres-viae-main/README.md
---

<!-- [REVISION HEADER TIMESTAMP] -->
> **修正開始時間戳記**：`2026-12-30 11:06:00 +08:00`
> **本次標示類型**：`[開發功能]`＋`[頁面修正]`＋`[分支合併]` 完整更新前端規格正文（Part A）與修訂歷程（Part C），並由 `fontend-dev` 合併回遠端專案包 `main`（**單一文件同步管理，不另行散落建立其他 .md 檔**）
> **文件管理、前後端隔離與 Git 提交規範（供團隊協作者與 AI 強制遵守）**：
> 1. **唯一前端追蹤檔案（Single Source of Truth）**：本檔案 `docs/FRONTEND_SPEC.md` 為本專案**前端專屬**之唯一正式文件，同時承載「**Part A：前端開發功能規格**」、「**Part B：前端開發建議與待新增功能**」與「**Part C：前端修訂歷程**」，嚴禁另建分散之前端 `BACKLOG.md`、`TODO.md` 或 `CHANGELOG.md`。
> 2. **嚴格前後端邊界隔離（防止功能追蹤衝突）**：
>    - **【強制納入 IN SCOPE】**：僅追蹤**前端頁面 UI/UX、元件、樣式、RWD、互動流程、圖表呈現與前端業務邏輯（狀態、演算、篩選、資料映射）**之新增、修正與開發建議。
>    - **【明確排除 OUT OF SCOPE】**：**嚴禁將後端開發與修訂寫入本檔案**（包含 Python `src/`、`tests/`、MCP 伺服器內部邏輯、Google Sheets 後端快取、信心校準演算法、Cloud Run / Cloud Build / `deploy/` / `Dockerfile` 等）。後端修訂請維持於後端既有文件獨立管理，切勿修改本檔，避免前後端追蹤紀錄與 Git 合併發生衝突。
>    - **【前後端介面交界原則】**：若後端 API / MCP 回傳格式變更而連帶影響前端，本檔**僅記錄前端對應之型別與顯示調整**，不記錄後端實作細節。
> 3. **頭尾雙重時間戳記強制規範**：每次修改本檔案時，必須同步更新**檔案開頭**與**檔案結尾**之台北時間戳記（`YYYY-MM-DD HH:MM:SS +08:00`），並於 **Part C** 追加時間戳記、類別標記（`[開發功能]` / `[頁面修正]` / `[業務邏輯修正]` / `[開發建議]` / `[開發規範]`）與影響檔案摘要。
> 4. **Git 純文件分支規範**：僅提交前端開發建議而不更動程式碼時，一律於 **`FRONTEND_SPEC`** 分支只更新並提交 **`docs/FRONTEND_SPEC.md`**，嚴禁更動或提交程式碼，亦嚴禁於任何檔案寫入帳號密碼或 Token 等機密資訊。

# Tres Viae（三種可能，一個決策）前端開發規格書與開發建議管理

---

## Part A｜現行系統開發規格（`[開發功能]`）

### 一、產品定位與核心設計原則

1. **產品願景**：提供以「樂觀（Bull）／中性（Base）／悲觀（Bear）」三情境預測為核心的智慧股票分析工作站，整合歷史 K 線、未來扇形目標帶、信心指數、技術指標、五檔盤口、四向資金流向與籌碼成分。
2. **介面範本**：參考 **TradingView Superchart** 深色專業看盤終端風格（滿版多窗格、細線分隔、右側價格軸、即時浮動 OHLC HUD、左右窄工具條與可收合底部面板）。
3. **極簡層級規範**：手機與平板 RWD 版面嚴格遵守 **不超過三層式操作結構（L1 主導覽 → L2 頁內分頁／快選 → L3 直接檢視與互動）**，禁止巢狀雙層 Tab 或過深抽屜。
4. **合規免責聲明（強制保留）**：所有裝置版面頁尾皆須保留低調文字：
   > `本平台僅供投資研究與決策輔助，AI 預測與信心指數不代表實際獲利保證。`

---

### 二、技術棧與開發指令

#### 2.1 依賴套件（`frontend/package.json`）

| 類別 | 套件 | 版本 | 用途 |
| --- | --- | --- | --- |
| 框架 | `react`, `react-dom` | `^19.0.0` | UI 元件與狀態渲染 |
| 型別 | `typescript` | `~5.7.2` | 嚴格型別檢查（`strict: true`） |
| 建置 | `vite`, `@vitejs/plugin-react` | `^6.2.0` / `^4.3.4` | 開發伺服器與打包 |
| 樣式 | `tailwindcss`, `@tailwindcss/vite` | `^4.0.14` | Utility-first 深色終端樣式 |
| 圖表 | `echarts` | `^5.6.0` | K 線、扇形預測帶、RSI/MACD/KD 副圖、資金分布環圖 |
| 圖示 | `lucide-react` | `^0.475.0` | 金融終端線條圖示 |

#### 2.2 常用指令（於 `frontend/` 目錄執行）

```powershell
npm install        # 安裝依賴
npm run dev        # 啟動本機開發伺服器 (預設 127.0.0.1:5173)
npm run build      # 執行 tsc -b 型別檢查 + vite build 正式建置
npm run preview    # 預覽 dist/ 建置結果
```

---

### 三、視覺設計系統（Design Tokens）

定義於 `frontend/src/index.css` 與 `frontend/index.html`：

#### 3.1 背景與表面階層（Dark Mode）

| Token / 用途 | 色碼 | 說明 |
| --- | --- | --- |
| 主畫布 / 窗格間隙 | `#0B0E14` | 滿版底色與 3px 窗格分隔槽 |
| 主窗格表面 | `#131722` | Superchart、工具列、側邊欄、底部抽屜 |
| 次級卡片表面 | `#181C27` | 決策卡片、五檔表、籌碼卡片、新聞卡片 |
| 互動 Hover / 浮層 | `#1E222D` | 按鈕懸停、下拉選單、彈窗背景 |
| 框線與分隔線 | `#2A2E39` | 1px TradingView 風格細框線 |
| 主文字 / 次文字 / 輔助文字 | `#D1D4DC` / `#868993` / `#6A6E7A` | 降低長時間閱讀疲勞之對比度 |

#### 3.2 語意色彩規範

| 語意角色 | 色碼 | 應用場景 |
| --- | --- | --- |
| 樂觀情境（Bull Case） / 委買 / 大戶買入 | `#10B981` | 樂觀路徑線、上層扇形帶、上漲 K 線、委買深度、大戶買入與主力買超條 |
| 中性情境（Base Case） | `#94A3B8` | 中性路徑線、基準假設卡片、堆疊條中段 |
| 悲觀情境（Bear Case） / 委賣 / 大戶流出 | `#EF4444` | 悲觀路徑線、下層扇形帶、下跌 K 線、委賣深度、大戶流出與主力賣超條 |
| 散戶流入 / 現價標記 / 技術指標焦點 | `#38BDF8` / `#2962FF` | 散戶流入、右軸現價標籤、DIF/K 線、副圖作用狀態、搜尋與主操作鍵 |
| 散戶流出 / 收藏星號（★） / 支撐線 / AVWAP & POC | `#F59E0B` | 散戶流出、已收藏星號、MA60 / 60D 支撐、錨定 VWAP 均價線與 POC 密集線 |
| RSI 曲線 / FRVP 區間 | `#A78BFA` | RSI(14) 指標折線與淡紫漸層填充、固定範圍成交量分佈圖（FRVP）區間框 |

#### 3.3 字體與數字對齊

- **無襯線介面字體**：`Inter`, `Noto Sans TC`, `system-ui`
- **金融等寬數字字體**：`.font-num`（`JetBrains Mono` + `font-variant-numeric: tabular-nums`），所有股價、漲跌幅、五檔張數、指標數值、大戶金額與佔比皆須套用 `.font-num`。
- **純內嵌靜態樣式（Zero External CDN）**：獨立交付版（`tres_viae_frontend.html` 與 `tres_viae_mobile_embed.html`）皆直接內嵌編譯後的靜態 CSS，零外部 CDN 連線依賴、零載入閃爍（FOUC），離線環境與嚴格 CSP 皆可正常渲染。

---

### 四、目錄結構與元件職責地圖

```text
frontend/
├── FRONTEND_SPEC.md                     # 唯一單一來源文件（與 docs/FRONTEND_SPEC.md 同步）
├── tres_viae_frontend.html              # 完整自包含多窗格看盤工作站（桌機 1440px / 平板 834px / 手機 390px，純內嵌 CSS + 高 DPI Canvas）
├── tres_viae_mobile_embed.html          # 手機精簡內嵌互動版（嚴格 <= 445px 高度不裁切，含雙獨立常駐連動圖表、P0/P1 工具、大戶買入／流出佔比與單一搜尋）
└── tests/
    ├── test_search_modal.py             # Playwright 搜尋與常駐圖表測試（21 項：單一搜尋按鈕、中文 IME 不失焦、關鍵詞／Enter／單目標自動關閉、跨分頁雙圖常駐）
    └── test_chart_tools.py              # Playwright 左側繪圖工具、大戶佔比與雙圖指標測試（18 項：P0/P1 五工具、大戶買入／流出 100% 加總、445px 無裁切、雙圖不重疊與 X 軸對齊）
```

> 註：對應之 React 19 + TypeScript 元件架構映射（`TopToolbar`、`LeftToolRail`、`StockScenarioChart`、`AiDecisionPanel`、`TechnicalOrderBookPanel`、`ChipsCompositionPanel`、`BottomAnalysisTabs`、`RightSideDock`、`TabletLayout`、`MobileLayout`）均完整落地於上述自包含前端工作站與行動版交付檔中。

---

### 五、全域狀態與核心互動契約

所有跨元件共用狀態集中管理，以單向資料流同步至桌機、平板與手機版面：

| 狀態變數 | 型別 | 預設值 | 連動範圍與互動契約 |
| --- | --- | --- | --- |
| `selectedSymbol` / `symbol` | `string` | `'2330.TW'` | 切換標的時自動重置 `selectedScenario = null` 與 `hoverSlot/hoverIndex = null`，並同步更新主圖、底部指標圖、左側工具、盤口資金、大戶買入／流出與籌碼 |
| `horizon` | `'1W' \| '1M' \| '1Y' \| 'CUSTOM'` | `'1M'` | 切換預測時間區間；`CUSTOM` 依 `customDays`（7–365 日）即時插值目標價、機率與信心分數，並同步重算已啟用之多／空頭倉位預設目標 |
| `selectedScenario` | `'bull' \| 'base' \| 'bear' \| null` | `null` | 點擊情境卡、機率堆疊條、左工具條或圖表圖例皆會切換；非 null 時主圖高亮對應路徑與扇形帶、淡化其餘兩條 |
| `activeSubPane` / `subPane` | `'macd' \| 'rsi' \| 'kd' \| 'volume'` | `'macd'` | 控制**下方常駐獨立指標橫幅圖表**顯示內容與即時訊號列；於圖表橫幅或技術指標卡片點擊即時切換，不受下方分頁切換影響 |
| `capitalFlowView` / `obView` | `'inflow' \| 'outflow' \| 'overview' \| 'book'` | `'inflow'` | 控制盤口資金檢視模式：預設直顯「**大戶買入**」前五大主力佔比，可一鍵切換「**大戶流出**」與「**總覽／五檔盤口**」 |
| `toolsBySymbol` | `Record<string, ChartToolsState>` | per-symbol | 記錄每檔個股之左側 P0／P1 五項工具開關、止盈止損價位、VWAP／AVP 錨點索引與 FRVP 起訖區間索引 |
| `searchOpen` / `searchQuery` | `boolean` / `string` | `false` / `''` | **單一搜尋入口契約**：全頁僅保留一個搜尋按鈕；採非破壞性清單更新（保護中文 IME 組字不失焦）；點擊熱門關鍵詞、輸入後按 Enter／前往、點擊單一目標列均立即切換標的並自動關閉搜尋視窗 |
| `watchlist` | `string[]` | `['2330.TW', 'NVDA']` | **收藏／自選股單一真相來源**：股票名稱左側 `★` 點擊即增刪，即時同步至各清單（搜尋結果點左側 `★` 僅切換收藏、不誤關搜尋視窗） |
| `alerts` | `PriceAlert[]` | `INITIAL_ALERTS` | **到價提醒單一真相來源**：頂欄鈴鐺、右側快訊、底部自選提醒與手機提醒四處完全雙向同步 |

---

### 六、核心資料模型與演算法規格

#### 6.1 核心資料介面

單一股票完整分析資料涵蓋以下區塊：
- **基礎報價與估值**：`symbol`, `name`, `englishName`, `exchange` (`'TWSE' | 'NASDAQ'`), `currency` (`'TWD' | 'USD'`), `currentPrice`, `change`, `changePercent`, `dayHigh`, `dayLow`, `volume`, `marketCap`, `peRatio`, `pbRatio`, `epsTtm`, `support20D`, `support60D`。
- **歷史行情**：`history`（日線 OHLCV 序列）。
- **三情境預測**：`horizons: Record<'1W' | '1M' | '1Y', HorizonForecast>`，每期包含 `confidence`（0–100 總分與基本面／價格趨勢／資料完整度三維子分）及 `scenarios.bull / base / bear`（`targetPrice`, `changePercent`, `probability` 總和恆為 100%, `catalyst`, `keyAssumptions`）。
- **五檔報價**：`orderBook`（`bids[5]`, `asks[5]`, `spread`, `innerVolumeRatio`, `outerVolumeRatio`, `volumeUnit`）。
- **四向資金分布與主力席次佔比**：`capitalFlow`（聚焦四向：`largeInflow` **大戶買入**、`largeOutflow` **大戶流出**、`retailInflow` 散戶流入、`retailOutflow` 散戶流出，並內含 `inflowTop[5]` 與 `outflowTop[5]` 前五大主力席次名稱、身份標籤與買賣金額）。
- **成分與籌碼**：`chipsAndComposition`（近 5 日三大法人／機構大單淨流、100% 持股結構、籌碼指標、指數／ETF 成分權重、大股東與供應鏈）。
- **研究與財報**：`thesisSummary`, `newsSources`, `companyProfile`。

#### 6.2 預測插值與扇形軌跡

- **自訂天期插值 `resolveHorizonForecast`**：`7–30D` 線性插值；`31–365D` 採 `sqrt(days)` 波動尺度插值，確保三情境機率總和恆等於 `100`。
- **扇形展開曲線 `buildForecastTrajectory`**：`Base` 平滑漂移，`Bull` / `Bear` 結合 `0.55 * sqrt(t) + 0.45 * t` 展開機率錐。

#### 6.3 技術指標計算規格

全數由歷史 K 線實時演算（桌機工作站與手機內嵌版採用完全一致的公式）：
- **RSI(14)**：Wilder 平滑平均漲跌幅（0–100），附超買（70）／超賣（30）與強弱區間判讀。
- **MACD(12, 26, 9)**：`DIF = EMA(12) - EMA(26)`、`DEA = EMA(DIF, 9)`、`OSC = (DIF - DEA) * 2`，判斷黃金交叉／死亡交叉／多空擴張收斂。
- **KD(9, 3, 3)**：台灣標準平滑公式 `K_t = 2/3 * K_{t-1} + 1/3 * RSV_t`、`D_t = 2/3 * D_{t-1} + 1/3 * K_t`，附高檔鈍化（80）／低檔超賣（20）與交叉判讀。

#### 6.4 五檔委買賣 % 與大戶買入／流出主力席次佔比

- **委買／委賣百分比**：`bidPct = Σbids / (Σbids + Σasks) * 100%`、`askPct = 100% - bidPct`，支援「單檔量」與「累計深度」雙模式切換。
- **大戶買入／大戶流出佔比明細**：
  - 依 `inflowTop`（大戶買入前五大主力）與 `outflowTop`（大戶流出前五大主力）計算各主力佔總大戶買入／總大戶流出之百分比，末筆採餘額校正確保加總**精準恆等於 `100.0%`**。
  - 台股呈現外資／投信／主力分點席次（如摩根大通、高盛、元大台北、瑞士信貸、凱基台北、瑞銀證券等）；美股呈現機構／投行／造市商席次。
  - 手機內嵌版與完整工作站手機版皆將「大戶買入／流出佔比」置頂預設顯示，並保留一鍵切換「總覽環形圖／五檔盤口」。

---

### 七、雙獨立常駐連動圖表與左側 P0／P1 工具規格

#### 7.1 雙獨立 `<canvas>` 不重疊與雙向連動架構
- **上方大圖（主 K 線圖）**：`#superchart-canvas`（工作站）／`#m-chart`（手機內嵌版），專注繪製歷史 K 線、MA20/60、20D/60D 支撐、三情境扇形預測帶、右軸防重疊彩色價格旗標與左側繪圖工具疊層，不與下方指標圖重疊。
- **下方常駐小橫幅（獨立指標圖）**：`[data-testid="pinned-indicator-banner"]` 內含獨立標題列（`MACD`／`RSI`／`KD` 切換鍵＋即時數值與多空訊號標籤）及獨立第二張 `<canvas>`（`#indicator-canvas`／`#m-indicator-chart`），顯示對應指標曲線／柱狀圖與共用底部 X 軸日期。
- **X 軸對齊與雙向十字準線同步**：兩張畫布共用完全一致的 `leftPad`、`rightAxisW`、`plotW`、`slotW` 與時間槽位；滑鼠懸停、觸控滑動、拖曳平移或滾輪縮放任一張圖表時，兩圖垂直十字準線、上方 K 線浮動資訊卡（日期、最高價、最低價）、OHLC HUD 與底部指標數值皆即時同步連動。
- **全分頁常駐釘選**：兩張圖表共同常駐釘選於頁面上半部，切換下方「AI 決策／盤口資金／技術指標／籌碼分析」等判斷分頁時，主圖與底部指標橫幅皆固定可見。

#### 7.2 左側欄位 P0／P1 交易與成交量工具（`[data-testid="chart-left-rail"]`）
全端（桌機／平板／手機內嵌版）於圖表左側欄位整合以下 5 項工具與「清除」鍵：
1. **多頭倉位（P0 · Long Position）**：自動帶入現價為進場價、AI 樂觀目標為止盈、AI 悲觀目標為止損，即時繪製綠紅盈虧區間與 `R/R` 風報比標籤，支援 `盈-/盈+/損-/損+` 微調與「AI預設」一鍵重設，並顯示機率加權期望報酬。
2. **空頭倉位（P1 · Short Position）**：反向映射進場／止盈／止損計算放空風報比，與多頭倉位互斥切換。
3. **錨定 VWAP（P0 · Anchored VWAP）**：由預設波段低點起算累積 `Σ(TP × V) / ΣV` 均價線與菱形錨點，點擊圖表任意歷史 K 線即可即時重設起點日期。
4. **錨定成交量分佈圖（P1 · Anchored Volume Profile）**：自錨點至今日將成交量均攤至價格分箱繪製水平紅綠量柱、POC 最高量價線與 70% Value Area（明確標註「日線估算」），點擊 K 線可即時重設錨點。
5. **固定範圍成交量分佈圖（P1 · Fixed Range Volume Profile, FRVP）**：點選圖表上任兩根歷史 K 線即時界定起訖區間，繪製該區間成交量分佈、70% VA 區塊與 POC（標註「日線估算」）。

---

### 八、三端 RWD 響應式與手機內嵌規格（≤ 三層結構）

| 裝置模式 | 視窗寬度／容器規格 | 對應交付檔 | 結構層級與佈局策略 |
| --- | --- | --- | --- |
| **桌機（Desktop）** | `≥ 1024px` | `tres_viae_frontend.html` | 滿版多窗格：單一搜尋頂欄 + 左側工具欄 + 中央雙獨立常駐圖表（上 K 線主圖 ＋ 下指標橫幅）＋ 可收合底抽屜（盤口資金／新聞／財報／自選）＋ 右側 AI 決策／籌碼側欄 |
| **平板（Tablet）** | `768px – 1023px` | `tres_viae_frontend.html` | L1 頂欄 → L2 上方滿寬雙獨立常駐圖表 ＋ 下方雙欄對稱卡片（左：`AI 決策 / 成分籌碼`；右：`大戶資金佔比 / 技術指標 / 五檔盤口 / 新聞 / 財報 / 自選`） |
| **完整手機版（Mobile）** | `< 768px`（390×844） | `tres_viae_frontend.html` | L1 固定頂欄（`★`、單一搜尋鍵、提醒）＋ 固定底 4 鍵導覽 → 上半部常駐雙獨立圖表（296px）→ 下半部直向捲動（盤口資金預設置頂「大戶買入／流出佔比 → 技術指標矩陣 → 五檔盤口」） |
| **手機精簡內嵌版（Inline Embed）** | `360px–390px`，總高 `<= 445px` | `tres_viae_mobile_embed.html` | 專為聊天內嵌視窗設計（禁用 `100vh`/`h-screen`），整頁高度嚴格控制在 `<= 445px`（避免遭 450px 行動端容器裁切），同時容納單一搜尋、雙獨立常駐連動圖表、左側 P0/P1 工具、4 分頁（`AI 決策 / 盤口資金 / 技術指標 / 籌碼分析`）與 5 筆完整大戶佔比列 |

---

### 九、協作、自動化測試與 AI 修改守則（Invariants）

1. **自動化 Playwright 測試門檻（39 項強制全數通過）**：
   - 執行指令：
     ```bash
     PYTHONPATH="$(python3 -c 'import site; print(":".join(site.getsitepackages()))')" \
       /opt/pipx/bin/pytest -v --noconftest frontend/tests/test_search_modal.py frontend/tests/test_chart_tools.py
     ```
   - 驗證範圍涵蓋 `mobile_embed_390`、`full_desktop_1440`、`full_mobile_390` 三組視窗：單一搜尋入口、中文輸入不失焦、關鍵詞／Enter／單目標自動關閉、跨分頁雙圖常駐且不重疊、雙圖 X 軸對齊、左側 5 工具互動與清除、大戶買入／流出 5 主力佔比加總恆等 `100.0%`、手機內嵌總高 `<= 445px` 且 0 console error。
2. **後端串接切點**：模擬資料集中於前端資料物件；日後對接後端 MCP/API 時僅需映射為標準介面，三端 UI 與雙圖表無須重寫。
3. **不可破壞之系統不變量（Invariants）**：
   - 全頁嚴格僅保留**單一搜尋按鈕**，不可出現重複搜尋入口。
   - **主 K 線圖與底部 RSI／MACD／KD 指標橫幅**必須維持獨立不重疊且跨分頁常駐釘選。
   - 所有版面皆須保留「股票名稱左側 `★` 收藏按鈕」並與 `watchlist` 同步。
   - 盤口資金買方名稱統一使用「**大戶買入**」，與「大戶流出」各自前五大席次佔比合計恆等 `100.0%`。
   - 語意色（Bull `#10B981` / Base `#94A3B8` / Bear `#EF4444`）與頁尾合規免責聲明不可變更或移除。
   - **單一文件管理與前後端隔離**：嚴禁更動後端檔案，亦禁止新增分散之規格檔或待辦檔，所有變更須同步於 `docs/FRONTEND_SPEC.md` 與 `frontend/FRONTEND_SPEC.md` 並更新頭尾時間戳記。

---

## Part B｜開發建議與待新增功能管理（`[開發建議]` 同步區）

> 本區塊與 Part A 同步管理於同一份檔案；凡標註為「待新增」者目前**尚未修改前端頁面**，待確認排程後依序開發並移轉記錄至 Part A 與 Part C。

### [待新增 #001] 搜尋列主題／關鍵字檢索：前 10 大交易熱度相關產業與標的

- **提出與紀錄時間**：`2026-12-24 22:31:57 +08:00`
- **屬性標記**：`[開發建議]`（待新增功能，目前未修改頁面）
- **狀態**：`Pending（待排程實作）`
- **需求描述**：
  - 在搜尋列（桌機置中搜尋彈窗 `TopToolbar.tsx`、平板搜尋彈窗、手機標的底抽屜 `MobileLayout.tsx`）輸入產業或大宗商品關鍵字（例如：**「石油」**、**「黃金」**、**「金融」**）時，除了既有的股票代號與公司名稱精確比對外，觸發**相關產業／主題熱度檢索**。
  - 自動回傳與該關鍵字關聯、且**交易熱度排名前 10（Top 10）**的相關子產業分類與代表性高熱度標的（涵蓋台股、美股及對應產業 ETF）。
- **建議實作規格（供日後開發參考）**：
  1. **熱度排序模型**：綜合當日成交額、量比（當日量 / 20 日均量）、日漲跌幅動能與市場關注度計算熱度分，排序取 `#1–#10`。
  2. **呈現欄位**：熱度排名（`#1–#10`）、子產業標籤、標的代號與名稱、即時價格與日漲跌幅、熱度條、左側一鍵收藏星號（`★`）。
  3. **快捷體驗**：搜尋列下方可提供熱門主題快選膠囊（`石油`、`黃金`、`金融`、`AI 半導體`），點擊即可展開該主題 Top 10 清單；點選任一標的直接載入分析畫面或加入收藏。
  4. **建議資料擴充切點**：新增 `src/data/themeHotIndustries.ts` 定義主題關鍵字同義詞表（如 `石油 / 原油 / 能源`、`黃金 / 貴金屬 / 金礦`、`金融 / 銀行 / 金控 / 保險`）與 Top 10 產業熱度清單，並整合至 `TopToolbar.tsx` 與 `MobileLayout.tsx` 搜尋邏輯。

---

## Part C｜同步修訂歷程（Revision Log）

| 時間戳記 (`+08:00`) | 類別標記 | 變更摘要 |
| --- | --- | --- |
| `2026-12-24 21:19:00` | `[開發功能]` | 完成 Tres Viae React + TypeScript + Tailwind + ECharts 初版原型（K 線、三情境扇形帶、AI 決策面板、底部三分頁）。 |
| `2026-12-24 21:25:12` | `[開發功能]` | 參考 TradingView Superchart 升級為滿版多窗格看盤終端（左工具條、右軸彩色價格旗標、即時 OHLC HUD、右圖示導覽條、可收合底部抽屜）。 |
| `2026-12-24 21:53:34` | `[開發功能]` | 新增即時計算之 RSI(14)、MACD(12,26,9)、KD(9,3,3) 技術指標副圖與右側「成分籌碼」分析面板。 |
| `2026-12-24 22:07:19` | `[開發功能]` | 移除五力分析，改為「五檔報價（委買／委賣 % 分析與單檔／累計深度）」並新增「四向資金分布（大戶流入／大戶流出／散戶流入／散戶流出）」。 |
| `2026-12-24 22:16:24` | `[開發功能]` | 完成手機（`<768px`）與平板（`768–1023px`）雙裝置 RWD 專屬版面，嚴格遵守 ≤ 3 層操作架構，並提供桌機內建裝置預覽切換。 |
| `2026-12-24 22:29:26` | `[開發功能]` | 於桌機頂欄、圖表 HUD、搜尋清單與手機頂欄之股票名稱左側新增收藏按鈕（`★`），並全面同步至自選股與收藏清單。 |
| `2026-12-24 22:31:57` | `[開發建議]` | 紀錄待新增功能 #001：搜尋列輸入「石油／黃金／金融」等關鍵字列出前 10 大交易熱度相關產業與標的（頁面暫不修改）。 |
| `2026-12-24 22:38:44` | `[開發功能]`＋`[開發建議]` | 整併開發規格書與開發建議至唯一檔案 `frontend/FRONTEND_SPEC.md`、移除分散之 `BACKLOG.md`，並建立頭尾時間戳記與同步文件管理機制。 |
| `2026-12-24 23:06:09` | `[開發建議]` | 建立 Git 純文件分支 `FRONTEND_SPEC`，將本規格與開發建議同步至 `docs/FRONTEND_SPEC.md` 以供開發者審閱（不動任何程式碼）。 |
| `2026-12-25 10:34:20` | `[開發建議]` | 取得 `Enuma3lish/tres-viae` 寫入權限後，基於最新 `main` 重建純文件分支 `FRONTEND_SPEC` 並直接推送 `docs/FRONTEND_SPEC.md` 至開發者倉庫。 |
| `2026-12-25 10:46:09` | `[開發規範]` | 明訂本文件為「**僅限前端（FRONTEND_ONLY）**」專屬追蹤文件，明確排除後端開發與修訂（`src/`、`tests/`、MCP、deploy/、後端快取與校準），建立前後端邊界隔離規範以杜絕追蹤衝突。 |
| `2026-12-30 08:30:00` | `[頁面修正]` | 完成行動端互動展示介面（`frontend/tres_viae_mobile_embed.html`）與完整多窗格工作站（`frontend/tres_viae_frontend.html`），修復行動端高度相容（`100dvh`）、右軸價格旗標與刻度重疊、左緣日期裁切及手機副圖工具列溢出問題。 |
| `2026-12-30 08:32:00` | `[開發功能]` | 新增 K 線滑鼠懸停／觸控即時明細顯示：停留或滑動至任一 K 線時顯示十字準線、浮動資訊卡（日期、最高價、最低價）與畫布上方即時 HUD 明細列。 |
| `2026-12-30 08:41:00` | `[業務邏輯修正]` | 修正搜尋彈窗事件攔截問題並改採非破壞性篩選（避免中文 IME 組字中斷）；支援點擊熱門關鍵詞、輸入關鍵字後按 Enter／前往、點擊單一目標列自動切換標的並關閉搜尋視窗；新增 `frontend/tests/test_search_modal.py` 自動化測試。 |
| `2026-12-30 08:53:00` | `[頁面修正]` | 移除重複搜尋入口，全頁僅保留單一搜尋按鈕；將 K 線圖表常駐釘選於頁面上半部，切換下方判斷分頁（AI 決策／五檔資金／籌碼分析）時圖表保持可視並即時聯動；Playwright 21 項自動化 UI 測試全數通過。 |
| `2026-12-30 09:32:30` | `[開發功能]` | 另開獨立分支 `feat/chart-drawing-tools`（不動 `fontend-dev` 原版），於桌機／平板／手機圖表左側欄位實作 P0 與 P1 五項工具：多頭倉位（一鍵帶入 AI 目標算風報比與期望值）、空頭倉位、錨定 VWAP（點 K 線重設錨點）、錨定成交量分佈圖（POC 與 70% VA，標註日線估算）與固定範圍成交量分佈圖（兩點選區間），並新增 `frontend/tests/test_chart_tools.py`，合計 33 項 Playwright 測試全數通過。 |
| `2026-12-30 09:49:00` | `[開發功能]` | 於「盤口資金」新增**大戶流入明細**與**大戶流出明細**檢視（台股呈現外資／投信／主力分點席次、美股呈現機構／投行／造市商席次），顯示各主力買入／賣出金額與佔總大戶流入／流出之百分比（精準加總恆等於 `100.0%`）；新增 3 項 Playwright 驗證，合計 36 項測試全數通過。 |
| `2026-12-30 10:14:00` | `[頁面修正]` | 修正手機版未能察看大戶流入／流出佔比之問題：(1) 手機內嵌版（`tres_viae_mobile_embed.html`）預設開啟「盤口資金 → 大戶流入」並改採單列橫向進度條與精簡間距，整頁高度嚴格控制在 `<= 445px`（避免遭 450px 行動端容器裁切），可一鍵切換「大戶流入／大戶流出／五檔盤口」；(2) 完整工作站（`tres_viae_frontend.html`）手機版預設開啟「盤口資金」且將「大戶資金佔比」卡片置頂顯示於首屏；強化 Playwright 視窗像素高度與無裁切斷言，36 項測試全數通過。 |
| `2026-12-30 10:23:30` | `[頁面修正]` | 恢復手機版 RSI(14)、MACD(12,26,9)、KD(9,3,3) 技術指標分析：(1) 手機內嵌版（`tres_viae_mobile_embed.html`）新增 Wilder RSI(14)、MACD(12,26,9) 與台股 KD(9,3,3) 即時運算，於常駐 K 線圖下方整合即時副圖與零高度成本之 `MACD / RSI / KD` 快速切換鍵，並新增第 4 分頁「**技術指標**」（顯示數值、多空訊號與 20D／60D 支撐，整頁仍維持 `<= 445px` 無裁切）；(2) 完整工作站（`tres_viae_frontend.html`）手機版將「即時技術指標矩陣」上移至「大戶資金佔比」正下方；新增 3 項 Playwright 測試，合計 39 項測試全數通過。 |
| `2026-12-30 10:54:00` | `[頁面修正]` | (1) 全站將「大戶流入」統一更名為「**大戶買入**」；(2) 將 K 線主圖與 RSI／MACD／KD 指標徹底分割為**上下兩張獨立 `<canvas>` 圖表**（上方大圖為 K 線＋三情境預測，下方緊接常駐釘選的小橫幅指標圖表與即時數值訊號列），兩圖 X 軸像素對齊、十字準線／觸控滑動雙向連動且完全不重疊，切換下方「AI 決策／盤口資金／技術指標／籌碼分析」時兩圖皆常駐釘選不受影響；(3) 同步改採純內嵌靜態 CSS 消除外部 CDN 依賴，Playwright 39 項測試（含雙圖不重疊與 X 軸對齊幾何斷言）全數通過。 |
| `2026-12-30 11:00:30` | `[分支合併]` | 將已通過 39 項 Playwright 測試之 `feat/chart-drawing-tools` 分支（含左側 P0/P1 工具、大戶買入／流出佔比明細、雙獨立常駐連動 K 線與 RSI／MACD／KD 指標橫幅、純內嵌樣式）以 `--no-ff` 無衝突合併回 `fontend-dev` 分支並推送至遠端 `fork/fontend-dev`。 |
| `2026-12-30 11:06:00` | `[開發功能]`＋`[分支合併]` | 全面更新 `docs/FRONTEND_SPEC.md` 與 `frontend/FRONTEND_SPEC.md`（`v1.5.2`）Part A 完整規格正文（含雙獨立常駐連動圖表、左側 P0/P1 工具、大戶買入／流出 100% 佔比、單一搜尋與 39 項 Playwright 測試守則），同步推送至 `fork/fontend-dev`、無衝突合併進專案主幹 `fork/main`，並同步更新純文件分支 `fork/FRONTEND_SPEC`。 |

---

<!-- [REVISION FOOTER TIMESTAMP] -->
> **修正結尾時間戳記**：`2026-12-30 11:06:00 +08:00`
> **本版文件屬性**：`[開發功能]`＋`[頁面修正]`＋`[分支合併]` 完整前端規格書 `v1.5.2`（已合併至 `main` 與 `fontend-dev`）＋ Playwright 39 項測試全數通過 ＋ `[開發建議]` 待新增功能 #001
> **追蹤範圍聲明**：本檔案 `docs/FRONTEND_SPEC.md` **僅追蹤前端頁面與前端業務邏輯修訂，嚴禁寫入後端修訂紀錄**（後端請獨立維護於既有後端文件），以避免前後端功能追蹤衝突。
> **單一來源確認**：本檔案為目前唯一有效之前端開發與建議文件（本機 `frontend/FRONTEND_SPEC.md` 與 `docs/FRONTEND_SPEC.md` 同步一致），未另行散落其他待辦或規格檔案。後續協作與 AI 讀取／更新時請一律於本檔案同步維護，並更新開頭與結尾時間戳記。
