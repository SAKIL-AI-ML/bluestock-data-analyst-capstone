from pathlib import Path
import pandas as pd
import requests

OUT_DIR = Path("data/raw")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    "125497": "hdfc_top_100_direct",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip",
}

for code, slug in SCHEMES.items():
    res = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    res.raise_for_status()
    payload = res.json()
    df = pd.DataFrame(payload.get("data", []))
    df["scheme_code"] = code
    df["scheme_name"] = payload.get("meta", {}).get("scheme_name", slug)
    df.to_csv(OUT_DIR / f"nav_{code}_{slug}.csv", index=False)
    print(f"Saved {code}: {len(df)} rows")