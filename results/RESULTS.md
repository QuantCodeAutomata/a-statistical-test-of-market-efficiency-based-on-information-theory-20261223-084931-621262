# Results

Replication of Xavier Brouty and Matthieu Garcin, "A statistical test of market
efficiency based on information theory", arXiv:2208.11976v1, 2022
(<https://arxiv.org/abs/2208.11976>).

All numbers below come from the tables saved in this directory. Verdicts:
*reproduced* = within 10 % of the paper's value with the same sign (or within the
rounding of a value close to zero); *not reproduced* = opposite sign or more than
50 % away; *partially reproduced* = anything in between. Values "read in Figure k"
are approximate readings of a plotted curve.

## Monte Carlo comparison of simulated and asymptotic gamma distributions of the market information under market efficiency

Setup: 1,000 binary trajectories of i.i.d. Bernoulli(0.5) symbols for (L = 1,
n = 100) and (L = 2, n = 4000), compared with Gamma(2^(L-1), 1/(n ln 2))
(Figures 2 and 3). Files: `exp1_metrics.csv`, `exp1_fit.csv`,
`exp1_paper_comparison.csv`, `exp1_figure2.png`, `exp1_figure3.png`.

| L, n | Quantity | Replication | Paper | Verdict |
|---|---|---|---|---|
| 1, 100 | simulated CDF at 0.01 | 0.482 | 0.48 (Figure 2) | reproduced |
| 1, 100 | simulated CDF at 0.02 | 0.761 | 0.75 (Figure 2) | reproduced |
| 1, 100 | simulated CDF at 0.04 | 0.947 | 0.93 (Figure 2) | reproduced |
| 1, 100 | gamma density at its mode (0) | 69.3 | about 69 (Figure 2 reads 70) | reproduced |
| 1, 100 | simulated mean | 0.01398 | 0.0144 = 1/(n ln 2) | reproduced |
| 2, 4000 | simulated CDF at 0.0005 | 0.414 | 0.40 (Figure 3) | reproduced |
| 2, 4000 | simulated CDF at 0.001 | 0.782 | 0.78 (Figure 3) | reproduced |
| 2, 4000 | gamma density at its mode | 1020 | about 1,000 (Figure 3) | reproduced |
| 2, 4000 | simulated mean | 0.000707 | 0.00072 = 2/(n ln 2) | reproduced |

Simulated against asymptotic moments and quantiles:

| Quantity | L = 1 sim. | L = 1 gamma | L = 2 sim. | L = 2 gamma |
|---|---|---|---|---|
| mean | 0.01398 | 0.01443 | 0.000707 | 0.000721 |
| variance | 0.000184 | 0.000208 | 2.545e-07 | 2.602e-07 |
| 95 % quantile | 0.0404 | 0.0432 | 0.00168 | 0.00171 |
| 99 % quantile | 0.0620 | 0.0664 | 0.00241 | 0.00239 |
| 99.9 % quantile | 0.0895 | 0.0997 | 0.00346 | 0.00333 |

The paper's claim that the gamma law matches the simulations is reproduced: the
Kolmogorov-Smirnov p-values are 0.107 (L = 1) and 0.643 (L = 2). The estimator is
never negative (minima 0 and 3.2e-06), and the simulated means lie 1.04 and 0.90
standard errors below the asymptotic means.

## Kolmogorov-Smirnov assessment of the asymptotic gamma approximation across sample sizes

Setup: L = 1, 1,000 trajectories per n, one-sample KS distance D to
Gamma(1, 1/(n ln 2)) (Figure 4). "Single run" is one seeded simulation, the
counterpart of the paper's figure; "median" is over 100 independent repetitions.
Files: `exp2_metrics.csv`, `exp2_paper_comparison.csv`, `exp2_thresholds.csv`,
`exp2_figure4.png`.

