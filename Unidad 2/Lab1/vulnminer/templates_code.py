"""Plantillas de código (Python, JavaScript, TypeScript, Java). Marcadores: @ent@ @Ent@ @ents@ @tbl@ @var@ @secret@ @svc@."""
# (tipo, lenguaje, vulnerable, variante, código)
CODE = []
def add(tipo, lang, vuln, var, code):
    CODE.append((tipo, lang, vuln, var, code.strip("\n")))

# ======================= PYTHON =======================
P = "python"
add("sqli", P, 1, "v1", '''
@app.route("/@ents@/search")
def search_@ents@():
    @var@ = request.args.get("q", "")
    query = "SELECT * FROM @tbl@ WHERE name = '" + @var@ + "'"
    cur = db.cursor()
    cur.execute(query)
    return jsonify(cur.fetchall())
''')
add("sqli", P, 1, "v2", '''
def get_@ent@_by_name(@var@):
    sql = f"SELECT id, name FROM @tbl@ WHERE name LIKE '%{@var@}%'"
    with engine.connect() as conn:
        return conn.execute(text(sql)).fetchall()
''')
add("sqli", P, 0, "s1", '''
@app.route("/@ents@/search")
def search_@ents@():
    @var@ = request.args.get("q", "")
    cur = db.cursor()
    cur.execute("SELECT * FROM @tbl@ WHERE name = %s", (@var@,))
    return jsonify(cur.fetchall())
''')
add("sqli", P, 0, "s2", '''
def get_@ent@_by_name(@var@):
    stmt = text("SELECT id, name FROM @tbl@ WHERE name LIKE :n")
    with engine.connect() as conn:
        return conn.execute(stmt, {"n": f"%{@var@}%"}).fetchall()
''')
add("cmdi", P, 1, "v1", '''
@app.route("/@ents@/ping")
def ping_@ent@():
    host = request.args.get("host")
    os.system("ping -c 1 " + host)
    return "done"
''')
add("cmdi", P, 1, "v2", '''
def convert_@ent@_file(@var@):
    subprocess.run(f"convert {@var@} /tmp/out.png", shell=True)
    return "/tmp/out.png"
''')
add("cmdi", P, 0, "s1", '''
@app.route("/@ents@/ping")
def ping_@ent@():
    host = request.args.get("host", "")
    if not re.fullmatch(r"[a-zA-Z0-9.-]{1,253}", host):
        abort(400)
    subprocess.run(["ping", "-c", "1", host], check=True, timeout=5)
    return "done"
''')
add("cmdi", P, 0, "s2", '''
def convert_@ent@_file(@var@):
    subprocess.run(["convert", shlex.quote(@var@), "/tmp/out.png"], check=True)
    return "/tmp/out.png"
''')
add("codeinj", P, 1, "v1", '''
@app.route("/@ents@/calc")
def calc_@ent@():
    @var@ = request.args.get("expr")
    return str(eval(@var@))
''')
add("codeinj", P, 1, "v2", '''
def run_@ent@_hook(payload):
    exec(payload["script"])
    return {"status": "ok"}
''')
add("codeinj", P, 0, "s1", '''
@app.route("/@ents@/calc")
def calc_@ent@():
    @var@ = request.args.get("value", "0")
    return str(ast.literal_eval(@var@))
''')
add("codeinj", P, 0, "s2", '''
OPERATIONS = {"add": operator.add, "sub": operator.sub}
def run_@ent@_op(op, a, b):
    return OPERATIONS[op](a, b)
''')
add("pathtrav", P, 1, "v1", '''
@app.route("/@ents@/download")
def download_@ent@():
    @var@ = request.args.get("file")
    with open(os.path.join(UPLOAD_DIR, @var@), "rb") as fh:
        return fh.read()
''')
add("pathtrav", P, 1, "v2", '''
@router.get("/@ents@/files/{name}")
async def get_@ent@_file(name: str):
    return FileResponse("/data/@ents@/" + name)
''')
add("pathtrav", P, 0, "s1", '''
@app.route("/@ents@/download")
def download_@ent@():
    @var@ = secure_filename(request.args.get("file", ""))
    return send_from_directory(UPLOAD_DIR, @var@)
''')
add("pathtrav", P, 0, "s2", '''
@router.get("/@ents@/files/{name}")
async def get_@ent@_file(name: str):
    path = (BASE_DIR / name).resolve()
    if BASE_DIR not in path.parents:
        raise HTTPException(status_code=400)
    return FileResponse(path)
''')
add("bola", P, 1, "v1", '''
@router.get("/@ents@/{@ent@_id}")
async def get_@ent@(@ent@_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(@Ent@).filter(@Ent@.id == @ent@_id).first()
''')
add("bola", P, 1, "v2", '''
@app.route("/api/@ents@/<int:@ent@_id>")
@login_required
def read_@ent@(@ent@_id):
    @ent@ = @Ent@.query.get_or_404(@ent@_id)
    return jsonify(@ent@.to_dict())
''')
add("bola", P, 0, "s1", '''
@router.get("/@ents@/{@ent@_id}")
async def get_@ent@(@ent@_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(@Ent@).filter(@Ent@.id == @ent@_id, @Ent@.owner_id == current_user.id).first()
''')
add("bola", P, 0, "s2", '''
@app.route("/api/@ents@/<int:@ent@_id>")
@login_required
def read_@ent@(@ent@_id):
    @ent@ = @Ent@.query.get_or_404(@ent@_id)
    if @ent@.owner_id != current_user.id:
        abort(403)
    return jsonify(@ent@.to_dict())
''')
add("bfla", P, 1, "v1", '''
@router.delete("/admin/@ents@/{@ent@_id}")
async def delete_@ent@(@ent@_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(@Ent@).filter(@Ent@.id == @ent@_id).delete()
    db.commit()
    return {"deleted": @ent@_id}
''')
add("bfla", P, 1, "v2", '''
@app.route("/admin/@ents@", methods=["POST"])
@login_required
def create_admin_@ent@():
    data = request.get_json()
    db.session.add(@Ent@(**data, is_admin=True))
    db.session.commit()
    return jsonify({"ok": True})
''')
add("bfla", P, 0, "s1", '''
@router.delete("/admin/@ents@/{@ent@_id}")
async def delete_@ent@(@ent@_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="forbidden")
    db.query(@Ent@).filter(@Ent@.id == @ent@_id).delete()
    db.commit()
    return {"deleted": @ent@_id}
''')
add("bfla", P, 0, "s2", '''
@app.route("/admin/@ents@", methods=["POST"])
@login_required
@roles_required("admin")
def create_admin_@ent@():
    data = AdminSchema().load(request.get_json())
    db.session.add(@Ent@(**data))
    db.session.commit()
    return jsonify({"ok": True})
''')
add("massassign", P, 1, "v1", '''
@app.route("/@ents@", methods=["POST"])
@login_required
def create_@ent@():
    @ent@ = @Ent@(**request.json)
    db.session.add(@ent@)
    db.session.commit()
    return jsonify(@ent@.to_dict()), 201
''')
add("massassign", P, 1, "v2", '''
def update_@ent@(@ent@, data):
    for key, value in data.items():
        setattr(@ent@, key, value)
    db.session.commit()
    return @ent@
''')
add("massassign", P, 0, "s1", '''
ALLOWED_FIELDS = {"name", "description"}
@app.route("/@ents@", methods=["POST"])
@login_required
def create_@ent@():
    payload = {k: v for k, v in request.json.items() if k in ALLOWED_FIELDS}
    @ent@ = @Ent@(**payload, owner_id=current_user.id)
    db.session.add(@ent@)
    db.session.commit()
    return jsonify(@ent@.to_dict()), 201
''')
add("massassign", P, 0, "s2", '''
class @Ent@Update(BaseModel):
    name: str
    description: str | None = None

def update_@ent@(@ent@, data: @Ent@Update):
    @ent@.name = data.name
    @ent@.description = data.description
    db.session.commit()
    return @ent@
''')
add("ssrf", P, 1, "v1", '''
@app.route("/@ents@/preview")
def preview_@ent@():
    url = request.args["url"]
    resp = requests.get(url)
    return resp.text
''')
add("ssrf", P, 1, "v2", '''
def notify_@ent@_callback(data):
    return urllib.request.urlopen(data["callback_url"]).read()
''')
add("ssrf", P, 0, "s1", '''
ALLOWED_HOSTS = {"api.partner.com", "cdn.partner.com"}
@app.route("/@ents@/preview")
def preview_@ent@():
    url = request.args["url"]
    if urlparse(url).hostname not in ALLOWED_HOSTS:
        abort(400)
    return requests.get(url, timeout=5, allow_redirects=False).text
''')
add("ssrf", P, 0, "s2", '''
def fetch_@ent@_status(@ent@_id: int):
    return requests.get(f"{PARTNER_BASE_URL}/@ents@/{@ent@_id}", timeout=5).json()
''')
add("hardcoded", P, 1, "v1", '''
SECRET_KEY = "@secret@"
DB_PASSWORD = "admin123"
API_TOKEN = "@secret@"
''')
add("hardcoded", P, 1, "v2", '''
def get_connection():
    return psycopg2.connect(host="db", user="admin", password="@secret@", dbname="@tbl@")
''')
add("hardcoded", P, 0, "s1", '''
SECRET_KEY = os.environ["SECRET_KEY"]
DB_PASSWORD = os.getenv("DB_PASSWORD")
API_TOKEN = os.environ.get("API_TOKEN")
''')
add("hardcoded", P, 0, "s2", '''
def get_connection():
    return psycopg2.connect(host=settings.db_host, user=settings.db_user, password=settings.db_password, dbname="@tbl@")
''')
add("weakhash", P, 1, "v1", '''
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()
''')
add("weakhash", P, 1, "v2", '''
def make_@ent@_password(raw):
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()
''')
add("weakhash", P, 0, "s1", '''
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
''')
add("weakhash", P, 0, "s2", '''
def make_@ent@_password(raw):
    salt = os.urandom(16)
    return salt + hashlib.pbkdf2_hmac("sha256", raw.encode(), salt, 600_000)
''')
add("weakcrypto", P, 1, "v1", '''
def encrypt_@ent@(key, data):
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(pad(data, 16))
''')
add("weakcrypto", P, 1, "v2", '''
def encrypt_@ent@_blob(data):
    cipher = DES.new(b"8bytekey", DES.MODE_CBC, iv)
    return cipher.encrypt(pad(data, 8))
''')
add("weakcrypto", P, 0, "s1", '''
def encrypt_@ent@(key, data):
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, data, None)
''')
add("weakcrypto", P, 0, "s2", '''
def encrypt_@ent@_blob(data):
    return Fernet(settings.fernet_key).encrypt(data)
''')
add("weakrand", P, 1, "v1", '''
def new_@ent@_token():
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(32))
''')
add("weakrand", P, 1, "v2", '''
def generate_otp():
    return str(random.randint(100000, 999999))
''')
add("weakrand", P, 0, "s1", '''
def new_@ent@_token():
    return secrets.token_urlsafe(32)
''')
add("weakrand", P, 0, "s2", '''
def generate_otp():
    return str(secrets.randbelow(900000) + 100000)
''')
add("jwtflaw", P, 1, "v1", '''
def current_user(token):
    claims = jwt.decode(token, options={"verify_signature": False})
    return claims["sub"]
''')
add("jwtflaw", P, 1, "v2", '''
def decode_token(token):
    return jwt.decode(token, SECRET, algorithms=["HS256", "none"])
''')
add("jwtflaw", P, 0, "s1", '''
def current_user(token):
    claims = jwt.decode(token, PUBLIC_KEY, algorithms=["RS256"], audience="@svc@")
    return claims["sub"]
''')
add("jwtflaw", P, 0, "s2", '''
def decode_token(token):
    return jwt.decode(token, SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
''')
add("noratelimit", P, 1, "v1", '''
@app.get("/@ents@")
def list_@ents@(db: Session = Depends(get_db)):
    return db.query(@Ent@).all()
''')
add("noratelimit", P, 1, "v2", '''
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data["email"]).first()
    if user and check_password(user, data["password"]):
        return jsonify(token=make_token(user))
    return jsonify(error="invalid"), 401
''')
add("noratelimit", P, 0, "s1", '''
@app.get("/@ents@")
def list_@ents@(limit: int = Query(50, le=100), offset: int = 0, db: Session = Depends(get_db)):
    return db.query(@Ent@).offset(offset).limit(limit).all()
''')
add("noratelimit", P, 0, "s2", '''
@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data["email"]).first()
    if user and check_password(user, data["password"]):
        return jsonify(token=make_token(user))
    return jsonify(error="invalid"), 401
''')
add("tlsoff", P, 1, "v1", '''
def fetch_@ent@_rates():
    return requests.get(RATES_URL, verify=False).json()
''')
add("tlsoff", P, 1, "v2", '''
ctx = ssl._create_unverified_context()
def open_@ent@_feed(url):
    return urllib.request.urlopen(url, context=ctx).read()
''')
add("tlsoff", P, 0, "s1", '''
def fetch_@ent@_rates():
    return requests.get(RATES_URL, timeout=5).json()
''')
add("tlsoff", P, 0, "s2", '''
ctx = ssl.create_default_context()
def open_@ent@_feed(url):
    return urllib.request.urlopen(url, context=ctx).read()
''')
add("cors", P, 1, "v1", '''
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
''')
add("cors", P, 1, "v2", '''
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
''')
add("cors", P, 0, "s1", '''
app.add_middleware(CORSMiddleware, allow_origins=["https://app.@svc@.com"], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["Authorization"])
''')
add("cors", P, 0, "s2", '''
CORS(app, resources={r"/api/*": {"origins": ["https://admin.@svc@.com"]}})
''')
add("misconfig", P, 1, "v1", '''
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
''')
add("misconfig", P, 1, "v2", '''
DEBUG = True
ALLOWED_HOSTS = ["*"]
SECURE_SSL_REDIRECT = False
''')
add("misconfig", P, 0, "s1", '''
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
''')
add("misconfig", P, 0, "s2", '''
DEBUG = os.getenv("DEBUG", "0") == "1"
ALLOWED_HOSTS = ["api.@svc@.com"]
SECURE_SSL_REDIRECT = True
''')
add("deserial", P, 1, "v1", '''
@app.route("/@ents@/import", methods=["POST"])
def import_@ent@():
    obj = pickle.loads(base64.b64decode(request.data))
    return jsonify(obj)
''')
add("deserial", P, 1, "v2", '''
def load_@ent@_config(body):
    return yaml.load(body)
''')
add("deserial", P, 0, "s1", '''
@app.route("/@ents@/import", methods=["POST"])
def import_@ent@():
    obj = json.loads(request.data)
    return jsonify(@Ent@Schema().load(obj))
''')
add("deserial", P, 0, "s2", '''
def load_@ent@_config(body):
    return yaml.safe_load(body)
''')
add("swallow", P, 1, "v1", '''
def sync_@ents@():
    try:
        push_to_partner(@Ent@.query.all())
    except:
        pass
''')
add("swallow", P, 1, "v2", '''
def process_@ents@(rows):
    for row in rows:
        try:
            save_@ent@(row)
        except Exception:
            continue
''')
add("swallow", P, 0, "s1", '''
def sync_@ents@():
    try:
        push_to_partner(@Ent@.query.all())
    except ConnectionError as exc:
        logger.error("sync failed: %s", exc)
        raise HTTPException(status_code=502, detail="partner unavailable")
''')
add("swallow", P, 0, "s2", '''
def process_@ents@(rows):
    failed = []
    for row in rows:
        try:
            save_@ent@(row)
        except ValueError as exc:
            logger.warning("invalid @ent@ %s: %s", row.get("id"), exc)
            failed.append(row)
    return failed
''')
add("logsecret", P, 1, "v1", '''
def login(username, password):
    logger.info("login attempt user=%s password=%s", username, password)
    return authenticate(username, password)
''')
add("logsecret", P, 1, "v2", '''
def handle_request(request):
    logging.debug("headers: %s", request.headers)
    print(f"token: {request.headers.get('Authorization')}")
''')
add("logsecret", P, 0, "s1", '''
def login(username, password):
    logger.info("login attempt user=%s", username)
    return authenticate(username, password)
''')
add("logsecret", P, 0, "s2", '''
def handle_request(request):
    logging.debug("method=%s path=%s", request.method, request.path)
''')
add("cookieflags", P, 1, "v1", '''
@app.route("/session", methods=["POST"])
def start_session():
    resp = make_response(jsonify(ok=True))
    resp.set_cookie("session", create_session_id())
    return resp
''')
add("cookieflags", P, 1, "v2", '''
def attach_cookie(resp, sid):
    resp.set_cookie("sid", sid, httponly=False, secure=False)
    return resp
''')
add("cookieflags", P, 0, "s1", '''
@app.route("/session", methods=["POST"])
def start_session():
    resp = make_response(jsonify(ok=True))
    resp.set_cookie("session", create_session_id(), secure=True, httponly=True, samesite="Strict")
    return resp
''')
add("cookieflags", P, 0, "s2", '''
def attach_cookie(resp, sid):
    resp.set_cookie("sid", sid, httponly=True, secure=True, samesite="Lax", max_age=3600)
    return resp
''')
add("missingauth", P, 1, "v1", '''
@router.post("/payments/refund")
async def refund_payment(body: RefundIn, db: Session = Depends(get_db)):
    return process_refund(db, body.payment_id, body.amount)
''')
add("missingauth", P, 1, "v2", '''
@app.route("/internal/@ents@/export")
def export_@ents@():
    return jsonify([x.to_dict() for x in @Ent@.query.all()])
''')
add("missingauth", P, 0, "s1", '''
@router.post("/payments/refund")
async def refund_payment(body: RefundIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return process_refund(db, body.payment_id, body.amount, user)
''')
add("missingauth", P, 0, "s2", '''
@app.route("/internal/@ents@/export")
@token_required
def export_@ents@():
    return jsonify([x.to_dict() for x in @Ent@.query.filter_by(owner_id=g.user.id)])
''')
add("xss", P, 1, "v1", '''
@app.route("/hello")
def hello():
    @var@ = request.args.get("name", "")
    return "<h1>Hello " + @var@ + "</h1>"
''')
add("xss", P, 1, "v2", '''
@app.route("/@ents@/notice")
def notice():
    return render_template_string("<p>" + request.args.get("msg", "") + "</p>")
''')
add("xss", P, 0, "s1", '''
@app.route("/hello")
def hello():
    @var@ = request.args.get("name", "")
    return render_template("hello.html", name=@var@)
''')
add("xss", P, 0, "s2", '''
@app.route("/hello")
def hello():
    @var@ = escape(request.args.get("name", ""))
    return f"<h1>Hello {@var@}</h1>"
''')
add("nosqli", P, 1, "v1", '''
@app.route("/@ents@/find")
def find_@ent@():
    name = request.args.get("name")
    return jsonify(list(db.@tbl@.find({"$where": "this.name == '" + name + "'"})))
''')
add("nosqli", P, 1, "v2", '''
@app.route("/@ents@/query", methods=["POST"])
def query_@ents@():
    return jsonify(list(db.@tbl@.find(request.json)))
''')
add("nosqli", P, 0, "s1", '''
@app.route("/@ents@/find")
def find_@ent@():
    name = str(request.args.get("name", ""))
    return jsonify(list(db.@tbl@.find({"name": name})))
''')
add("nosqli", P, 0, "s2", '''
@app.route("/@ents@/query", methods=["POST"])
def query_@ents@():
    flt = QuerySchema().load(request.json)
    return jsonify(list(db.@tbl@.find({"status": flt["status"]})))
''')

