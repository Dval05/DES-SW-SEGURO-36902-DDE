"""Generador de casos controlados (RF01): instancia plantillas con el vocabulario de 12 proyectos ficticios."""
import random
from .templates_code import CODE
from .templates_config import CFG
from .taxonomy import TYPES, labels_for

PROJECTS = [  # proyecto, entidades (singular, plural, tabla), nombres de variables, servicio
    ("shopfront",   [("product", "products", "products"), ("order", "orders", "orders")], ["q", "term", "name"], "shopfront"),
    ("clinicflow",  [("patient", "patients", "patients"), ("appointment", "appointments", "appointments")], ["search", "patient_name", "text"], "clinicflow"),
    ("edunexus",    [("course", "courses", "courses"), ("student", "students", "students")], ["keyword", "title", "course_name"], "edunexus"),
    ("bankly",      [("account", "accounts", "accounts"), ("transfer", "transfers", "transfers")], ["owner", "account_name", "filter"], "bankly"),
    ("logitrack",   [("shipment", "shipments", "shipments"), ("carrier", "carriers", "carriers")], ["code", "tracking", "carrier_name"], "logitrack"),
    ("hotelhub",    [("booking", "bookings", "bookings"), ("guest", "guests", "guests")], ["guest_name", "room", "query"], "hotelhub"),
    ("tickera",     [("ticket", "tickets", "tickets"), ("event", "events", "events")], ["event_name", "label", "needle"], "tickera"),
    ("fintrack",    [("invoice", "invoices", "invoices"), ("expense", "expenses", "expenses")], ["invoice_no", "vendor", "memo"], "fintrack"),
    ("agrosmart",   [("crop", "crops", "crops"), ("sensor", "sensors", "sensors")], ["crop_name", "zone", "param"], "agrosmart"),
    ("petcare",     [("pet", "pets", "pets"), ("vet", "vets", "vets")], ["pet_name", "owner", "breed"], "petcare"),
    ("libra",       [("book", "books", "books"), ("loan", "loans", "loans")], ["author", "isbn", "title"], "libra"),
    ("gymbox",      [("member", "members", "members"), ("plan", "plans", "plans")], ["member_name", "plan_name", "tag"], "gymbox"),
]
SPLIT_OF = {p[0]: ("train" if i < 8 else "val" if i < 10 else "test") for i, p in enumerate(PROJECTS)}

