from pathlib import Path

import pandas as pd

from strategy_core import select_target


def main() -> None:
    path = Path(__file__).with_name("sample_panel.csv")
    panel = pd.read_csv(path, index_col="date", parse_dates=True)
    quotes = {}
    for code in panel.columns:
        series = panel[code].dropna()
        quotes[code] = {
            "price": float(series.iloc[-1]),
            "prev_close": float(series.iloc[-2]),
        }
    result = select_target(panel, quotes, str(panel.index[-1].date()))
    print("target:", result["target"])
    print("ranked:")
    for code, score20, score26 in result["ranked"][:5]:
        print(f"  {code} score20={score20:.4f} score26={score26:.4f}")


if __name__ == "__main__":
    main()
