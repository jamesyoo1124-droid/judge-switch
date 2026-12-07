# How many answer keys should we review before reporting a benchmark winner?

[Open the live calculator](https://jamesyoo1124-droid.github.io/benchmark-audit-planner/) · [Example CSV](https://jamesyoo1124-droid.github.io/benchmark-audit-planner/example.csv)

For offline use, save [index.html](index.html) and open it in a browser.

The calculator estimates the review workload for a fixed exact-match comparison and computes the minimum uniform sample size under each of three review assumptions. Your predictions stay on your device. No account or installation is needed.

**Try it in one minute.** Choose GSM8K and leave the risk limit at 5%. Under perfect detection, 164 of the 211 active keys suffice. Reviewing 163 exceeds the limit. The minimum rises to 172 under the 99% per-error detection assumption and to 206 if one missed error is allowed per sample. These are planned numbers of distinct keys.

## Bring your own predictions

1. Download or copy [example.csv](example.csv). Use one row per item. Put the supplied answer first, the current leader second and the rivals next. Use distinct headers and complete, standardized labels. The limit is 5,000 items and 32 models.
2. Open **Use your own prediction CSV** and choose the file. The three-row example has two active items. Under perfect detection both need review at 5%. Allowing one missed error makes that target infeasible, even with both items reviewed.
3. Choose a risk limit and select **Calculate**. Check whether your team can justify the review assumption. If you export a plan, inspect row positions and notes before sharing.

## What the number means

Freeze the rows, model outputs and scoring rules before sampling. Each item has one shared correct key. Each predicted label must be a possible key. Items carry equal weight and the leader may tie. Draw uniformly without replacement from the active rows. Release the claim only if the review finds no error.

The risk limit bounds the unconditional chance of releasing a false claim under these assumptions. A clean review does not give a posterior probability that the leader is correct. For the 99% option, every erroneous item must meet that detection floor conditional on being sampled. Average reviewer accuracy alone is insufficient.

The calculator does not select rows, establish reviewer accuracy or optimize stratified quotas. Its stratified comparison numbers come from Table 2 of the paper. The uniform counts are recomputed locally.

## Reproduction and feedback

[Share feedback on GitHub](https://github.com/jamesyoo1124-droid/benchmark-audit-planner/issues). Please post only information you are comfortable sharing publicly.

If you try the method, an independently calculated count, discrepancy or workflow constraint would be useful. Please omit private records. The version, active row count, reversal size, risk limit and assumed detection model usually suffice.

Method and attribution: Jae-hyun Yoo, [Auditing benchmark leaders when reviewers can miss answer-key errors](https://doi.org/10.5281/zenodo.24912629), preprint. The calculator was prepared with OpenAI assistance.
