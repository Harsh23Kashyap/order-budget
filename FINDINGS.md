# Selection can combine the failure events of valid ordered bounds

The unadjusted maximum exceeds its nominal failure budget in **12 of 324 authored contexts**, covering **12 of 14,499 context/distribution assessments**. Fixed mean ordering and split-budget maximum have zero violations on the declared families. Each fixed-order bound also passes its own exact coverage check.

| Reporting rule | Contexts with a violation | Distribution assessments with a violation | Largest failure/α ratio |
|---|---:|---:|---:|
| Fixed mean ordering at α | 0 | 0 | 1 |
| Maximum over the library's α bounds | 12 | 12 | 35/32 |
| Maximum over the library's α/L bounds | 0 | 0 | 1/2 |

The largest exact coverage shortfall is 3/160, or 1.875 percentage points. All observed violations occur in the eight-order library. The grids overlap and some orderings coincide for small samples; neither contexts nor distribution assessments are independent samples. These are complete finite-domain counts, not natural frequencies.

A post-hoc opening example is context 42, distribution F11. Support is {0,1/2,1}; probabilities are {1/2,1/4,1/4}; true mean is 3/8; n=3; α=1/5; L=8. Failure probabilities are 1/16 for fixed mean, 13/64 for unadjusted maximum and 1/64 for split maximum. Sample outcome 3 has counts (0,2,1) and probability 3/64. Its mean-order bound is 3/8, while the selected left-heavy bound is 1/2. The split-budget maximum is 3/8. Equality with the mean is coverage.

Context 69, F11 is the post-hoc largest relative miss: middle support 3/4, probabilities {1/2,1/4,1/4}, mean 7/16 and α=1/5. Unadjusted failure is 7/32, giving ratio 35/32. Fixed mean failure is 1/8 and split failure is 1/64.

The study implements Definition 2.1 exactly on sealed finite distribution families. It does not implement the paper's sampled MILP or certify answers for probability vectors outside those families. Splitting the budget is a known union-bound correction, not a new statistical method or a defect in the fixed-order theorem. It can reduce the reported bound and expected bound. These finite examples do not evaluate an optimal choice of multiplicity correction.

The independent checker uses every ordered iid sample sequence and integer probability products instead of the scorer's multinomial formula. It verifies 565,461 sequence/distribution instances, 3,348 sample records, 31,248 individual/split bound witness records, 149,823 exact outcome probabilities, 43,497 expected-bound fields, all coverage calculations, strict tail boundaries, witness/argmax ties and aggregate strata. Nine hand groups, nine malformed contexts and eight planted corruptions pass; clean replay preserves original bytes. Two fresh local runs and independent checks agree exactly with original results. Original scientific logs are retained; no first scientific failure occurred.

Local application checks have started. Browser exports match the saved context/result, selection fields and all source hashes; all 12 filtered CSV rows match. All 324 website case records and 27 shard hashes match preserved evidence. Accessibility, deliberate-load recovery, revised coverage-label recheck, fresh-environment CI and hosted verification remain publication gates. No public deployment claimed yet.
