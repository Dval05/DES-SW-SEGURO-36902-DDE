"""Utilidades de modelado (fases Model y Assess): etiquetas multietiqueta, candidatos, métricas y serialización."""
import warnings
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.multiclass import OneVsRestClassifier
from sklearn.svm import LinearSVC
from .taxonomy import TARGETS, LABELS, CATEGORIES

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "model_store" / "vulnminer_model.joblib"

def build_targets(df):
    """Matriz multietiqueta: columna VULN + 20 categorías OWASP (2025 y API 2023)."""
    Y = np.zeros((len(df), len(TARGETS)), dtype=int)
    Y[:, 0] = df["vulnerable"].values
    lab = df["labels"].fillna("").str.split("|")
    for j, l in enumerate(LABELS, start=1):
        Y[:, j] = lab.apply(lambda s: l in s).astype(int)
    return Y

class SvmProba(BaseEstimator, ClassifierMixin):
    """OneVsRest LinearSVC con calibración sigmoide global (Platt) ajustada en validación → predict_proba."""
    def __init__(self, C=1.0, class_weight="balanced", max_iter=5000):
        self.C, self.class_weight, self.max_iter = C, class_weight, max_iter
    def fit(self, X, Y):
        self.ovr_ = OneVsRestClassifier(LinearSVC(C=self.C, class_weight=self.class_weight, max_iter=self.max_iter)).fit(X, Y)
        self.a_, self.b_ = 2.0, 0.0
        return self
    def calibrate(self, X, Y):
        s = self.ovr_.decision_function(X).ravel().reshape(-1, 1)
        lr = LogisticRegression(C=100).fit(s, Y.ravel())
        self.a_, self.b_ = float(lr.coef_[0, 0]), float(lr.intercept_[0])
        return self
    def calibrate_groupcv(self, X, Y, groups, n_splits=4):
        """Platt global con puntuaciones fuera de muestra (GroupKFold por plantilla): evita confianzas saturadas."""
        from sklearn.model_selection import GroupKFold
        S = np.zeros(Y.shape, dtype=float)
        for a, b in GroupKFold(n_splits).split(X, Y, groups):
            S[b] = OneVsRestClassifier(LinearSVC(C=self.C, class_weight=self.class_weight, max_iter=self.max_iter)).fit(X[a], Y[a]).decision_function(X[b])
        lr = LogisticRegression(C=100).fit(S.ravel().reshape(-1, 1), Y.ravel())
        self.a_, self.b_ = float(lr.coef_[0, 0]), float(lr.intercept_[0])
        return self
    def decision(self, X):
        return self.ovr_.decision_function(X)
    def predict_proba(self, X):
        s = self.ovr_.decision_function(X)
        return 1.0 / (1.0 + np.exp(-(self.a_ * s + self.b_)))
    def predict(self, X):
        return (self.predict_proba(X) >= 0.5).astype(int)

class RFProba(RandomForestClassifier):
    """RandomForest multietiqueta con predict_proba en forma (n_muestras, n_etiquetas)."""
    def predict_proba(self, X):
        P = super().predict_proba(X)
        return np.column_stack([p[:, 1] if p.shape[1] > 1 else np.zeros(X.shape[0]) for p in P])

class LRProba(OneVsRestClassifier):
    pass

def candidates():
    """Rejilla de hiperparámetros para tres algoritmos supervisados."""
    out = []
    for C in (1, 10, 100):
        out.append(("Regresión logística", {"C": C},
                    lambda C=C: OneVsRestClassifier(LogisticRegression(C=C, max_iter=3000, class_weight="balanced", solver="liblinear"))))
    for C in (0.1, 1, 10):
        out.append(("SVM lineal (Platt)", {"C": C}, lambda C=C: SvmProba(C=C)))
    for n, d in ((200, None), (400, 40)):
        out.append(("Random Forest", {"n_estimators": n, "max_depth": d},
                    lambda n=n, d=d: RFProba(n_estimators=n, max_depth=d, class_weight="balanced_subsample", n_jobs=-1, random_state=0)))
    return out

def fit_model(factory, X, Y, Xcal=None, Ycal=None):
    m = factory()
    m.fit(X, Y)
    if isinstance(m, SvmProba) and Xcal is not None:
        m.calibrate(Xcal, Ycal)
    return m

def proba(model, X):
    P = model.predict_proba(X)
    return np.asarray(P)

def metrics_table(Y, P, thr=0.5, names=TARGETS):
    """Precisión, recall, F1 y soporte por etiqueta; + F1 macro (solo etiquetas con soporte) y micro."""
    Yhat = (P >= thr).astype(int)
    pr, rc, f1, sup = precision_recall_fscore_support(Y, Yhat, zero_division=0)
    t = pd.DataFrame({"etiqueta": names, "precision": pr, "recall": rc, "f1": f1, "soporte": sup})
    ev = t[t.soporte > 0]
    micro = precision_recall_fscore_support(Y[:, 1:], Yhat[:, 1:], average="micro", zero_division=0)[:3]
    summary = dict(f1_macro=float(ev[ev.etiqueta != "VULN"].f1.mean()), f1_micro=float(micro[2]),
                   precision_micro=float(micro[0]), recall_micro=float(micro[1]), f1_vuln=float(t.loc[0, "f1"]))
    return t, summary

def choose_threshold(Y, P, names=TARGETS, grid=np.arange(0.2, 0.81, 0.05)):
    best = max(grid, key=lambda t: metrics_table(Y, P, t, names)[1]["f1_macro"])
    return float(round(best, 2))

def save_bundle(bundle, path=MODEL_PATH):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path, compress=3)
    return path

def load_bundle(path=None):
    p = Path(path) if path else MODEL_PATH
    if not p.exists():
        raise FileNotFoundError(f"No se encontró el modelo entrenado en {p}. Ejecute el notebook 04_model.ipynb o 'python tools/train_model.py'.")
    return joblib.load(p)
