# T7 Topic 3 完整流程：認證 verifier / reviewer agent 的表現與獨立性

> 依據：`Task-T7.pdf`（任務與評分標準）、T5 老師評語、T6 老師的開放問題。術語見 `CONTEXT.md`。
> 截止：2026-10-26（週一）。

## 0. 總覽

**研究問題（Topic 3）：** 能否認證 verifier 或 reviewer agent 的表現與獨立性？
三個子目標（RQ）：
- **RQ1 錯誤率**：如何對照專家判斷，估計 agent 的錯誤率？
- **RQ2 獨立性**：如何檢驗它的錯誤是否獨立於第一個 agent？
- **RQ3 信心水準**：如何為它的輸出附上信心水準或保證？

| 階段 | 步驟 | 對應評分標準 | 主要產出 |
|---|---|---|---|
| A. 準備 | 1 Protocol · 2 已知文獻集 | C1.2 | `protocol.md`、`seed_set.csv` |
| B. 找文獻（PRISMA） | 3 搜尋 · 4 去重 · 5 標題摘要篩選 · 6 全文審查與抽樣 | C1.1 C1.2 C1.3 | `search_log.csv`、`records_dedup.csv`、`screening.csv`、`analysis_sample.csv` |
| C. 分析（O1） | 7 萃取 · 8 編碼與分類 · 9 綜合 | C1.4 C1.5 | `extraction.csv`、分類表、比較表 |
| D. 往前看（O2） | 10 缺口 · 11 提案 · 12 評估計畫 · 13 限制 | C2.1–C2.4 | 報告第 4–5 節 |
| E. 交付 | 14 組裝報告 · 15 對照評分標準自查 | 全部 | `T7_Final_Report.pdf` |

### T5 被扣分的地方 → T7 的對策

| T5 老師評語 | T7 的對策 | 在哪一步 |
|---|---|---|
| 1,227 筆沒篩、snowballing 沒做 | 篩選必須 100% 完成；量太大就收窄查詢，不留未篩紀錄 | 3、5 |
| Asta prompt 按模式寫，所以只找得到查詢的模式 | 用通用 prompt；分類值從資料歸納；另設「查詢詞以外浮現的類別」 | 3、8 |
| 引用門檻與依日期排序篩選造成近期論文太少（2/30） | 不設引用門檻、隨機順序篩選、依年份分層抽樣、forward snowballing | 3、5、6 |
| 23 篇的標籤未經人工驗證 | 關鍵欄位人工抽查，並報告一致率 | 7 |
| 多代理協作沒有細分 | 分類維度要細（見步驟 8） | 8 |
| C2.4 沒說規模化要多少成本 | 提案附上每次更新的專家時數與 API 成本 | 11、12 |

---

## A. 準備

### 步驟 1 — 寫 protocol（研究計畫書），寫完就凍結
- **要做什麼：** 寫下研究問題（RQ1–RQ3）、操作型定義、納入/排除準則、資料來源、搜尋策略、篩選流程、萃取 schema、抽樣方法。
- **工具：** Claude Code 起草；以 T5 的 `HW5/protocol.md` 為模板。
- **怎麼做：**
  1. 複製 T5 protocol 的結構，替換成 T7 的內容。
  2. 定義兩種獨立性：**程序獨立**（不看第一個 agent 的答案，也不共用模型、prompt 或證據）與**統計獨立**（兩者的錯誤不相關）。
  3. 納入準則草案：IC1 研究對象是 LLM 或 LLM-based agent 的輸出；IC2 有估計錯誤率、檢驗錯誤相關或獨立、或附加信心水準或保證，三者至少一項；IC3 2022-01-01 以後；IC4 英文且可取得全文或摘要。
  4. 排除代碼：E1 非 LLM；E2 只提出方法、沒有可靠度評估；E3 survey 或 position paper（可當 snowballing 來源）；E4 重複；E5 日期不符；E6 取不到文獻。
  5. 凍結成 v1；之後任何更動都寫進 changelog，記錄日期與理由。
- **Impact：** C1.2 可稽核性的基礎。先寫準則、後篩選，才能證明篩選沒有事後調整。T5 這項拿到 Plus，要延續。

