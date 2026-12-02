# Render 首頁 503 排查

`/health` 為 200 只代表 Flask 存活。首頁和詳情頁需要查詢 Notion，查詢或設定失敗會回傳 503，不會自動切換 Mock。Render 啟動後在 Logs 查看 `Notion query failed`、`Notion response invalid` 或 `Notion configuration incomplete`；不要公開 Token、完整環境變數或認證標頭。

1. 在 Render Environment 確認 `NOTION_TOKEN` 和 `NOTION_DATA_SOURCE_ID` 都已設定，更新後重新部署。ID 必須是 data source ID，而非 database ID。
2. HTTP 401：確認 Token 有效；403 或 404：確認 integration 已連接目標資料庫、具備讀取權限，並確認 data source ID。404 也可能表示目標不存在。
3. HTTP 400：檢查 `Status` 是 select，選項包含 `Published`，以及 API 版本與 ID。HTTP 429：請求受到限速；稍後重試。5xx 或 timeout：檢查 Notion 服務與網路後重試。
4. `KeyError` 或資料格式錯誤：核對 README 中的欄位名稱及類型（包括大小寫）。網址欄位只接受 HTTPS。程式不記錄 API 回應內文或認證資訊。
5. 修正設定後重新部署，檢查首頁、搜尋、分類及詳情；若仍為 503，記下錯誤類別和 HTTP 狀態碼供排查，不要複製機密。

Notion API 固定使用 `2025-09-03` 與 `POST /v1/data_sources/{id}/query`。如需升版，應先對照官方遷移文件測試，避免直接改動已運作的整合。
