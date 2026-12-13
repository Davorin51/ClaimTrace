from experiment import run, OUT
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import matplotlib.pyplot as plt

with TemporaryDirectory() as tmp, (OUT/'replications.csv').open('w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['seed','errors','table_misses','lineage_misses','extra_false_alarms'])
    shares = []
    for seed in range(81,91):
        r = run(seed,Path(tmp))
        a, b = r['rule_confusion'], r['lineage_confusion']
        total = a['tp']+a['fn']
        w.writerow([seed,total,a['fn'],b['fn'],b['fp']-a['fp']])
        shares.append(100*a['fn']/total)

fig, ax = plt.subplots(figsize=(9,3.8))
bars = ax.bar(range(81,91),shares,color='#126b68',width=.65)
ax.bar_label(bars,fmt='%.1f%%',padding=4)
ax.set(xticks=range(81,91),ylim=(0, max(shares)+9),xlabel='Simulation seed',
       ylabel='Share of injected errors (%)')
ax.set_title('How many errors escape a results-table audit?',loc='left',
             fontsize=16,weight='bold',pad=14)
ax.spines[:].set_visible(False)
ax.grid(axis='y',alpha=.15)
fig.savefig(OUT/'misses.png',bbox_inches='tight',dpi=150)
