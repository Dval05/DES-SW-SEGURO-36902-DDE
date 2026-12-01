"""Entrenamiento reproducible de punta a punta (misma lógica que los notebooks 03 y 04)."""
import time, datetime
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from .features import build_vectorizer
from .model import (build_targets, candidates, fit_model, proba, metrics_table, choose_threshold, save_bundle)
from .taxonomy import TARGETS, LABELS, TYPE_NAMES, TYPES

def evaluated_labels(Ytr, Yte, min_train=10, min_test=3):
    return [l for j, l in enumerate(TARGETS) if j > 0 and Ytr[:, j].sum() >= min_train and Yte[:, j].sum() >= min_test]

def train(df, verbose=True, save=True):
    tr, va, te = (df[df.split == s].reset_index(drop=True) for s in ("train", "val", "test"))
    vec = build_vectorizer()
    Xtr = vec.fit_transform(tr.code); Xva = vec.transform(va.code); Xte = vec.transform(te.code)
    Ytr, Yva, Yte = build_targets(tr), build_targets(va), build_targets(te)
    ev = evaluated_labels(Ytr, Yte)
    ev_idx = [0] + [TARGETS.index(l) for l in ev]
    rows, models = [], {}
    for name, params, factory in candidates():
        t0 = time.time()
        m = fit_model(factory, Xtr, Ytr, Xva, Yva)
        P = proba(m, Xva)
        tab, s = metrics_table(Yva[:, ev_idx], P[:, ev_idx], 0.5, [TARGETS[i] for i in ev_idx])
        key = f"{name} {params}"
        models[key] = m
        rows.append(dict(algoritmo=name, hiperparametros=str(params), f1_macro_val=s["f1_macro"], f1_micro_val=s["f1_micro"],
                         f1_vuln_val=s["f1_vuln"], seg=round(time.time() - t0, 1), _key=key))
        if verbose:
            print(f"{key:55s} F1-macro val={s['f1_macro']:.3f} F1-micro={s['f1_micro']:.3f}  ({rows[-1]['seg']}s)")
    res = pd.DataFrame(rows).sort_values("f1_macro_val", ascending=False).reset_index(drop=True)
    best_key = res.loc[0, "_key"]; best = models[best_key]
    if hasattr(best, "calibrate_groupcv"):       # calibración honesta de la confianza (plantillas no vistas)
        best.calibrate_groupcv(Xtr, Ytr, tr.template_id.values)
    Pva = proba(best, Xva)
    thr = choose_threshold(Yva[:, ev_idx], Pva[:, ev_idx], [TARGETS[i] for i in ev_idx])
    # cabeza auxiliar: tipo de vulnerabilidad (→ CWE, descripción, remediación)
    type_clf = LogisticRegression(C=30, max_iter=3000, class_weight="balanced").fit(Xtr, tr.vuln_type)
    Pte = proba(best, Xte)
    tab_te, s_te = metrics_table(Yte, Pte, thr)
    bundle = dict(vectorizer=vec, clf=best, type_clf=type_clf, targets=TARGETS, threshold=thr, evaluated=ev,
                  not_evaluated=[l for l in LABELS if l not in ev], model_name=best_key,
                  metrics_test=tab_te.to_dict("records"), summary_test=s_te,
                  trained_at=datetime.datetime.now().isoformat(timespec="seconds"),
                  n_train=len(tr), n_val=len(va), n_test=len(te))
    if save:
        save_bundle(bundle)
    return dict(bundle=bundle, results=res, models=models, X=(Xtr, Xva, Xte), Y=(Ytr, Yva, Yte), frames=(tr, va, te))

if __name__ == "__main__":
    from .dataset import ROOT
    d = pd.read_csv(ROOT / "data" / "dataset.csv").fillna("")
    out = train(d)
    b = out["bundle"]
    print("\nMejor modelo:", b["model_name"], "| umbral:", b["threshold"])
    print("Test:", {k: round(v, 3) for k, v in b["summary_test"].items()})
    print("Evaluadas:", b["evaluated"]); print("No evaluadas:", b["not_evaluated"])
