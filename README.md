# SSR 市場研究工具｜不懂 Skill 也能用

用 AI 模擬消費者如何看待你的產品：為什麼想買、為什麼猶豫、為什麼不買。適合店家、課程、品牌、電商或專業服務。

## 最簡單：複製這段話，貼進你的 AI

不必安裝程式、不必懂 GitHub。把下方整段複製到 ChatGPT、Claude、Grok 或能讀 GitHub 的 AI，再填入品牌資料。

```text
請閱讀這個 GitHub 專案：
https://github.com/chelseaweng/ssr-market-research

請先讀取 SKILL.md 及它需要的檔案，
使用 SSR 語意相似評分方法幫我做市場研究。

我的品牌／店家網址：【貼上網址】
我想知道：【例如：哪些顧客願意付費預約？為什麼不買？】
比較方案：【例如現有服務 A 與改良服務 B；沒有可先協助設計】
樣本數：先測 40–100 位虛擬顧客。

先核對現有服務與價格，未知條件標成假設。每個虛構顧客先用自己的話回答，不直接要求評分；使用實際語意向量算出 SSR 五點分布。最後給我購買意向、拒絕原因、改善建議，以及可下載的表格。

若無法讀取 GitHub、沒有語意嵌入／程式執行能力，請直接告訴我，不要假裝已經安裝或計算。只準備已完成的部分與下一步；不要使用付費 API、公開發文或變更正式資料。
```

**看不到 GitHub 或無法讀來源檔？** [開啟完整繁中 Prompt](PROMPT.zh-TW.md)，複製全文；也可以下載 ZIP 並附加到對話，請 AI 閱讀。只看連結不等於永久安裝 Skill，工具能否實際執行取決於你的 AI 平台及權限。

## 想永久安裝？（選擇性）

[下載 SSR Skill ZIP](SSR-Market-Research-Skill.zip?raw=true)

- **Claude**：在 Plugins 頁面新增並上傳 ZIP（部分畫面為 Customize → Skills → Upload）；請先啟用程式執行功能。 [官方說明](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- **ChatGPT**：具有 Skills 功能的帳號進入 Plugins → Skills → Add → Upload from your computer。可用方案依官方與工作區設定；沒有該選項就使用上方免安裝 Prompt。 [官方說明](https://help.openai.com/zh-hant/articles/20001066-skills-in-chatgpt)
- **Codex／Claude Code／其他 Agent**：支援 Skills CLI 的開發者可執行 `npx skills add chelseaweng/ssr-market-research --skill ssr-market-research`。這不是一般使用者必做步驟。[安裝工具說明](https://github.com/vercel-labs/skills)

## 可以拿來問什麼？

| 產業 | 一句話開始 |
| --- | --- |
| 美業 | 比較兩版首次臉部保養的服務說明，顧客會不會預約？ |
| 餐飲 | 比較兩種同價午餐套餐，模擬不買的原因。 |
| 教育 | 比較實體及線上課程的整體方案，哪些學員會考慮？ |
| 專業服務 | 顧客看過清楚的服務流程與費用後，還缺少哪些資訊？ |
| 電商 | 固定商品與價格，測試兩段商品頁文案。 |

## 請不要把模擬當訂單

研究依 Maier 等人（2025）的 [SSR 語意相似評分論文](https://arxiv.org/abs/2510.08338)。流程是自然文字回答 → 實際語意向量 → 1–5 分機率分布 → 原因分析。虛構回覆及意向分布不是真人調查、實際轉換率或營收預測。應用到新產業需自行以真實且自願的顧客研究校準。

[詳細 Skill 指引](SKILL.md) · [計算及資料格式](protocol.md)

## License

[MIT](LICENSE). Reuse, modify, and share this implementation under the license terms. The cited scientific paper, external models, and third-party AI platforms retain their respective terms. No external model weights, personal customer records or API credentials are bundled.
