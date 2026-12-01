"""Construcción del dataset etiquetado (fase Sample): casos controlados + OWASP Benchmark + datasets externos opcionales."""
import random
from pathlib import Path
import pandas as pd
from . import synth, benchmark
from .taxonomy import TYPES, labels_for

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
EXTERNAL = ROOT / "data" / "external"
COLS = ["id", "project", "source", "language", "file_kind", "filename", "code", "vulnerable", "vuln_type", "cwe",
        "labels", "template_id", "split"]
CWE2TYPE = {}
for _tid, _t in TYPES.items():
    CWE2TYPE.setdefault(_t["cwe"], _tid)

def split_of_bench_project(p):
    k = int(p.split("-")[1])
    return "train" if k < 8 else "val" if k < 10 else "test"

def load_benchmark(sample_per_group=0.4, seed=42, download=True):
    cache = RAW / "benchmark_java_sample.csv"
    if cache.exists():
        return pd.read_csv(cache).fillna("")
    if not download:
        return pd.DataFrame(columns=COLS)
    rows = benchmark.download_rows()
    df = pd.DataFrame(rows)
    df["split"] = df["project"].map(split_of_bench_project)
    df = df.groupby(["template_id", "vulnerable", "split"]).sample(frac=sample_per_group, random_state=seed)
    RAW.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache, index=False)
    return df.fillna("")

def load_external(folder=EXTERNAL):
    """Integra CSV externos (p. ej. de Kaggle). Columnas requeridas: code, language, vulnerable (0/1); opcional: cwe.
    Los registros vulnerables solo se conservan si su CWE está en la tabla CWE→tipo de la taxonomía."""
    out = []
    for f in sorted(Path(folder).glob("*.csv")):
        d = pd.read_csv(f).fillna("")
        for i, r in d.iterrows():
            cwe = str(r.get("cwe", "")).strip()
            cwe = cwe if cwe.upper().startswith("CWE-") else (f"CWE-{cwe}" if cwe.isdigit() else cwe)
            vuln = int(r["vulnerable"])
            tipo = CWE2TYPE.get(cwe)
            if vuln and not tipo:
                continue
            chunk = (i * 12) // max(len(d), 1)
            split = "train" if chunk < 8 else "val" if chunk < 10 else "test"
            out.append(dict(id=f"ext-{f.stem}-{i}", project=f"ext-{f.stem}-{chunk:02d}", source=f"external:{f.name}",
                            language=str(r["language"]).lower(), file_kind="code", filename=f.name, code=r["code"],
                            vulnerable=vuln, vuln_type=tipo if vuln else "safe", cwe=cwe if vuln else "",
                            labels="|".join(labels_for(tipo)) if vuln else "", template_id=f"external/{f.stem}",
                            split=split))
    return pd.DataFrame(out, columns=COLS)

def build(seed=42, use_benchmark=True, use_external=True):
    parts = [pd.DataFrame(synth.generate(seed), columns=COLS)]
    if use_benchmark:
        parts.append(load_benchmark(seed=seed)[COLS])
    if use_external:
        e = load_external()
        if len(e):
            parts.append(e)
    df = pd.concat(parts, ignore_index=True)
    df["code"] = df["code"].astype(str)
    df = df.drop_duplicates(subset=["code"]).reset_index(drop=True)     # evita duplicados exactos / fugas
    # ningún código idéntico puede aparecer en dos particiones
    assert df.groupby("code")["split"].nunique().max() == 1
    return df

if __name__ == "__main__":
    d = build()
    d.to_csv(ROOT / "data" / "dataset.csv", index=False)
    print(d.split.value_counts(), d.vulnerable.value_counts())
