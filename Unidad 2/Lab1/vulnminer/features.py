"""Representación del código (fase Modify): tokenización, TF-IDF y características sintácticas/semánticas."""
import re
import numpy as np
from scipy import sparse
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+|==|!=|<=|>=|\+=|=>|->|\$\{|[^\sA-Za-z0-9_]")
_CAMEL = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")

def tokenize(code):
    """Tokens léxicos: identificadores (completos y subpalabras camelCase/snake_case), números y símbolos."""
    out = []
    for t in _TOKEN.findall(code):
        if t[0].isalpha() or t[0] == "_":
            low = t.lower()
            out.append(low)
            parts = [p.lower() for p in _CAMEL.findall(t.replace("_", " ")) ]
            if len(parts) > 1:
                out.extend(parts)
        else:
            out.append(t)
    return out

HAND_PATTERNS = {   # características (NO asignan categorías): conteos de construcciones sintácticas relevantes
 "concat_str": r"[\"'`]\s*\+|\+\s*[\"'`]",
 "fstring": r"\bf[\"']",
 "interp": r"\$\{|%s|\{\w+\}",
 "placeholder": r"\?\s*[,)\"']|:\w+\b|\$\d|%s",
 "dyn_query": r"(?i)\b(select|insert|update|delete)\b.*\b(from|into|set|where)\b",
 "authn": r"(?i)authenticate|login_required|@auth|jwtauthguard|authguard|depends\(get_current_user|token_required|authenticated\(\)|@preauthorize|requirerole|roles_required|@roles",
 "role_check": r"(?i)role|admin|hasrole|forbidden|403|accessdenied",
 "owner_check": r"(?i)owner|belongs|user_id|current_user\.id|req\.user\.id|principal",
 "validation": r"(?i)escape|sanitize|secure_filename|basename|normalize|startswith|fullmatch|matches\(|allowlist|allowed|whitelist|valid|literal_eval|safe_load|quote\(",
 "crypto_weak": r"(?i)md5|sha-?1\b|\bdes\b|\becb\b|rc4|math\.random|random\.(random|choice|randint)|new random\(",
 "crypto_strong": r"(?i)bcrypt|argon|scrypt|pbkdf2|gcm|secrets\.|securerandom|randombytes|fernet",
 "exception": r"(?i)\btry\b|\bcatch\b|\bexcept\b",
 "empty_handler": r"(?i)except[^\n:]*:\s*(pass|continue)|catch\s*\([^)]*\)\s*\{\s*(//[^\n]*)?\s*\}|catch\s*\{\s*\}|\.catch\(\s*\(\)\s*=>\s*\{\s*\}\)",
 "logging": r"(?i)logger|logging|log\.(info|debug|warn|error)|console\.log|print\(",
 "secret_word": r"(?i)password|passwd|secret|token|api_?key|credential",
 "secret_literal": r"(?i)(password|secret|token|key|pwd)\w*\s*[:=]\s*[\"']?[A-Za-z0-9_\-@!#]{6,}",
 "env_read": r"(?i)os\.environ|getenv|process\.env|\$\{[A-Z_]+\}|@value|configservice|settings\.",
 "route": r"(?i)@(app|router|bp)\.(get|post|put|delete|patch|route)|router\.(get|post|put|delete|patch)|@(get|post|put|delete|patch)mapping|@(get|post|put|delete|patch)\(|app\.(get|post)",
 "path_param": r"\{\w+\}|<\w*:?\w+>|:id\b|@pathvariable|@param\(",
 "pagination": r"(?i)limit|pageable|offset|skip|take|rate_?limit|throttle|max:",
 "http_plain": r"http://",
 "https": r"https://",
 "wildcard": r"[\"']\*[\"']|=\*|\"\*\"|\banyrequest\(\)\.permitall|\ballow_origins",
 "true_flag": r"(?i)\b(debug|privileged|permitall|enabled)\b\s*[:=(]?\s*(true|\"?\*)",
 "false_flag": r"(?i)(verify|secure|http-?only|ssl|enabled|rejectunauthorized|csrf)\w*\s*[:=(]?\s*false|verify=false|\.disable\(\)",
 "shell_exec": r"(?i)os\.system|subprocess|shell\s*=\s*true|runtime\.getruntime|processbuilder|child_process|\bexec\(|execsync|new function|\beval\(",
 "deserialize": r"(?i)pickle|yaml\.load\(|objectinputstream|unserialize|readobject",
 "outbound_http": r"(?i)requests\.(get|post)|urlopen|axios|fetch\(|resttemplate|httpclient|http\.get",
 "user_input": r"(?i)request\.(args|form|json|data|get_json)|req\.(query|body|params)|@requestparam|@requestbody|@queryparam|getparameter|@body|@query",
 "mass_assign": r"(?i)\*\*request|\*\*data|setattr\(|object\.assign|\.create\(req\.body\)|@requestbody\s+@?\w*\s*\w+\s+\w+\)|partial<",
 "docker_from_latest": r"(?im)^from\s+[\w./-]+(:latest)?\s*$",
 "curl_pipe": r"(?i)(curl|wget)[^\n|]*\|\s*(sh|bash)|\bADD\s+https?://",
 "user_nonroot": r"(?im)^user\s+(?!root)\S+",
 "user_root": r"(?im)^user\s+root",
 "version_old": r"(?:==|\"|<version>)\s*(0\.\d+|1\.\d+|2\.[0-9]\.)\d*",
 "wildcard_version": r"[\"']\s*(\*|latest|>=[\d.]+)\s*[\"']|^[a-z0-9_.-]+\s*$",
}
_COMPILED = {k: re.compile(v, re.M) for k, v in HAND_PATTERNS.items()}

class HandFeatures(BaseEstimator, TransformerMixin):
    """Características numéricas (conteos log-escalados) extraídas del fragmento de código."""
    names_ = ["n_lines", "n_chars"] + list(HAND_PATTERNS)
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        rows = []
        for code in X:
            r = [np.log1p(code.count("\n") + 1), np.log1p(len(code))]
            r += [np.log1p(len(_COMPILED[k].findall(code))) for k in HAND_PATTERNS]
            rows.append(r)
        return sparse.csr_matrix(np.array(rows, dtype=np.float32))

def build_vectorizer(max_features=30000, ngram=(1, 3), min_df=2):
    tfidf = TfidfVectorizer(tokenizer=tokenize, token_pattern=None, lowercase=False, ngram_range=ngram,
                            min_df=min_df, max_features=max_features, sublinear_tf=True, dtype=np.float32)
    return FeatureUnion([("tfidf", tfidf), ("hand", HandFeatures())])
