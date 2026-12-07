# Judge Switch / WMT24 replay

Keep an untouched copy. Work in an empty directory on a case-sensitive file system.
Export all attachments from this PDF in binary form and run python restore.py.
Alternatively export only restore.py, install PyMuPDF, then run python restore.py /path/to/WMT24_Results.pdf.
If your viewer hides attachments, use PyMuPDF from an empty directory:
    python -c "import fitz,pathlib,sys; d=fitz.open(sys.argv[1]); pathlib.Path('restore.py').write_bytes(d.embfile_get('restore.py'))" /path/to/WMT24_Results.pdf
Inspect the code first. Flat double underscores map the bundled files to subdirectories.

## Verify before rerunning
Use a trusted CA bundle. Substitute its location if needed. For each row run
    openssl ts -verify -data DATA -in RESPONSE -CAfile /etc/ssl/certs/ca-certificates.crt
Repeat replacing -data DATA by -queryfile REQUEST to check the original nonce.
Inspect dates with openssl ts -reply -in RESPONSE -text. For historical verification after certificate expiry, use a suitable historical trust store and verification time.
DATA | RESPONSE | REQUEST
protocol.txt | proof/timestamp.sectigo.com.tsr | proof/request.tsq
proof/inputs.json | proof/inputs.tsr | proof/inputs.tsq
proof/results.json | proof/results.tsr | proof/results.tsq

The results manifest covers bundled scripts, outputs, release snapshots and earlier evidence. It excludes itself, its own receipt and this PDF layout. A timestamp attests to a digest by a time. The sequence of local acquisition and execution is an internal record.
For optional inspection of four upstream files hashed by inputs.json, use
https://github.com/google-research/mt-metrics-eval/tree/68a481aea1a787392d55af8f76ac8ef40c5f4664/mt_metrics_eval
See meta_info.py, data.py, stats.py and converters/score_mqm.py. These are provenance references. The replay uses the frozen roster and reads the release directly.

## Reproduce in a disposable copy
Use CPython 3.12.16 with NumPy 2.3.5 and pandas 2.2.3. Enable assertions. Do not use -O.
    python restore.py --data
The original archive (~870 MiB) is fetched only if needed. You can supply wmt/source.tgz yourself. The live archive may change. Do not substitute different bytes for a replication. The original release is not bundled. Observe its terms.
    mv results reference
    python partial_check.py
    python run.py
    python crosscheck.py
    python summaries.py
    python diagnostic.py
    for f in reference/*.csv reference/*.json; do cmp "$f" "results/${f##*/}" || break; done

Logs contain execution times and are excluded from this comparison. On platforms with different newlines or float format, compare parsed values. Witness lists specify which documents use B. All other documents use A. The summary pairs random prefixes within each permutation. Diagnostic and matched-weight analyses are exploratory. The canary omission check is also exploratory. The ready directory is a separate copy of the Paper 9 public planner, unrelated to the WMT calculation.