### 步驟 2 — 已知文獻集（seed / known-item set）
- **要做什麼：** 列出 6–10 篇「一定要被搜到」的論文，用來測 recall。
- **候選：** Jung et al. 2025（Trust or Escalate）、Kim et al. 2025（Correlated Errors）、Zheng et al. 2023（Judging LLM-as-a-Judge）、Angelopoulos et al. 2023（Prediction-Powered Inference）、Mohri & Hashimoto 2024（Conformal Factuality），以及 1–2 篇 SR 領域的 LLM 篩選驗證研究。逐篇用 API 核實存在。
- **工具：** Semantic Scholar API（`/paper/search/match` 或 arXiv ID）。
- **怎麼做：** **不要拿 seed 來調查詢**（T5 的教訓：用 seed 調出來的查詢，13/13 只代表一致，不代表 recall）。查詢先凍結，跑完才比對 seed 命中率。
- **Impact：** C1.2 加分（T5 老師特別稱讚過 seed recall test），也能得到一個誠實的 recall 估計。

---

## B. 找文獻（PRISMA）

### 步驟 3 — 搜尋
- **要做什麼：** 題目要求「有 SR 詞」與「沒有 SR 詞」兩種查詢都要搜。
- **工具與用法：**

| 來源 | 用法 | 為什麼 |
|---|---|---|
| Semantic Scholar bulk API | 複用 T5 的 `scripts/s2_search.py`；FoS=CS；2022 年以後；**不設引用門檻** | 可重現，原始結果存在 `raw_exports/` |
| 查詢 Q-A（不含 SR 詞） | `("LLM judge" \| "LLM-as-a-judge" \| verifier \| "LLM evaluator") + (calibration \| "human agreement" \| "error rate" \| "correlated errors" \| conformal \| "selective prediction" \| abstention \| guarantee)` | 方法論大多來自一般 AI/NLP |
| 查詢 Q-B（含 SR 詞） | `("systematic review" \| screening \| "data extraction" \| "evidence synthesis") + ("large language model" \| LLM \| GPT) + (agreement \| sensitivity \| recall \| validation \| reliability \| "second reviewer")` | SR 領域的驗證研究 |
| Asta | **一個**通用 prompt，例如「measuring and certifying the reliability of LLM judges or LLM reviewers against human experts」 | 補語意相近、但用詞不同的論文；不按類別拆開，避免 T5 的偏誤 |
| Forward snowballing | S2 `/paper/{id}/citations`，從 Jung et al. 與 Kim et al. 出發 | 補 2025–26 年的新文獻 |

- **記錄：** 每次查詢寫一列 `search_log.csv`：id、日期、時間、工具、精確 query、filter、回傳筆數、存檔路徑。
- **量的控制：** 去重後如果超過約 1,500 筆，先收窄查詢，記為新的 search id 並寫明理由。**寧可窄，不要留下沒篩的紀錄。**
- **Impact：** C1.1（PRISMA 的 identification 數字）、C1.2；有無 SR 詞兩組查詢直接回應題目要求；snowballing 處理近期論文太少的問題。

### 步驟 4 — 去重
- **工具：** Claude Code，複用 T5 的合併邏輯：以 S2 CorpusId 為主，再加上正規化後的標題比對。
- **產出：** `records_dedup.csv`，含 `found_in_sources` 欄位，記錄每筆來自 S2、Asta 還是 snowball。
- **Impact：** C1.1 的「duplicates removed」數字；來源重疊的分析可寫進報告的方法節。

### 步驟 5 — 標題與摘要篩選
- **要做什麼：** 篩完 100% 的紀錄。
- **工具：** Claude Code 當 AI screener，規則寫在 `screening_ai_criteria.md`；T5 的 `screening_tool.html` 給人工盲篩用。
- **怎麼做：**
  1. 所有紀錄以固定 seed 隨機排序，**不依日期排序**。
  2. AI 逐筆給出 Include / Maybe / Exclude 和排除代碼，並寫一句理由。
  3. 抽出分層樣本給你盲篩（約 50–100 筆），**刻意多抽 AI 排除的紀錄**，看漏掉的比例。
  4. 計算 κ，以及**排除端的 escape rate 和它的 95% 上界**。
