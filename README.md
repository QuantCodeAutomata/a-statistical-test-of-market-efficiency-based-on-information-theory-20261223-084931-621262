# A statistical test of market efficiency based on information theory

Replication of the paper by **Xavier Brouty and Matthieu Garcin**, "A statistical
test of market efficiency based on information theory", arXiv:2208.11976v1, 2022
(<https://arxiv.org/abs/2208.11976>).

The paper measures market information as I = 1 + H^L - H^(L+1), where H^L is the
Shannon entropy of the length-L blocks of price directions. Under market
efficiency I follows asymptotically a Gamma(2^(L-1), 1/(n ln 2)) law, which gives
a statistical test of efficiency.

## Experiments

| Script | Content | Paper |
|---|---|---|
| `exp/exp1.py` | simulated against asymptotic distribution of I | Figures 2 and 3 |
| `exp/exp2.py` | Kolmogorov-Smirnov distance against sample size | Figure 4 |
| `exp/exp3.py` | bound of the characteristic-function remainder | Figure 1 |
| `exp/exp4.py` | critical values of the test | Figure 5 |
| `exp/exp5.py` | rolling test of CAC 40, Russell 2000, Perficient, BTC/USD (2021) | section 4, Figure 6 |

Findings and deviations are in [`results/RESULTS.md`](results/RESULTS.md).

## Setup

Python 3.12.

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in the two keys
```

The keys are needed only by `exp.exp5` and the tests marked `market_data`.
Downloaded bars are cached in the system temporary directory.

## Usage

Run from the repository root:

```bash
python -m pytest                       # all tests
python -m pytest -m "not market_data"  # tests without API access
python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4
python -m exp.exp5
./reproduce.sh                         # tests and all experiments
```

To replace a downloaded series with closes from another vendor (CSV with the
columns `date,close`):

```bash
python -m exp.exp5 --csv "Perficient=/path/closes.csv"
```

Each run overwrites the tables and figures in `results/`.

## Layout

- `src/`: parameters (`config.py`), entropy estimator, gamma test, simulation,
  error bound, rolling test, table output.
- `data/`: market-data loader and synthetic price-direction generator.
- `exp/`: experiment scripts.
- `tests/`: unit and integration tests.
- `results/`: summary tables (`.csv`, `.json`) and figures (`.png`).
