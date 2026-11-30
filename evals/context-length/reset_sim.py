"""Simulate "start a new chat when context passes T" on real transcripts.
python3 reset_sim.py TRANSCRIPTS_DIR
Weights = API pricing: cache read 0.1, 1h cache write 2x, output 5x (subscription-limit weights are unknown)."""
import sys, glob, os
sys.path.insert(0, os.path.dirname(__file__))
from session_usage import load
d = sys.argv[1]
B, START_RESUME = 85000, 60000  # context after a resume (measured 73-94k); ~8 calls to resume
S = []
for f in glob.glob(f'{d}/*.jsonl'):
    R = load(f)
    if len(R) < 20: continue
    ctx = [x['inp'] + x['w1h'] + x['w5'] + x['r'] for x in R]
    S.append((ctx[0], [(max(0, ctx[i] - ctx[i-1]) if i else 0, x['out'], i > 0 and (x['w1h'] + x['w5']) > 0.5 * ctx[i]) for i, x in enumerate(R)]))
def sim(T):
    tot = 0
    for c0, steps in S:
        c = c0; tot += 2 * c0
        for dlt, out, full in steps:
            tot += (2 * (c + dlt) if full else 0.1 * c + 2 * dlt) + 5 * out; c += dlt
            if c > T: tot += 2 * B + START_RESUME; c = B
    return tot
base = sim(10**12)
for T in (150e3, 200e3, 250e3, 300e3):
    print(f'{int(T/1000)}k: {100*(sim(T)-base)/base:+.1f}%')