| n | D, single run | D, median | D read in Figure 4 | Verdict (single run) | Verdict (median) |
|---|---|---|---|---|---|
| 10 | 0.1405 | 0.1435 | 0.099 | partially reproduced | partially reproduced |
| 20 | 0.1042 | 0.0928 | 0.084 | partially reproduced | partially reproduced |
| 50 | 0.0582 | 0.0539 | 0.070 | partially reproduced | partially reproduced |
| 80 | 0.0489 | 0.0445 | 0.054 | reproduced | partially reproduced |
| 100 | 0.0491 | 0.0391 | 0.041 | partially reproduced | reproduced |
| 150 | 0.0331 | 0.0343 | 0.035 | reproduced | reproduced |
| 200 | 0.0399 | 0.0335 | 0.030 | partially reproduced | partially reproduced |
| 300 | 0.0268 | 0.0283 | 0.026 | reproduced | reproduced |
| 400 | 0.0356 | 0.0293 | 0.025 | partially reproduced | partially reproduced |
| 600 | 0.0395 | 0.0281 | 0.027 | partially reproduced | reproduced |
| 800 | 0.0285 | 0.0282 | 0.027 | reproduced | reproduced |
| 1000 | 0.0212 | 0.0266 | 0.025 | partially reproduced | reproduced |

D falls with n and then stays at the Monte Carlo noise level, as in Figure 4.

Critical distances for 1,000 draws and the first grid value of n from which the
gamma law is no longer rejected:

| p-value | exact critical D | line drawn in Figure 4 | Verdict (line) | p-value of the drawn line | from n, single run | from n, median D | from n, drawn line |
|---|---|---|---|---|---|---|---|
| 5 % | 0.0428 | 0.038 | partially reproduced | 0.109 | 150 | 100 | 150 |
| 1 % | 0.0513 | 0.044 | partially reproduced | 0.040 | 60 | 60 | 100 |
| 0.1 % | 0.0615 | 0.049 | partially reproduced | 0.016 | 50 | 50 | 60 |

The paper states that the asymptotic distribution is valid for n of about 100 or
more. At the 5 % level this is reproduced by the median distance (n = 100) and
partially reproduced by the single run (n = 150). At n = 100 the law is rejected
at 5 % in 35 % of the repetitions, and at n = 1000 in 7 %.

## Numerical evaluation of the asymptotic error bound of the binomial characteristic-function approximation

Setup: the bound of equation (10) with p_j = 1/2, t = 1, epsilon = 1 and
q = 2, ..., 5 (Figure 1), for n_j from 50 to 1000. Files: `exp3_metrics.csv`,
`exp3_paper_comparison.csv`, `exp3_validation.csv`, `exp3_figure1.png`,
`exp3_exact_vs_bound.png`.

Each cell is "replication / value read in Figure 1 (verdict)"; R = reproduced,
P = partially reproduced, N = not reproduced.

| n_j | q = 2 | q = 3 | q = 4 | q = 5 |
|---|---|---|---|---|
| 200 | 0.0137 / 0.02 (P) | 0.0757 / 0.07 (R) | 0.270 / 0.26 (R) | 0.731 / 0.72 (R) |
| 400 | 0.0041 / 0.01 (N) | 0.0212 / 0.02 (R) | 0.074 / 0.07 (R) | 0.196 / 0.19 (R) |
| 600 | 0.0020 / 0.00 (R) | 0.0101 / 0.01 (R) | 0.034 / 0.03 (R) | 0.091 / 0.09 (R) |
| 800 | 0.0012 / 0.00 (R) | 0.0060 / 0.00 (N) | 0.020 / 0.01 (N) | 0.052 / 0.05 (R) |
| 1000 | 0.0008 / 0.00 (R) | 0.0040 / 0.00 (R) | 0.013 / 0.01 (R) | 0.034 / 0.03 (R) |

16 cells are reproduced, 1 partially and 3 not. The ordering q = 2 < 3 < 4 < 5
holds at every n_j up to 1000, and the fitted decay exponents equal
-2 + 1/(2q) (-1.75 for q = 2).

