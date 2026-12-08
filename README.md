# Order Budget

Inspect how choosing the largest of several confidence bounds can exceed a fixed failure budget. This application presents saved exact rational calculations over 324 declared finite-family contexts, inspired by Definition 2.1 of My Phan and Erik Learned-Miller’s *Towards Automated Confidence Bound Provers and Searchers* (arXiv:2607.10379v1).

The unadjusted choice violates its budget in 12 of 14,499 context/distribution assessments. The fixed mean ordering and equal-split control have zero violations in this finite domain. These overlapping authored grids are not natural frequencies or coverage over every distribution on [0,1]. This is an independent finite enumeration, not the paper’s MILP solver, continuum theorem reproduction, or an endorsed project.

Use the bound inspector to change the evaluation distribution, reported policy, sample outcome and fixed ordering. The family atlas filters the sealed contexts. Native JSON includes the full saved context and result, selected fields and scoped source hashes; CSV exports the filtered atlas.

Run `python3 research/check.py`, `python3 research/controls.py`, `python3 research/fresh_check.py`, and `python3 build.py`. Serve `website` with a local HTTP server. Python standard library only. Inputs and protocol were sealed before scoring; original outputs remain unchanged. Read PROTOCOL.md, FINDINGS.md, SOURCES.md and QA.md for boundaries and evidence.
