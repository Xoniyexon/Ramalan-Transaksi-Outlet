import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
if not (DATA_DIR / "forecast.csv").is_file():
    DATA_DIR = DATA_DIR.parent
SHIFTS = ["Pagi", "Siang", "Malam"]
DAY_NAMES = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


def load_data():
    forecast = pd.read_csv(DATA_DIR / "forecast.csv", parse_dates=["origin", "date", "timestamp"])
    profile = pd.read_csv(DATA_DIR / "profile.csv", parse_dates=["origin"])
    with (DATA_DIR / "metrics.json").open(encoding="utf-8") as file:
        metadata = json.load(file)
    return forecast, profile, metadata


def weekly_forecast(forecast, outlet, origin):
    return forecast.loc[(forecast["outlet"] == outlet) & (forecast["origin"] == origin)]


def shift_totals(week, model):
    table = week.groupby(["date", "shift"], observed=True)[model].sum().unstack("shift")
    table = table.reindex(columns=SHIFTS, fill_value=0).fillna(0)
    table["Total"] = table.sum(axis=1)
    return table.rename_axis("Tanggal")


def daily_totals(week, model):
    return week.groupby("date")[["actual", model]].sum()


def hourly_profile(profile, outlet, origin, dates):
    history = profile.loc[(profile["outlet"] == outlet) & (profile["origin"] == origin)]
    weekdays = dates.dayofweek
    hours = history.pivot(index="hour", columns="weekday", values="average")
    hours = hours.reindex(index=range(7, 23), columns=weekdays)
    hours.columns = [f"{DAY_NAMES[day]} {date:%d/%m}" for day, date in zip(weekdays, dates)]
    return hours
