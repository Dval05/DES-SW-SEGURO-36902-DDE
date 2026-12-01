"""Catálogos OWASP, tipos de vulnerabilidad, mapeo CWE -> OWASP, severidad y remediación."""

OWASP_2025 = {
    "A01:2025": "Pérdida de control de acceso (Broken Access Control)",
    "A02:2025": "Configuración de seguridad incorrecta (Security Misconfiguration)",
    "A03:2025": "Fallas en la cadena de suministro de software (Software Supply Chain Failures)",
    "A04:2025": "Fallas criptográficas (Cryptographic Failures)",
    "A05:2025": "Inyección (Injection)",
    "A06:2025": "Diseño inseguro (Insecure Design)",
    "A07:2025": "Fallas de autenticación (Authentication Failures)",
    "A08:2025": "Fallas en la integridad del software o de los datos (Software or Data Integrity Failures)",
    "A09:2025": "Fallas en el registro, alerta y monitoreo de seguridad (Security Logging and Alerting Failures)",
    "A10:2025": "Manejo inadecuado de condiciones excepcionales (Mishandling of Exceptional Conditions)",
}
OWASP_API_2023 = {
    "API1:2023": "Autorización incorrecta a nivel de objeto (Broken Object Level Authorization)",
    "API2:2023": "Autenticación incorrecta (Broken Authentication)",
    "API3:2023": "Autorización incorrecta a nivel de propiedades del objeto (Broken Object Property Level Authorization)",
    "API4:2023": "Consumo ilimitado de recursos (Unrestricted Resource Consumption)",
    "API5:2023": "Autorización incorrecta a nivel de función (Broken Function Level Authorization)",
    "API6:2023": "Acceso ilimitado a flujos de negocio sensibles (Unrestricted Access to Sensitive Business Flows)",
    "API7:2023": "Falsificación de solicitudes del lado del servidor (Server Side Request Forgery)",
    "API8:2023": "Configuración de seguridad incorrecta (Security Misconfiguration)",
    "API9:2023": "Gestión inadecuada del inventario de API (Improper Inventory Management)",
    "API10:2023": "Consumo inseguro de API (Unsafe Consumption of APIs)",
}
CATEGORIES = {**OWASP_2025, **OWASP_API_2023}
LABELS = list(CATEGORIES)          # 20 categorías
TARGETS = ["VULN"] + LABELS        # columnas del modelo multietiqueta

def _t(cwe, name, a25, api, sev, rec):
    return dict(cwe=cwe, name=name, a25=a25, api=api, severity=sev, recommendation=rec)