- **Impact：** C1.1、C1.2。這一步同時**示範 Topic 3 本身**：我們用自己要調查的認證方法，認證自己的 AI 篩選者。這是很強的 C1.5 洞見來源。

### 步驟 6 — 全文審查與抽樣
- **要做什麼：** 從合格論文中抽至少 30 篇。
- **怎麼做：**
  1. 依年份分層，2025–26 年的論文至少占 40%；各層內用固定 seed 隨機抽樣。
  2. 強制納入題目指定的範例論文 Jung et al.，以及 Kim et al.。
  3. 抽到的論文讀全文確認資格；被排除的記下代碼，再依順序補抽下一篇。
  4. 合格論文如果少於 40 篇，就全部納入。
- **工具：** Claude Code（抽樣腳本、下載 arXiv PDF；可複用 T5 的 `fetch_fulltext.py`）。
- **產出：** `sampling_order.csv`、`fulltext_eligibility.csv`、`analysis_sample.csv`，以及 PRISMA 流程圖的所有數字。
- **Impact：** C1.3（至少 30 篇），並直接修正 T5 在 C1.3 被扣分的近期論文比例問題。

---

## C. 分析（O1）

### 步驟 7 — 萃取資料
- **萃取 schema（題目指定的 6 項，加上 Topic 3 需要的細欄位）：**

| 欄位 | 內容 |
|---|---|
| setting | 任務領域；屬於哪個 SR 步驟（search / screening / extraction / RoB / synthesis / 無） |
| object | 被認證的是什麼：LLM judge、verifier、second reviewer、ensemble |
| method_what | 量什麼：錯誤率、一致性、錯誤相關、calibration、保證 |
| independence | 程序獨立怎麼做（看不看答案、是否共用模型或證據），以及是否量測統計獨立 |
| reference | 參考標準：專家、群眾標註、其他模型、無 |
| guarantee | 經驗估計、信賴區間、distribution-free（如 conformal / PAC）、無 |
| human_role | 標註者、升級審查者、稽核者、無 |
| evaluation | 資料集、指標、主要數字 |
| cost | 人工時數、API 呼叫次數、需要的標註量 |
| limitations | 作者自述的限制與我看到的限制 |
| transferability | 能不能搬到 SR？需要什麼條件？（高、中、低，附理由） |
| evidence_quote | 每個欄位附一段原文引文 |

- **工具：** NotebookLM 或 Claude Code 讀 PDF；用 T5 的 `check_extraction.py` 檢查引文是否逐字出現在原文。
- **人工驗證：** 你抽查約 5–8 篇的 `method_what`、`independence`、`guarantee` 三個關鍵欄位，報告一致率。
- **Impact：** C1.4 的證據基礎。T5 證明了「引文逐字正確」不等於「解讀正確」（9/9 escape），所以這次人工抽查要對準**解讀**，不只是引文。

### 步驟 8 — 編碼與建立分類法
- **要做什麼：** 依方法綜合，不是逐篇摘要。
- **怎麼做：** 先定好維度（對應 RQ1–RQ3），**值從論文中歸納**。預期可能浮現的類別：

| 類別（暫定） | 它怎麼建立信任 | 例 |
|---|---|---|
| Meta-evaluation（對照人類量一致性） | 用 κ、相關係數、準確率報告 judge 與人的一致程度 | Zheng et al. 2023 |
| 錯誤相關分析 | 量測不同模型是否錯在同一處 | Kim et al. 2025 |
| Calibration | 讓信心分數對應實際正確率 | — |
| Selective prediction / 升級給人（escalation） | 信心不足就交給人，保證放行部分的一致率 | Jung et al. 2025 |
| Distribution-free 保證（conformal / risk control） | 對錯誤率給出有限樣本的保證 | Mohri & Hashimoto 2024 |
| 小量人工標註加大量 AI 推論的統計估計 | 用少量專家標註校正 AI 的偏差 | Angelopoulos et al. 2023 |
| SR 領域驗證研究 | LLM 篩選或萃取相對人類的 sensitivity 與 specificity | 待搜尋 |

