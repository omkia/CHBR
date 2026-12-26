# A second extract of the 2021 cohort

The Stack Overflow coverage file shows all 12 months for questions and answers in 2019 through 2025. The latest post is dated 19 December 2026. The exact database refresh date is unknown.

Run python validate.py coverage.csv replication_2021.csv in this folder. Repeat with archive_2021.csv as the second argument to calculate the original estimates. The latter file contains aggregate counts derived from the processed archive, using the same column labels for comparison. Coverage refers to SEDE in both commands. The 180 SEDE groups have unique keys and their four follow-up outcomes sum to group size.

Mixed minus answer-only gaps in percentage points, averaged equally over five baseline volumes and two prior activity groups. Matching on answers uses the mixed group's distribution of answer counts within each group and includes answer-only controls with one to five answers.

Outcome | Matched on | Archive | SEDE
---|---|---:|---:
Any return | Volume | +8.428 | +8.224
Any answer | Volume | -9.869 | -9.992
Answer to another known account | Volume | -19.403 | -19.494
At least two answers | Volume | -12.722 | -12.709
Answers in at least two months | Volume | -10.784 | -10.749
Any return | Answers | +24.682 | +24.458
Any answer | Answers | +6.503 | +6.362
Answer to another known account | Answers | -2.936 | -3.062
Same outcome excluding mixed self-answerers | Answers | +3.473 | +3.343
At least two answers | Answers | +3.810 | +3.741
Answers in at least two months | Answers | +3.754 | +3.737

The two extracts describe overlapping historical records. Differences cannot be attributed to specific deletions or changes in ownership from these aggregates.

## Follow-up through 2025

Run python compare.py to check all three SEDE cohort exports and the archive aggregate and regenerate comparisons.csv. The 2024 file contains 176 nonempty groups. The ten volume and history strata have mixed and answer-only contributors, and each required answer count has comparison accounts. Each year's rows are separate. Do not add the 2021 rerun to the archive totals.

For each outcome, mixed and reference rates are percentages. The gap is mixed minus reference in percentage points. For equal volume, give each of the ten cells weight 0.1. For equal answers, split each mixed cell weight in proportion to its observed answer counts. Sum weights for each reused reference group before calculating variance. For self-answer subgroups restrict the mixed accounts only and recalculate weights. The possible outcome counts all uncertain parent links as other-account answers when there is no confirmed such answer. For extreme bounds subtract the reference possible rate from the mixed confirmed rate and vice versa.

Conditional on these weights, sum squared cell weights times p(1-p)/(n-1) across both groups, where p is the cell proportion and n the account count. Use 0.25 for a singleton cell. The approximate interval adds and subtracts 1.96 standard errors. It assumes independent accounts and excludes uncertainty in matching weights, shared shocks and data retention. It cannot support an independent test of change across overlapping cohorts.

At equal prior answers the 2024 mixed sample contains 5,593 accounts with at least one baseline self-answer and 2,050 without one. The gaps for answering another known account are -2.60 points (95% interval -3.96 to -1.24) and +3.78 (0.70 to 6.86), respectively. The pooled gap is -0.86 (-2.26 to +0.54). Allowing unknown ownership to favor either group gives a range of -0.97 to -0.72 for the observed point estimate. That range addresses linkage alone.

## Additional exports

Use the Stack Overflow database at https://data.stackexchange.com/stackoverflow. The 2023 baseline uses 04_replication_2023.sql and adds 180 observed groups to the analysis as a separate year. The 2023 and 2024 recognition cells in recognition_later.csv use 05_recognition.sql. All 40 account and other-owner totals agree with the corresponding cohort files. The parent folder contains extensions.py and the revised weighting checks. Aggregate cells can be small. Review release permissions and disclosure risk before publishing the unpooled files.

## Posting volume and coverage

06_volume.sql covers 2023 and 2024 baselines and all exact volumes 2–20. Save as volume_later.csv. 07_coverage.sql follows 2023–2025 questions for 30 days. Save as question_coverage.csv. Run python validate_later.py to check the seven-column, 152-row cohort export and the nine-column, three-row question export. Compare only like snapshots. If a later run differs, preserve the original exports, report discrepancies and assess the changed snapshot before pooling. The second extract uses elapsed milliseconds and permits responses in the following year. No refresh timestamp is embedded in these two exports.
