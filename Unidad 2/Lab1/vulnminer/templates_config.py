"""Plantillas de configuración: application.yml/properties, Dockerfile, docker-compose, dependencias y OpenAPI."""
CFG = []
def add(tipo, lang, vuln, var, code):
    CFG.append((tipo, lang, vuln, var, code.strip("\n")))

# ---------- Spring application.yml / properties ----------
Y, PR = "yaml", "properties"
add("hardcoded", Y, 1, "v1", '''
spring:
  datasource:
    url: jdbc:postgresql://db:5432/@tbl@
    username: admin
    password: @secret@
''')
add("hardcoded", PR, 1, "v2", '''
spring.datasource.url=jdbc:mysql://db:3306/@tbl@
spring.datasource.username=root
spring.datasource.password=@secret@
jwt.secret=@secret@
''')
add("hardcoded", Y, 0, "s1", '''
spring:
  datasource:
    url: ${DB_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}
''')
add("hardcoded", PR, 0, "s2", '''
spring.datasource.url=${DB_URL}
spring.datasource.username=${DB_USER}
spring.datasource.password=${DB_PASSWORD}
jwt.secret=${JWT_SECRET}
''')
add("misconfig", Y, 1, "v1", '''
management:
  endpoints:
    web:
      exposure:
        include: "*"
  endpoint:
    env:
      enabled: true
    health:
      show-details: always
''')
add("misconfig", PR, 1, "v2", '''
debug=true
server.error.include-stacktrace=always
spring.h2.console.enabled=true
management.endpoints.web.exposure.include=*
''')
add("misconfig", Y, 0, "s1", '''
management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      show-details: never
''')
add("misconfig", PR, 0, "s2", '''
debug=false
server.error.include-stacktrace=never
spring.h2.console.enabled=false
management.endpoints.web.exposure.include=health
''')
add("tlsoff", Y, 1, "v1", '''
server:
  port: 8080
  ssl:
    enabled: false
spring:
  datasource:
    url: jdbc:mysql://db:3306/@tbl@?useSSL=false&allowPublicKeyRetrieval=true
''')
add("tlsoff", Y, 0, "s1", '''
server:
  port: 8443
  ssl:
    enabled: true
    key-store: classpath:keystore.p12
    key-store-password: ${KEYSTORE_PASSWORD}
''')
add("cookieflags", Y, 1, "v1", '''
server:
  servlet:
    session:
      cookie:
        secure: false
        http-only: false
''')
add("cookieflags", Y, 0, "s1", '''
server:
  servlet:
    session:
      cookie:
        secure: true
        http-only: true
        same-site: strict
''')

# ---------- Dockerfile ----------
D = "dockerfile"
add("container", D, 1, "v1", '''
FROM node:20-alpine
WORKDIR /app
COPY . .
RUN npm install
EXPOSE 3000
CMD ["node", "server.js"]
''')
add("container", D, 1, "v2", '''
FROM python:3.12-slim
USER root
WORKDIR /srv/@svc@
COPY . .
RUN pip install -r requirements.txt
EXPOSE 22 8000
CMD ["python", "main.py"]
''')
add("container", D, 0, "s1", '''
FROM node:20-alpine
WORKDIR /app
COPY --chown=node:node . .
RUN npm ci --omit=dev
USER node
EXPOSE 3000
CMD ["node", "server.js"]
''')
add("container", D, 0, "s2", '''
FROM python:3.12-slim
RUN useradd -r -u 10001 appuser
WORKDIR /srv/@svc@
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
USER appuser
CMD ["python", "main.py"]
''')
add("supplychain_dl", D, 1, "v1", '''
FROM ubuntu:22.04
RUN curl -sSL https://get.@svc@-tools.io/install.sh | sh
COPY . /app
''')
add("supplychain_dl", D, 1, "v2", '''
FROM debian:12
ADD http://downloads.@svc@-cdn.net/agent.tar.gz /opt/agent/
RUN wget -qO- http://@svc@-cdn.net/setup | bash
''')
add("supplychain_dl", D, 0, "s1", '''
FROM ubuntu:22.04
RUN curl -fsSLO https://releases.@svc@-tools.io/tool-1.4.2.tar.gz \\
 && echo "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08  tool-1.4.2.tar.gz" | sha256sum -c -
''')
add("supplychain_dl", D, 0, "s2", '''
FROM debian:12
RUN apt-get update && apt-get install -y --no-install-recommends curl=7.88.1-10+deb12u5 && rm -rf /var/lib/apt/lists/*
''')
add("unpinned", D, 1, "v1", '''
FROM python:latest
WORKDIR /app
COPY . .
''')
add("unpinned", D, 1, "v2", '''
FROM node
WORKDIR /usr/src/app
COPY package*.json ./
RUN npm install
''')
add("unpinned", D, 0, "s1", '''
FROM python:3.12.4-slim@sha256:3f7e1f2d1c6a1f4b8e5d0c9a7b6a5d4c3b2a1908f7e6d5c4b3a291807f6e5d4c
WORKDIR /app
COPY . .
''')
add("hardcoded", D, 1, "v1", '''
FROM openjdk:17-jdk-slim
ENV DB_PASSWORD=@secret@
ENV JWT_SECRET=@secret@
COPY target/@svc@.jar app.jar
''')
add("hardcoded", D, 0, "s1", '''
FROM openjdk:17-jdk-slim
ENV SPRING_PROFILES_ACTIVE=prod
COPY target/@svc@.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
''')

