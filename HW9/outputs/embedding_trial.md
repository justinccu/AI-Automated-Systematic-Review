# Embedding pilot on the 10 dev reviews (descriptive only)

Model BAAI/bge-small-en-v1.5. 45 review pairs. Spearman(similarity, |difference in target|): negative means similar reviews have similar escape rates. Mantel one-sided p from 10000 label permutations. MAE: leave-one-out error predicting the target from the 3 most similar reviews vs from all 9 others.

| Embedding | Target | Spearman | Mantel p | MAE kNN-3 | MAE all | cosine sim min / median / max |
|---|---|---|---|---|---|---|
| (1) title + objectives + criteria | C2 r (TA) | +0.21 | 0.851 | 28.2 pts | 22.5 pts | 0.57 / 0.65 / 0.76 |
| (1) title + objectives + criteria | C2 r (included) | -0.01 | 0.532 | 12.8 pts | 12.0 pts | 0.57 / 0.65 / 0.76 |
| (1) title + objectives + criteria | first agent e1 (TA) | +0.26 | 0.888 | 27.7 pts | 22.0 pts | 0.57 / 0.65 / 0.76 |
| (3) criteria only | C2 r (TA) | +0.01 | 0.547 | 24.0 pts | 22.5 pts | 0.57 / 0.66 / 0.74 |
| (3) criteria only | C2 r (included) | -0.14 | 0.253 | 11.3 pts | 12.0 pts | 0.57 / 0.66 / 0.74 |
| (3) criteria only | first agent e1 (TA) | +0.06 | 0.654 | 23.4 pts | 22.0 pts | 0.57 / 0.66 / 0.74 |
| (2) mean of 50 candidate abstracts | C2 r (TA) | -0.15 | 0.234 | 24.5 pts | 22.5 pts | 0.77 / 0.85 / 0.94 |
| (2) mean of 50 candidate abstracts | C2 r (included) | +0.11 | 0.694 | 10.6 pts | 12.0 pts | 0.77 / 0.85 / 0.94 |
| (2) mean of 50 candidate abstracts | first agent e1 (TA) | -0.16 | 0.231 | 23.8 pts | 22.0 pts | 0.77 / 0.85 / 0.94 |

## Three nearest reviews (embedding 1)

- CD008892: CD011926, CD009175, CD011126
- CD009175: CD011926, CD008892, CD011686
- CD010296: CD011126, CD011686, CD011053
- CD010409: CD011126, CD011926, CD011686
- CD011053: CD011686, CD012216, CD011126
- CD011126: CD010409, CD012009, CD011686
- CD011686: CD011053, CD009175, CD011126
- CD011926: CD008892, CD009175, CD011686
- CD012009: CD011126, CD011926, CD012216
- CD012216: CD011053, CD011126, CD011926