- 另設一節**「查詢詞以外浮現的類別」**，回應 T5 的批評。
- **Impact：** C1.5（完整、有系統）。分類的細緻程度正是 T5 被扣分的地方。

### 步驟 9 — 綜合
- **要產出：**
  1. **比較表：** 類別 × {量什麼、參考標準、保證類型、如何處理獨立性、成本、SR 可轉移性、證據強度}。
  2. **證據強度評等：** 例如 A = 有理論保證且在專家資料上驗證；B = 只有實證，但資料或任務不只一種；C = 單一資料集或沒有對照組。
  3. **回答研究問題（附理由）：** 例如「部分可以：錯誤率估計和信心保證已有成熟方法，但多數假設 i.i.d. 且只有單一 judge；**獨立性檢驗幾乎沒有方法能給出保證**」。這只是假設，要等資料確認。
  4. **非顯而易見的洞見與取捨：** 例如：
     - 保證越嚴格，交給人的比例越高（abstention rate 是保證的代價）。
     - 兩個 agent 錯誤相關時，「兩者一致」會高估信心。
     - κ 高不代表少數漏判的上界小：T5 的 κ 0.85，但排除端 escape 的 95% 上界約 15%（見步驟 12）。
- **Impact：** C1.4、C1.5。老師在 T5 說 insight「could be elaborated with more evidence」，所以每個洞見都要附上論文或數字。

---

## D. 往前看（O2）

### 步驟 10 — 缺口分析（C2.1）
- **格式：** SR 步驟 × {SR 需要什麼、現有方法提供什麼、缺口、依據的論文}。
- **可能的缺口（暫定，待資料確認）：**
  - **Screening：** 要保證 recall（不能漏掉該收錄的研究），但多數方法保證的是整體準確率或一致率。
  - **Extraction：** 錯誤常是「引文是真的，但解讀錯了」，現有 verifier 多半只查有沒有依據。
  - **跨步驟：** 第一個 agent 和 verifier 的錯誤相關，在既有保證中通常被假設不存在。
  - **Living review：** 每次更新都會改變資料分布，而保證多半假設 i.i.d.。這正是老師在 T6 問的「escape rate 是否穩定」。
- **Impact：** 缺口必須**對應到具體的 SR 步驟**，這是評分標準的原文要求。

### 步驟 11 — 提出的認證方法（C2.2）
- **建議設計，延續 T6 的 escape-rate certificate：**
  1. **分層人工稽核：** 每個 SR 步驟、每種檢查各抽樣一部分，估計 escape rate，給出 Clopper–Pearson 上界（回答 RQ1）。
  2. **獨立性檢驗：** 在稽核過的項目上，比較 P(verifier 錯 | 第一個 agent 錯) 與 P(verifier 錯)。如果錯誤相關，就下修「兩者一致」帶來的信心（回答 RQ2）。
  3. **信心附加：** 用 selective 或 conformal 的方式設定放行門檻；沒達到門檻的項目交給人（回答 RQ3）。
  4. **漂移監控：** 每次更新抽一小部分稽核，檢驗 escape rate 有沒有改變；改變了才重新校準（回答老師在 T6 的開放問題）。
  5. **輸出：** 每個結論標示 Robust（穩健）或 Too close to call（太接近、無法判定），延續 T6 的設計。
- **Impact：** C2.2 要求提案「addresses the gaps」，所以每個元件都要對應到步驟 10 的某個缺口。另外要算出每次更新的專家時數與成本，修正 T5 C2.4 被扣分的地方。

### 步驟 12 — 評估計畫（C2.3）
- **資料：** 公開的 SR 資料集，保留了人類的篩選決定（例如 CLEF TAR、SYNERGY，待核實）；T5 的資料當算例。
- **指標：**

| 要證明的事 | 指標 |
|---|---|
| 錯誤率估計準確 | 估計值與真實錯誤率的差距；上界的實際覆蓋率是否 ≥ 95% |
| 獨立性檢驗有用 | 校正相關後，「兩者一致」的實際正確率是否和宣稱的信心相符 |
| 信心有校準 | ECE、reliability diagram |
| 增加 justified trust | 與專家判斷的一致性；在相同錯誤上界下，需要的專家時數比逐篇驗證少多少 |
| 跨更新穩定 | 依時間切分資料，比較前後兩期的 escape rate |

