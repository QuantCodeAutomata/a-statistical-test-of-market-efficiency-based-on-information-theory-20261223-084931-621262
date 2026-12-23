"""Experiment parameters for Brouty and Garcin, "A statistical test of market efficiency
based on information theory" (arXiv:2208.11976v1).

Equation, section and figure numbers below are those of the paper.
"""

# --- Shared ---
RESULTS_DIR = "results"  # output directory relative to the repository root
RANDOM_SEED = 2208  # seed of numpy.random.default_rng; not specified in the paper
NULL_PROBABILITY = 0.5  # P(next symbol = 1 | prefix) under market efficiency; section 3.3

# --- Experiment 1: simulated vs asymptotic distribution (Figures 2 and 3) ---
EXP1_PREFIX_LENGTHS = (1, 2)  # prefix length L of each configuration; Figures 2 and 3
EXP1_SAMPLE_SIZES = (100, 4000)  # number n of (prefix, suffix) windows; Figures 2 and 3
EXP1_N_TRAJECTORIES = 1000  # simulated trajectories per configuration; Figures 2 and 3
EXP1_PLOT_UPPER = (0.08, 0.004)  # upper x limit per configuration, market information units; Figures 2 and 3
EXP1_HIST_BINS = 200  # histogram bins up to the plot limit, about as fine as in Figures 2 and 3; not specified in the paper
EXP1_QUANTILES = (0.95, 0.99, 0.999)  # reported quantile levels; test levels of section 3.3
EXP1_PAPER_CDF_POINTS_L1 = (0.01, 0.02, 0.04)  # abscissae read on Figure 2
EXP1_PAPER_CDF_L1 = (0.486, 0.739, 0.929)  # simulated CDF at those abscissae, measured on Figure 2
EXP1_PAPER_CDF_POINTS_L2 = (0.0005, 0.001)  # abscissae read on Figure 3
EXP1_PAPER_CDF_L2 = (0.415, 0.751)  # simulated CDF at those abscissae, measured on Figure 3

# --- Experiment 2: Kolmogorov-Smirnov distance vs sample size (Figure 4) ---
EXP2_PREFIX_LENGTH = 1  # prefix length L; section 3.2.2
EXP2_SAMPLE_SIZES = (10, 20, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000)  # n grid: points of Figure 4, plus 10
EXP2_N_TRAJECTORIES = 1000  # simulated trajectories per n; Figure 4
EXP2_P_VALUES = (0.05, 0.01, 0.001)  # p-value levels of the threshold lines; Figure 4
EXP2_N_SEEDS = 100  # independent repetitions for the median distance; not specified in the paper
EXP2_PAPER_SAMPLE_SIZES = (20, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000)  # n of the points; Figure 4
EXP2_PAPER_KS = (0.099, 0.085, 0.070, 0.054, 0.042, 0.035, 0.030, 0.026, 0.025, 0.027, 0.027, 0.025)  # D; Figure 4
EXP2_PAPER_LINES = (0.038, 0.043, 0.049)  # D of the 5%, 1%, 0.1% lines as drawn; Figure 4
EXP2_PAPER_VALIDITY_N = 100  # n from which the asymptotic law is stated valid; section 3.2.2

# --- Experiment 3: bound of the remainder R(t, n_j) (Theorem 2, Figure 1) ---
EXP3_PROBABILITY = 0.5  # prefix probability p_j; Figure 1
EXP3_T = 1.0  # argument t of the characteristic function; Figure 1
EXP3_Q_VALUES = (2, 3, 4, 5)  # Holder exponents q; Figure 1
EXP3_EPSILON = 1.0  # epsilon of equation (10) in its asymptotic form; section 3.2.1
EXP3_N_MIN = 50  # smallest n_j plotted; not specified in the paper
EXP3_N_MAX = 1000  # largest n_j plotted; Figure 1
EXP3_REPORT_N = (200, 400, 600, 800, 1000)  # n_j of the reported table; Figure 1
EXP3_FIGURE_RESOLUTION = 0.0023  # one pixel of the image of Figure 1, in units of the bound
EXP3_PAPER_BOUND_Q2 = (0.013, 0.005, 0.003, 0.000, 0.000)  # bound at EXP3_REPORT_N, measured on Figure 1
EXP3_PAPER_BOUND_Q3 = (0.075, 0.020, 0.010, 0.006, 0.005)  # idem for q = 3; Figure 1
EXP3_PAPER_BOUND_Q4 = (0.271, 0.072, 0.035, 0.020, 0.013)  # idem for q = 4; Figure 1
EXP3_PAPER_BOUND_Q5 = (0.732, 0.193, 0.089, 0.052, 0.034)  # idem for q = 5; Figure 1

