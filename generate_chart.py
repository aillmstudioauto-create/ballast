"""Render the equity-curve grid used in the README (ballast_chart.png)."""

import os
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import matplotlib.pyplot as plt

from ballast import ASSETS, THRESHOLD, macro_frame, backtest

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ballast_chart.png")

START = "2006-01-01"
END   = str(pd.Timestamp.today().date())


def main():
    macro = macro_frame(START, END)

    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    axes = axes.ravel()

    for ax, (ticker, name) in zip(axes, ASSETS.items()):
        r  = backtest(ticker, START, END, macro)
        bh = (1 + r["ret"].fillna(0)).cumprod()
        st = (1 + r["gross"].fillna(0)).cumprod()

        ax.plot(bh.index, bh, color="#9aa0a6", lw=1.3,
                label=f"Buy & Hold   {r['buyhold']['cagr']*100:.1f}% CAGR   {r['buyhold']['mdd']*100:.0f}% DD")
        ax.plot(st.index, st, color="#1a73e8", lw=1.7,
                label=f"Ballast       {r['ballast']['cagr']*100:.1f}% CAGR   {r['ballast']['mdd']*100:.0f}% DD")
        ax.set_yscale("log")
        ax.set_title(f"{name}  ({ticker})", fontsize=10, fontweight="bold")
        ax.legend(fontsize=7.5, loc="upper left")
        ax.grid(True, which="both", alpha=0.20)
        ax.set_ylabel("Growth of 1 (log)", fontsize=8)
        ax.tick_params(labelsize=8)

    notes = axes[5]
    notes.axis("off")
    notes.text(0.02, 0.5,
               f"Rule: hold the asset when the score is above {THRESHOLD}, "
               "otherwise sit in cash.\n"
               f"Signal lagged one day. Window {START} to {END}.\n"
               "In-sample, gross of trading costs. Bitcoin data starts 2014.",
               fontsize=10, va="center")

    fig.suptitle("Ballast vs Buy & Hold — five assets, 2006 to today",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"saved {OUTPUT}")


if __name__ == "__main__":
    main()
