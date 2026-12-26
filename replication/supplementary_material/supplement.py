from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).parent
def read(n):return pd.read_csv(p/(n+'.csv'))
def fmt(v):return '$%.2f$'%v
def ci(row):return fmt(row.gap)+' ['+fmt(row.low)+', '+fmt(row.high)+']'
tex=p/'additional_tables.tex'
t=tex.read_text().split(r'\begin{table}[!ht]')[0]
def table(title,format,header,rows,note):
    return r"""\begin{table}[!ht]
\centering\small\setlength{\tabcolsep}{4pt}
\caption{"""+title+r"""}
\begin{tabular}{"""+format+r"""}
\toprule
"""+header+r"""\\
\midrule
"""+''.join(' & '.join(x)+r'\\'+'\n' for x in rows)+r"""\bottomrule
\end{tabular}

\parbox{0.98\linewidth}{\footnotesize """+note+r"""}
\end{table}
"""
a=read('timing').query("outcome=='ans'").set_index(['subset','timing','match'])
rows=[]
for label,sub,method in [('Original','full','initial'),('All posts','all','all'),('Answers','answer','answer'),('Shared, initial','shared','initial'),('Shared, all posts','shared','all'),('Shared, answers','shared','answer'),('Paired change','shared','answer-all')]:
 x,y=[a.loc[sub,method,k] for k in ['n','a']]
 rows.append([label,f'{int(x.mixed_n):,}',ci(x),ci(y)])
t+=table('Renewed answering by timing definition and benchmark.','lrrr','Timing & Mixed rows & Equal posts & Equal answers',rows,r"""Mixed rows are account-years. Intervals are pointwise 95\% limits clustered by account. Shared rows use the same mixed records throughout. Paired change subtracts all-post timing from answer timing and includes covariance. Original and initial rows match on year, history and the column benchmark only.""")
t+=r"""\noindent
Of 82,007 exclusions under all-post timing, 81,121 involved more active months than answers. At equal answers an answer-only reference cannot span that many months. Requiring at least five reference accounts under both benchmarks retained 63,429 mixed observations for all-post timing and 133,859 for answer timing. Equal-answer gaps were $-4.52$ and $+3.22$ points. At ten references the gaps were $-4.05$ and $+3.13$, respectively. These thresholds change the eligible samples.
\clearpage
"""
b=read('conditional').set_index(['months','sample','outcome'])
rows=[]
for months in [12,6]:
 for sample,label in [('all','All eligible'),('providers','Providers'),('quarter','Quarter'),('count_quarter','Quarter and count')]:
    x,y=[b.loc[months,sample,k] for k in ['positive','accepted']]
    rows.append([str(months),label,f'{int(x.mixed_n):,}',f'{int(x.reference_n):,}',ci(x),ci(y)])
t+=table('Recognition of answers to other accounts in the archive.','rlrrrr','Months & Comparison & Mixed & Reference & Positive score & Accepted',rows,r"""Months indicate the January start window for posting answers. Providers answered another identified account in that window. Quarter matches on the first such answer's quarter. Count adds the exact number of such answers. Denominators are account-years in supported groups. Brackets give 95\% account-clustered intervals. Recognition is measured at extraction, regardless of when a vote or acceptance occurred.""")
b=read('moderation').set_index(['year','subset','timing','outcome'])
rows=[]
for year,sub,timing,label in [('archive','full','initial','Archive'),('archive','shared','initial','Shared, initial'),('archive','shared','all','Shared, all posts'),('archive','shared','answer','Shared, answers')]+[(str(y),'full','initial','SEDE '+str(y)) for y in [2021,2023,2024]]:
 rows.append([label]+[ci(b.loc[year,sub,timing,k]) for k in ['ret','ans']])
