"""Carga de OWASP Benchmark v1.2 (Java, con etiquetas reales vulnerable/seguro por CWE)."""
import csv, io, re, zipfile, urllib.request
from pathlib import Path
from .taxonomy import TYPES, labels_for

URL = "https://codeload.github.com/OWASP-Benchmark/BenchmarkJava/zip/refs/heads/master"
CAT2TYPE = {"sqli": "sqli", "cmdi": "cmdi", "xss": "xss", "ldapi": "ldapi", "xpathi": "xpathi",
            "pathtraver": "pathtrav", "crypto": "weakcrypto", "hash": "weakhash", "weakrand": "weakrand",
            "securecookie": "cookieflags", "trustbound": "trustbound"}

def _clean(src):
    src = re.sub(r"^\s*/\*\*.*?\*/\s*", "", src, count=1, flags=re.S)   # cabecera de licencia
    src = re.sub(r"^package .*?;\s*", "", src, flags=re.M)
    src = re.sub(r"^import .*?;\s*", "", src, flags=re.M)
    src = re.sub(r"@WebServlet\(.*?\)\s*", "", src, flags=re.S)       # la ruta contiene la categoría (fuga de etiqueta)
    src = re.sub(r"private static final long serialVersionUID = \d+L;\s*", "", src)
    src = re.sub(r"BenchmarkTest\d+", "BenchmarkTest", src)
    return src.strip()

def download_rows(n_chunks=12, per_chunk_cap=None):
    """Descarga el ZIP oficial y devuelve registros normalizados (todas las pruebas)."""
    data = urllib.request.urlopen(URL, timeout=120).read()
    z = zipfile.ZipFile(io.BytesIO(data))
    names = {Path(n).name: n for n in z.namelist()}
    exp = z.read([n for n in z.namelist() if n.endswith("expectedresults-1.2.csv")][0]).decode().splitlines()
    rows = []
    for line in exp:
        if line.startswith("#") or not line.strip():
            continue
        name, cat, real, cwe = [x.strip() for x in line.split(",")[:4]]
        fn = f"{name}.java"
        if fn not in names or cat not in CAT2TYPE:
            continue
        num = int(name[-5:])
        src = _clean(z.read(names[fn]).decode("utf-8", "ignore"))
        tipo = CAT2TYPE[cat]; vuln = real.lower() == "true"
        rows.append(dict(id=f"bench-{num:05d}", project=f"bench-{(num-1)//230:02d}", source="owasp-benchmark-1.2",
                         language="java", file_kind="code", filename=fn, code=src, vulnerable=int(vuln),
                         vuln_type=tipo if vuln else "safe", cwe=f"CWE-{cwe}" if vuln else "",
                         labels="|".join(labels_for(tipo)) if vuln else "", template_id=f"bench/{cat}"))
    return rows
