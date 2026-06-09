"""
Ballast — a risk-on / risk-off regime filter.

A 0-100 score is built from macro signals (10-year yields, the dollar index,
the VIX) and technical signals (RSI and a price z-score). When the score is
above the threshold the asset is held; otherwise the position is cash. The
signal is lagged one day, so today's decision only uses data through
yesterday's close.

The goal is not to beat buy-and-hold on return. It is to cut the size of the
worst drawdowns. Results, including the cases where it underperforms, are in
the README.

Data: Yahoo Finance. Backtests are in-sample; the gross figures ignore
trading costs and a net-of-cost column is reported alongside.
"""

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import yfinance as yf

LOOKBACK  = 60      # rolling window for 0-100 normalisation
W_MACRO   = 0.40
W_TECH    = 0.60
THRESHOLD = 55      # hold when score > THRESHOLD, else cash
COST      = 0.001   # cost charged per position change in the net column

MACRO = {"y10": "^TNX", "dxy": "DX-Y.NYB", "vix": "^VIX"}

ASSETS = {
    "SPY":     "S&P 500",
    "QQQ":     "Nasdaq 100",
    "BTC-USD": "Bitcoin",
    "GLD":     "Gold",
    "TLT":     "20Y Treasuries",
}


def _norm(s, window):
    lo = s.rolling(window).min()
    hi = s.rolling(window).max()
    return (100 * (s - lo) / (hi - lo).replace(0, np.nan)).fillna(50)


def _rsi(s, period=14):
    d  = s.diff()
    up = d.clip(lower=0).rolling(period).mean()
    dn = (-d.clip(upper=0)).rolling(period).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def macro_frame(start, end):
    series = {}
    for key, ticker in MACRO.items():
        series[key] = yf.download(ticker, start=start, end=end,
                                  auto_adjust=True, progress=False)["Close"].squeeze()
    idx = pd.DatetimeIndex([])
    for s in series.values():
        idx = idx.union(s.index)
    out = pd.DataFrame(index=idx)
    for key, s in series.items():
        out[key] = s.reindex(idx).ffill()
    return out.dropna(how="all")


def score(close, y10, dxy, vix, lookback=LOOKBACK):
    # macro: low rates, soft dollar and low volatility are risk-on, so invert
    macro = ((100 - _norm(y10, lookback))
             + (100 - _norm(dxy, lookback))
             + (100 - _norm(vix, lookback))) / 3
    sma = close.rolling(50).mean()
    std = close.rolling(50).std().replace(0, np.nan)
    z   = (50 + (close - sma) / std * 25).clip(0, 100)
    tech = (_rsi(close) + z) / 2
    return W_MACRO * macro + W_TECH * tech


def metrics(r, rf=0.0):
    r = r.dropna()
    if r.empty:
        return {}
    years = len(r) / 252
    total = float((1 + r).prod() - 1)
    cagr  = float((1 + total) ** (1 / years) - 1)
    sharpe = float(np.sqrt(252) * (r.mean() - rf / 252) / r.std()) if r.std() else 0.0
    curve = (1 + r).cumprod()
    mdd = float(((curve - curve.cummax()) / curve.cummax()).min())
    return {"cagr": cagr, "sharpe": sharpe, "mdd": mdd, "total": total}


def backtest(ticker, start, end, macro):
    px = yf.download(ticker, start=start, end=end,
                     auto_adjust=True, progress=False)["Close"].squeeze()
    idx = px.index.intersection(macro.index)
    px, m = px.loc[idx], macro.loc[idx]
    ret = px.pct_change()

    sig  = (score(px, m["y10"], m["dxy"], m["vix"]).shift(1) > THRESHOLD).astype(float)
    turn = sig.diff().abs().fillna(0)
    gross = ret * sig
    net   = gross - turn * COST

    return {
        "buyhold":     metrics(ret),
        "ballast":     metrics(gross),
        "ballast_net": metrics(net),
        "exposure":    float(sig.mean()),
        "trades":      int((turn > 0).sum()),
        "start":       px.index.min(),
        "end":         px.index.max(),
        "ret":         ret,
        "gross":       gross,
    }


def main():
    start = "2006-01-01"
    end   = str(pd.Timestamp.today().date())
    macro = macro_frame(start, end)

    print(f"Ballast  |  hold when score > {THRESHOLD}, else cash  |  {start} to {end}\n")
    header = (f"{'Asset':<16}{'span':<26}"
              f"{'Buy & Hold  CAGR  Shrp   MaxDD':<32}"
              f"{'Ballast     CAGR  Shrp   MaxDD':<32}"
              f"{'net':>7}{'expo':>7}{'trades':>8}")
    print(header)
    print("-" * len(header))
    for ticker, name in ASSETS.items():
        r = backtest(ticker, start, end, macro)
        b, s = r["buyhold"], r["ballast"]
        span = f"{r['start'].date()} - {r['end'].date()}"
        print(f"{name:<16}{span:<26}"
              f"{b['cagr']*100:>7.1f}%{b['sharpe']:>6.2f}{b['mdd']*100:>8.1f}%    "
              f"{s['cagr']*100:>6.1f}%{s['sharpe']:>6.2f}{s['mdd']*100:>8.1f}%   "
              f"{r['ballast_net']['cagr']*100:>5.1f}%{r['exposure']*100:>6.0f}%{r['trades']:>8}")
    print(f"\nIn-sample. Gross figures ignore costs; 'net' charges {COST*100:.1f}% "
          "per position change. Past results do not predict the future.")


if __name__ == "__main__":
    main()
