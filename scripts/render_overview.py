import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path('experiment_results/final')
with (root/'analysis_archive_cma/summary_stats.csv').open() as stream: rows=list(csv.DictReader(stream))
methods=['random','robustness_guided','diversity_aware','archive_cma']
labels=['Random','CMA-ES','Archive\nmutation','Archive\nCMA-ES']
colors=['#377eb8','#e68613','#36945d','#6a4ce2']
fig,axes=plt.subplots(2,3,figsize=(13,7))
for col,budget in enumerate((100,300,1000)):
 for row,metric in enumerate(('observed_failure_coverage','worst_impact_speed_kmh')):
  selected=[next(r for r in rows if int(r['budget'])==budget and r['method']==m and r['metric']==metric) for m in methods]
  means=np.array([float(r['mean']) for r in selected]);lo=np.array([float(r['ci_low']) for r in selected]);hi=np.array([float(r['ci_high']) for r in selected])
  ax=axes[row,col]
  ax.bar(range(4),means,color=colors,alpha=.8,yerr=[means-lo,hi-means],capsize=3)
  ax.set_xticks(range(4),labels,fontsize=9)
  ax.set_ylim(0,(40 if row==0 else 58))
  ax.set_title(f'{budget:,} simulations per run' if row==0 else 'Worst collision found',fontsize=11)
  if col==0:ax.set_ylabel('Distinct failure categories' if row==0 else 'Ego impact speed (km/h)')
  for i,value in enumerate(means):ax.text(i,hi[i]+.9,f'{value:.1f}',ha='center',fontsize=9)
  ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
fig.suptitle('Corrected AEB experiments | 30 runs per method at each budget',fontsize=15)
fig.text(.5,.02,'Bars = averages; whiskers = 95% confidence intervals. Higher coverage = broader discovery; higher impact = more severe failure.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.05,1,.94))
fig.savefig(root/'overview.png',dpi=180);plt.close(fig)
print('Wrote overview.png')