t+=table('How the mixed versus answer-only difference varies by history.','lrr','Equal-volume comparison & Return & Any answer',rows,r"""Each estimate subtracts the established gap from the first-observed gap. A positive estimate means a larger advantage or smaller deficit among first-observed accounts. The archive estimates use account-clustered intervals. SEDE intervals combine independent within-year history groups. Estimates from different years may share accounts and should not be treated as independent.""")
t+=r"""\noindent
\textbf{Uncertainty.} Within each year, history and volume combination, we center each mixed outcome minus its matched reference rate. Each reference observation contributes its negative residual times the total matching weight assigned to its group divided by group size. We sum these contributions by account before squaring and summing across accounts. Paired estimates use differences in account contributions. The resulting intervals condition on observed support. Sparse reference groups can understate variation.
\clearpage
"""
g=read('SEDE/volume_gaps').set_index(['year','lo','hi','outcome'])
rows=[]
for y in [2023,2024]:
 for l,h in [(2,2),(3,3),(4,5),(6,10),(11,20)]:
    x,z=[g.loc[y,l,h,k] for k in ['returned','answered']]
    assert x.strata==2*(h-l+1)
    rows.append([str(y),str(l) if l==h else f'{l}--{h}',str(int(x.smallest_cell)),ci(x),ci(z)])
t+=table('Subsequent participation by posting volume in SEDE.','rlrrr','Year & Posts & Minimum & Return & Any answer',rows,r"""Each baseline is followed for one year. Minimum is the smallest observed account count for one profile, exact volume and history in each band. Approximate 95\% intervals weight all exact volumes and both histories equally. Small cells, particularly at high volume, warrant caution. All forty six-to-ten-post group counts and outcomes matched the earlier exports.""")
x=read('archive_coverage').assign(source='Archive')
if (p/'SEDE/question_coverage.csv').exists():
 x=pd.concat([x,read('SEDE/question_coverage').rename(columns={'post_year':'year'}).assign(source='SEDE')],ignore_index=True)
assert (x.any1<=x.any7).all() and (x.any7<=x.any30).all() and (x.any30<=x.questions).all()
assert (x.peer1<=x.peer7).all() and (x.peer7<=x.peer30).all() and (x.peer30<=x.known).all()
for j in ['1','7','30']:assert (x['peer'+j]<=x['any'+j]).all()
rows=[]
for v in x.itertuples():
 rows.append([v.source,str(v.year),f'{v.questions:,}']+[f'{100*getattr(v,k)/v.questions:.2f}' for k in 'any1 any7 any30 peer1 peer7 peer30'.split()])
t+=table('Questions receiving a response within fixed windows (percent).','llrrrrrrr','Source & Year & Questions & Any 1 & Any 7 & Any 30 & Peer 1 & Peer 7 & Peer 30',rows,r"""The denominator is all retained questions created in that calendar year, including those without a known owner. Any includes self-answers. Peer requires a different identified owner. Windows include responses up to 24 hours, seven days and thirty days after creation, including across year boundaries. Snapshot differences can alter the denominator and the observed responses. No question is counted more than once per column.""")
t+=r'\clearpage'+'\n'
g=read('recognition_intervals').set_index(['source','outcome'])
rows=[]
for outcome,label in [('positive','Positive score'),('accepted','Accepted'),('multiple','Multiple recipients'),('earliest','Earliest response')]:
    rows.append([label]+[ci(g.loc[src,outcome]) if (src,outcome) in g.index else '---' for src in ['archive','2023','2024']])
t+=table('Recognition, reach and earliest responses among eligible contributors.','lrrr','Outcome & Archive & SEDE 2023 & SEDE 2024',rows,r"""Equal-volume gaps in percentage points with pointwise 95\% intervals. Each outcome requires an answer to a different known account. Multiple recipients means at least two distinct owners in the follow-up year. Earliest means the account supplied a first retained answer to a question, including ties. Dashes indicate unobserved outcomes. Archive limits cluster by account. SEDE limits use independent within-year proportions conditional on weights.""")
rows=[]
b=read('thresholds').query("match=='a'").set_index(['timing','minimum'])
for k in [1,2,5,10,20]:
    x,y=[b.loc[z,k] for z in ['all','answer']]
    rows.append([str(k),f'{int(x.mixed_n):,}',fmt(x.gap),f'{y.mixed_n:,}',fmt(y.gap),str(int(x.cells))])
