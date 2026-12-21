"""python run.py  ->  writes results.md (average of 10 seeds)"""
import random
from spam import ATTACKS, dataset, evaluate, sanitise, train

RATES = [0.05, 0.10, 0.20]
SEEDS = range(10)

def trial(seed, attack, rate, defend):
    rng = random.Random(seed)
    data, test, trusted = dataset(rng, 1000), dataset(rng, 1000), dataset(rng, 100)
    if attack:
        data = ATTACKS[attack](rng, data, rate)
    if defend:
        data = sanitise(data, trusted)
    return evaluate(train(data), random.Random(seed + 999), test)

def average(attack, rate, defend):
    runs = [trial(s, attack, rate, defend) for s in SEEDS]
    return {k: sum(r[k] for r in runs) / len(runs) for k in runs[0]}

def main():
    lines = ["| Attack | Poison rate | Defence | Accuracy | Spam caught | Campaign evades | Backdoor evades |",
             "|---|---|---|---|---|---|---|"]
    for attack, rate in [(None, 0)] + [(a, r) for a in ATTACKS for r in RATES]:
        for defend in (False, True):
            m = average(attack, rate, defend)
            lines.append(f"| {attack or 'clean'} | {rate:.0%} | {'yes' if defend else 'no'} | "
                         + " | ".join(f"{v:.1%}" for v in m.values()) + " |")
    out = "\n".join(lines) + "\n"
    open("results.md", "w", encoding="utf-8").write(out)
    print(out)

if __name__ == "__main__":
    main()
