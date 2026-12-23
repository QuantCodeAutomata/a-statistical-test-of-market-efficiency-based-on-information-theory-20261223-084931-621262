# Guide for contributors and coding agents

## What this implements

Brouty and Garcin, "A statistical test of market efficiency based on information
theory", arXiv:2208.11976v1: the market-information estimator of section 2, its
asymptotic gamma law (section 3) and the empirical study of section 4.

## Layout

- `src/config.py`: every experiment parameter.
- `src/market_information.py`: estimator of the market information.
- `src/gamma_test.py`: null distribution, critical values, p-values.
- `src/simulation.py`: Monte Carlo draws and Kolmogorov-Smirnov distance.
- `src/error_bound.py`: equation (10) and the exact remainder.
- `src/rolling.py`: price directions and rolling-window test.
- `src/reporting.py`: verdicts and table output.
- `data/data_loader.py`: daily bars (QuantX Dataloader) and local CSV closes.
- `data/generate_synthetic.py`: price directions of an efficient market.
- `exp/exp1.py` ... `exp/exp5.py`: experiments.
- `tests/`: pytest files; `results/`: outputs and `RESULTS.md`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest
python -m pytest -m "not market_data"
python -m exp.exp1   # likewise exp2, exp3, exp4, exp5
./reproduce.sh
```

The default commands run the paper's full configuration.

## Conventions

- Parameters live only in `src/config.py`, one commented variable each.
- Market data is read only through `data/data_loader.py`; synthetic data comes
  only from `data/generate_synthetic.py`.
- Unit tests use synthetic inputs. Tests on market data are marked
  `market_data`, share one session fixture and are skipped without keys.
- API keys go only into an uncommitted `.env` (see `.env.example`).
- Only aggregate tables and static figures are stored in `results/`.
- A rerun overwrites the files in `results/`; the numbers and verdicts in
  `results/RESULTS.md` must then be checked against them and updated by hand.
