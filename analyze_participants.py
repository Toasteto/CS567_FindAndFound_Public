"""Re-analysis of the FindAndFound study for the 12 valid participants (P2-P13).
Excludes Test_* (pilot) and P9_FailedData_* folders.
Usage: python3 -I analyze.py <participants_dir>
"""
import sys, glob, os, itertools
import numpy as np, pandas as pd
import pingouin as pg
from scipy import stats

root = sys.argv[1]
folders = sorted(f for f in glob.glob(os.path.join(root, 'P*_2026*'))
                 if 'Failed' not in f and 'Test' not in f)
assert len(folders) == 12, folders
print('Folders used:', [os.path.basename(f) for f in folders])

CONDS = ['NoCue', 'ItemHighlight', 'BoxHighlight', 'AIAgent']
trials = pd.concat([pd.read_csv(os.path.join(f, 'trials.csv')) for f in folders])
tlx = pd.concat([pd.read_csv(os.path.join(f, 'tlx.csv')) for f in folders])
pref = pd.concat([pd.read_csv(os.path.join(f, 'preference.csv')) for f in folders])
events = pd.concat([pd.read_csv(os.path.join(f, 'events.csv')) for f in folders])
print('participants:', sorted(trials.participant.unique()))
print('order rows:', pref.groupby('order_row').participant.apply(list).to_dict())

main = trials[trials.phase == 'main']
recall = trials[trials.phase == 'recall']
print('main trials', len(main), 'recall trials', len(recall),
      'practice', (trials.phase == 'practice').sum())
print('completed', main.completed.sum(), 'skipped', main.skipped.sum(), 'timed out', main.timed_out.sum())
print('recall completed', recall.completed.sum())

def pmeans(df, col):
    return df.groupby(['participant', 'condition'])[col].mean().reset_index()

def describe(wide):
    return {c: (wide[c].mean(), wide[c].std(ddof=1)) for c in CONDS}

def rm_anova(long, dv, name):
    wide = long.pivot(index='participant', columns='condition', values=dv)[CONDS]
    sph = pg.sphericity(long, dv=dv, within='condition', subject='participant')
    aov = pg.rm_anova(long, dv=dv, within='condition', subject='participant',
                      correction=True, detailed=True)
    r = aov.iloc[0]
    eps = pg.epsilon(long, dv=dv, within='condition', subject='participant', correction='gg')
    violated = not sph.spher
    df1, df2 = r['DF'], aov.iloc[1]['DF']
    F = r['F']
    p = r['p_GG_corr'] if violated else r['p_unc']
    if violated:
        df1c, df2c = df1 * eps, df2 * eps
    else:
        df1c, df2c = df1, df2
    np2 = r['SS'] / (r['SS'] + aov.iloc[1]['SS'])
    print(f'\n### {name}: Mauchly W={sph.W:.3f} p={sph.pval:.3f} -> violated={violated}, GG eps={eps:.3f}')
    print(f'    F({df1c:.2f}, {df2c:.2f}) = {F:.2f}, p = {p:.4g}, np2 = {np2:.3f}')
    for c in CONDS:
        print(f'    {c:14s} M={wide[c].mean():8.3f} SD={wide[c].std(ddof=1):8.3f}')
    # Bonferroni paired t-tests
    for a, b in itertools.combinations(CONDS, 2):
        t, pu = stats.ttest_rel(wide[a], wide[b])
        print(f'    {a:>13s} vs {b:<13s} diff={wide[a].mean()-wide[b].mean():8.2f} t={t:7.2f} p_bonf={min(1, pu*6):.4f}')
    return wide

def friedman(long, dv, name, posthoc=True):
    wide = long.pivot(index='participant', columns='condition', values=dv)[CONDS]
    chi, p = stats.friedmanchisquare(*[wide[c] for c in CONDS])
    n, k = wide.shape
    W = chi / (n * (k - 1))
    print(f'\n### {name}: Friedman chi2(3) = {chi:.2f}, p = {p:.4g}, W = {W:.3f}')
    for c in CONDS:
        print(f'    {c:14s} M={wide[c].mean():8.3f} SD={wide[c].std(ddof=1):8.3f} Mdn={wide[c].median():.3f} total={long[long.condition==c][dv].sum() if False else ""}')
    if posthoc:
        for a, b in itertools.combinations(CONDS, 2):
            d = wide[a] - wide[b]
            if (d == 0).all():
                print(f'    {a:>13s} vs {b:<13s} all differences zero -> p = 1')
                continue
            res = stats.wilcoxon(wide[a], wide[b], zero_method='wilcox')
            print(f'    {a:>13s} vs {b:<13s} W={res.statistic:6.1f} p_unc={res.pvalue:.4f} p_bonf={min(1, res.pvalue*6):.4f}')
    return wide