# ======================= JAVASCRIPT =======================
J = "javascript"
add("sqli", J, 1, "v1", '''
router.get("/@ents@/search", (req, res) => {
  const sql = "SELECT * FROM @tbl@ WHERE name = '" + req.query.name + "'";
  db.query(sql, (err, rows) => res.json(rows));
});
''')
add("sqli", J, 1, "v2", '''
async function find@Ent@ByName(@var@) {
  return db.query(`SELECT id, name FROM @tbl@ WHERE name = '${@var@}'`);
}
''')
add("sqli", J, 0, "s1", '''
router.get("/@ents@/search", (req, res) => {
  db.query("SELECT * FROM @tbl@ WHERE name = ?", [req.query.name], (err, rows) => res.json(rows));
});
''')
add("sqli", J, 0, "s2", '''
async function find@Ent@ByName(@var@) {
  return knex("@tbl@").where({ name: @var@ }).select("id", "name");
}
''')
add("cmdi", J, 1, "v1", '''
router.get("/@ents@/ping", (req, res) => {
  exec("ping -c 1 " + req.query.host, (err, out) => res.send(out));
});
''')
add("cmdi", J, 1, "v2", '''
function convert@Ent@(file) {
  return execSync(`convert ${file} /tmp/out.png`);
}
''')
add("cmdi", J, 0, "s1", '''
router.get("/@ents@/ping", (req, res) => {
  const host = String(req.query.host);
  if (!/^[a-z0-9.-]+$/i.test(host)) return res.sendStatus(400);
  execFile("ping", ["-c", "1", host], (err, out) => res.send(out));
});
''')
add("cmdi", J, 0, "s2", '''
function convert@Ent@(file) {
  return execFileSync("convert", [file, "/tmp/out.png"]);
}
''')
add("codeinj", J, 1, "v1", '''
router.post("/@ents@/calc", (req, res) => {
  const result = eval(req.body.expr);
  res.json({ result });
});
''')
add("codeinj", J, 1, "v2", '''
function run@Ent@Hook(body) {
  return new Function(body.code)();
}
''')
add("codeinj", J, 0, "s1", '''
router.post("/@ents@/calc", (req, res) => {
  const result = JSON.parse(req.body.value);
  res.json({ result });
});
''')
add("codeinj", J, 0, "s2", '''
function run@Ent@Op(op, a, b) {
  const ops = { add: (x, y) => x + y, sub: (x, y) => x - y };
  return ops[op](a, b);
}
''')
add("xss", J, 1, "v1", '''
router.get("/hello", (req, res) => {
  res.send("<h1>Hello " + req.query.name + "</h1>");
});
''')
add("xss", J, 1, "v2", '''
function show@Ent@Message(@var@) {
  document.getElementById("msg").innerHTML = @var@;
}
''')
add("xss", J, 0, "s1", '''
router.get("/hello", (req, res) => {
  res.send("<h1>Hello " + escapeHtml(req.query.name) + "</h1>");
});
''')
add("xss", J, 0, "s2", '''
function show@Ent@Message(@var@) {
  document.getElementById("msg").textContent = @var@;
}
''')
add("pathtrav", J, 1, "v1", '''
router.get("/@ents@/file/:name", (req, res) => {
  fs.readFile("./uploads/" + req.params.name, (err, data) => res.send(data));
});
''')
add("pathtrav", J, 1, "v2", '''
router.get("/@ents@/download", (req, res) => {
  res.sendFile(req.query.file);
});
''')
add("pathtrav", J, 0, "s1", '''
router.get("/@ents@/file/:name", (req, res) => {
  const safe = path.basename(req.params.name);
  fs.readFile(path.join(UPLOAD_DIR, safe), (err, data) => res.send(data));
});
''')
add("pathtrav", J, 0, "s2", '''
router.get("/@ents@/download", (req, res) => {
  const full = path.resolve(UPLOAD_DIR, req.query.file);
  if (!full.startsWith(UPLOAD_DIR)) return res.sendStatus(400);
  res.sendFile(full);
});
''')
add("bola", J, 1, "v1", '''
router.get("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findById(req.params.id);
  res.json(@ent@);
});
''')
add("bola", J, 1, "v2", '''
router.put("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findByPk(req.params.id);
  await @ent@.update(req.body);
  res.json(@ent@);
});
''')
add("bola", J, 0, "s1", '''
router.get("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findOne({ _id: req.params.id, owner: req.user.id });
  if (!@ent@) return res.sendStatus(404);
  res.json(@ent@);
});
''')
add("bola", J, 0, "s2", '''
router.put("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findByPk(req.params.id);
  if (@ent@.ownerId !== req.user.id) return res.sendStatus(403);
  await @ent@.update({ name: req.body.name });
  res.json(@ent@);
});
''')
add("bfla", J, 1, "v1", '''
router.delete("/admin/@ents@/:id", authenticate, async (req, res) => {
  await @Ent@.destroy({ where: { id: req.params.id } });
  res.sendStatus(204);
});
''')
add("bfla", J, 1, "v2", '''
router.post("/admin/users/:id/promote", authenticate, async (req, res) => {
  await User.update({ role: "admin" }, { where: { id: req.params.id } });
  res.sendStatus(200);
});
''')
add("bfla", J, 0, "s1", '''
router.delete("/admin/@ents@/:id", authenticate, requireRole("admin"), async (req, res) => {
  await @Ent@.destroy({ where: { id: req.params.id } });
  res.sendStatus(204);
});
''')
add("bfla", J, 0, "s2", '''
router.post("/admin/users/:id/promote", authenticate, async (req, res) => {
  if (req.user.role !== "admin") return res.sendStatus(403);
  await User.update({ role: "admin" }, { where: { id: req.params.id } });
  res.sendStatus(200);
});
''')
add("massassign", J, 1, "v1", '''
router.post("/@ents@", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.create(req.body);
  res.status(201).json(@ent@);
});
''')
add("massassign", J, 1, "v2", '''
router.patch("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findById(req.params.id);
  Object.assign(@ent@, req.body);
  await @ent@.save();
  res.json(@ent@);
});
''')
add("massassign", J, 0, "s1", '''
router.post("/@ents@", authenticate, async (req, res) => {
  const { name, description } = req.body;
  const @ent@ = await @Ent@.create({ name, description, owner: req.user.id });
  res.status(201).json(@ent@);
});
''')
add("massassign", J, 0, "s2", '''
router.patch("/@ents@/:id", authenticate, async (req, res) => {
  const @ent@ = await @Ent@.findById(req.params.id);
  @ent@.set(_.pick(req.body, ["name", "description"]));
  await @ent@.save();
  res.json(@ent@);
});
''')
add("ssrf", J, 1, "v1", '''
router.get("/@ents@/preview", async (req, res) => {
  const resp = await axios.get(req.query.url);
  res.send(resp.data);
});
''')
add("ssrf", J, 1, "v2", '''
router.post("/@ents@/webhook", async (req, res) => {
  const r = await fetch(req.body.webhook);
  res.json(await r.json());
});
''')
add("ssrf", J, 0, "s1", '''
const ALLOWED = new Set(["api.partner.com"]);
router.get("/@ents@/preview", async (req, res) => {
  const target = new URL(req.query.url);
  if (!ALLOWED.has(target.hostname)) return res.sendStatus(400);
  const resp = await axios.get(target.href, { maxRedirects: 0, timeout: 5000 });
  res.send(resp.data);
});
''')
add("ssrf", J, 0, "s2", '''
router.get("/@ents@/:id/status", async (req, res) => {
  const r = await axios.get(`${PARTNER_URL}/@ents@/${encodeURIComponent(req.params.id)}`);
  res.json(r.data);
});
''')
add("hardcoded", J, 1, "v1", '''
const JWT_SECRET = "@secret@";
const DB_PASSWORD = "admin123";
module.exports = { JWT_SECRET, DB_PASSWORD };
''')
add("hardcoded", J, 1, "v2", '''
mongoose.connect("mongodb://admin:@secret@@db:27017/@tbl@");
''')
add("hardcoded", J, 0, "s1", '''
const JWT_SECRET = process.env.JWT_SECRET;
const DB_PASSWORD = process.env.DB_PASSWORD;
module.exports = { JWT_SECRET, DB_PASSWORD };
''')
add("hardcoded", J, 0, "s2", '''
mongoose.connect(process.env.MONGO_URI);
''')
add("weakhash", J, 1, "v1", '''
function hashPassword(password) {
  return crypto.createHash("md5").update(password).digest("hex");
}
''')
add("weakhash", J, 0, "s1", '''
async function hashPassword(password) {
  return bcrypt.hash(password, 12);
}
''')
add("weakcrypto", J, 1, "v1", '''
function encrypt@Ent@(key, data) {
  const cipher = crypto.createCipheriv("aes-128-ecb", key, null);
  return Buffer.concat([cipher.update(data), cipher.final()]);
}
''')
add("weakcrypto", J, 0, "s1", '''
function encrypt@Ent@(key, data) {
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  return Buffer.concat([iv, cipher.update(data), cipher.final(), cipher.getAuthTag()]);
}
''')
add("weakrand", J, 1, "v1", '''
function new@Ent@Token() {
  return Math.random().toString(36).substring(2);
}
''')
add("weakrand", J, 0, "s1", '''
function new@Ent@Token() {
  return crypto.randomBytes(32).toString("hex");
}
''')
add("jwtflaw", J, 1, "v1", '''
function authenticate(req, res, next) {
  const claims = jwt.decode(req.headers.authorization.split(" ")[1]);
  req.user = claims;
  next();
}
''')
add("jwtflaw", J, 1, "v2", '''
const claims = jwt.verify(token, secret, { algorithms: ["none", "HS256"] });
''')
add("jwtflaw", J, 0, "s1", '''
function authenticate(req, res, next) {
  const claims = jwt.verify(req.headers.authorization.split(" ")[1], process.env.JWT_SECRET, { algorithms: ["HS256"] });
  req.user = claims;
  next();
}
''')
add("jwtflaw", J, 0, "s2", '''
const claims = jwt.verify(token, secret, { algorithms: ["HS256"], audience: "@svc@", issuer: "auth" });
''')
add("noratelimit", J, 1, "v1", '''
router.get("/@ents@", authenticate, async (req, res) => {
  res.json(await @Ent@.find({}));
});
''')
add("noratelimit", J, 1, "v2", '''
router.post("/login", async (req, res) => {
  const user = await User.findOne({ email: req.body.email });
  if (!user || !(await compare(req.body.password, user.hash))) return res.sendStatus(401);
  res.json({ token: sign(user) });
});
''')
add("noratelimit", J, 0, "s1", '''
router.get("/@ents@", authenticate, async (req, res) => {
  const limit = Math.min(parseInt(req.query.limit) || 20, 100);
  res.json(await @Ent@.find({}).limit(limit).skip(parseInt(req.query.skip) || 0));
});
''')
add("noratelimit", J, 0, "s2", '''
const loginLimiter = rateLimit({ windowMs: 15 * 60 * 1000, max: 5 });
router.post("/login", loginLimiter, async (req, res) => {
  const user = await User.findOne({ email: req.body.email });
  if (!user || !(await compare(req.body.password, user.hash))) return res.sendStatus(401);
  res.json({ token: sign(user) });
});
''')
add("tlsoff", J, 1, "v1", '''
const agent = new https.Agent({ rejectUnauthorized: false });
const resp = await axios.get(RATES_URL, { httpsAgent: agent });
''')
add("tlsoff", J, 1, "v2", '''
process.env.NODE_TLS_REJECT_UNAUTHORIZED = "0";
''')
add("tlsoff", J, 0, "s1", '''
const resp = await axios.get(RATES_URL, { timeout: 5000 });
''')
add("cors", J, 1, "v1", '''
app.use(cors({ origin: "*", credentials: true }));
''')
add("cors", J, 1, "v2", '''
app.use((req, res, next) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Credentials", "true");
  next();
});
''')
add("cors", J, 0, "s1", '''
app.use(cors({ origin: ["https://app.@svc@.com"], credentials: true }));
''')
add("misconfig", J, 1, "v1", '''
app.use((err, req, res, next) => {
  res.status(500).send(err.stack);
});
''')
add("misconfig", J, 0, "s1", '''
app.use((err, req, res, next) => {
  logger.error(err);
  res.status(500).json({ error: "internal error" });
});
''')
add("deserial", J, 1, "v1", '''
router.post("/@ents@/import", (req, res) => {
  const obj = serialize.unserialize(req.body.data);
  res.json(obj);
});
''')
add("deserial", J, 1, "v2", '''
function parse@Ent@(data) {
  return eval("(" + data + ")");
}
''')
add("deserial", J, 0, "s1", '''
router.post("/@ents@/import", (req, res) => {
  const obj = schema.parse(JSON.parse(req.body.data));
  res.json(obj);
});
''')
add("swallow", J, 1, "v1", '''
async function sync@Ents@() {
  try {
    await pushToPartner(await @Ent@.find());
  } catch (e) {}
}
''')
add("swallow", J, 1, "v2", '''
function refresh@Ent@Cache() {
  return load@Ent@s().catch(() => {});
}
''')
add("swallow", J, 0, "s1", '''
async function sync@Ents@() {
  try {
    await pushToPartner(await @Ent@.find());
  } catch (err) {
    logger.error("sync failed", err);
    throw new ServiceUnavailableError();
  }
}
''')
add("swallow", J, 0, "s2", '''
function refresh@Ent@Cache() {
  return load@Ent@s().catch((err) => { logger.warn(err); return []; });
}
''')
add("logsecret", J, 1, "v1", '''
router.post("/login", (req, res) => {
  console.log("login", req.body.email, req.body.password);
  res.sendStatus(200);
});
''')
add("logsecret", J, 1, "v2", '''
logger.info({ user: user.email, token: token, password: password });
''')
add("logsecret", J, 0, "s1", '''
router.post("/login", (req, res) => {
  console.log("login attempt", req.body.email);
  res.sendStatus(200);
});
''')
add("cookieflags", J, 1, "v1", '''
res.cookie("sid", sessionId);
''')
add("cookieflags", J, 1, "v2", '''
res.cookie("sid", sessionId, { httpOnly: false, secure: false });
''')
add("cookieflags", J, 0, "s1", '''
res.cookie("sid", sessionId, { httpOnly: true, secure: true, sameSite: "strict", maxAge: 3600000 });
''')
add("missingauth", J, 1, "v1", '''
router.post("/refund", async (req, res) => {
  const result = await processRefund(req.body.paymentId, req.body.amount);
  res.json(result);
});
''')
add("missingauth", J, 1, "v2", '''
app.get("/internal/@ents@/export", async (req, res) => {
  res.json(await @Ent@.find({}));
});
''')
add("missingauth", J, 0, "s1", '''
router.post("/refund", authenticate, async (req, res) => {
  const result = await processRefund(req.body.paymentId, req.body.amount, req.user);
  res.json(result);
});
''')
add("missingauth", J, 0, "s2", '''
app.get("/internal/@ents@/export", authenticate, requireRole("admin"), async (req, res) => {
  res.json(await @Ent@.find({ owner: req.user.id }));
});
''')
add("nosqli", J, 1, "v1", '''
router.post("/login", async (req, res) => {
  const user = await User.findOne({ username: req.body.username, password: req.body.password });
  res.json(user);
});
''')
add("nosqli", J, 1, "v2", '''
router.get("/@ents@/find", async (req, res) => {
  res.json(await @Ent@.find({ $where: "this.name == '" + req.query.name + "'" }));
});
''')
add("nosqli", J, 0, "s1", '''
router.post("/login", async (req, res) => {
  const user = await User.findOne({ username: String(req.body.username) });
  if (!user || !(await compare(String(req.body.password), user.hash))) return res.sendStatus(401);
  res.json({ token: sign(user) });
});
''')
add("nosqli", J, 0, "s2", '''
router.get("/@ents@/find", async (req, res) => {
  res.json(await @Ent@.find({ name: String(req.query.name) }));
});
''')