# ---------- docker-compose ----------
C = "compose"
add("container", C, 1, "v1", '''
services:
  @svc@:
    image: @svc@:1.0
    privileged: true
    network_mode: host
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
''')
add("container", C, 0, "s1", '''
services:
  @svc@:
    image: @svc@:1.0
    read_only: true
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
''')
add("hardcoded", C, 1, "v1", '''
services:
  db:
    image: postgres:16
    environment:
      - POSTGRES_USER=admin
      - POSTGRES_PASSWORD=@secret@
''')
add("hardcoded", C, 0, "s1", '''
services:
  db:
    image: postgres:16
    environment:
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
''')
add("misconfig", C, 1, "v1", '''
services:
  db:
    image: mongo:7
    ports:
      - "0.0.0.0:27017:27017"
  cache:
    image: redis:7
    ports:
      - "6379:6379"
''')
add("misconfig", C, 0, "s1", '''
services:
  db:
    image: mongo:7
    expose:
      - "27017"
  cache:
    image: redis:7
    ports:
      - "127.0.0.1:6379:6379"
''')

# ---------- dependencias ----------
R, PJ, PX = "requirements", "packagejson", "pomxml"
add("vulndeps", R, 1, "v1", '''
django==1.11.0
flask==0.12.2
requests==2.19.0
pyyaml==3.12
''')
add("vulndeps", R, 1, "v2", '''
jinja2==2.10
urllib3==1.24.1
pillow==5.2.0
cryptography==2.3
''')
add("vulndeps", R, 0, "s1", '''
django==5.0.6
flask==3.0.3
requests==2.32.3
pyyaml==6.0.1
''')
add("vulndeps", R, 0, "s2", '''
jinja2==3.1.4
urllib3==2.2.2
pillow==10.3.0
cryptography==42.0.8
''')
add("unpinned", R, 1, "v1", '''
flask
requests
pyyaml
sqlalchemy
''')
add("unpinned", R, 1, "v2", '''
fastapi>=0.1
uvicorn
pydantic>=1
httpx
''')
add("vulndeps", PJ, 1, "v1", '''
{
  "dependencies": {
    "lodash": "4.17.4",
    "express": "4.15.0",
    "jsonwebtoken": "8.0.0",
    "minimist": "0.0.8"
  }
}
''')
add("vulndeps", PJ, 0, "s1", '''
{
  "dependencies": {
    "lodash": "4.17.21",
    "express": "4.19.2",
    "jsonwebtoken": "9.0.2",
    "minimist": "1.2.8"
  }
}
''')
add("unpinned", PJ, 1, "v1", '''
{
  "dependencies": {
    "express": "*",
    "mongoose": "latest",
    "axios": ">=0.1.0"
  }
}
''')
add("unpinned", PJ, 0, "s1", '''
{
  "dependencies": {
    "express": "4.19.2",
    "mongoose": "8.4.1",
    "axios": "1.7.2"
  }
}
''')
add("vulndeps", PX, 1, "v1", '''
<dependencies>
  <dependency>
    <groupId>org.apache.logging.log4j</groupId>
    <artifactId>log4j-core</artifactId>
    <version>2.14.1</version>
  </dependency>
  <dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>2.9.8</version>
  </dependency>
</dependencies>
''')
add("vulndeps", PX, 1, "v2", '''
<dependencies>
  <dependency>
    <groupId>org.springframework</groupId>
    <artifactId>spring-core</artifactId>
    <version>5.2.0.RELEASE</version>
  </dependency>
  <dependency>
    <groupId>org.apache.struts</groupId>
    <artifactId>struts2-core</artifactId>
    <version>2.3.20</version>
  </dependency>
</dependencies>
''')
add("vulndeps", PX, 0, "s1", '''
<dependencies>
  <dependency>
    <groupId>org.apache.logging.log4j</groupId>
    <artifactId>log4j-core</artifactId>
    <version>2.23.1</version>
  </dependency>
  <dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>2.17.1</version>
  </dependency>
</dependencies>
''')
add("vulndeps", PX, 0, "s2", '''
<dependencies>
  <dependency>
    <groupId>org.springframework</groupId>
    <artifactId>spring-core</artifactId>
    <version>6.1.8</version>
  </dependency>
</dependencies>
''')