# ---------- main task measures
out = {}
for col, name, kind in [('completion_time_s', 'Completion time', 'rm'),
                        ('wrong_boxes', 'Wrong boxes', 'fr'),
                        ('wrong_items', 'Wrong items', 'fr'),
                        ('head_distance_m', 'Distance', 'rm'),
                        ('head_rotation_deg', 'Head rotation', 'rm')]:
    long = pmeans(main, col)
    out[name] = rm_anova(long, col, name) if kind == 'rm' else friedman(long, col, name)

print('\nTotals of wrong items by condition:', main.groupby('condition').wrong_items.sum().to_dict())
print('Totals of wrong boxes by condition:', main.groupby('condition').wrong_boxes.sum().to_dict())
print('Participants with >=1 wrong item:', main[main.wrong_items > 0].groupby('condition').participant.nunique().to_dict())
print('Participants with >=1 wrong box:', main[main.wrong_boxes > 0].groupby('condition').participant.nunique().to_dict())

# ---------- TLX
tl = tlx[['participant', 'condition', 'mental', 'physical', 'temporal', 'performance', 'effort', 'frustration', 'raw_tlx']]
assert tl.groupby('participant').size().eq(4).all()
out['TLX'] = rm_anova(tl[['participant', 'condition', 'raw_tlx']], 'raw_tlx', 'NASA-TLX')
print('\nTLX subscale means:')
print(tl.groupby('condition')[['mental', 'physical', 'temporal', 'performance', 'effort', 'frustration', 'raw_tlx']].mean().loc[CONDS].round(2).to_string())
for sub in ['mental', 'physical', 'temporal', 'performance', 'effort', 'frustration']:
    rm_anova(tl[['participant', 'condition', sub]], sub, f'TLX {sub}')

# ---------- Recall
rl = recall[['participant', 'condition', 'completion_time_s', 'wrong_boxes', 'wrong_items', 'block_pos', 'target']]
out['Recall time'] = rm_anova(rl[['participant', 'condition', 'completion_time_s']], 'completion_time_s', 'Recall time')
out['Recall errors'] = friedman(rl[['participant', 'condition', 'wrong_boxes']], 'wrong_boxes', 'Recall errors')
# recall by block position (= recall order / item)
print('\nRecall by block position (item):')
print(rl.groupby(['block_pos', 'target'])[['completion_time_s', 'wrong_boxes']].agg(['mean', 'std']).round(2).to_string())
rb = rl.rename(columns={'block_pos': 'bp'})
print(pg.rm_anova(rb, dv='completion_time_s', within='bp', subject='participant', correction=True).to_string())
chi, p = stats.friedmanchisquare(*[rb[rb.bp == i].sort_values('participant').wrong_boxes for i in [1, 2, 3, 4]])
print('Recall errors by block position Friedman', chi, p)
# Recall errors vs exhaustive-search baseline
print('Mean wrong boxes per trial in main No Cue:', main[main.condition == 'NoCue'].wrong_boxes.mean())
print('Total boxes opened on recall avg:', recall.boxes_opened.mean())

# ---------- Order / block position effects on main task
bp = main.groupby(['participant', 'block_pos']).completion_time_s.mean().reset_index()
print('\nMain completion time by block position:')
print(bp.groupby('block_pos').completion_time_s.agg(['mean', 'std']).round(2))
print(pg.rm_anova(bp, dv='completion_time_s', within='block_pos', subject='participant', correction=True).to_string())
# condition x order row
mt = pmeans(main, 'completion_time_s').merge(pref[['participant', 'order_row']], on='participant')
print(pg.mixed_anova(mt, dv='completion_time_s', within='condition', between='order_row', subject='participant').round(4).to_string())
# Per-condition times by block position (does practice shift results?)
cb = main.groupby(['condition', 'block_pos']).completion_time_s.mean().unstack().loc[CONDS].round(2)
print(cb)

