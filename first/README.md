# When two judges agree on the winner

Prompt-level experiments · 8 December 2026

## Try the result

Open Judge_Switch.html locally. The 490-prompt example loads automatically. Inspect the exported order. At step 421 the margin falls to −20. Each prompt moves at most five positions. Every displacement up to four rules out a strict reversal for that comparison. To compare your own pair, use the exact CSV header in results/demo.csv. Supply additive contributions in a common integer unit, one row per switching unit, in the planned order. Do not refit a ranking model on the two displayed columns. The calculator checks one comparison at a time. Repeat on the same frozen roster for every rival.

The PDF states the assumptions, proofs, exploratory choices and limitations. No human or independent external replication is claimed. OpenAI ChatGPT/Codex helped develop the analysis, write the code and draft the material.

## Replay from source

Use Python 3.12 in a fresh directory. The first run downloads three public Parquet files, about 34 MB, and verifies SHA-256 hashes. To work offline supply the same files in data/ under their original filenames. Read study.py for immutable dataset revisions, names and hashes. Running the scripts regenerates the files under results/. Keep an untouched copy for comparison.

    python -m venv env
    . env/bin/activate
    python -m pip install -r requirements.txt
    python study.py
    python queues.py
    python sensitivity.py
    python mt.py
    python queue_test.py
    python validate.py
    python figure.py

For Windows use env\Scripts\activate. See the parent README.md to rebuild the full manuscript.

## Reading the outputs

- judge_pairs.csv lists pairs with a common unique leader. The pair frame drops incomplete prompts separately for each pair. The global frame uses one common subset. A and B follow lexical configuration order. first_A starts at A. The 1% and 5% budgets take the better direction. half tests floor(n/2) switches from A. The other path columns exist only for the pair frame. The tie breaker for all starting-gap rules is ascending prompt ID.
- witnesses.json records a smallest violating set starting at A for each feasible pair and frame. validate.py recomputes scores by direct opponent comparison and checks all 777 examples and minimality. The 777 include the second frame on overlapping data.
- size.csv compares strict thresholds in basis points of the normalized win share. The repeated uniform paths use PCG64 with seed 20261208 + 100i + j for zero-based sorted evaluator indices i < j. Certifiably impossible cases contribute exact zeros. The event checks every prefix and all rivals. A path through intermediate updates is the sampling unit. No probability for actual deployment is estimated.
- queues.csv covers both directions under the small-gap-first rule. Blank width means impossible. A zero means the reference order already crosses. prefix is a violating time. min_A and min_B are the two endpoint margins against that row’s selected rival. demo.json gives the example order using 1-based positions in demo.csv. queue_test.py compares the sliding-window bound and witnesses with enumeration through length eight.
- mt_summary.csv and mt_pairs.csv use oriented, matched, fixed-denominator system scores. Margins are fractions of one. Question IDs denote whole units for switching. first and last refer to feasible exact budgets. The same 20,000 question permutations use PCG64 seed 1729 in each frame. Human votes are observations with incomplete coverage.
- figure.py regenerates the two panels. All scripts are local apart from fetching the public inputs. No prediction text or human conversations are bundled.

## Data credits

JuStRank, Gera et al., ACL 2025. https://aclanthology.org/2025.acl-long.34/ and https://huggingface.co/datasets/ibm-research/justrank_judge_scores . Derived midranks, subsets, margins and queue examples were computed for this study. The archived judgments are provided under the included CDLA-Permissive-2.0 terms.

MT-Bench, Zheng et al., NeurIPS 2023. https://arxiv.org/abs/2306.05685 and https://huggingface.co/datasets/lmsys/mt_bench_human_judgments . The source is licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). We reoriented, aggregated, filtered and recombined the judgments. Neither source team has endorsed these analyses.