Added validation (not in the paper): the exact remainder |R|, obtained by summing
over the binomial distribution, is below the bound at all 951 values of n_j for
every q. It is at most 0.0007 times the bound, so the bound is very loose.

## Critical values of the market-efficiency test as a function of sample size

Setup: c(n) is the (1 - alpha) quantile of Gamma(1, 1/(n ln 2)) for L = 1
(Figure 5); `src/gamma_test.py` also returns p-values and rejection decisions for
any (I, n, L). Files: `exp4_metrics.csv`, `exp4_paper_comparison.csv`,
`exp4_figure5.png`.

| n | p = 5 % | read in Figure 5 | p = 1 % | read in Figure 5 | p = 0.1 % | read in Figure 5 |
|---|---|---|---|---|---|---|
| 100 | 0.0432 | - | 0.0664 | - | 0.0997 | - |
| 200 | 0.0216 | 0.020 (R) | 0.0332 | 0.034 (R) | 0.0498 | 0.052 (R) |
| 400 | 0.0108 | 0.010 (R) | 0.0166 | 0.016 (R) | 0.0249 | 0.025 (R) |
| 600 | 0.0072 | 0.007 (R) | 0.0111 | 0.011 (R) | 0.0166 | 0.016 (R) |
| 800 | 0.0054 | 0.005 (R) | 0.0083 | 0.009 (R) | 0.0125 | 0.012 (R) |
| 1000 | 0.0043 | 0.006 (P) | 0.0066 | 0.007 (R) | 0.0100 | 0.010 (R) |

R = reproduced, P = partially reproduced. The one partial cell is a reading that
exceeds the reading of the same curve at n = 800, although the curve decreases as
1/n. The 1/n decrease and the order of the three curves are reproduced.

## Rolling-window test of weak-form efficiency on CAC 40, Russell 2000, Perficient and BTC/USD (2021)

Setup: L = 1, window of the last 100 daily returns (99 pairs), null law
Gamma(1, 1/(100 ln 2)), 2021 data, each asset on its own calendar (section 4,
Figure 6). Files: `exp5_metrics.csv`, `exp5_paper_comparison.csv`,
`exp5_alternative_series.csv`, `exp5_alternative_comparison.csv`,
`exp5_ranking.csv`, `exp5_figure6.png`.

| Asset (symbol, source) | dates | first estimate (paper) | level | rejected, % | paper, % | Verdict |
|---|---|---|---|---|---|---|
| CAC 40 (^FCHI, Yahoo Finance) | 158 | 2021-05-26 (same) | 95 % | 60.1 | 60.8 | reproduced |
| | | | 99 % | 32.3 | 31.0 | reproduced |
| | | | 99.9 % | 4.43 | 4.4 | reproduced |
| Russell 2000 (^RUT, Yahoo Finance) | 152 | 2021-05-27 (same) | 95 % | 0 | 0 | reproduced |
| | | | 99 % | 0 | 0 | reproduced |
| | | | 99.9 % | 0 | 0 | reproduced |
| Perficient (PRFT, Massive) | 152 | 2021-05-27 (same) | 95 % | 55.9 | 57.0 | reproduced |
| | | | 99 % | 14.5 | 15.2 | reproduced |
| BTC/USD (X:BTCUSD, Massive) | 265 | 2021-04-11 (same) | 95 % | 1.89 | 4.2 | not reproduced |

Qualitative results:

| Paper's statement | Replication | Verdict |
|---|---|---|
| Russell 2000 and BTC/USD carry less information than CAC 40 and Perficient | mean information 0.0078 and 0.0149 against 0.0532 and 0.0473 | reproduced |
| CAC 40 is above Perficient in June | 0.0826 against 0.0437 | reproduced |
| Perficient is above CAC 40 in late October | 0.0647 against 0.0420 | reproduced |