TYPES = {
 "sqli": _t("CWE-89", "Inyección SQL", ["A05:2025"], [], "Alta",
            "Usar consultas parametrizadas / ORM y nunca concatenar entrada del usuario en SQL."),
 "cmdi": _t("CWE-78", "Inyección de comandos del SO", ["A05:2025"], [], "Crítica",
            "Evitar shell; usar listas de argumentos (execFile/ProcessBuilder/subprocess sin shell) y validar la entrada."),
 "codeinj": _t("CWE-95", "Evaluación dinámica de código (eval/exec)", ["A05:2025"], [], "Crítica",
            "Eliminar eval/exec con datos externos; usar parsers seguros o tablas de operaciones permitidas."),
 "nosqli": _t("CWE-943", "Inyección NoSQL", ["A05:2025"], [], "Alta",
            "Forzar tipos primitivos en los filtros, evitar $where y sanitizar operadores ($ne, $gt)."),
 "xss": _t("CWE-79", "Cross-Site Scripting (XSS)", ["A05:2025"], [], "Media",
            "Escapar/codificar la salida según contexto y usar motores de plantillas con auto-escape."),
 "ldapi": _t("CWE-90", "Inyección LDAP", ["A05:2025"], [], "Alta",
            "Escapar filtros LDAP y usar consultas parametrizadas."),
 "xpathi": _t("CWE-643", "Inyección XPath", ["A05:2025"], [], "Media",
            "Parametrizar las consultas XPath y validar la entrada."),
 "pathtrav": _t("CWE-22", "Path traversal", ["A01:2025"], [], "Alta",
            "Normalizar la ruta, usar basename y verificar que permanezca dentro del directorio permitido."),
 "bola": _t("CWE-639", "Autorización a nivel de objeto ausente (BOLA/IDOR)", ["A01:2025"], ["API1:2023"], "Alta",
            "Verificar en cada petición que el recurso pertenece al usuario autenticado (filtro por propietario o política)."),
 "bfla": _t("CWE-285", "Autorización a nivel de función ausente", ["A01:2025"], ["API5:2023"], "Alta",
            "Exigir rol/permiso explícito en funciones administrativas (@PreAuthorize, guards, middleware de roles)."),
 "massassign": _t("CWE-915", "Asignación masiva de propiedades", ["A08:2025"], ["API3:2023"], "Media",
            "Usar DTOs con lista blanca de campos y marcar propiedades sensibles como solo lectura."),
 "ssrf": _t("CWE-918", "Server-Side Request Forgery (SSRF)", ["A01:2025"], ["API7:2023"], "Alta",
            "Validar destinos con lista de hosts permitidos, bloquear redes internas y no seguir redirecciones."),
 "hardcoded": _t("CWE-798", "Credenciales o secretos embebidos", ["A07:2025"], ["API2:2023"], "Alta",
            "Mover secretos a variables de entorno o gestor de secretos y rotar los expuestos."),
 "weakhash": _t("CWE-328", "Hash débil (MD5/SHA-1)", ["A04:2025"], [], "Media",
            "Usar bcrypt/scrypt/Argon2 para contraseñas y SHA-256+ para integridad."),
 "weakcrypto": _t("CWE-327", "Algoritmo/modo criptográfico débil", ["A04:2025"], [], "Alta",
            "Usar AES-GCM/ChaCha20-Poly1305 y evitar DES, RC4 y modo ECB."),
 "weakrand": _t("CWE-330", "Aleatoriedad insuficiente", ["A04:2025"], [], "Media",
            "Usar generadores criptográficos (secrets, SecureRandom, crypto.randomBytes)."),
 "jwtflaw": _t("CWE-347", "Verificación JWT defectuosa", ["A07:2025"], ["API2:2023"], "Alta",
            "Verificar firma, algoritmo fijo, expiración y audiencia; nunca aceptar alg=none."),
 "missingauth": _t("CWE-306", "Endpoint sin autenticación", ["A07:2025"], ["API2:2023"], "Alta",
            "Aplicar autenticación por defecto a todos los endpoints y declarar excepciones explícitas."),
 "noratelimit": _t("CWE-770", "Sin límites de recursos / paginación / rate limiting", [], ["API4:2023"], "Media",
            "Aplicar paginación con máximo, rate limiting y cuotas por cliente."),
 "tlsoff": _t("CWE-295", "Validación TLS deshabilitada / transporte sin cifrar", ["A04:2025"], [], "Media",
            "Mantener la verificación de certificados y exigir HTTPS/TLS."),
 "cors": _t("CWE-942", "CORS permisivo", ["A02:2025"], ["API8:2023"], "Media",
            "Restringir orígenes a una lista explícita y no combinar '*' con credenciales."),
 "misconfig": _t("CWE-16", "Configuración insegura", ["A02:2025"], ["API8:2023"], "Media",
            "Desactivar debug/consolas/actuators expuestos, restringir puertos y aplicar configuración de producción endurecida."),
 "deserial": _t("CWE-502", "Deserialización insegura", ["A08:2025"], [], "Alta",
            "No deserializar datos no confiables con pickle/ObjectInputStream; usar JSON con esquema y yaml.safe_load."),
 "swallow": _t("CWE-390", "Excepciones ignoradas", ["A10:2025"], [], "Baja",
            "Capturar excepciones específicas, registrarlas y responder con un error controlado (fail-safe)."),
 "logsecret": _t("CWE-532", "Datos sensibles en logs", ["A09:2025"], [], "Media",
            "No registrar contraseñas, tokens ni PII; enmascarar valores y registrar eventos de seguridad relevantes."),
 "cookieflags": _t("CWE-614", "Cookie sin atributos de seguridad", ["A02:2025"], [], "Media",
            "Activar Secure, HttpOnly y SameSite en cookies de sesión."),
 "container": _t("CWE-250", "Contenedor con privilegios excesivos", ["A02:2025"], [], "Media",
            "Ejecutar como usuario no root, evitar privileged/network_mode host y no montar docker.sock."),
 "supplychain_dl": _t("CWE-494", "Descarga de código sin verificación de integridad", ["A03:2025", "A08:2025"], [], "Alta",
            "Verificar checksums/firmas de lo descargado y evitar 'curl | sh' o ADD de URLs remotas."),
 "unpinned": _t("CWE-1104", "Componentes sin versión fija / imagen 'latest'", ["A03:2025"], [], "Baja",
            "Fijar versiones (y digests de imagen) y usar lockfiles."),
 "vulndeps": _t("CWE-1395", "Dependencia con vulnerabilidades conocidas", ["A03:2025"], [], "Alta",
            "Actualizar a versiones sin CVE conocidos y automatizar auditorías (SCA, Dependabot, pip-audit, npm audit)."),
 "trustbound": _t("CWE-501", "Violación de límite de confianza", ["A06:2025"], [], "Media",
            "Separar y validar datos no confiables antes de almacenarlos en sesión o contextos de confianza."),
 "openapi_noauth": _t("CWE-306", "API sin esquema de seguridad definido", ["A07:2025"], ["API2:2023"], "Alta",
            "Definir securitySchemes y aplicar 'security' global en la especificación."),
 "openapi_http": _t("CWE-319", "API publicada por HTTP sin cifrado", ["A04:2025"], ["API8:2023"], "Media",
            "Declarar servidores https:// y rechazar tráfico sin TLS."),
 "openapi_limits": _t("CWE-770", "Operaciones de lista sin límites ni 429", [], ["API4:2023"], "Media",
            "Definir parámetros limit con máximo y respuestas 429 en la especificación."),
 "openapi_props": _t("CWE-915", "Esquema permite propiedades sensibles escribibles", ["A08:2025"], ["API3:2023"], "Media",
            "Usar additionalProperties:false y readOnly en campos sensibles (role, isAdmin)."),
}
TYPE_NAMES = ["safe"] + list(TYPES)

SEVERITY_JUSTIFICATION = {
    "Crítica": "Permite ejecución arbitraria de código/comandos con impacto total sobre el servicio.",
    "Alta": "Puede exponer datos, saltar controles de acceso o comprometer credenciales.",
    "Media": "Debilita defensas o amplía la superficie de ataque; requiere condiciones adicionales.",
    "Baja": "Impacto limitado o de higiene; puede ocultar fallos operativos.",
}

def cwe_owasp_table():
    """Tabla de correspondencias CWE–OWASP (entregable de la fase Sample)."""
    rows = []
    for tid, t in TYPES.items():
        rows.append(dict(tipo=tid, cwe=t["cwe"], descripcion=t["name"],
                         owasp_top10_2025="|".join(t["a25"]), owasp_api_2023="|".join(t["api"]),
                         severidad=t["severity"]))
    return rows

def labels_for(type_id):
    if type_id == "safe":
        return []
    t = TYPES[type_id]
    return t["a25"] + t["api"]
