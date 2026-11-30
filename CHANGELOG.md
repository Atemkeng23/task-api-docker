# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.1.0] - 2026-11-30

### Added
- `/metrics` endpoint exposing Prometheus metrics: request counter, latency histogram, task counter and gauge. Published as `ghcr.io/atemkeng23/task-api:0853770`.
- `prometheus-client` dependency and tests covering the metrics endpoint.
- Dependabot for pip, GitHub Actions and Docker.

### Notes
- Unknown URLs are grouped under `route="unmatched"` to keep metric label cardinality bounded.

## [1.0.0] - 2026-11-28

### Added
- FastAPI task API imported from `task-api-cicd`.
- Dockerfile with a slim base image and a non-root user.
- `.dockerignore` and split runtime/dev requirements.
- Docker Compose file with a healthcheck.
- GitHub Actions CI: tests, image build and container smoke test.
- Trivy vulnerability scan, with the action pinned to a commit SHA.
- Image published to GitHub Container Registry.
- Project README.

### Security
- OS packages upgraded at build time to fix a HIGH vulnerability in `libzstd1` reported by Trivy.