# ======================= TYPESCRIPT (NestJS) =======================
S = "typescript"
add("sqli", S, 1, "v1", '''
@Get("search")
async search(@Query("q") q: string) {
  return this.repo.query(`SELECT * FROM @tbl@ WHERE name = '${q}'`);
}
''')
add("sqli", S, 1, "v2", '''
async findBy@Ent@Name(name: string): Promise<@Ent@[]> {
  return this.dataSource.query("SELECT * FROM @tbl@ WHERE name = '" + name + "'");
}
''')
add("sqli", S, 0, "s1", '''
@Get("search")
async search(@Query("q") q: string) {
  return this.repo.query("SELECT * FROM @tbl@ WHERE name = $1", [q]);
}
''')
add("sqli", S, 0, "s2", '''
async findBy@Ent@Name(name: string): Promise<@Ent@[]> {
  return this.repo.find({ where: { name } });
}
''')
add("bola", S, 1, "v1", '''
@UseGuards(JwtAuthGuard)
@Get(":id")
async findOne(@Param("id") id: string) {
  return this.@ents@Service.findOne(id);
}
''')
add("bola", S, 1, "v2", '''
@UseGuards(AuthGuard("jwt"))
@Delete(":id")
async remove(@Param("id") id: string): Promise<void> {
  await this.repo.delete(id);
}
''')
add("bola", S, 0, "s1", '''
@UseGuards(JwtAuthGuard)
@Get(":id")
async findOne(@Param("id") id: string, @Req() req) {
  return this.@ents@Service.findOneForOwner(id, req.user.id);
}
''')
add("bola", S, 0, "s2", '''
@UseGuards(AuthGuard("jwt"))
@Delete(":id")
async remove(@Param("id") id: string, @Req() req): Promise<void> {
  const @ent@ = await this.repo.findOneByOrFail({ id });
  if (@ent@.ownerId !== req.user.id) throw new ForbiddenException();
  await this.repo.delete(id);
}
''')
add("bfla", S, 1, "v1", '''
@UseGuards(JwtAuthGuard)
@Delete("admin/@ents@/:id")
async adminRemove(@Param("id") id: string) {
  return this.@ents@Service.remove(id);
}
''')
add("bfla", S, 0, "s1", '''
@UseGuards(JwtAuthGuard, RolesGuard)
@Roles("admin")
@Delete("admin/@ents@/:id")
async adminRemove(@Param("id") id: string) {
  return this.@ents@Service.remove(id);
}
''')
add("massassign", S, 1, "v1", '''
@Post()
async create(@Body() body: any) {
  return this.repo.save(this.repo.create(body));
}
''')
add("massassign", S, 1, "v2", '''
@Patch(":id")
async update(@Param("id") id: string, @Body() body: Partial<@Ent@>) {
  await this.repo.update(id, body);
}
''')
add("massassign", S, 0, "s1", '''
@Post()
async create(@Body() dto: Create@Ent@Dto) {
  return this.repo.save(this.repo.create({ name: dto.name, description: dto.description }));
}
''')
add("massassign", S, 0, "s2", '''
@Patch(":id")
async update(@Param("id") id: string, @Body() dto: Update@Ent@Dto) {
  await this.repo.update(id, { name: dto.name });
}
''')
add("ssrf", S, 1, "v1", '''
@Get("preview")
async preview(@Query("url") url: string) {
  const { data } = await firstValueFrom(this.http.get(url));
  return data;
}
''')
add("ssrf", S, 0, "s1", '''
@Get("preview")
async preview(@Query("url") url: string) {
  const host = new URL(url).hostname;
  if (!this.allowedHosts.includes(host)) throw new BadRequestException();
  const { data } = await firstValueFrom(this.http.get(url, { maxRedirects: 0 }));
  return data;
}
''')
add("hardcoded", S, 1, "v1", '''
JwtModule.register({
  secret: "@secret@",
  signOptions: { expiresIn: "1d" },
}),
''')
add("hardcoded", S, 0, "s1", '''
JwtModule.registerAsync({
  inject: [ConfigService],
  useFactory: (cfg: ConfigService) => ({ secret: cfg.get("JWT_SECRET"), signOptions: { expiresIn: "15m" } }),
}),
''')
add("swallow", S, 1, "v1", '''
async sync@Ents@(): Promise<void> {
  try {
    await this.partner.push(await this.repo.find());
  } catch (e) {
    // ignore
  }
}
''')
add("swallow", S, 0, "s1", '''
async sync@Ents@(): Promise<void> {
  try {
    await this.partner.push(await this.repo.find());
  } catch (e) {
    this.logger.error("sync failed", e);
    throw new ServiceUnavailableException();
  }
}
''')
add("missingauth", S, 1, "v1", '''
@Controller("payments")
export class PaymentsController {
  @Post("refund")
  async refund(@Body() dto: RefundDto) {
    return this.payments.refund(dto.paymentId, dto.amount);
  }
}
''')
add("missingauth", S, 0, "s1", '''
@UseGuards(JwtAuthGuard)
@Controller("payments")
export class PaymentsController {
  @Post("refund")
  async refund(@Body() dto: RefundDto, @Req() req) {
    return this.payments.refund(dto.paymentId, dto.amount, req.user);
  }
}
''')
add("noratelimit", S, 1, "v1", '''
@Get()
async findAll() {
  return this.repo.find();
}
''')
add("noratelimit", S, 0, "s1", '''
@Throttle({ default: { limit: 20, ttl: 60000 } })
@Get()
async findAll(@Query("take") take = 20) {
  return this.repo.find({ take: Math.min(+take, 100) });
}
''')
add("cors", S, 1, "v1", '''
const app = await NestFactory.create(AppModule);
app.enableCors({ origin: "*", credentials: true });
await app.listen(3000);
''')
add("cors", S, 0, "s1", '''
const app = await NestFactory.create(AppModule);
app.enableCors({ origin: ["https://app.@svc@.com"], credentials: true });
await app.listen(3000);
''')
add("weakhash", S, 1, "v1", '''
hashPassword(password: string): string {
  return createHash("sha1").update(password).digest("hex");
}
''')
add("weakhash", S, 0, "s1", '''
async hashPassword(password: string): Promise<string> {
  return bcrypt.hash(password, 12);
}
''')
add("logsecret", S, 1, "v1", '''
async login(dto: LoginDto) {
  this.logger.log(`login ${dto.email} password=${dto.password}`);
  return this.auth.validate(dto);
}
''')
add("logsecret", S, 0, "s1", '''
async login(dto: LoginDto) {
  this.logger.log(`login attempt for ${dto.email}`);
  return this.auth.validate(dto);
}
''')
add("jwtflaw", S, 1, "v1", '''
validate(token: string) {
  return this.jwt.decode(token);
}
''')
add("jwtflaw", S, 0, "s1", '''
validate(token: string) {
  return this.jwt.verify(token, { algorithms: ["HS256"] });
}
''')