- **基準方法：** 逐篇人工驗證；只看兩模型是否一致；只報告 κ。
- **T5 算例：** AI 排除的 35 筆中，人工發現 1 筆漏判，點估計 2.9%，但 95% Clopper–Pearson 上界約 **14.9%**。要把上界壓到 5% 以下，大約需要 60 筆 AI 排除的紀錄稽核後都沒有錯誤（rule of three）。這直接回答了老師在 T6 問的「certificate 怎麼計算」。
- **Impact：** C2.3 問的是「how you would show it increases **justified** trust」，所以重點是信心要和實際正確率相符，不只是準確率高。

### 步驟 13 — 限制（C2.4）
- **風險與無法保證的事：**
  - 專家判斷本身就有雜訊和分歧，保證最多只能做到「和專家一樣好」。
  - 罕見的錯誤類型，抽樣稽核很難抓到；保證只涵蓋稽核過的錯誤類型。
  - 漂移太快或幅度太大時，監控會來不及。
  - 保證只關於錯誤**率**，不能保證某一個特定結論一定正確。
  - 人工稽核仍然有成本，沒辦法做到完全不需要人。
  - 本次調查本身的限制：時間壓縮、萃取以抽查驗證、單一主要審查者。
- **Impact：** C2.4 明確要求寫出「what it would still not guarantee」，不能只寫風險。

---

## E. 交付

### 步驟 14 — 組裝報告
- **工具：** 以 Markdown 寫 `report/T7_final_report.md`，用 T5 的 `scripts/build_report.py` 轉成 PDF；附錄由 CSV 自動產生。
- **結構（對應題目的三項交付物）：**
  1. Summary
  2. Methods（protocol、PRISMA 流程與數字、AI 篩選的認證結果）
  3. Results — O1：分類法、各類別綜合（方法、優點、限制、引用）、比較表、證據強度、回答研究問題、洞見
  4. Gaps（依 SR 步驟）
  5. Proposed approach、評估計畫、限制
  6. References
  7. Appendix：搜尋日誌、篩選決定、萃取資料、protocol changelog

### 步驟 15 — 對照評分標準自查

| 標準 | 自查問題 |
|---|---|
| C1.1 | PRISMA 圖每一階段都有數字，而且前後加總一致？有沒有任何紀錄沒被篩？ |
| C1.2 | Query、日期、準則、每筆篩選決定、萃取 schema 都在附錄？ |
| C1.3 | 至少 30 篇？抽樣方法寫清楚了？2025–26 年的比例合理？ |
| C1.4 | 每個類別都說明它怎麼建立信任、效果如何，並附數字？ |
| C1.5 | 是依方法綜合，而不是逐篇摘要？有沒有非顯而易見的洞見與取捨？ |
| C2.1 | 每個缺口都對應到某個 SR 步驟？ |
| C2.2 | 提案的每個元件都對應某個缺口？有寫成本嗎？ |
| C2.3 | 有資料、指標、基準方法？證明的是 justified trust，而不只是準確率？ |
| C2.4 | 有寫「仍然無法保證什麼」？ |

---

## 時間分配（壓縮版，約 12 小時）

| 步驟 | 時間 | 負責 |
|---|---|---|
| 1–2 Protocol、已知文獻集 | 1 h | Claude 起草，你確認 |
| 3–4 搜尋、去重 | 1.5 h | Claude 跑 API；Asta 由你操作 |
| 5 篩選，加人工盲篩 | 1.5 h | Claude 篩全部；你盲篩約 50 筆 |
| 6 全文審查與抽樣 | 1 h | Claude |
| 7 萃取，加人工抽查 | 2.5 h | Claude 萃取；你抽查 |
| 8–9 分類與綜合 | 2 h | Claude 起草，你修改 |
| 10–13 O2 | 1.5 h | Claude 起草，你修改 |
| 14–15 組裝與自查 | 1 h | Claude |
