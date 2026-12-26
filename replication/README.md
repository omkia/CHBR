# Standalone data deposit

This version omits the article and figures. For the main aggregate and recipient results run python extension/verify.py and python extension/check_peer.py. To run checks that compare against printed text, copy the separate article source into manuscript/manuscript.tex or use the complete Supplement S2 supplied with the paper. The following instructions describe the complete supplement.

# Supplement S2. Replication data and code

Who answers again? Participation roles and the persistence of peer support on Stack Overflow

Unzip the entire directory. Run commands from this directory in a working copy. All paths are relative. Keep the manuscript, extension and supplementary_material directories together. No account identifiers, private arrays or post text are needed for the aggregate checks. The aggregate checks were tested with pandas 3.0.1 and NumPy 2.3.5. Plot generation additionally uses Pillow and Arial.

## Primary results

1. Run `python extension/verify.py`. This reconciles 304 rows of archive_cells.csv with supplementary_material/exact.csv, verifies the 24 rows of decomposition.csv and compares the primary standardized rates and intervals with Table 1.
2. Run `python supplementary_material/verify_scope.py` to check the weighting targets, Table 2, support and additional tables.
3. Run `python extension/fixed_population.py supplementary_material` to regenerate fixed_population.csv for the six cohorts. The raw_gap column uses each profile's own composition. The fixed_gap column uses common weights from the archive, aggregated over year. The 38 history and volume weights are held fixed for all annual intervals. No comparison between years assumes independent cohorts.
4. Run `python extension/plots.py` to regenerate Fig1.tif and Fig2.tif from gradient.csv and weights.csv. The first plot uses the truncated power basis for a cubic spline with knots at 5, 10 and 15. The submitted vector plots use supplementary_material/figures.py with Matplotlib and SciPy. Its volume.pdf and history.pdf are Figure_1.pdf and Figure_2.pdf respectively. The both and answers_only fields partition the answered outcome.

Each archive row represents one year, history, exact volume and profile. Established = 1 indicates a prior visible post. Mixed = 1 indicates both questions and answers. The peer field counts accounts answering another identified owner. Questions alone equals returned minus answered. Rates are percentages and differences are percentage points. Calculations use unrounded values.

For each archive outcome and weighting rule, cross_year.csv reports six sums of products of account influence contributions across pairs of years in proportion units. The variance is the sum of the within-year squared contributions computed from the cells plus twice the sum of the six cross-year terms. The products reflect repeat accounts and allow clustered intervals to be reconstructed without disclosing records. The annual SEDE samples require no cross-year terms. See Supplement S1 for the influence calculation.

## Additional results and sources

Run `python supplementary_material/validate.py`, `python supplementary_material/check_tables.py`, `python supplementary_material/check_composition.py`, `python supplementary_material/verify_revision.py` and `python supplementary_material/SEDE/validate_later.py`. These check the secondary tables and identities. Consult supplementary_material/README.md and supplementary_material/SOURCE.md for rebuilding event histories, file hashes, external data access and limitations. The SEDE subdirectory contains the exports and SQL. Later snapshots may differ.

For a full rebuild, use the private arrays created by supplementary_material/prepare.py, then run `python extension/decomposition.py ARRAY_DIRECTORY supplementary_material`. This regenerates archive_cells.csv, decomposition.csv and cross_year.csv. Individual histories are required to regenerate the cross-year terms and some secondary uncertainty estimates. No individual records are distributed here.

The manuscript LaTeX is in manuscript/manuscript.tex. The source for Supplement S1 is supplementary_material/additional_tables.tex. Compile each separately using Tectonic or a compatible LaTeX distribution. Figure captions in the main document correspond to the separately supplied TIFF files.


## Recipient checks for Table S15

Run python extension/check_peer.py. The check compares all_cells.csv with the original archive counts and checks the rates and account-clustered intervals in peer_results.csv and peer_benchmarks.csv. The prior_peer_cells.csv file requires a baseline answer to a different known account. joint_peer indicates a return in both roles with at least one peer response. joint_self indicates both roles with all answers to the same owner's questions. joint_unknown indicates both roles without an identified peer and with at least one unresolved question owner. These fields partition both.

Files beginning match_ give counts and outcome totals by year, established status, matching variable and profile. The matching variable is volume for posts and prior_count for prior peer responses. A repeat_ prefix requires at least two such responses in both profiles. Match-specific weights are proportional to the mixed counts. Reference observations with no mixed counterpart are omitted. Cross_sum is the sum of within-account score products over unordered pairs of different years. Add twice that term to the variance reconstructed from the marginal cells. See Table S15 for the linearization.

To regenerate the files from the same private arrays as decomposition.py, run python extension/peer_history.py ARRAY_DIRECTORY supplementary_material and python extension/benchmark.py ARRAY_DIRECTORY supplementary_material. The scripts use the first argument for input and write aggregate outputs beside the scripts. Distinct account counts are computed from the private arrays and cannot be recovered from annual marginal cells alone.

## Annual benchmark comparisons (Table 3)

Run python extension/annual_peer.py from the package root. The script regenerates annual_peer.csv from the four match files. Within each cohort, it estimates pooled and separate first-observed and established comparisons. It checks that both matching rules retain the same number of mixed observations and peer outcomes, and that weighted annual gaps recover the pooled estimates. The annual variance uses the cell contributions of Table S15 without the cross-year terms because each account occurs once in each baseline year. The estimates across years are correlated. The repeated-response rows require two or more prior peer responses. The article labels the narrower six-to-ten-post analyses as Appendix A, Tables A1–A3.