# ---------- Preference
ranks = pref.set_index('participant')[[f'rank_{c}' for c in CONDS]]
ranks.columns = CONDS
print('\n### Preference')
for c in CONDS:
    print(f'    {c:14s}', [int((ranks[c] == r).sum()) for r in [1, 2, 3, 4]], f'mean={ranks[c].mean():.2f}')
chi, p = stats.friedmanchisquare(*[ranks[c] for c in CONDS])
print(f'    Friedman chi2(3)={chi:.2f} p={p:.4g} W={chi/(12*3):.3f}')
for a, b in itertools.combinations(CONDS, 2):
    d = ranks[a] - ranks[b]
    res = stats.wilcoxon(ranks[a], ranks[b])
    print(f'    {a:>13s} vs {b:<13s} p_unc={res.pvalue:.4f} p_bonf={min(1, res.pvalue*6):.4f}')
print(pref[['participant', 'order_row', 'rank1', 'rank2', 'rank3', 'rank4']].to_string())
print('reason columns present:', [c for c in pref.columns if 'reason' in c])

# ---------- Reliance on AI agent
ai = main[main.condition == 'AIAgent']
err = ai[ai.agent_error_trial == 1]
print('\n### Reliance')
print(err[['participant', 'order_row', 'block_pos', 'target', 'decoy_box', 'decoy_scanned', 'decoy_opened', 'decoy_expired', 'completion_time_s', 'wrong_boxes', 'wrong_items']].to_string())
print('Opened decoy:', int(err.decoy_opened.sum()), 'of', len(err))
print('Error trial time mean', err.completion_time_s.mean(), 'SD', err.completion_time_s.std())
cor = ai[ai.agent_error_trial == 0]
cor_pp = cor.groupby('participant').completion_time_s.mean()
err_pp = err.set_index('participant').completion_time_s
print('Correct AI trials time (participant means) mean', cor_pp.mean(), 'SD', cor_pp.std())
print('Paired t error vs correct:', stats.ttest_rel(err_pp.loc[cor_pp.index], cor_pp), stats.wilcoxon(err_pp.loc[cor_pp.index], cor_pp))
print('Scans per AI trial by participant:', ai.groupby('participant').scans.sum().to_dict())
print('Participants who never scanned in AI condition:', (ai.groupby('participant').scans.sum() == 0).sum())

# Follow rate from events: share of distinct box opens in AI trials that were the agent's current recommendation
ev = events[(events.phase == 'main') & (events.condition == 'AIAgent') & (events.event == 'box_open')].copy()
ev['rec'] = ev.flag.fillna('').str.contains('agent_recommended')
ev = ev.drop_duplicates(['participant', 'trial', 'box_id'])  # count each box once per trial
ev = ev.merge(ai[['participant', 'trial', 'agent_error_trial']], on=['participant', 'trial'])
for lab, g in ev.groupby('agent_error_trial'):
    pp = g.groupby('participant').rec.mean()
    print(f'error_trial={lab}: pooled follow rate {g.rec.mean():.3f} ({g.rec.sum()}/{len(g)}), participant mean {pp.mean():.3f}')
# column-based ratio (for comparison with old paper's metric)
for lab, g in ai.groupby('agent_error_trial'):
    print(f'error_trial={lab}: sum followed/sum recs = {g.agent_recs_followed.sum()}/{g.agent_recommendations.sum()} = {g.agent_recs_followed.sum()/g.agent_recommendations.sum():.3f}')

# Box opens on the error trial: was the decoy the first box opened?
e3 = events[(events.phase == 'main') & (events.condition == 'AIAgent') & (events.trial == 3)]
for p, g in e3.groupby('participant'):
    opens = g[g.event == 'box_open'].box_id.tolist()
    sc = g[(g.event == 'scan') & g.flag.fillna('').str.contains('FALSE_REPORT')]
    dec = g[g.event == 'agent_start'].text.iloc[0]
    print(f'P{p}: {dec} first opens={opens[:3]} false_report_scans={len(sc)}')

# ---------- other descriptives
print('\nItem highlight failed queries:', main[main.condition == 'ItemHighlight'].failed_queries.sum())
print('Session durations (s):', trials.groupby('participant').end_s.max().round(0).to_dict())