t+=table('Minimum number of reference observations per match.','rrrrrr','Minimum & All posts, rows & Gap & Answers, rows & Gap & Cells',rows,r"""Rows count eligible mixed account-years under each timing definition. Every retained observation must have at least the stated number of answer-only records at both matching benchmarks. Gaps concern renewed answering at equal prior answers. We weight the supported combinations of year, history and volume equally. At 20 references, each specification loses one combination.""")
t+=r"""\noindent
\textbf{Interpreting the denominators.} A contributor who does not answer in the follow-up year contributes a zero to every recognition measure in Table S9. Table S5 also considers contributors who answered another owner. Its final specification compares providers with the same number of such answers and quarter of first response. Both characteristics arise after baseline. This comparison illustrates how opportunities to receive recognition vary among providers. Positive scores and acceptance measure recognition, multiple recipients measure reach, and earliest responses describe timing. None directly measures answer quality.

\medskip\noindent
\textbf{Reading across sources.} The original archive and SEDE provide different views of surviving content. For example, the difference between their 2023 question counts cannot be explained by changing calendar windows alone. Individual record histories are unavailable for reconciling these snapshots. Table S8 therefore presents the two series separately.
"""
t+=r'\clearpage'+'\n'+(p/'cohort_table.tex').read_text().replace('[htbp]','[!ht]')+'\n'
q=read('paired_review_intervals').set_index(['sample','weights','timing'])
rows=[]
for k,label in [('main','Shared'),('first','First observed'),('established','Established'),('min5','At least five'),('min10','At least ten'),('first_minus_established','History contrast')]:
 for mode in ['equal','mixed'] if k=='main' else ['equal']:
    assert (k,mode,'all') in q.index
    a,b,c=[q.loc[k,mode,n] for n in ['all','answer','paired']]
    rows.append([label if mode=='equal' else 'Mixed weights',f'{int(a.N):,}',ci(a),ci(b),ci(c)])
t+=table('Answering differences on the same eligible mixed accounts at equal prior answer counts.','lrrrr','Sample & Rows & All posts & Answers & Paired shift',rows,r"""Timing uses the number of active months and last such month. Paired shifts subtract the all-post gap from the answer-timing gap. Mixed weights use observed frequencies of eligible mixed observations. Other rows weight supported cells equally. Minimum thresholds apply to all four reference matches simultaneously. The history contrast subtracts established from first-observed, accounting for shared contributors across years. All intervals are pointwise 95\% limits clustered by account.""")
t+=r"""\noindent
\textbf{Why the benchmark moves.} Let $M$ denote the mixed rate and let $C_P$ and $C_A$ denote the reference rates matched on posting and answering months. Under identical mixed weights,
\[
(M-C_A)-(M-C_P)=C_P-C_A.
\]
At equal answers $M=46.46\%$, $C_P=51.09\%$ and $C_A=45.12\%$. The paired shift is 5.97 points. The shift is zero by construction where both timing definitions coincide.

\medskip\noindent
Of the 69,581 shared observations, 35,211 had identical timing. An additional 21,402 posted in more months than they answered but ended both activities in the same month. Their weighted contribution was 2.28 points. The remaining 12,968 posted after their last answering month and contributed 3.68 points. Components are rounded independently. These are partitions of the observed shift. The last group differs on both dimensions, so its contribution cannot identify a separate effect of recency.
\clearpage
"""
v=read('scope')
rows=[]
for x in v.itertuples():
 rows.append([x.period.title(),x.weights.title(),'Return' if x.outcome=='ret' else 'Answer',f'{x.mixed:.2f}',f'{x.reference:.2f}',f'{100*x.small_share:.2f}',fmt(x.small_contribution)])
