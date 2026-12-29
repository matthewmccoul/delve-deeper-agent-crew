"""Token use at list price, read from each run's own stream (one record per request).

python -I -X utf8 cost_report.py <crew folder> [<chat session .jsonl> ...]
Counts every request once (the last line seen for its message id) and prices it by its model.
Also lists the runs that have a stream and no row in the ledger (stopped or timed out)."""
import sys, json, glob, os, csv, collections
from concurrent.futures import ProcessPoolExecutor
M = 1e6
P = {  # dollars per million tokens: input, output, cache read, 5-minute write, 1-hour write
    'haiku': (0.10, 0.50, 0.01, 0.125, 0.20), 'opus': (4.0, 20.0, 0.20, 5.0, 8.0)}
def price(model, u):
    k = next((k for k in P if k in model), None)
    if not k: return None
    cc = u.get('cache_creation') or {}
    w5, w1 = cc.get('ephemeral_5m_input_tokens', 0) or 0, cc.get('ephemeral_1h_input_tokens', 0) or 0
    if not (w5 or w1): w5 = u.get('cache_creation_input_tokens', 0) or 0
    i, r, o = (u.get(x, 0) or 0 for x in ('input_tokens', 'cache_read_input_tokens', 'output_tokens'))
    p = P[k]; c = (i*p[0] + o*p[1] + r*p[2] + w5*p[3] + w1*p[4]) / M
    return c * 5 if k == 'haiku' and i + r + w5 + w1 > 100000 else c
def one(path):
    seen, billed, other, days = {}, None, collections.Counter(), collections.defaultdict(float)
    for line in open(path, encoding='utf-8', errors='replace'):
        if '"usage"' not in line and '"type":"result"' not in line and '"type": "result"' not in line: continue
        try: d = json.loads(line)
        except ValueError: continue
        if not isinstance(d, dict): continue
        if d.get('type') == 'result': billed = max(billed or 0, d.get('total_cost_usd') or 0)
        m = d.get('message')
        if d.get('type') == 'assistant' and isinstance(m, dict) and m.get('usage'):
            seen[m.get('id')] = (m.get('model', ''), m['usage'], d.get('timestamp', ''))
    t = 0
    for model, u, ts in seen.values():
        c = price(model, u)
        if c is None: other[model] += 1
        else: t += c; days[ts[:13]] += c
    return path, t, billed, len(seen), dict(other), dict(days)
if __name__ == '__main__':
    root = sys.argv[1]
    rows = list(csv.DictReader(open(os.path.join(root, 'agent_design/tests/run_ledger.csv'), encoding='utf-8')))
    led = {(r['label'], r['utc_ts']) for r in rows}
    files = [f for n in range(3, 14) for f in glob.glob(f'{root}/work/T{n:03d}/live/*.jsonl')]
    res = collections.defaultdict(lambda: [0, 0.0, 0, 0.0]); miss = []; unk = collections.Counter()
    with ProcessPoolExecutor(6) as ex:
        for path, t, billed, n, other, days in ex.map(one, files):
            unk.update(other); b = os.path.basename(path)[:-6].split('__'); task = path.replace('\\', '/').split('/work/')[1][:4]
            val = billed if billed else t
            res[task][0] += 1; res[task][1] += val
            if (b[0], b[-1]) not in led: res[task][2] += 1; res[task][3] += val; miss.append((round(val, 2), b[0], b[-1]))
    ledger = collections.Counter()
    for r in rows: ledger[r['label'].split('-')[0]] += float(r['cost_usd'] or 0)
    print('task  streams  dollars  not-in-ledger  dollars   ledger')
    for t in sorted(res): print(t, *(f'{x:9.2f}' if isinstance(x, float) else f'{x:6d}' for x in res[t]), f'{ledger[t]:9.2f}')
    print('Status Checker rows (CHK) in the ledger', round(ledger['CHK'], 2)); print('unpriced models', dict(unk))
    for m in sorted(miss, reverse=True)[:15]: print('  no ledger row:', *m)
    for f in sys.argv[2:]:
        p, t, b, n, other, days = one(f); print('chat', os.path.basename(p), n, 'requests', round(t, 2), other)
        json.dump(days, open(os.path.splitext(os.path.basename(p))[0] + '_hours.json', 'w'))
