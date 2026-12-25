# The record of predictions

The scored record behind [`../THE_METHOD.md`](../THE_METHOD.md) §3.

| file | what it is |
|---|---|
| [`predictions_ledger.csv`](predictions_ledger.csv) | one row per registered prediction or calibration found in the repository (456 rows): its file, the line where the outcome is written, the date, the round, who it came from, the outcome and the kind |
| [`tally.py`](tally.py) | re-reads every outcome line, flags any row whose line does not carry its outcome, and counts the ledger |
| [`tally.log`](tally.log) | the output of `tally.py` |
| [`LEDGER_NOTES.md`](LEDGER_NOTES.md) | how the ledger was built: conventions, judgment calls, scoring inconsistencies found in the repository, and the git audit |
| [`registration_evidence.csv`](registration_evidence.csv) | for every row, what git shows about when its registration became public |
| [`registration_commits_seven_levels.csv`](registration_commits_seven_levels.csv) | for each seven_levels round, its registration commit and first scoring commit |
| [`census/`](census/) | the hand-read rows (`chunks/`), the script that checks and writes the ledger, and the audit scripts |

To count it again:

```
python -I -B -X utf8 tally.py
```

The ledger was built on 24 December 2026 by an AI agent (Claude, in Claude Code), reading each registration file. It
has not been checked by anyone outside. A row that looks wrong can be checked against its file and line.
