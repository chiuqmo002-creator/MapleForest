# MapleForest — 677 張原始 Minimap 批次抽取

此工作流程針對交接資料中的 677 個 map ID，逐一查詢 MapleStory.io 公開 Map API 的原始 minimap 端點。

- API 文件列出 `GET /api/{region}/{version}/map/{mapId}/minimap`。
- 來源範圍跨 TMS、TWMS、GMS、EMS、KMS、KMST、JMS、CMS、CMST、SEA、THMS；不限制單一版本。
- 只接受 PNG 檔頭且能完整解碼的圖片回應。
- 每張以九位數 map ID 命名，保留回傳 PNG bytes，記錄地區、版本、尺寸、bytes、SHA-256、來源 URL。
- 無法取得的 ID 記錄為 MISSING；不以完整地圖 render、icon、截圖、重繪圖或占位圖代替。

## 執行
GitHub Actions 的 `Extract 677 original minimaps from public sources` 可由 workflow_dispatch 手動啟動。執行後在 Actions artifacts 下載 `mapleforest-677-original-minimaps`。

本工作流程僅在獨立分支 `work/extract-677-minimaps` 新增抽取工具，不更動遊戲 HTML、既有地圖場景、Stage 5 或怪物配置。