Other series and window convention:

| Series | window (returns) | 95 % | 99 % | 99.9 % |
|---|---|---|---|---|
| CAC 40, ^FCHI | 101 | 63.7 (R) | 33.1 (R) | 3.18 (P) |
| Russell 2000, ^RUT | 101 | 0 (R) | 0 (R) | 0 (R) |
| Perficient, PRFT | 101 | 58.9 (R) | 11.3 (P) | 0 |
| BTC/USD, X:BTCUSD | 101 | 1.52 (N) | 0 | 0 |
| Russell 2000, IWM (ETF) | 100 | 0 (R) | 0 (R) | 0 (R) |
| Russell 2000, IWM (ETF) | 101 | 0 (R) | 0 (R) | 0 (R) |
| BTC/USD, BTC-USD (Yahoo Finance) | 100 | 4.15 (R) | 0 | 0 |
| BTC/USD, BTC-USD (Yahoo Finance) | 101 | 3.79 (R) | 0 | 0 |

The BTC/USD gap comes from the price source: the same code and window give 4.15 %
on the Yahoo Finance BTC-USD closes (paper: 4.2 %) and 1.89 % on the Massive
X:BTCUSD closes.

## Deviations from the paper

**Simulations (Figures 2 to 4).**
- The paper does not specify the generator, seed or histogram bins. Trajectories
  are i.i.d. Bernoulli(0.5) symbols (seed 2208), with 40 bins for the densities.
- n counts (prefix, suffix) windows, so each trajectory has n + L symbols. Prefix
  probabilities are estimated from the trajectory.
- The grid of n for the KS distance is taken from Figure 4. The median and
  rejection frequencies over 100 repetitions are an addition.
- The lines of Figure 4 are labelled 5 %, 1 % and 0.1 % but lie below the exact
  critical distances of a KS test with 1,000 draws; their p-values are 0.109,
  0.040 and 0.016. The exact distances are used here.
- At n = 10 and n = 20 the distance is above the one read in Figure 4, also in the
  median over repetitions. Using n - 1 pairs, the true prefix probabilities or a
  one-sided KS statistic does not reproduce the reading at n = 10. The cause was
  not identified.

**Error bound (Figure 1).**
- The paper does not specify where the n_j grid starts; it starts at 50.
- The exact remainder is an added check.
- Three cells are not reproduced; they differ from the readings by about 0.01 or
  less. For q = 3 and q = 4 no constant multiple of the equation (10) curve,
  decaying as n_j^(-2+1/(2q)), rounds to all five readings of that curve (two
  decimals), so these readings are less precise than their last digit. For q = 2
  the reading at n_j = 400 would need a constant at least 1.22 times larger,
  while the readings for q = 5 allow only 0.98 to 0.99 times the computed one, so
  a common scale error is excluded. The cause of the q = 2 difference was not
  identified; the limited precision of the reading is a likely one.

**Critical values (Figure 5).** The n grid starts at 50; the paper does not
specify it.

**Market data (Figure 6).**
- The paper names neither a data vendor nor symbols. Index levels come from the
  Yahoo Finance source of the QuantX Dataloader, because the Massive index symbols
  were not accessible (`NOT_AUTHORIZED`). Perficient and BTC/USD come from its
  Massive source. The IWM and Yahoo Finance BTC-USD series are comparisons only.
- Stock and ETF bars are split- and dividend-adjusted; the paper does not say
  which closes it uses.
- The main window holds 100 returns, as in section 4 ("the last n observed daily
  price returns"), and the null law uses n = 100 although the window contains 99
  pairs. The 101-return window (100 pairs) is a sensitivity check.
- The paper compares CAC 40 and Perficient visually. Here the comparison uses the
  mean estimate in June and from 15 October to the end of October.

## Not reproduced

Nothing to report: Figures 1 to 6 and the rejection shares of section 4 are all
computed above, with their verdicts.