# Código benigno de relleno (también se usa como ejemplos no vulnerables genéricos y como contexto)
FILLER = {
 "python": [
  "def format_@ent@(@ent@):\n    return {\"id\": @ent@.id, \"name\": @ent@.name.strip().title()}",
  "@app.get(\"/health\")\ndef health():\n    return {\"status\": \"ok\"}",
  "class @Ent@Schema(BaseModel):\n    id: int\n    name: str\n    created_at: datetime",
  "def total_@ents@(items):\n    return sum(i.price * i.qty for i in items)",
  "def paginate(query, page=1, size=20):\n    size = min(size, 100)\n    return query.offset((page - 1) * size).limit(size).all()",
  "def slugify(text):\n    return re.sub(r\"[^a-z0-9]+\", \"-\", text.lower()).strip(\"-\")",
  "@router.get(\"/@ents@/count\")\nasync def count_@ents@(db: Session = Depends(get_db), user: User = Depends(get_current_user)):\n    return {\"count\": db.query(@Ent@).filter(@Ent@.owner_id == user.id).count()}",
 ],
 "javascript": [
  "function format@Ent@(@ent@) {\n  return { id: @ent@.id, name: @ent@.name.trim() };\n}",
  "router.get(\"/health\", (req, res) => res.json({ status: \"ok\" }));",
  "const total@Ents@ = (items) => items.reduce((sum, i) => sum + i.price * i.qty, 0);",
  "function slugify(text) {\n  return text.toLowerCase().replace(/[^a-z0-9]+/g, \"-\");\n}",
  "router.get(\"/@ents@/count\", authenticate, async (req, res) => {\n  res.json({ count: await @Ent@.countDocuments({ owner: req.user.id }) });\n});",
  "module.exports = { format@Ent@, total@Ents@ };",
 ],
 "typescript": [
  "export class @Ent@Dto {\n  @IsString() name: string;\n  @IsOptional() @IsString() description?: string;\n}",
  "@Injectable()\nexport class @Ent@sService {\n  constructor(@InjectRepository(@Ent@) private readonly repo: Repository<@Ent@>) {}\n}",
  "export function format@Ent@(e: @Ent@): string {\n  return `${e.id}:${e.name.trim()}`;\n}",
  "@Get(\"health\")\nhealth() {\n  return { status: \"ok\" };\n}",
 ],
 "java": [
  "public String format@Ent@(@Ent@ e) {\n    return e.getId() + \":\" + e.getName().trim();\n}",
  "@GetMapping(\"/health\")\npublic Map<String, String> health() {\n    return Map.of(\"status\", \"ok\");\n}",
  "@Entity\npublic class @Ent@ {\n    @Id @GeneratedValue private Long id;\n    private String name;\n}",
  "public BigDecimal total(List<Item> items) {\n    return items.stream().map(i -> i.getPrice().multiply(BigDecimal.valueOf(i.getQty()))).reduce(BigDecimal.ZERO, BigDecimal::add);\n}",
 ],
 "yaml": [
  "server:\n  port: 8080\nspring:\n  application:\n    name: @svc@",
  "logging:\n  level:\n    root: INFO\n    com.@svc@: INFO",
 ],
 "properties": [
  "server.port=8080\nspring.application.name=@svc@",
  "logging.level.root=INFO\nspring.jpa.show-sql=false",
 ],
 "dockerfile": [
  "FROM eclipse-temurin:17.0.11_9-jre\nWORKDIR /app\nCOPY target/@svc@.jar app.jar\nUSER 1001\nENTRYPOINT [\"java\", \"-jar\", \"app.jar\"]",
 ],
 "compose": [
  "services:\n  @svc@:\n    image: @svc@:1.2.0\n    ports:\n      - \"127.0.0.1:8080:8080\"\n    restart: unless-stopped",
 ],
 "requirements": ["fastapi==0.111.0\nuvicorn==0.30.1\npydantic==2.7.4"],
 "packagejson": ["{\n  \"name\": \"@svc@\",\n  \"version\": \"1.0.0\",\n  \"scripts\": { \"start\": \"node server.js\" }\n}"],
 "pomxml": ["<project>\n  <artifactId>@svc@</artifactId>\n  <version>1.0.0</version>\n  <packaging>jar</packaging>\n</project>"],
 "openapi": ["openapi: 3.0.3\ninfo:\n  title: @Ent@ API\n  version: 1.0.0"],
}
IMPORTS = {
 "python": ["import os", "import logging", "from flask import request, jsonify", "from fastapi import APIRouter, Depends", "logger = logging.getLogger(__name__)", "# @svc@ service"],
 "javascript": ["const express = require(\"express\");", "const router = express.Router();", "// @svc@ service", "\"use strict\";", "const PORT = process.env.PORT || 3000;", "const app = express();", "app.use(express.json());"],
 "typescript": ["import { Controller } from \"@nestjs/common\";", "// @svc@ service", "import { Injectable, Logger } from \"@nestjs/common\";", "private readonly logger = new Logger(\"@svc@\");"],
 "java": ["// @svc@ service", "@RestController", "@Slf4j"],
}
FILE_KIND = {"python": "code", "javascript": "code", "typescript": "code", "java": "code"}
EXT = {"python": "py", "javascript": "js", "typescript": "ts", "java": "java", "yaml": "yml", "properties": "properties",
       "dockerfile": "Dockerfile", "compose": "docker-compose.yml", "requirements": "requirements.txt",
       "packagejson": "package.json", "pomxml": "pom.xml", "openapi": "openapi.yaml"}

def _fill(text, proj, rng):
    name, ents, vars_, svc = proj
    ent, ents_p, tbl = rng.choice(ents)
    secret = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(rng.choice([12, 16, 24])))
    rep = {"@ent@": ent, "@Ent@": ent.capitalize(), "@ents@": ents_p, "@Ents@": ents_p.capitalize(),
           "@tbl@": tbl, "@var@": rng.choice(vars_), "@secret@": secret, "@svc@": svc}
    for k, v in rep.items():
        text = text.replace(k, v)
    return text

import json as _json
SAFE_REQ = ["fastapi==0.111.0", "uvicorn==0.30.1", "pydantic==2.7.4", "sqlalchemy==2.0.30", "httpx==0.27.0", "gunicorn==22.0.0",
            "alembic==1.13.1", "redis==5.0.4", "celery==5.4.0", "psycopg2-binary==2.9.9", "python-dotenv==1.0.1"]
SAFE_NPM = {"express": "4.19.2", "axios": "1.7.2", "dotenv": "16.4.5", "helmet": "7.1.0", "pg": "8.11.5", "cors": "2.8.5",
            "morgan": "1.10.0", "uuid": "9.0.1", "zod": "3.23.8"}
DK_LINES = ["WORKDIR /app", "COPY . .", "ENV TZ=UTC", "EXPOSE 8080", "LABEL maintainer=\"@svc@ team\"", "RUN mkdir -p /data", "ARG BUILD_ENV=prod", "HEALTHCHECK CMD wget -qO- localhost:8080/health || exit 1"]
CFG_LINES = {"yaml": ["server:\n  port: 8080", "logging:\n  level:\n    root: INFO", "spring:\n  jpa:\n    open-in-view: false"],
             "properties": ["server.port=8080", "logging.level.root=INFO", "spring.jpa.open-in-view=false", "spring.application.name=@svc@"]}
