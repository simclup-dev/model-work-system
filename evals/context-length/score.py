#!/usr/bin/env python3
"""Grade an agent's answers against a regex key.

score.py VERIFY.json --key KEY.json
KEY.json: {"Q1": {"ok": [regex, ...], "bad": [regex, ...]}, ...}
Each question: ok (all ok-patterns, no bad) / bad (bad, no ok) / disputed (both, or no answer).
Disputed ones are decided by a human: manual.json next to VERIFY.json - {"Q1": "ok"|"bad"}.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEG = re.compile(r'(а\s+)?не\s+«[^»]*»', re.I)  # a quoted old version inside a negation (Ukrainian: 'а не «...»') is not a regression


def split_answers(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r'\s*\**([A-Z]\d+)\**\s*[:.]', line)
        if m:
            cur = m.group(1); out[cur] = line.strip()
        elif cur:
            out[cur] += ' ' + line.strip()
    return out


def grade(ans, rule):
    if not ans:
        return 'disputed'
    ok = rule['ok'] and all(re.search(p, ans, re.I | re.M) for p in rule['ok'])
    plain = NEG.sub('', ans)
    bad = any(re.search(p, plain, re.I | re.M) for p in rule['bad'])
    return 'ok' if ok and not bad else 'bad' if bad and not ok else 'disputed'


def main():
    vpath = sys.argv[1]
    key = json.load(open(sys.argv[sys.argv.index('--key') + 1]))
    manual_p = os.path.join(os.path.dirname(vpath), 'manual.json')
    manual = json.load(open(manual_p)) if os.path.exists(manual_p) else {}
    answers = split_answers(json.load(open(vpath))['answer'])
    res = {}
    for qid, rule in key.items():
        if qid.startswith('_'):
            continue
        g = grade(answers.get(qid, ''), rule)
        res[qid] = {'auto': g, 'final': manual.get(qid, g), 'answer': answers.get(qid, '')}
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
