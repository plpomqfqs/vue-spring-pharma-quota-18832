# Pharma Wholesale Quota, Lot-Recall & Split-Backorder Portal (`vue_spring_pharma_quota_18832`)

Offline full-stack B5 requirement-change benchmark task built with Vue 3.5.12, Pinia 2.2.6, Vite 5.4.11, Spring Boot 3.3.5 (Java 21, Spring Data JDBC, Log4j2), Flyway 10.20.1, PostgreSQL 16, and a behavior-only API + concurrency + Playwright E2E verifier (`pytest` + `playwright` + `pg8000`).

## Repository Layout

- `task.yaml`: Task metadata, pinned offline stack, and deterministic `seed=418832` counts.
- `instruction.md`: Complete V1 baseline contract and four coupled requirement changes.
- `docker-compose.yml`: Offline 2-container application stack (`app` serving API + built Vue 3 SPA, `db` PostgreSQL 16) over an internal bridge network (`internal: true`), plus `verifier` under profile `verify`.
- `workspace/`: Working V1 OTC wholesale portal (`backend/`, `frontend/`, `seed_wholesale.sql`).
- `solution/`: Reference solution (`solve.sh`, `reference.patch` using pessimistic `FOR UPDATE` row locking) and second independent valid solution (`alt_impl.patch` using PostgreSQL `SERIALIZABLE` isolation + SQL window CTE + Pinia store).
- `verifier/`: Behavior-only test suite (`test_quota_recall.py`, `test_split_concurrency.py`, `test_e2e_playwright.py`), negative-control patches (`matrix_patches/`), and entrypoint `run_verifier.sh`.
- `audit/`: Cold-build reproducibility hashes (`repro_hashes.txt`), matrix logs (`nop_result.txt`, `oracle_result.txt`, `alt_impl_result.txt`, `partial_fail_result.txt`), SPDX & hygiene scan (`compliance_scan.txt`, `spdx_inventory.json`), and `SHA256SUMS`.
- `LICENSE`, `LICENSE_AND_PROVENANCE.md`: MIT license, AI training/eval grant, and third-party SPDX inventory.

## Quick Verification

Verify repository integrity and patch applicability without Docker:

```bash
sha256sum -c audit/SHA256SUMS
git apply --check solution/reference.patch
git apply --check solution/alt_impl.patch
```

Run the full offline Docker reproducibility and 6-way verification matrix (2x `--no-cache` cold builds, NOP fail, Oracle pass, Alt Impl pass, 3 negative controls rejected):

```bash
COMPOSE_PROJECT_NAME=ch18832 bash verifier/run_verifier.sh --all
```