# --- Experiment 4: critical values of the test (Figure 5) ---
EXP4_PREFIX_LENGTH = 1  # prefix length L; section 3.3
EXP4_ALPHAS = (0.05, 0.01, 0.001)  # p-value levels; Figure 5
EXP4_N_MIN = 50  # smallest n plotted; not specified in the paper
EXP4_N_MAX = 1000  # largest n plotted; Figure 5
EXP4_REPORT_N = (100, 200, 400, 600, 800, 1000)  # n of the reported table; Figure 5
EXP4_PAPER_N = (200, 400, 600, 800, 1000)  # n of the readings; Figure 5
EXP4_FIGURE_RESOLUTION = 0.00024  # one pixel of the image of Figure 5, in units of I
EXP4_PAPER_CRIT_5 = (0.0217, 0.0106, 0.0070, 0.0051, 0.0043)  # bottom curve (p = 5%), measured on Figure 5
EXP4_PAPER_CRIT_1 = (0.0331, 0.0164, 0.0109, 0.0082, 0.0065)  # middle curve (p = 1%), measured on Figure 5
EXP4_PAPER_CRIT_01 = (0.0495, 0.0246, 0.0165, 0.0123, 0.0098)  # top curve (p = 0.1%), measured on Figure 5

# --- Experiment 5: rolling-window test on 2021 data (section 4, Figure 6) ---
EXP5_START_DATE = "2021-01-01"  # first calendar day of the sample; section 4
EXP5_END_DATE = "2021-12-31"  # last calendar day of the sample, inclusive; section 4
EXP5_PREFIX_LENGTH = 1  # prefix length L; section 4
EXP5_WINDOW_RETURNS = 100  # rolling window of the last n daily returns (n - 1 = 99 pairs); section 4
EXP5_WINDOW_RETURNS_ALT = 101  # sensitivity: window holding 100 (prefix, suffix) pairs; not used by the paper
EXP5_GAMMA_N = 100  # n of the null law Gamma(1, 1/(n ln 2)); section 4
EXP5_ALPHAS = (0.05, 0.01, 0.001)  # test levels (95%, 99%, 99.9% confidence); section 4
EXP5_ASSETS = ("CAC 40", "Russell 2000", "Perficient", "BTC/USD")  # asset names, Figure 6 panel order
EXP5_TICKERS = ("^FCHI", "^RUT", "PRFT", "X:BTCUSD")  # provider symbols; not specified in the paper
EXP5_SOURCES = ("yahoo", "yahoo", "massive", "massive")  # Dataloader source per symbol; not specified in the paper
EXP5_ALT_ASSETS = ("Russell 2000", "BTC/USD")  # assets with a second vendor series for sensitivity
EXP5_ALT_TICKERS = ("IWM", "BTC-USD")  # ETF tracking the index; second BTC/USD quote series
EXP5_ALT_SOURCES = ("massive", "yahoo")  # Dataloader source of the alternative symbols
EXP5_IDENTITY_DATE = "2021-12-31"  # date identifying a stock symbol (PRFT was delisted later); end of sample
EXP5_PAPER_FIRST_DATES = ("2021-05-26", "2021-05-27", "2021-05-27", "2021-04-11")  # first estimate; Figure 6
EXP5_PAPER_RESOLUTION = 0.05  # half of the last digit of the rejection shares, percentage points; section 4
EXP5_PAPER_REJECT_95 = (60.8, 0.0, 57.0, 4.2)  # % of dates rejected at 95%; section 4
EXP5_PAPER_REJECT_99 = (31.0, 0.0, 15.2, None)  # % of dates rejected at 99%; section 4
EXP5_PAPER_REJECT_999 = (4.4, 0.0, None, None)  # % of dates rejected at 99.9%; section 4
