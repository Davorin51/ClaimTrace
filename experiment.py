"""Generate controlled reporting errors and audit structured claim records."""
import os
for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'

import csv
import json
import sqlite3
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent
OUT = ROOT / 'reports'
KINDS = ('clean', 'peak', 'missing', 'budget', 'universal', 'split', 'selection')
COLUMNS = ('mean_error', 'peak_distance', 'missing_pairs', 'mismatches',
           'universal_statement', 'worst_gain', 'spread')


def generate(seed=81, size=2400):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript('''
    CREATE TABLE runs(study INT, seed INT, arm TEXT, split_hash TEXT,
      epochs INT, accuracy REAL CHECK(accuracy BETWEEN 0 AND 100),
      PRIMARY KEY(study,seed,arm));
    CREATE TABLE trials(study INT, variant INT, metric_source TEXT, gain REAL, selected INT, PRIMARY KEY(study,variant));
    CREATE TABLE claims(study INT PRIMARY KEY, planned INT, reported REAL,
      universal INT, sentence TEXT);
    ''')
    truth = {}
    for i in range(size):
        phase = i * 10 // size
        # A new export format introduces split mismatches only in the holdout.
        pool = ['peak', 'missing', 'budget', 'universal']
        if phase >= 8:
            pool += ['split'] + ['selection'] * 3
        kind = str(rng.choice(pool)) if rng.random() < .32 else 'clean'
        n = int(rng.choice([5, 8, 10]))
        base = rng.uniform(60, 90) + rng.normal(0, .6, n)
        diffs = rng.normal(rng.uniform(-.4, 1.4), rng.uniform(.15, 1.2), n)
        if kind == 'universal':
            diffs[0] = -abs(diffs[0]) - .05
        # Normal runs select on validation. A contaminated run selects on test.
        trials = rng.normal(.3, .7, (6,n))
        source = 'validation'
        if kind == 'selection':
            source = 'test'
            diffs = trials[trials.mean(axis=1).argmax()]
        for v, gain in enumerate(trials.mean(axis=1)):
            db.execute('INSERT INTO trials VALUES(?,?,?,?,?)',
                       (i, v, source, float(gain), int(v == trials.mean(axis=1).argmax())))
        new = base + diffs
        universal = kind == 'universal' or (min(diffs) > 0 and rng.random() < .5)
        reported = new.max()-base.mean() if kind == 'peak' else diffs.mean()
        reported = round(float(reported), 2)
        sentence = f'Mean test accuracy changed by {reported:+.2f} pp across {n} paired seeds.'
        if universal:
            sentence += ' The candidate improved on every seed.'
        db.execute('INSERT INTO claims VALUES(?,?,?, ?,?)',
                   (i, n, reported, int(universal), sentence))
        for j in range(n):
            for arm, value in [('base', base[j]), ('new', new[j])]:
                inject = j == 0 and arm == 'new'
                if inject and kind == 'missing':
                    continue
                split = 'B' if inject and kind == 'split' else 'A'
                epochs = 150 if inject and kind == 'budget' else 100
                db.execute('INSERT INTO runs VALUES(?,?,?,?,?,?)',
                           (i, j, arm, split, epochs, value))
        truth[i] = kind
    return db, truth


def audit(db):
    return list(db.execute((ROOT/'audit.sql').read_text()))


def verdict(r):
    if (r['pairs'] or 0) != r['planned']:
        return 'incomplete'
    if r['matched'] != r['pairs']:
        return 'incomparable'
    if abs(r['reported']-r['gain']) > .005000001:
        return 'arithmetic'
    if r['universal'] and r['worst'] <= 0:
        return 'counterexample'
    return 'consistent'


def features(r):
    if not r['pairs']:
        raise ValueError('Route empty studies to manual review before ranking')
    return [abs(r['reported']-r['gain']), abs(r['reported']-r['peak_gain']),
            r['planned']-r['pairs'], r['pairs']-r['matched'], r['universal'],
            r['worst'], np.sqrt(max(0, r['second_moment']-r['gain']**2))]


def select(scores, ids, k):
    return np.lexsort((ids, -scores))[:k]


def run(seed=81, out=OUT):
    out.mkdir(exist_ok=True, parents=True)
    db, truth = generate(seed)
    rows = audit(db)
    x = np.array([features(r) for r in rows])
    y = np.array([truth[r['study']] != 'clean' for r in rows])
    train, val, test = np.split(np.arange(len(rows)), [1440,1920])
    models = {
        'logistic': make_pipeline(StandardScaler(), LogisticRegression(C=2)),
        'forest': RandomForestClassifier(n_estimators=120, min_samples_leaf=2,
                                         random_state=seed, n_jobs=1)}
    scores = {'arithmetic_only': x[:,0]}
    for name, model in models.items():
        model.fit(x[train], y[train])
        scores[name] = model.predict_proba(x)[:,1]
    flags = np.array([verdict(r) != 'consistent' for r in rows])
    scores['rules'] = flags.astype(float)
    unsafe = {r[0] for r in db.execute((ROOT/'provenance.sql').read_text())}
    extended = flags | np.array([r['study'] in unsafe for r in rows])
    scores['with_lineage'] = extended.astype(float)
    result_lineage = dict(tp=int(sum(extended[test] & y[test])),
                          fp=int(sum(extended[test] & ~y[test])),
                          fn=int(sum(~extended[test] & y[test])))
    result = {'seed':seed}
    for name, ids in [('validation',val),('holdout',test)]:
        summary = {}
        for method, s in scores.items():
            chosen = ids[select(s[ids], ids, 100)]
            hits = int(y[chosen].sum())
            summary[method] = dict(hits=hits, errors=int(y[ids].sum()),
                recall=round(hits/int(y[ids].sum()),4),
                ap=round(float(average_precision_score(y[ids],s[ids])),4))
        result[name] = summary
    best = max(models, key=lambda m: result['validation'][m]['hits'])
    result['selected'] = best
    result['lineage_confusion'] = result_lineage
    result['rule_confusion'] = {'tp':int(sum(flags[test] & y[test])),
        'fp':int(sum(flags[test] & ~y[test])), 'fn':int(sum(~flags[test] & y[test])),
        'tn':int(sum(~flags[test] & ~y[test]))}
    with (out/'holdout.csv').open('w', newline='') as fp:
        w = csv.writer(fp)
        w.writerow(['study','claim','injected','verdict',*COLUMNS,*scores])
        for i in test:
            w.writerow([i,rows[i]['sentence'],truth[i],verdict(rows[i]),
                        *x[i],*[s[i] for s in scores.values()]])
    with (out/'runs.csv').open('w', newline='') as fp:
        w = csv.writer(fp)
        cur = db.execute('SELECT * FROM runs WHERE study>=1920 ORDER BY study,seed,arm')
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur)
    with (out/'trials.csv').open('w', newline='') as fp:
        w = csv.writer(fp)
        cur = db.execute('SELECT * FROM trials WHERE study>=1920 ORDER BY study,variant')
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur)
    db.close()
    (out/'metrics.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


if __name__ == '__main__':
    print(run())
