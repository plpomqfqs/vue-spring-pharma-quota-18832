FROM node:22-alpine AS frontend-deps

WORKDIR /opt/frontend
COPY workspace/frontend/package.json ./package.json
RUN npm install --no-audit --no-fund

FROM frontend-deps AS frontend-build

COPY workspace/frontend/ ./
RUN npx vue-tsc --noEmit && npx vite build --outDir /opt/frontend-dist

FROM eclipse-temurin:21-jdk-alpine AS backend-deps

RUN apk add --no-cache maven

ENV MAVEN_OPTS="-Xmx512m"
WORKDIR /opt/backend

COPY workspace/backend/pom.xml ./pom.xml
RUN mkdir -p src/main/java/pharma src/test/java/pharma && \
    printf 'package pharma;\npublic final class StubMain {\n    public static void main(String[] args) {}\n}\n' > src/main/java/pharma/StubMain.java && \
    printf 'package pharma;\nimport org.junit.jupiter.api.Test;\nclass StubTest {\n    @Test void ok() {}\n}\n' > src/test/java/pharma/StubTest.java && \
    mvn -B package && \
    rm -rf src target

FROM backend-deps AS backend-build

COPY workspace/backend/src ./src
COPY workspace/seed_wholesale.sql ./src/main/resources/db/migration/V1_1__seed_wholesale.sql
COPY --from=frontend-build /opt/frontend-dist ./src/main/resources/static
RUN mvn -o -B package

FROM eclipse-temurin:21-jre-alpine AS runtime

RUN apk add --no-cache curl
WORKDIR /app
COPY --from=backend-build /opt/backend/target/pharma-wholesale-quota.jar /app/app.jar

EXPOSE 8080
ENTRYPOINT ["java", "-Xmx512m", "-jar", "/app/app.jar"]
