import pandas as pd

BASE_NUM = [
    "Account length", "Number vmail messages",
    "Total day minutes", "Total day calls", "Total day charge",
    "Total eve minutes", "Total eve calls", "Total eve charge",
    "Total night minutes", "Total night calls", "Total night charge",
    "Total intl minutes", "Total intl calls", "Total intl charge",
    "Customer service calls"
]
BASE_CAT = ["International plan", "Voice mail plan"]
RAW_INPUT_COLS = BASE_NUM + BASE_CAT
NUM_COLS = BASE_NUM + ["Total charge", "Total calls", "Total mins"]
CAT_COLS = BASE_CAT

def add_features(df):
    d = df.copy()
    for c in BASE_NUM:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    for c in BASE_CAT:
        d[c] = d[c].astype(str).str.strip().str.title()
    d["Total charge"] = d[["Total day charge", "Total eve charge", "Total night charge", "Total intl charge"]].sum(axis=1)
    d["Total calls"] = d[["Total day calls", "Total eve calls", "Total night calls", "Total intl calls"]].sum(axis=1)
    d["Total mins"] = d[["Total day minutes", "Total eve minutes", "Total night minutes", "Total intl minutes"]].sum(axis=1)
    return d[NUM_COLS + CAT_COLS]
