"""Pokemon practice"""
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Dict
import logging

import pandas as pd
import matplotlib.pyplot as plt

# ------ Paths & Logging Config -------
BASEPATH = Path(__file__).resolve().parent
RAWDATA = BASEPATH / "data" / "pokemon.csv"
OUTDIR = BASEPATH / "out"
OUTDIR.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("pokemon_logger")

EXPECTED_COLS = [
    "pokemon_id", "identifier", "species_id", "height", "weight", "base_experience", "order", "is_default"
]
INT_COLS = [
    "pokemon_id", "species_id", "height", "weight", "base_experience", "order", "is_default"
]

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


# ------ Extract & Validate --------
def load(source: Path) -> pd.DataFrame:
    """Goal is to load pokemon from a csv into a Datastructure and return all rows"""
    logger.info("Reading raw pokemon csv from %s", RAWDATA)
    df = pd.read_csv(source, dtype=str)
    logger.info("Loaded shape: %s", df.shape)
    return df

def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    # Check for columns
    missing = [c for c in EXPECTED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    
    # Cast integers safely and ignore bad values
    for c in INT_COLS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["identifier"] = df["identifier"].astype(str).str.strip()

    # Simple validity: non-negative 
    #for c in ["pokemon_id", "species_id", "height", "weight", "base_experience", "order"]:
        #df = df[df[c].get(0)]
    #df = df[df["is_default"].isin([0,1])]

    # Drop rows with any NaNs
    df = df.dropna(subset=EXPECTED_COLS).copy()

    return df

# ------- Transformations --------
def add_weight_kg(df: pd.DataFrame) -> pd.DataFrame:
    # Weight in kg (10 kg to 1 hg)
    df["weight_kg"] = (df["weight"] * 0.1).round(2)
    return df

def dedupe_on_id(df: pd.DataFrame) -> pd.DataFrame:
    # Keep first occurance
    return df.drop_duplicates(subset=["pokemon_id"], keep="first").copy()

# ------- Analytics --------
def heaviest_pokemon(df: pd.DataFrame) -> pd.Series:
    return df.loc[df["weight"].idxmax()]

def plot_weight_hist(df: pd.DataFrame, outpath: Path) -> None:
    plt.figure(figsize=(8, 5))
    plt.hist(df["weight_kg"], bins=30, color="#4C7200", edgecolor="white")
    plt.title("Distribution of Pokemon Weights (kg)")
    plt.xlabel("Weight (kg)")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(outpath, dpi=150)
    plt.close()

# ------- Orchestration ---------
@dataclass
class LineageEvent:
    step: str
    description: str
    timestamp: str
    input_rows: int
    output_rows: int
    columns_added: List[str]
    columns_removed: List[str]

def run_pipeline(source: Path) -> Dict[str, object]:
    lineage: List[LineageEvent] = []

    # Extract
    raw = load(source)
    lineage.append(LineageEvent(
        step="extract",
        description="Loading CSV as string",
        timestamp=now_iso(),
        input_rows=0,
        output_rows=len(raw),
        columns_added=[],
        columns_removed=[]
    ))

    # Schema checks
    clean = enforce_schema(raw)
    lineage.append(LineageEvent(
        step="validate",
        description="Enforce schema",
        timestamp=now_iso(),
        input_rows=len(raw),
        output_rows=len(clean),
        columns_added=[],
        columns_removed=[]
    ))

    # Dedupe
    deduped = dedupe_on_id(clean)
    lineage.append(LineageEvent(
        step="dedupe",
        description="Dropped duplicates by pokemon_id",
        timestamp=now_iso(),
        input_rows=len(clean),
        output_rows=len(deduped),
        columns_added=[],
        columns_removed=[]
    ))

    # Derived Column
    with_weight_kg = add_weight_kg(deduped)
    lineage.append(LineageEvent(
        step="derive weight_kg",
        description="Added weight_kg (weight * 0.1)",
        timestamp=now_iso(),
        input_rows=len(deduped),
        output_rows=len(with_weight_kg),
        columns_added=["weight_kg"],
        columns_removed=[]
    ))

    # Analytics
    heaviest = heaviest_pokemon(with_weight_kg)

    # Visualization
    chart_path = OUTDIR / "pokemon_weight_histogram.png"
    plot_weight_hist(with_weight_kg, chart_path)
    lineage.append(LineageEvent(
        step="viz",
        description="Histogram of weight_kg saved to {chart_path.name}",
        timestamp=now_iso(),
        input_rows=len(with_weight_kg),
        output_rows=len(with_weight_kg),
        columns_added=[],
        columns_removed=[]
    ))

    return {
        "df": with_weight_kg,
        "heaviest": heaviest,
        "lineage": lineage,
        "chart_path": chart_path
    }

def main():    
    out = run_pipeline(RAWDATA)
    heaviest = out["heaviest"]
    print(f"Heaviest Pokemon: {heaviest['identifier']} ~ {heaviest['weight_kg']} kg")
    print("Saved analysis of all pokemon weights to ", out["chart_path"])

    print("===== DATA LINEAGE ======")
    for ev in out["lineage"]:
        print(f"{ev.timestamp} | {ev.step:7s} | in={ev.input_rows:5d} | out={ev.output_rows:5d} | +{ev.columns_added} -{ev.columns_removed} | {ev.description}")

if __name__ == "__main__":
    main()