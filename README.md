# Ballast

A risk-on / risk-off regime filter. It does not try to beat buy-and-hold on return — it trades some return away for materially smaller drawdowns.

## The idea

Build a single 0–100 score from two kinds of signal:

- **Macro** (40%): 10-year Treasury yields, the US dollar index, and the VIX, each normalised to a 0–100 range over a rolling 60-day window and inverted — low rates, a soft dollar and low volatility read as risk-on.
- **Technical** (60%): RSI-14 and a price z-score against the 50-day average.

When the score is above 55, hold the asset. Otherwise, sit in cash. The signal is lagged one day, so the decision for any given day only uses data available the day before. That's the whole rule — no optimiser, no position-size tricks.

## Results, 2006 to today

Same rule, unchanged, on five assets across a window that includes 2008, 2020 and 2022. Run `python ballast.py` to reproduce.

| Asset | Buy & Hold — CAGR / Sharpe / Max DD | Ballast — CAGR / Sharpe / Max DD | Ballast net of costs (CAGR) |
| --- | --- | --- | --- |
| S&P 500 | 11.1% / 0.64 / −55% | 5.9% / 0.61 / −31% | 3.5% |
| Nasdaq 100 | 15.9% / 0.78 / −53% | 10.0% / 0.82 / −26% | 7.5% |
| Bitcoin *(from 2014)* | 52.3% / 0.97 / −83% | 61.3% / 1.26 / −46% | 58.0% |
| Gold | 10.4% / 0.63 / −46% | 6.3% / 0.54 / −38% | 3.9% |
| 20Y Treasuries | 2.8% / 0.26 / −48% | 0.2% / 0.07 / −41% | −2.1% |

![Ballast vs Buy & Hold across five assets](ballast_chart.png)

## How to read this

On the S&P, gold and long bonds it **trails buy-and-hold on return** — sometimes by a wide margin. What it does on every asset is **cut the worst drawdown**, often by a third to a half.

On the two most violent assets, Nasdaq and Bitcoin, stepping aside during the worst stretches improved *risk-adjusted* return, not just lowered risk. Bitcoin is the standout: staying long the bull while avoiding the −80% washouts beat buy-and-hold on return, drawdown and Sharpe at once. On calmer assets that edge disappears — which is the honest summary of what this is. A crash filter, not an alpha engine.

## What's weak about it

- **In-sample.** No out-of-sample or walk-forward test.
- **Turnover.** It changes position roughly a dozen times a year per asset. At a modest 0.1% per change it gives back 2–3 points of annual return; on something low-returning like long bonds that is enough to turn it negative (the net column above).
- **Parameters are untuned defaults** — 60-day window, 40/60 weights, a 55 threshold. They are not optimised, and stability across regimes is not demonstrated.
- **Gross figures ignore costs and slippage**; the net column is a flat per-trade estimate, not a full cost model.
- Past backtested results do not predict the future.

The one thing it does *not* do is look ahead: the score is built only from trailing windows and the signal is lagged a day. If you find a leak, open an issue.

## Quick start

```bash
git clone https://github.com/aillmstudioauto-create/ballast.git
cd ballast
pip install -r requirements.txt

python ballast.py        # prints the results table above
python generate_chart.py # regenerates ballast_chart.png
```

## Files

```
ballast.py          score, signal, backtest, metrics
generate_chart.py   the equity-curve grid
ballast_chart.png   pre-generated chart
requirements.txt    numpy, pandas, yfinance, matplotlib
```

## Inspiration

Economic-regime investing in the spirit of Ray Dalio's All Weather framework, and standard rolling-normalisation techniques.

## License

MIT.

---

*Personal research project. Critique and pull requests welcome.*
