# T9 proof of concept: certifying an AI screening pair from completed reviews

Problem B, refined to title/abstract (TA) screening of Cochrane diagnostic test accuracy (DTA) reviews. A record is
excluded only when both agents exclude it; the certifier bounds the pair's combined escape rate (share of TA-eligible
records both agents exclude) on a new review, and measures the dependence lift P(e2|e1)/P(e2), using only reviews
whose expert decisions already exist.

## Data

- CLEF TAR (github.com/CLEF-TAR/tar, commit dbc13d0): the 42 reliable CLEF 2017 topics (shipped as 2018 Task 2
  Training) and the 30 CLEF 2018 Task 2 Testing topics; 72 DTA reviews. TA-eligible = abstract-level qrels, i.e. the
  review's included plus excluded references (CLEF 2017 overview, Sec. 2).
- Eligibility criteria: the topic files have none, so `build_bank.py` takes OBJECTIVES and SELECTION CRITERIA from the
  earliest PubMed record of each Cochrane review (results sections are never used). 9 of 72 reviews have no such
  record.
- Abstracts: PubMed E-utilities, every structured section kept in full (`abstract_chars` is stored per call).

## Pipeline

| Step | Script | Output |
|---|---|---|
| Bank, criteria, overlap between reviews | `scripts/build_bank.py` | `data/bank.json`, `data/overlap.csv` |
| Groups of overlapping reviews, dev set, record samples | `scripts/select_dev.py` | `data/groups.json`, `data/dev.json` |
| Abstracts | `scripts/fetch_abstracts.py` | `data/abstracts.json` |
| Screening agents (cached, one JSON per call) | `scripts/screen.py --agent {first,c1_second,c2_second,c3_verify,first_retest}` | `cache/<agent>/` |
| Certifier and baselines | `scripts/certify.py --level {ta,included}` | `outputs/results_<level>.{json,md}`, `outputs/examples_<level>.md` |
| Embedding pilot (does text similarity track escape?) | `scripts/embed_trial.py` (local fastembed, BAAI/bge-small-en-v1.5) | `outputs/embedding_trial.{md,json}` |

Run every script with `python -I` (Python 3.10, openai 3.13, numpy, scipy). API keys are read from `../HW2/.env`
(`DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY`).

## Agents

| Agent | Model | Setting | Pairs |
|---|---|---|---|
| first | deepseek-flash | temperature 0, thinking disabled | C1, C2, C3 |
| c1_second | deepseek-flash | same prompt, temperature 0.6, separate call | C1 |
| c2_second | kimi-k3 | blind; Kimi accepts only temperature 0.6 | C2 |
| c3_verify | kimi-k3 | sees the first agent's decision and reason | C3 |
| first_retest | deepseek-flash | identical to `first`, 200 random records | test-retest |

The prompt (in `screen.py`) was fixed before the dev run and is not tuned on results. A call that fails or cannot be
parsed is stored with `status != "ok"` and is excluded from every rate, never counted as include or exclude.
