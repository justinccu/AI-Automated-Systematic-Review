"""Count candidates and TA-eligible records per topic in the CLEF TAR 2018 Task 2 abstract qrels."""
import collections, sys

def load(path):
    per = collections.defaultdict(lambda: [0, 0])
    for line in open(path):
        parts = line.split()
        if len(parts) < 4:
            continue
        topic, _, pid, rel = parts[:4]
        per[topic][0] += 1
        per[topic][1] += int(rel) > 0
    return per

for path in sys.argv[1:]:
    per = load(path)
    elig = sorted(v[1] for v in per.values())
    print(path.split("/")[-1], "topics", len(per), "candidates", sum(v[0] for v in per.values()),
          "eligible", sum(elig), "| eligible/topic min/median/max", elig[0], elig[len(elig)//2], elig[-1],
          "| topics with >=10 eligible", sum(e >= 10 for e in elig))
    for t, (n, e) in sorted(per.items(), key=lambda kv: kv[1][1]):
        print(f"   {t} n={n} eligible={e}")
