# 校園專題成果展

以 Flask 建置的校園專題展示網站。首頁提供搜尋與分類篩選，並以響應式卡片牆呈現專題；可進入個別詳情頁查看介紹。

## 本機執行

支援 Python 3.11/3.12。在 Windows PowerShell 執行：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

開啟 [http://127.0.0.1:5000](http://127.0.0.1:5000)。健康檢查端點為 `/health`。

## Mock 專題資料

本機未設定 Notion 的兩個環境變數時，網站會呈現以下六筆示範資料；Render 環境必須設定兩個變數，否則回傳 503。

- Raspberry Pi 5 AI 自走車
- ESP32 無人機
- YOLO 物件辨識
- AI 狗狗監視系統
- IoT 智慧家庭
- APP 手機應用程式

版面在桌面顯示三欄、平板顯示兩欄、手機顯示一欄。專題圖固定使用 16:9 容器，遠端圖片載入失敗時會自動顯示替代視覺區塊。

## Notion 串接

複製 `.env.example` 為 `.env`，再填入下列內容；**不要將 Token 寫入原始碼或提交 `.env`**。

```env
NOTION_TOKEN=secret_...
NOTION_DATA_SOURCE_ID=...
```

Notion data source 需具備下列欄位：

| 欄位 | 類型 | 說明 |
| --- | --- | --- |
| Name | title | 專題名稱 |
| Summary | rich text | 卡片摘要與詳情介紹 |
| Category | select | 專題分類 |
| Status | select | 僅 `Published` 會顯示 |
| ImageURL | url | `https://` 專題圖片網址（選填） |
| Link | url | `https://` 成果連結（選填） |

只有兩個 Notion 環境變數都設定時才會呼叫 API。只設定其中一個、Notion 回應失敗或資料欄位不符時，網站會回傳 503，而不會改用 Mock 資料掩蓋設定問題。

## 部署

Render 或 Railway 從 GitHub 部署時，設定兩個 Notion 環境變數，啟動命令使用：

```text
gunicorn app:app --bind 0.0.0.0:$PORT
```

Render 可使用 Procfile 的啟動命令。在 Render 的 Environment 設定兩個變數並重新部署；請參閱 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)。`/health` 僅表示程序存活，不代表 Notion 可用。Railway 不會自動啟用 Render 專用的缺設定防護，務必設定兩個變數。

## 驗收重點

安裝 requirements 後可執行 `python -m unittest -v test_cloud`，測試使用模擬 Notion 回應，不會連線或讀取真實 Token。

- 首頁、搜尋、分類與清除篩選
- 六筆 Mock 專題與個別詳情頁
- `/health` 程序存活檢查
- 375px 手機版單欄、平板雙欄、桌面三欄
- 圖片失敗替代區塊
- Published 篩選及 Notion 設定錯誤 503

## Trouble Shooting：專題圖片顯示為預留畫面

首頁與詳情頁使用 `project.image` 產生圖片網址。預留畫面及圖片本身的 CSS 分別設定了 `display: flex` 與 `display: block`，可能覆蓋瀏覽器對 `hidden` 屬性的預設樣式，導致預留畫面蓋住已載入的圖片，或圖片失敗後未隱藏。現已明確設定圖片與預留畫面的 `[hidden] { display: none; }`；圖片載入失敗時仍透過 `onerror` 切換顯示。圖片容器維持 16:9。

若仍無法顯示，請確認圖片 URL 可由使用者瀏覽器直接讀取、重新啟動 Flask 並重新整理瀏覽器快取；Notion 的 `ImageURL` 需為公開 HTTPS 圖片網址。