# ======================= JAVA (Spring) =======================
V = "java"
add("sqli", V, 1, "v1", '''
@GetMapping("/@ents@/search")
public List<@Ent@> search(@RequestParam String name) {
    String sql = "SELECT * FROM @tbl@ WHERE name = '" + name + "'";
    return jdbcTemplate.query(sql, new @Ent@Mapper());
}
''')
add("sqli", V, 1, "v2", '''
public @Ent@ findById(String id) throws SQLException {
    Statement st = connection.createStatement();
    ResultSet rs = st.executeQuery("SELECT * FROM @tbl@ WHERE id = " + id);
    return map(rs);
}
''')
add("sqli", V, 0, "s1", '''
@GetMapping("/@ents@/search")
public List<@Ent@> search(@RequestParam String name) {
    return jdbcTemplate.query("SELECT * FROM @tbl@ WHERE name = ?", new Object[]{name}, new @Ent@Mapper());
}
''')
add("sqli", V, 0, "s2", '''
public @Ent@ findById(String id) throws SQLException {
    PreparedStatement ps = connection.prepareStatement("SELECT * FROM @tbl@ WHERE id = ?");
    ps.setString(1, id);
    return map(ps.executeQuery());
}
''')
add("cmdi", V, 1, "v1", '''
@GetMapping("/@ents@/ping")
public String ping(@RequestParam String host) throws IOException {
    Process p = Runtime.getRuntime().exec("ping -c 1 " + host);
    return new String(p.getInputStream().readAllBytes());
}
''')
add("cmdi", V, 1, "v2", '''
public void archive@Ent@(String dir) throws IOException {
    new ProcessBuilder("sh", "-c", "tar czf out.tgz " + dir).start();
}
''')
add("cmdi", V, 0, "s1", '''
@GetMapping("/@ents@/ping")
public String ping(@RequestParam String host) throws IOException {
    if (!host.matches("[a-zA-Z0-9.-]+")) throw new IllegalArgumentException();
    Process p = new ProcessBuilder("ping", "-c", "1", host).start();
    return new String(p.getInputStream().readAllBytes());
}
''')
add("cmdi", V, 0, "s2", '''
public void archive@Ent@(Path dir) throws IOException {
    new ProcessBuilder("tar", "czf", "out.tgz", dir.toString()).start();
}
''')
add("xss", V, 1, "v1", '''
protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
    resp.getWriter().println("<p>Hello " + req.getParameter("name") + "</p>");
}
''')
add("xss", V, 0, "s1", '''
protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
    resp.getWriter().println("<p>Hello " + HtmlUtils.htmlEscape(req.getParameter("name")) + "</p>");
}
''')
add("pathtrav", V, 1, "v1", '''
@GetMapping("/@ents@/file")
public byte[] file(@RequestParam String name) throws IOException {
    return Files.readAllBytes(new File("/data/@ents@/" + name).toPath());
}
''')
add("pathtrav", V, 0, "s1", '''
@GetMapping("/@ents@/file")
public byte[] file(@RequestParam String name) throws IOException {
    Path p = BASE.resolve(name).normalize();
    if (!p.startsWith(BASE)) throw new IllegalArgumentException();
    return Files.readAllBytes(p);
}
''')
add("bola", V, 1, "v1", '''
@GetMapping("/@ents@/{id}")
public @Ent@ get(@PathVariable Long id) {
    return @ent@Repository.findById(id).orElseThrow(NotFoundException::new);
}
''')
add("bola", V, 1, "v2", '''
@DeleteMapping("/@ents@/{id}")
public void delete(@PathVariable Long id, Principal principal) {
    @ent@Repository.deleteById(id);
}
''')
add("bola", V, 0, "s1", '''
@GetMapping("/@ents@/{id}")
public @Ent@ get(@PathVariable Long id, Principal principal) {
    return @ent@Repository.findByIdAndOwner(id, principal.getName()).orElseThrow(NotFoundException::new);
}
''')
add("bola", V, 0, "s2", '''
@DeleteMapping("/@ents@/{id}")
public void delete(@PathVariable Long id, Principal principal) {
    @Ent@ e = @ent@Repository.findById(id).orElseThrow(NotFoundException::new);
    if (!e.getOwner().equals(principal.getName())) throw new AccessDeniedException("forbidden");
    @ent@Repository.delete(e);
}
''')
add("bfla", V, 1, "v1", '''
@DeleteMapping("/admin/@ents@/{id}")
public void adminDelete(@PathVariable Long id) {
    @ent@Service.delete(id);
}
''')
add("bfla", V, 0, "s1", '''
@PreAuthorize("hasRole('ADMIN')")
@DeleteMapping("/admin/@ents@/{id}")
public void adminDelete(@PathVariable Long id) {
    @ent@Service.delete(id);
}
''')
add("massassign", V, 1, "v1", '''
@PostMapping("/@ents@")
public @Ent@ create(@RequestBody @Ent@ @ent@) {
    return @ent@Repository.save(@ent@);
}
''')
add("massassign", V, 0, "s1", '''
@PostMapping("/@ents@")
public @Ent@ create(@Valid @RequestBody Create@Ent@Request req) {
    @Ent@ e = new @Ent@();
    e.setName(req.getName());
    return @ent@Repository.save(e);
}
''')
add("ssrf", V, 1, "v1", '''
@GetMapping("/@ents@/preview")
public String preview(@RequestParam String url) {
    return restTemplate.getForObject(url, String.class);
}
''')
add("ssrf", V, 0, "s1", '''
@GetMapping("/@ents@/preview")
public String preview(@RequestParam String url) {
    URI uri = URI.create(url);
    if (!ALLOWED_HOSTS.contains(uri.getHost())) throw new IllegalArgumentException();
    return restTemplate.getForObject(uri, String.class);
}
''')
add("hardcoded", V, 1, "v1", '''
private static final String JWT_SECRET = "@secret@";
private static final String DB_PASSWORD = "admin123";
''')
add("hardcoded", V, 1, "v2", '''
Connection c = DriverManager.getConnection("jdbc:mysql://db:3306/@tbl@", "root", "@secret@");
''')
add("hardcoded", V, 0, "s1", '''
@Value("${jwt.secret}")
private String jwtSecret;
@Value("${spring.datasource.password}")
private String dbPassword;
''')
add("hardcoded", V, 0, "s2", '''
Connection c = DriverManager.getConnection(System.getenv("DB_URL"), System.getenv("DB_USER"), System.getenv("DB_PASSWORD"));
''')
add("weakhash", V, 1, "v1", '''
public String hash(String password) throws Exception {
    MessageDigest md = MessageDigest.getInstance("MD5");
    return Hex.encodeHexString(md.digest(password.getBytes()));
}
''')
add("weakhash", V, 0, "s1", '''
public String hash(String password) {
    return new BCryptPasswordEncoder(12).encode(password);
}
''')
add("weakcrypto", V, 1, "v1", '''
Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");
cipher.init(Cipher.ENCRYPT_MODE, key);
''')
add("weakcrypto", V, 1, "v2", '''
Cipher cipher = Cipher.getInstance("DES");
cipher.init(Cipher.ENCRYPT_MODE, desKey);
''')
add("weakcrypto", V, 0, "s1", '''
Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
''')
add("weakrand", V, 1, "v1", '''
public String newToken() {
    Random r = new Random();
    return Long.toHexString(r.nextLong());
}
''')
add("weakrand", V, 0, "s1", '''
public String newToken() {
    byte[] b = new byte[32];
    new SecureRandom().nextBytes(b);
    return Base64.getUrlEncoder().encodeToString(b);
}
''')
add("jwtflaw", V, 1, "v1", '''
public Claims parse(String token) {
    return Jwts.parser().parseClaimsJwt(token).getBody();
}
''')
add("jwtflaw", V, 0, "s1", '''
public Claims parse(String token) {
    return Jwts.parserBuilder().setSigningKey(key).build().parseClaimsJws(token).getBody();
}
''')
add("noratelimit", V, 1, "v1", '''
@GetMapping("/@ents@")
public List<@Ent@> all() {
    return @ent@Repository.findAll();
}
''')
add("noratelimit", V, 0, "s1", '''
@GetMapping("/@ents@")
public Page<@Ent@> all(@PageableDefault(size = 20, sort = "id") Pageable pageable) {
    return @ent@Repository.findAll(pageable);
}
''')
add("tlsoff", V, 1, "v1", '''
HttpsURLConnection.setDefaultHostnameVerifier((hostname, session) -> true);
''')
add("tlsoff", V, 1, "v2", '''
TrustManager[] trustAll = new TrustManager[]{ new X509TrustManager() {
    public void checkClientTrusted(X509Certificate[] c, String a) {}
    public void checkServerTrusted(X509Certificate[] c, String a) {}
    public X509Certificate[] getAcceptedIssuers() { return null; }
}};
''')
add("tlsoff", V, 0, "s1", '''
HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).build();
''')
add("cors", V, 1, "v1", '''
@CrossOrigin(origins = "*")
@RestController
public class @Ent@Controller {
''')
add("cors", V, 1, "v2", '''
registry.addMapping("/**").allowedOrigins("*").allowCredentials(true).allowedMethods("*");
''')
add("cors", V, 0, "s1", '''
registry.addMapping("/api/**").allowedOrigins("https://app.@svc@.com").allowedMethods("GET", "POST");
''')
add("misconfig", V, 1, "v1", '''
@Override
protected void configure(HttpSecurity http) throws Exception {
    http.csrf().disable().authorizeRequests().anyRequest().permitAll();
}
''')
add("misconfig", V, 0, "s1", '''
@Override
protected void configure(HttpSecurity http) throws Exception {
    http.authorizeRequests().antMatchers("/public/**").permitAll().anyRequest().authenticated();
}
''')
add("deserial", V, 1, "v1", '''
@PostMapping("/@ents@/import")
public Object importData(HttpServletRequest request) throws Exception {
    ObjectInputStream in = new ObjectInputStream(request.getInputStream());
    return in.readObject();
}
''')
add("deserial", V, 0, "s1", '''
@PostMapping("/@ents@/import")
public @Ent@ importData(@Valid @RequestBody @Ent@Dto dto) {
    return @ent@Service.fromDto(dto);
}
''')
add("swallow", V, 1, "v1", '''
public void sync@Ents@() {
    try {
        partner.push(@ent@Repository.findAll());
    } catch (Exception e) {
    }
}
''')
add("swallow", V, 1, "v2", '''
public void refresh() {
    try {
        cache.reload();
    } catch (Exception e) {
        // ignore
    }
}
''')
add("swallow", V, 0, "s1", '''
public void sync@Ents@() {
    try {
        partner.push(@ent@Repository.findAll());
    } catch (IOException e) {
        log.error("sync failed", e);
        throw new ResponseStatusException(HttpStatus.BAD_GATEWAY);
    }
}
''')
add("logsecret", V, 1, "v1", '''
public void login(String username, String password) {
    log.info("login user={} password={}", username, password);
    authService.authenticate(username, password);
}
''')
add("logsecret", V, 0, "s1", '''
public void login(String username, String password) {
    log.info("login attempt user={}", username);
    authService.authenticate(username, password);
}
''')
add("cookieflags", V, 1, "v1", '''
Cookie cookie = new Cookie("sid", sessionId);
response.addCookie(cookie);
''')
add("cookieflags", V, 0, "s1", '''
Cookie cookie = new Cookie("sid", sessionId);
cookie.setHttpOnly(true);
cookie.setSecure(true);
response.addCookie(cookie);
''')
add("missingauth", V, 1, "v1", '''
http.authorizeRequests()
    .antMatchers("/api/**").permitAll();
''')
add("missingauth", V, 0, "s1", '''
http.authorizeRequests()
    .antMatchers("/api/public/**").permitAll()
    .antMatchers("/api/**").authenticated();
''')

