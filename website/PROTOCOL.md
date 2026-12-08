# Prospective protocol: choosing among ordered confidence bounds

Question: does taking the largest bound from a library of individually valid, fixed-order bounds preserve the requested coverage? Compare the unadjusted choice with a Bonferroni split of the significance budget. This is an original finite-family composition audit of Definition 2.1, not a new multiplicity correction, a full reproduction, the paper's MILP or a claim of validity over all distributions on [0,1].

Before any scoring, seal all 324 contexts: probability-grid denominator d in {4,6,8,12} × middle support a in {1/4,1/2,3/4} × sample size n in {2,3,4} × significance alpha in {1/10,1/5,1/4} × library size L in {2,4,8}. All observations are iid with replacement. For each context, F is exactly the finite set of all distributions on support {0,a,1} whose probability vector is (k0,k1,k2)/d with nonnegative integers summing to d. Retain all zero probabilities and repeated/equivalent context or ordering behavior. Distribution grids overlap; these are not independent samples or natural frequencies. There are 14,499 context/distribution assessments across the complete authored domain.

Represent a sample by its three category counts. Enumerate every count triple summing to n. Its exact probability under each F is the multinomial coefficient times the product of the three rational probabilities. Calculate every mean, order score, tail probability, bound, failure probability and expected bound with exact rational arithmetic. Equality b=mean is coverage; a failure is b>mean.

Eight fixed order functions are normalized nonnegative weighted averages of the sorted sample. In this exact order:
1. mean: all coefficients 1;
2. minimum: coefficient 1 only for the first order statistic;
3. maximum: coefficient 1 only for the last;
4. lower-half: coefficients 1 for the first ceil(n/2), 0 otherwise;
5. upper-half: coefficients 1 for the last ceil(n/2), 0 otherwise;
6. lower-median: coefficient 1 at position floor((n-1)/2), using zero-based positions;
7. left-heavy: coefficients n,n-1,...,1;
8. right-heavy: coefficients 1,2,...,n.
Libraries are prefixes of this list of sizes 2,4,8. Some functions coincide when n is small; do not deduplicate them after evaluation. Bonferroni divides by the declared L, including redundant functions.

For each fixed T, observed count outcome x and significance beta, implement the finite-family specialization of Definition 2.1:
 b_T(x,beta)=min{mean(F): F in the sealed family and P_F[T(X)>=T(x)]>beta}.
The tail includes ties in T, and eligibility uses a strict >beta. A witness is the lexicographically first probability-count triple among minimum-mean eligible distributions. This family always has a feasible witness because it contains a point mass at 1, all scores are monotone and T(ones)=1. Do not silently replace strict/inclusive conditions. The finite family is not a probability discretization certified to lower-bound the continuous-family answer.

Methods:
- fixed-mean: mean-order bound computed at alpha; a prespecified simple valid control on this finite family;
- unadjusted-max: maximum over all L individual bounds computed at alpha;
- split-max: maximum over the same L bounds computed at alpha/L.
Choose the first order in the declared list when bounds tie, preserving this choice in saved results. Each split bound has failure probability at most alpha/L on F, so the union bound certifies split-max at alpha. The unadjusted maximum has no such alpha guarantee. This is a known composition fact being exercised, not a claimed discovery or defect in the authors' fixed-order theorem. No randomness from MILP scenarios or solver gap enters this audit.

Primary endpoints: number of the 324 contexts with at least one F whose exact failure probability exceeds alpha, and number of the 14,499 context/distribution assessments exceeding alpha, separately for unadjusted-max and split-max. Record the largest exact failure/alpha ratio. Secondary: each fixed order's coverage, total sample outcomes with an increased unadjusted bound over fixed-mean, expected-bound differences between methods under each F, worst coverage shortfall, and strata by d,a,n,alpha,L. Do not claim a general prevalence or optimized utility.

No stochastic sampling, seeds, confidence intervals, tuning or early stopping. Run the entire frozen domain once. Any post-hoc illustrative cases must be labeled. Preserve zero-event/tied cases and all first failures. No expansion of the domain after inspecting results without a new prospective amendment.

Independent verification: enumerate all ordered iid sample sequences, multiply their integer probability weights and aggregate by count outcome. Independently recompute score ranks, inclusive tails, strict eligibility, minimum-mean witnesses, argmax ties, coverage and every saved aggregate/stratum without importing scorer code. Add hand boundary cases, invalid context rejection, planted output corruptions and preserved-original clean replay. Fresh-environment checks and browser/export/hosting verification are separate gates.

Source interpretation: the paper's Appendix D.2 prints a union in Equation 205, while its displayed subsequent union-bound argument uses intersection language. This audit defines bound maxima and their failure-event unions explicitly from elementary event algebra; it does not execute that inconsistent printed set formula or claim an upstream implementation bug. Source author claims about fixed-order optimality remain distinct from this composition experiment. Alternative 26-page admissibility paper is acquired but unread.
