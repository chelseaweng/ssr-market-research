# 研究協議與資料格式

## 各產業設計
- B2C：需求、預算、替代方案、使用情境、時間、渠道及信任。B2B：組織規模、角色／決策權、採購流程、預算、導入條件；不將估計購買量當營收。
- 課程、旅宿、專業服務：實際可用時間、地區、適配、交付能力。訂閱：統一計費期間、續訂與取消條件。
- 使用相同刺激、同一批人物及可比較的條件；文字與圖片需保存版本。供應、時段、價格未知時標示情境，不臆造。
- 探索性樣本配額不是代表性市場資料；40–100 的先導樣本只是實務起點非統計樣本數依據。
- 不以合成畫像作個人醫療、信貸、保險、就業等高風險資格決策或針對脆弱個人施壓。

## 檔案格式（UTF-8 JSON/JSONL）
profiles.json 陣列範例：
    [{"respondent_id":"P001","segment":"時間有限","context":{"需求":"便利收納","預算":"1000元內","偏好":"線上"}}]
concepts.json 陣列：
    [{"concept_id":"A","stimulus":"概念、售價及限制"},{"concept_id":"B","stimulus":"另一個概念、售價及限制"}]
每個 ID 必須唯一且不含 |。圖片測試請另保存圖片及版本，提示產生程式本身是文字版。
    python prepare_prompts.py profiles.json concepts.json prompts.jsonl
提示檔每列包含 request_id（respondent_id|concept_id）、respondent_id、concept_id、segment、messages。用已授權模型逐筆獨立生成自然回覆；不要求評分。透過該模型支援的介面保留每列：
    {"request_id":"P001|A","response":"我有興趣，但想確認是否適合週末使用。","generation_model":"實際模型版本","parameters":{"temperature":0.5},"generated_at":"ISO時間"}
寫入 responses.jsonl。缺漏或重複時停止計算，另建立明確先導樣本提示檔，不補造回覆。
embeddings.json 格式：
    {"model":"實際模型與版本","vectors":{"anchor:1:1":[0.1,0.2],"response:P001|A":[0.1,0.3]}}
向量數字純示意格式，非真實 embedding。所有 30 句 anchor:1:1 到 anchor:6:5 及全部 response:ID 必須有同維度非零有限向量；同一模型，不混用。

## 取得語意向量
可使用有授權的 embedding API。原文使用 text-embedding-3-small。另一種成本較低的選項是本機模型 sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2，公開頁 https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2；固定 revision e8f8c211226b894fcb81acc59f3b34ba3efd5f42。下載該版 tokenizer.json 與 onnx/model_quint8_avx2.onnx（AVX2 x86 CPU，約 120 MB），將 ONNX 檔存為 model.onnx；其他架構選相容版，記錄版本，先驗證。取得必要套件 numpy、onnxruntime、tokenizers==0.21.4；不自動安裝或下載。執行：
    python embed_local.py prompts.jsonl responses.jsonl anchors-zh-TW.json MODEL_DIR embeddings.json
使用 attention mask mean pooling、128 tokens 上限、L2 正規化；記錄截斷數、模型雜湊。若句子截斷可能改变意向，改用足夠長的模型或重新誘發短句並標明，不能默默丟棄理由。替代模型須測試錨句一致性與敏感度。
    python score_ssr.py prompts.jsonl responses.jsonl embeddings.json anchors-zh-TW.json results
輸出 respondents.csv 逐人及概念原文回應、P1–P5、均分、Top2、Bottom2。summary.csv 概念／分群等權分布。details.json 保存原始相似度、每套 PMF、錨句敏感度、配對平均差與模型資訊。加權分析須另記權重。缺實際 embedding 則只交付準備好資料／未完成項目。

## 驗收及解讀
- 交叉乘積必須 N×K，ID 唯一，回答不空白，缺漏明確處理。
- 每套及最終 PMF 非負、和為 1；原始相似度保留，等距防呆列數。錨句留一組檢查排序，當作自我診斷而非市場準確率。
- 同一批人物成對比較；若需要 bootstrap，重抽受訪者 ID 而非單筆概念，僅反映合成樣本不確定性。
- 真人驗證以同一刺激收集自願真人 Likert 1–5 與實際詢問／付款。KS similarity = 1 − 最大累積分布差；correlation attainment 需多概念及可信真人重測上限。沒有真人資料不得虛構或外推。
- 原始研究為美國個人護理商品 57 份調查、9,300 人；漸進移植至其他產業需真人校準。來源 https://arxiv.org/abs/2510.08338。
