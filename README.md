# CampusCompass 2.1 校園羅盤
AI 智慧校園資訊與行動管理系統。將分散的公告轉成分類、日期候選、原文重點、待辦及行事曆事件；不需要 API Key 或資料庫。

## 安裝與啟動（Windows / macOS / Linux）
Python 3.10+。解壓縮後，用 VS Code 開啟內含 app.py 的 CampusCompass 資料夾。
```bash
python -m pip install -r requirements.txt
python app.py
```
瀏覽器開啟 http://127.0.0.1:8000/ 。保持終端機執行；Ctrl+C 停止。若開啟外層資料夾，先 `cd CampusCompass`。可選擇使用 Python 虛擬環境。

## 主要功能與操作流程
1. 貼上公告原文，按「AI 分析並加入清單」。模型分類為課業、行政、活動、資源或待確認。日期請含完整年份。
2. 閱讀原文重點、截止候選及一般日期；待辦為包含要求與動作關鍵字的原文句子，並非生成式推論。可自行新增、刪除、勾選。
3. 期限倒數以本機日期計算：0–3天紅色、4–7天橘色、其餘一般；過期灰色，完成綠色。多個期限採最近未過期者，全部過期採最後一個。每日重新開啟或回到頁面時更新。
4. 儀表板顯示總數、三天內截止、已完成、已過期；搜尋、分類、狀態篩選、收藏、期限/新增時間排序。完成公告需手動標記，不會因勾選全部待辦自動完成。
5. 月曆顯示所有辨識日期，切換月份、點選日期查看公告；確認後匯出 ICS 全天事件，可自行匯入 Outlook 等行事曆。原始分鐘與提醒須自行設定。
6. 清單、收藏、待辦進度存於同一瀏覽器 localStorage；清空需確認。舊版清單會保留，但舊公告沒有新擷取內容，需移除後重新匯入才會補上。切換瀏覽器、主機或連接埠不共用資料。

## 架構與限制
- `app.py`：Python 本機 HTTP server，GET /、POST /analyze、POST /calendar。
- `engine.py`：28 筆合成示例訓練資料，中文字元 1–3 gram TF-IDF + Logistic Regression；內部閾值 0.35 標記待確認。V2 不顯示分類分數（非準確率）。
- `index.html`：HTML/CSS/JavaScript，日期排序、月曆、儀表板、待辦管理、localStorage。使用 textContent 避免將公告當成 HTML 執行。
- Regex 日期及關鍵句擷取：不猜未提供的年份；可能漏判日期區間、語意或要求，須核對原文。日期只精確到日。
- 無外部 AI API、無跨裝置同步、無背景通知、無自動抓取校園網站；使用者已實測 V2 的 Outlook 匯入；V2.1 新標題仍需在 Outlook 複驗。無獨立真實標註資料或真人效益調查。

## 測試
```bash
python -m unittest discover -s tests -v
```
請執行上述指令取得當前測試結果。瀏覽器自動化因執行環境政策阻擋 localhost 而未通過驗收；可在自己電腦安裝 Playwright 後，在另一個終端機執行 `python -m pip install playwright`、`python -m playwright install chromium`、`python tests/browser_check.py`（先啟動伺服器）。

## GitHub 協作
組長建立公開 repo，邀請組員；各組員實際修改、測試、commit、開 PR。建議分工：分類與日期、待辦擷取、前端月曆與測試、文件。不可虛構 commit 或組員貢獻。勿上傳 .venv、私人公告或機敏資料。

## 版本紀錄
V1：AI 分類、完整日期辨識、行動清單、ICS。V2：移除分數與範例按鈕，新增重點、待辦、即時期限、儀表板、收藏搜尋、月曆及重複公告防呆。

V2.1：依日期原文用途產生 ICS 標題前綴（例如【決賽日期】），並在網頁顯示用途。日期用途由前端規則推定，仍須人工核對。