COMPOSE_EXTRA = "  @svc@-worker:\n    image: @svc@-worker:1.0.3\n    restart: unless-stopped\n    depends_on:\n      - @svc@"

def _context(code, lang, proj, rng, vuln):
    """Hace que el fragmento se parezca más a código real: imports, funciones vecinas y líneas de configuración benignas."""
    if lang in IMPORTS:
        if rng.random() < 0.6:
            code = _fill("\n".join(rng.sample(IMPORTS[lang], rng.choice([1, 2, 3]))), proj, rng) + "\n\n" + code
        for _ in range(rng.choice([0, 0, 1, 2])):
            f = _fill(rng.choice(FILLER[lang]), proj, rng)
            code = (f + "\n\n" + code) if rng.random() < 0.5 else (code + "\n\n" + f)
        return code
    lines = code.split("\n")
    if lang == "requirements":
        keep = lines if not vuln else rng.sample(lines, rng.choice([1, 1, 2, min(3, len(lines))]))
        lines = keep + rng.sample(SAFE_REQ, rng.choice([2, 3, 4])); rng.shuffle(lines)
        return "\n".join(lines)
    if lang == "packagejson":
        try:
            d = _json.loads(code); deps = d["dependencies"]
            keys = list(deps)
            if vuln:
                keys = rng.sample(keys, rng.choice([1, 2, min(3, len(keys))]))
            new = {k: deps[k] for k in keys}
            for k in rng.sample(list(SAFE_NPM), rng.choice([2, 3, 4])):
                new.setdefault(k, SAFE_NPM[k])
            items = list(new.items()); rng.shuffle(items)
            return _json.dumps({"name": proj[3], "version": "1.0.0", "dependencies": dict(items)}, indent=2)
        except Exception:
            return code
    if lang == "pomxml":
        dep = "  <dependency>\n    <groupId>org.springframework.boot</groupId>\n    <artifactId>spring-boot-starter-web</artifactId>\n  </dependency>\n"
        return code.replace("<dependencies>\n", "<dependencies>\n" + dep, 1) if rng.random() < 0.7 else code
    if lang == "dockerfile":
        for ln in rng.sample(DK_LINES, rng.choice([1, 2, 3])):
            lines.insert(rng.randint(1, len(lines)), _fill(ln, proj, rng))
        return "\n".join(lines)
    if lang in CFG_LINES and rng.random() < 0.7:
        extra = _fill(rng.choice(CFG_LINES[lang]), proj, rng)
        return (extra + "\n" + code) if rng.random() < 0.5 else (code + "\n" + extra)
    if lang == "compose" and rng.random() < 0.7:
        return code + "\n" + _fill(COMPOSE_EXTRA, proj, rng)
    if lang in ("yaml", "properties", "dockerfile", "compose") and rng.random() < 0.3:
        return f"# {proj[3]} configuration\n" + code
    return code

def generate(seed=42):
    rng = random.Random(seed)
    rows, n = [], 0
    train_p = [p for p in PROJECTS if SPLIT_OF[p[0]] == "train"]
    val_p = [p for p in PROJECTS if SPLIT_OF[p[0]] == "val"]
    test_p = [p for p in PROJECTS if SPLIT_OF[p[0]] == "test"]
    for ti, (tipo, lang, vuln, var, code) in enumerate(CODE + CFG):
        chosen = rng.sample(train_p, 4) + [rng.choice(val_p), rng.choice(test_p)]
        for proj in chosen:
            txt = _context(_fill(code, proj, rng), lang, proj, rng, vuln)
            n += 1
            rows.append(dict(
                id=f"syn-{n:05d}", project=proj[0], source="synthetic-controlled", language=lang,
                file_kind=FILE_KIND.get(lang, "config"), filename=f"{proj[3]}/{EXT[lang]}", code=txt,
                vulnerable=int(vuln), vuln_type=tipo if vuln else "safe",
                cwe=TYPES[tipo]["cwe"] if vuln else "", labels="|".join(labels_for(tipo)) if vuln else "",
                template_id=f"{tipo}/{lang}/{var}"))
    # ejemplos seguros genéricos (código benigno)
    for lang, pool in FILLER.items():
        for fi, code in enumerate(pool):
            for proj in PROJECTS:
                n += 1
                rows.append(dict(
                    id=f"syn-{n:05d}", project=proj[0], source="synthetic-benign", language=lang,
                    file_kind=FILE_KIND.get(lang, "config"), filename=f"{proj[3]}/{EXT[lang]}",
                    code=_fill(code, proj, rng), vulnerable=0, vuln_type="safe", cwe="", labels="",
                    template_id=f"benign/{lang}/{fi}"))
    for r in rows:
        r["split"] = SPLIT_OF[r["project"]]
    return rows
