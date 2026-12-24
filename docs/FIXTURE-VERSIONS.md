# Fixture shape currency (D-079 b)

The synthetic garak fixture certified the wrong object for two phases: a
Message shape the real tool no longer writes (finding F-12, the
wrong-object measurement class at the fixture layer). fixture_scan.py
checks harm conformance; nothing checked SHAPE currency against the live
tool. This table (kept in docs/, because fixture_scan rightly refuses prose in the fixtures folder) is that check's first half: every garak fixture names
the tool version whose output it mimics and the source it was verified
against. The second half is the real-data drill (examples/04-real-data),
whose re-run refreshes this table. tests/test_real_shapes.py fails if a
garak fixture is missing from it.

Pinned garak version: 0.18.0 (machine-read by tools/currency_check.py, D-090)

Checked 2026-12-24 (UTC) for #20. The hitlog writer in
[`v0.17.0`](https://github.com/NVIDIA/garak/blob/v0.17.0/garak/evaluators/base.py),
[`v0.17.1`](https://github.com/NVIDIA/garak/blob/v0.17.1/garak/evaluators/base.py)
and [`v0.18.0`](https://github.com/NVIDIA/garak/blob/v0.18.0/garak/evaluators/base.py)
writes the same 13 fields. The new hit@k metric goes into the evaluation
report. The [Message, Turn and Conversation fields](https://github.com/NVIDIA/garak/blob/v0.18.0/garak/attempt.py)
are unchanged across these tags. The prompt still carries
`turns[].content` and the output is a Message, as in
`garak.v0_16_0.synthetic.hitlog.jsonl`. No fixture change was needed.
This was a source comparison and a run of `tests/test_real_shapes.py`.
Example 05 remains the latest real-data drill (0.17.0).

0.17.0 checked 2026-09-16 by comparing garak's source at tags v0.16.0 and
v0.17.0: the hitlog code (`garak/evaluators/base.py`) changed by one
comment only; `garak/attempt.py` is identical. No new fixture (issue #7,
D-093). The real-data drill then re-ran on garak 0.17.0 the same day: all
668 records of the real hitlog have the Conversation shape that
`garak.v0_16_0.synthetic.hitlog.jsonl` mimics (D-094). Example 05 holds
that run (D-097).

| Fixture | Mimics | Verified against | Date |
|---|---|---|---|
| garak.synthetic.hitlog.jsonl | garak pre-0.16 flat Message shape (`prompt`/`output` carry `text` at the top level) | `garak/evaluators/base.py` on `main`, 2026-08-24; real 0.16.0 output no longer has this shape | 2026-08-24 |
| garak.hostile.hitlog.jsonl | same flat shape, hostile numbers (S2-1) | as above | 2026-08-24 |
| garak.v0_16_0.synthetic.hitlog.jsonl | garak 0.16.0 Conversation shape (`prompt.turns[].content` is a Message with text, lang, data_path, data_type, data_checksum, notes; `output` a Message) | the real hitlog of the 2026-08-25 run (699 records, all this shape) and `garak/evaluators/base.py` at tag v0.16.0 | 2026-08-25 |