t+=table('How low volumes enter the two-to-twenty-post comparison.','lllrrrr','Source & Weights & Outcome & Mixed & Reference & Share & Contribution',rows,r"""Rates and shares are percentages. Share is the weight of the two- and three-post cells. Contribution is the signed sum of weighted gaps in those cells, in percentage points. The remaining cells make up the difference between this contribution and Table 2. Subtraction of printed rates can differ from the gap by rounding.""")
t+=r"""\noindent
\textbf{Population represented.} Each combination $j$ of year, history and exact volume has a mixed and an answer-only rate. Let $d_j$ be the mixed minus answer-only difference, and $n_j$ the number of observations in both groups combined. We average the differences using either $w_j=1/J$ or $w_j=n_j/N$, where $N=\sum_j n_j$. The archive has $J=152$ combinations, and each later cohort has 38. Both profiles contribute to estimation of the observed weights.

\medskip\noindent
\textbf{Intervals for Table 2.} In proportion units let $D=\sum_j w_j d_j$. In group $g$ of cell $j$ each observation contributes
\[
  s_g\,\frac{w_j}{n_{jg}}(Y_i-\bar Y_{jg})
  + I_{\mathrm{observed}}\,\frac{d_j-D}{N},
\]
where $s_g$ is positive one for mixed and negative one for answer-only. The second term accounts for estimating the pooled distribution and vanishes with fixed equal weights. We sum these contributions within each archive account before taking the square root of the sum of squares. For SEDE, each account appears once within a year and grouped binary outcome counts give the corresponding sum directly. Intervals use 1.96 standard errors on either side of the estimate. They describe sensitivity to account composition within the retained years, excluding changes in which records survive.

\medskip\noindent
\textbf{Scope of the results.} The 2021 SEDE rerun covers the six-to-ten-post comparison only. The broader comparison uses archive baselines from 2019 through 2022 and SEDE baselines from 2023 and 2024. The estimates are descriptive, and the archive and SEDE samples should not be combined into an uninterrupted trend.
"""
t+=r'\clearpage'+'\n'
x=read('weight_checks').set_index(['period','target','outcome'])
rows=[]
for period,key in [(a,b) for a in ['archive','2023','2024'] for b in ['volume','history']]+[('archive',str(y)) for y in range(2019,2023)]:
    a,b=[x.loc[period,key,k] for k in ['ret','ans']]
    label={'volume':'Volume','history':'Year and history'}.get(key,'Joint')
    rows.append([key if key.isdigit() else period.title(),label,f'{int(a.N):,}',ci(a),ci(b)])
t+=table('Return and answering under alternative weights for two to twenty posts.','llrrr','Baseline & Observed weights & Rows & Return & Answer',rows,r"""Mixed minus answer-only differences in percentage points with pointwise 95\% intervals. The first six rows change one distribution at a time relative to equal weights in Table 2. The last four use each archive year's own joint distribution of history and volume. Rows count eligible account-years in both profiles combined.""")
t+=r"""\noindent
\textbf{How to read the weights.} For the volume rows, we first average gaps equally over year and history combinations at each exact count. We then average these results using observed frequencies of the 19 counts. For the year and history rows we average equally over counts within each year and history combination, then weight those averages by the frequencies of those combinations. In a single SEDE cohort only the history distribution varies in this second step.

\medskip\noindent
\textbf{Example.} In 2024 the return estimate was $+1.73$ points with equal cell weights. Using the observed volume distribution alone gave $-2.91$ points. Keeping volumes equally weighted and using observed history frequencies gave $+2.26$ points. The joint estimate of $-4.02$ points retains the association between volume and history. The two separate changes are descriptive comparisons and cannot be added to recover the joint estimate.

\medskip\noindent
\textbf{Uncertainty.} Within the relevant sample, let $G$ collect cells sharing the observed characteristic, $n_G$ count their combined observations and $|G|$ count their cells. For $j$ in $G$, use $w_j=n_G/(N|G|)$ in the Table S13 calculation and replace $d_j$ in the weight estimation term by the unweighted average gap across $G$. For the annual joint rows each set contains one cell and $N$ counts that year's observations. We preserve archive account clusters. The annual intervals do not test differences between years.
"""
tex.write_text(t+r'\input{peer_table.tex}\end{document}'+'\n')

