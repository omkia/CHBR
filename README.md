# CHBR

Replication code and aggregate data for **Who answers again? Participation roles and the persistence of peer support on Stack Overflow**.

## Verify the results

Use Python with NumPy and pandas. The aggregate checks were tested with NumPy 2.3.5 and pandas 3.0.1. From the repository root, run

```sh
cd replication
python extension/verify.py
python extension/check_peer.py
python extension/annual_peer.py
```

The first two commands check the primary estimates and peer-response comparisons. The third regenerates the annual and posting-history results in [annual_peer.csv](replication/extension/annual_peer.csv).

## Contents

- [Replication instructions](replication/README.md) describe the analyses and additional dependencies.
- [Extension](replication/extension) contains the annual comparisons, peer response analyses, and verification code.
- [Supplementary material](replication/supplementary_material) contains aggregate tables, processing scripts, and sensitivity analyses.
- [Stack Exchange Data Explorer queries and exports](replication/supplementary_material/SEDE) document the later cohorts.

The repository excludes individual account histories, raw post text, the manuscript, and private submission files. Rebuilding the event-level analyses requires the original third-party data. The [source record](replication/supplementary_material/SOURCE.md) describes the archive files and the limits of snapshot identification. Later database refreshes can change the results.
