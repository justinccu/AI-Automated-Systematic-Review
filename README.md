# T10: evaluating a certifier for AI screening pairs on held-out Cochrane reviews

Repository: https://github.com/justinccu/AI-Automated-Systematic-Review

Problem B (CS 598 research project T8–T11), refined to title/abstract (TA) screening. A record is excluded only when
both agents exclude it. The certifier issues, before a pair screens a new review and with no label from it, a
four-part certificate from completed reviews (the bank):
- U1 and U2: bounds on each agent's escape
- a lower bound on the rescue rate 1 − P(e2|e1), which decides independence
- U: a bound on the combined escape r (the share of a review's included studies that both agents exclude)

The pre-registered protocol and every deviation are in `PROTOCOL.md`. The slides are `T10_Slides.pptx`.

## Results at a glance

Pair C2: DeepSeek first agent, blind Kimi second agent. 80 held-out reviews.

| | Value |
|---|---|
| Coverage of U on later reviews (time split) | 42/43 = 98% [88%, 100%] |
| U (α = 0.1) | 17–24%, so no certificate is issued at τ = 5% |
| Independence-product baseline | certifies 43/43 reviews; 11 are unsafe (r > 5%) |
| Rescue rate | 25.5% (95% lower bound 17.6%); 81% if independent; independence fails |
| C2 losses not answerable from the abstract | 99 of 105 (AI-assisted judgment, from abstracts) |

## Environment

- Python 3.10 at `/opt/anaconda3/envs/py310`, with numpy, openai 3.13 and fastembed 0.4.2 (local
  BAAI/bge-small-en-v1.5). Run every script with `python -I`.
- API keys are read from `../HW2/.env` if it exists, otherwise from the environment variables `DEEPSEEK_API_KEY` and
  `MOONSHOT_API_KEY`. No key is stored in this repository.
- Slides: Node with pptxgenjs 3.12.0 and the pptx skill's `apply_theme.js`.

## Getting the data (not in the repository)

Two inputs are excluded on purpose:
- The CLEF TAR files, which are public.
- The PubMed abstracts, which are publishers' text and are not redistributed.

Everything derived from them is included: the bank, the frozen units and splits, every cached LLM reply, and all
outputs.

```
git clone https://github.com/CLEF-TAR/tar data/raw/clef-tar && git -C data/raw/clef-tar checkout dbc13d0
python -I scripts/fetch_abstracts.py --units t10      # also --units dev and --units smoke; free PubMed E-utilities
```

The analyses (steps 7-10) and the demo need `data/abstracts.json`, so fetch the abstracts first. The certificate
numbers themselves come from `cache/` and need no API call.

## Rerun order

Every LLM call is cached in `cache/<agent>/<review>_<pmid>.json` with its prompt hash, so steps 5 onward rerun from
the cache with no API call.

| # | Script | Output |
|---|---|---|
| 1 | `build_bank_t10.py` | `data/bank_t10.json`, `data/overlap_t10.csv` (120 CLEF TAR 2017–19 reviews) |
| 2 | `patch_objectives.py` | fills 2 empty OBJECTIVES (logged deviation) |
| 3 | `freeze_splits.py` | `data/units_t10.json`, `data/splits_t10.json` (sha256 eb31891c…) |
| 4 | `fetch_abstracts.py --units t10` | `data/abstracts.json` |
| 5 | `screen.py --agent {first,c1_second,c2_second,c3_verify} --units t10` | `cache/` |
| 6 | `gate0.py --prepare / --balance / --report` | `outputs/gate0_report.md` (drift, price, Intervention smoke test) |
| 7 | `main_results.py` | `outputs/scores_t10.json`, `outputs/results_t10_main.{md,json}` (ticket 06) |
| 8 | `baselines.py` | `outputs/results_t10_baselines.{md,json}` (ticket 07) |
| 9 | `bank_study.py` | `outputs/results_t10_bank.{md,json}` (ticket 08) |
| 10 | `error_analysis.py [--list]` | `outputs/results_t10_errors.{md,json}`, `outputs/losses_C2.md` (ticket 09) |
| 11 | `node scripts/build_t10_deck.js` | `T10_Slides.pptx` |

Helpers:
- `common.py`: paths
- `reviews.py`: loads the dev reviews, the T10 units and the Gate 0 lists
- `score.py`: per-review scoring
- `certify_t10.py`: the certificate, the shuffled control and the CIs
- `certify.py`: T9 dev certifier; reproduces T9 byte for byte

## Demo (cache only, under 1 second)

```
/opt/anaconda3/envs/py310/bin/python -I scripts/demo.py --list                                # later reviews, time split
/opt/anaconda3/envs/py310/bin/python -I scripts/demo.py --review CD008874                     # bound held, baseline violated
/opt/anaconda3/envs/py310/bin/python -I scripts/demo.py --review CD007868                     # the one review U missed
/opt/anaconda3/envs/py310/bin/python -I scripts/demo.py --review CD010558 --pair C3 --split type
```

## Models, prompts and costs

| Agent | Model | Setting |
|---|---|---|
| first | deepseek-flash | temperature 0 |
| c1_second | deepseek-flash | temperature 0.6 |
| c2_second | kimi-k3 | blind, fixed temperature 0.6 |
| c3_verify | kimi-k3 | sees the first decision; runs only on included studies the first agent excluded |

The prompts are in `scripts/screen.py`. DTA prompts are byte-identical to T9; Intervention reviews change one phrase.

All of T10 cost Kimi $15.95 and DeepSeek 13.52 CNY, for about 12M tokens. Measured prices: Kimi $0.0026 per call,
DeepSeek 0.0015 CNY per call.
