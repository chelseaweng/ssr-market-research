---
name: ssr-market-research
description: Use when comparing product or service concepts, price scenarios, landing-page messaging or purchase intent using synthetic consumer panels and semantic similarity rating (SSR). Not for claiming real conversion or replacing human market research.
---

# SSR 市場研究

依 Maier 等人（2025）[arXiv:2510.08338v3](https://arxiv.org/abs/2510.08338) 的方法，先讓虛擬受眾自然回答，再使用實際語意嵌入與六套五點錨句轉成意向機率分布。

## 1. 建立可比較的研究

查閱使用者現有資料、必要的官方來源。確認市場、產品、價格、交付條件、目標與分群；未知標假設。A/B 測文案固定其他條件，測價格固定文案、服務，多因素共同改變只能比較整體方案。

建立或讀入合成／授權匿名畫像，標記來源、抽樣方式、匿名 ID。無人口比例則採探索性配額，非代表樣本；不因人口特徵直接推定信念、脆弱程度或購買意向。先用小型先導，再擴大。詳見 [protocol.md](protocol.md) 的方法、格式及產業調整。

## 2. 誘發自由文字

每人物×每概念獨立模型呼叫，不帶前次回答，打散順序，匿名版本、不透露希望哪個版本贏。輸入人物生活情境及一個完整概念（價格、功能、限制），只要求第一人稱自然問答：是否考慮付費，下一步及原因。不要提示分數、分類、先前模擬結論或參考錨句。

用 `python prepare_prompts.py profiles.json concepts.json prompts.jsonl` 產生提示（不呼叫外部 API）。保存原始文字、ID、生成模型、版本、參數、時間及完成數。單一助理集中撰寫只能稱角色扮演先導；欠缺獨立模型呼叫時輸出已完成部分與待執行提示，不假裝全量。付費或第三方 API 需先獲准。

## 3. 真正計算 SSR

測試前鎖定六套錨句及嵌入模型；繁中錨句見 [anchors-zh-TW.json](anchors-zh-TW.json)。原論文用 text-embedding-3-small；本地語意模型可作替代，必須標明差異，不能聲稱完整復現。對原始回答及參考句用同一模型與前處理取得實際 embedding，見 protocol 的本地適配方式或授權 API。

用 `python score_ssr.py prompts.jsonl responses.jsonl embeddings.json anchors.json output_dir` 計算。依研究式（8）與（9）：每套 cosine 相似度減最小值，epsilon=0、T=1，正規化並平均六套 PMF。等距防呆需列數，保存每人每套原始相似度、機率與最終分布。

沒有真正向量或成功執行就不輸出假分數。不使用 TF-IDF、關鍵字、人工／LLM 直接打分、原有預算規則或亂數冒充 SSR。缺回答不補模板；另宣告較小先導。

## 4. 報告及真人驗證

交付決策摘要、逐筆明細、概念／分群五級 PMF、均分、Top-2、同人差異、六套錨句敏感度、虛構回答中的購買動機／拒絕主題及待驗證事項。記錄所有生成與評分設定、實測筆數、未執行項目、替代模型和樣本限制。

Top-2 是意向機率質量，不是實際轉換率；沒有真人資料不能宣稱市場準確率、營收或真人見證。只有真實當地問卷才能計算 KS similarity、概念排序相關；correlation attainment 需真人重測／分樣本的上限。原論文的約 90% 是相關達成程度，非通用購買預測準確率。

推薦一個可量測的自願真人測試，對照同刺激與五點問卷，另記詢問和實際付款、預先訂成功或停止條件。不擅自發布、改價、聯絡客戶或付費呼叫。