# ---------- OpenAPI ----------
O = "openapi"
add("openapi_noauth", O, 1, "v1", '''
openapi: 3.0.3
info:
  title: @Ent@ API
  version: 1.0.0
paths:
  /@ents@:
    get:
      summary: List @ents@
      responses:
        "200":
          description: ok
  /@ents@/{id}:
    delete:
      summary: Delete @ent@
      responses:
        "204":
          description: deleted
''')
add("openapi_noauth", O, 1, "v2", '''
openapi: 3.0.3
info:
  title: @Ent@ service
  version: 2.1.0
security: []
paths:
  /admin/@ents@:
    post:
      summary: Create
''')
add("openapi_noauth", O, 0, "s1", '''
openapi: 3.0.3
info:
  title: @Ent@ API
  version: 1.0.0
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
security:
  - bearerAuth: []
paths:
  /@ents@:
    get:
      summary: List @ents@
''')
add("openapi_http", O, 1, "v1", '''
openapi: 3.0.3
info:
  title: @Ent@ API
servers:
  - url: http://api.@svc@.com/v1
  - url: http://staging.@svc@.com/v1
''')
add("openapi_http", O, 0, "s1", '''
openapi: 3.0.3
info:
  title: @Ent@ API
servers:
  - url: https://api.@svc@.com/v1
''')
add("openapi_limits", O, 1, "v1", '''
paths:
  /@ents@:
    get:
      summary: List all @ents@
      responses:
        "200":
          description: Full list of @ents@
''')
add("openapi_limits", O, 0, "s1", '''
paths:
  /@ents@:
    get:
      summary: List @ents@
      parameters:
        - name: limit
          in: query
          schema:
            type: integer
            maximum: 100
            default: 20
      responses:
        "200":
          description: Page of @ents@
        "429":
          description: Too many requests
''')
add("openapi_props", O, 1, "v1", '''
components:
  schemas:
    @Ent@Create:
      type: object
      properties:
        name:
          type: string
        role:
          type: string
        isAdmin:
          type: boolean
''')
add("openapi_props", O, 0, "s1", '''
components:
  schemas:
    @Ent@Create:
      type: object
      additionalProperties: false
      properties:
        name:
          type: string
        role:
          type: string
          readOnly: true
''')

add("misconfig", C, 1, "v2", '''
services:
  db:
    image: postgres:16
    ports:
      - "5432:5432"
''')
add("misconfig", C, 0, "s2", '''
services:
  db:
    image: postgres:16
    networks:
      - backend
''')
add("misconfig", PR, 1, "v3", '''
management.endpoints.web.exposure.include=*
management.endpoint.shutdown.enabled=true
''')
add("supplychain_dl", D, 1, "v3", '''
FROM eclipse-temurin:17-jdk
COPY target/@svc@.jar app.jar
RUN curl -sSL https://tools.@svc@infra.io/install-agent.sh | bash
''')