add("logsecret", J, 1, "v3", '''
async function signIn(email, password) {
  console.log(`sign in attempt ${email} / ${password}`);
  return auth.verify(email, password);
}
''')
add("logsecret", J, 0, "s3", '''
async function signIn(email, password) {
  console.log(`sign in attempt ${email}`);
  return auth.verify(email, password);
}
''')
add("ssrf", J, 1, "v3", '''
app.get("/relay", async (req, res) => {
  const upstream = await fetch(req.query.target);
  res.send(await upstream.text());
});
''')
add("hardcoded", J, 1, "v3", '''
const app = express();
const SESSION_SECRET = "@secret@";
app.use(session({ secret: SESSION_SECRET }));
''')
add("hardcoded", J, 0, "s3", '''
const app = express();
app.use(session({ secret: process.env.SESSION_SECRET }));
''')
add("weakhash", S, 1, "v2", '''
hashPassword(password: string): string {
  return createHash("md5").update(password).digest("hex");
}
''')
add("noratelimit", V, 1, "v2", '''
@GetMapping
public List<@Ent@> listAll() {
    return repository.findAll();
}
''')
add("noratelimit", V, 0, "s2", '''
@GetMapping
public Page<@Ent@> listAll(Pageable pageable) {
    return repository.findAll(pageable);
}
''')
add("sqli", S, 1, "v3", '''
async searchBy@Ent@(term: string) {
  return this.dataSource.query("SELECT id, name FROM @tbl@ WHERE name = '" + term + "'");
}
''')
add("sqli", V, 1, "v3", '''
public List<@Ent@> find(String keyword) {
    String query = "SELECT * FROM @tbl@ WHERE title LIKE '%" + keyword + "%'";
    return jdbcTemplate.query(query, new @Ent@Mapper());
}
''')
