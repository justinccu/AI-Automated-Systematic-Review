"""T11 three-part certificate (PROTOCOL_T11.md, 2026-12-08, T10 feedback point 3a).

Safety and independence are judged separately, so a safe but dependent pair is no longer rejected:
  1. pair safe   : U  <= tau  (combined escape bound, alpha = 0.1, as in T10)
  2. single safe : U1 <= tau or U2 <= tau, each at alpha/2 (Bonferroni, because the better of two agents is chosen);
                   both agents are checked, i.e. each agent takes a turn as the one that screens alone
  3. independence: the rescue ratio R with its one-sided 95% lower bound (rescue_ratio.py); reported, no threshold
The certificate admits the pair if 1 holds, else admits one agent alone if 2 holds, else issues nothing.
"""
import math

import numpy as np

from certify_t10 import ALPHA, TAU, conformal_upper

SEED = 2026


def three_part(bank, key, alpha=ALPHA, tau=TAU):
    from rescue_ratio import arrays, bounds, ratio  # imported here: rescue_ratio imports pair_range, which imports this module
    q = [r["pairs"][key] for r in bank]
    U = conformal_upper([x["r"] for x in q], alpha)
    U1 = conformal_upper([x["e1"] for x in q], alpha / 2)
    U2 = conformal_upper([x["e2"] for x in q], alpha / 2) if all("e2" in x and x["e2"] == x["e2"] for x in q) else math.nan
    x1, both, e2, n, x2 = arrays(bank, key)
    R = ratio(x1, both, e2)
    RL = bounds(x1, both, e2, np.random.default_rng(SEED))["R_lower95_one_sided"] if x1.sum() else math.nan
    if U <= tau:
        decision, quantity = "pair safe", "r"
    elif U1 <= tau or (U2 == U2 and U2 <= tau):
        decision, quantity = ("single: first agent", "e1") if U1 <= U2 or U2 != U2 else ("single: second agent", "e2")
    else:
        decision, quantity = "none", "r"
    return {"U": U, "U1_bonf": U1, "U2_bonf": U2, "R": R, "R_L": RL, "decision": decision, "quantity": quantity,
            "admit": decision != "none"}
