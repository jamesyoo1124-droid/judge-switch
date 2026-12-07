# Judge Switch

Can a leaderboard briefly change winners while a team replaces one judge with another? Both judges can agree on the winner and still leave room for a reversal. This repository measures that possibility and the work needed to rule it out.

[Author preprint](https://doi.org/10.5281/zenodo.24955980) · [Archived software v1.0.0](https://doi.org/10.5281/zenodo.24955984) · [Report a result](https://github.com/jamesyoo1124-droid/judge-switch/issues)

## Try one comparison

Download the repository or extract the software archive. Open [first/Judge_Switch.html](first/Judge_Switch.html) in a browser and load the 490-prompt example. With a displacement limit of four positions the leader cannot fall strictly behind this rival. At five, inspect the order at step 421. The integer margin reaches −20. For another comparison, use the columns in [demo.csv](first/results/demo.csv) and keep the roster fixed.

For an offline check with Python 3.12 and no extra packages, run from the project root

    python reproduce.py

This verifies the distributed file hashes, recomputes the queue threshold, checks Tables 8 and 9 against derived files and tests 1,000 small partial tables. It reads no raw judgments.

## Recompute from public scores

In a fresh Python 3.12 environment on a case-sensitive filesystem, run

    python -m pip install -r requirements.txt
    python reproduce.py --full

Allow about 905 MiB of downloads and extra space for extraction. No model calls are needed. The scripts check pinned inputs, recompute tables, verify witnesses and optimal costs, and regenerate four figures in a new replay-output directory. Use --output NEW_DIRECTORY for a second run. Tied optimal subsets may differ. The comparison checks their costs. Numerical libraries, line endings and fonts can affect exact files. The original run used CPython 3.12.16 on Linux with assertions enabled.

For local inputs add --cache PATH. Place the three named Parquet files from first/study.py under PATH/first and the pinned WMT archive at PATH/source.tgz. A changed upstream archive will fail verification. Retain the matching version if available.

## Find a result

| Paper | Start here | What to inspect |
|---|---|---|
| Table 1 | first/study.py and sensitivity.py | results/size.csv and the threshold in basis points |
| Table 2 and Figure 1 | first/queues.py and figure.py | queues.csv and demo.json in first/results |
| Table 3 | first/mt.py | mt_summary.csv and mt_pairs.csv |
| Tables 4 and 6 | wmtstudy/run.py and summaries.py | direction-specific pairs, pilots and summary.json |
| Table 5 and Figure 2 | wmtstudy/extension.py and plots.py | weight_intervals.csv |
| Table 7 and Figure 3 | wmtstudy/extension.py and plots.py | negative_bounds.csv |
| Table 8 and Figure 4 | wmtstudy/oracle.py, order_test.py, oracle_summary.py and plot4.py | oracle.csv and order_results.csv |
| Table 9 | reproduce.py and the three archive summaries | different denominators for each archive |
| Online Appendix 1 | run python stratify.py inside wmtstudy | costs by endpoint agreement and language direction |

The four figure PDFs and article source are in paper. Run pdflatex Judge_Switch.tex twice there. This distribution replaces the earlier PDF extraction step. The historical WMT instructions in wmtstudy/REPLAY.md are preserved because the timestamp manifest covers that file. Skip its PDF export step. The ready directory preserves a separate audit planner snapshot included in that manifest.

## Interpret the result

In 759 WMT24 comparisons the mean minimum fraction of segments needed was 15.59% in 579 possible cases and 94.91% in 180 ruled-out cases. The minimum uses hindsight. An order based on initial scores used 29.87% and 95.75%, respectively. These are means of within-comparison fractions. A possible reversal need never occur in a particular deployment.

Only the original WMT analysis described in protocol.txt was fixed in advance. Matched weighting comparisons and the full cost analysis are exploratory. Timestamp receipts attest to digests at particular times. The checks here are internal. If you run a check, please report your version, method and result, including disagreements. Indicate whether you used these scripts or an independent implementation. Omit private data.

## Attribution and terms

Jae-hyun Yoo, 2026. Cite the [paper](https://doi.org/10.5281/zenodo.24955980) for the analysis and the [software](https://doi.org/10.5281/zenodo.24955984) for this implementation. OpenAI assisted with the research, code and writing as described in the paper.

- The MIT license covers original code and software documentation. The preprint, its source and figures are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party materials retain their existing terms.
- [JuStRank and MT-Bench credits](first/README.md) describe the transformations. Preserve the included CDLA-Permissive-2.0 notice for JuStRank. Credit Zheng et al. for MT-Bench under CC BY 4.0.
- WMT24 scores are aggregated and reranked by document. See the paper, [toolkit](https://github.com/google-research/mt-metrics-eval) and wmtstudy/wmt/manifest.json for sources. Observe the providers' terms. Raw archives are downloaded separately.
