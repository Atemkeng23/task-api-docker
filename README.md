# task-api-docker

[![CI](https://github.com/Atemkeng23/task-api-docker/actions/workflows/ci.yml/badge.svg)](https://github.com/Atemkeng23/task-api-docker/actions/workflows/ci.yml)
![Docker](https://img.shields.io/badge/image-ghcr.io-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A small FastAPI service shipped as a Docker image. A CI pipeline builds the image, scans it for vulnerabilities and publishes it to GitHub Container Registry.

## Why this project

This is the second step of my DevOps learning path. The first project, `task-api-cicd`, was about automating the tests. This one is about the container: writing a clean Dockerfile, keeping the image small and safe, scanning it for known vulnerabilities, and publishing it without any manual step.

## Status

| Item | State |
|---|---|
| Dockerfile (slim base, non-root user) | Done |
| Docker Compose with healthcheck | Done |
| CI: tests, image build, smoke test | Done |
| Trivy vulnerability scan in CI | Done |
| Image published to GitHub Container Registry | Done |
| Dependabot (pip, GitHub Actions, Docker) | Done |
| Prometheus metrics on `/metrics` | Done |
| Jenkins pipeline (`Jenkinsfile`) | Done |
| Deployment to a cluster | Planned (later project) |

## Quick start

Pull and run the published image:

```powershell
docker run --rm -p 8000:8000 ghcr.io/atemkeng23/task-api:latest
```

Or build it locally with Docker Compose:

```powershell
git clone https://github.com/Atemkeng23/task-api-docker.git
cd task-api-docker
docker compose up -d --build
docker compose ps
```

The API answers on `http://127.0.0.1:8000`, with the Swagger UI on `/docs`. `docker compose down` stops everything.

## Endpoints

| Method | Route | Description | Response |
|---|---|---|---|
| GET | `/health` | Check that the API is up | 200 |
| GET | `/metrics` | Prometheus metrics: `http_requests_total`, `http_request_duration_seconds`, `tasks_created_total`, `tasks_current` | 200 |
| GET | `/tasks` | List tasks | 200 |
| POST | `/tasks` | Create a task (`{"title": "..."}`) | 201, or 422 if the title is empty |
| DELETE | `/tasks/{id}` | Delete a task | 204, or 404 if it does not exist |

Tasks only live in memory, so a restart wipes them.

## Docker image

| Choice | Why |
|---|---|
| `python:3.12-slim` base | Smaller attack surface and faster pulls |
| OS packages upgraded at build time | Picks up Debian security fixes before the base image is rebuilt (this is what fixed the first Trivy failure) |
| Only runtime dependencies in `requirements.txt` | pytest and httpx2 stay out of the image (about 50 MB compressed, down from 57 MB) |
| Non-root user `appuser` | If the process is compromised, it has very few rights |
| `.dockerignore` | Tests, `.git` and local files never reach the build context |
| Dependencies copied before the code | The `pip install` layer stays cached when only the code changes |
| `PYTHONUNBUFFERED=1` | Logs show up right away in `docker logs` |
| `org.opencontainers.image.source` label | Links the package on GHCR back to this repository |

## Local development

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -v
uvicorn app.main:app --reload
```

## CI pipeline

`.github/workflows/ci.yml` runs on every pull request and on every push to `main`. It has three jobs, each one waiting for the previous:

1. **test**: installs the dev dependencies, runs pytest and uploads the JUnit report.
2. **docker**: builds the image, scans it with Trivy, then starts a container and checks that `/health` responds.
3. **publish** (only on `main`): pushes the image to `ghcr.io` with two tags, `latest` and the short commit SHA.

Trivy breaks the build on any HIGH or CRITICAL vulnerability that already has a fix. On the first run it flagged a HIGH issue in `libzstd1` from the base image, which is why the Dockerfile now upgrades OS packages.

## Jenkins pipeline

The same checks also run in Jenkins, from the `Jenkinsfile` at the root of the repository. The Jenkins server itself is a local lab started with Docker Compose: [jenkins-docker-setup](https://github.com/Atemkeng23/jenkins-docker-setup).

| Stage | What it does |
|---|---|
| Declarative: Checkout SCM | Jenkins checks out the commit being built (no separate checkout stage) |
| Tests | runs pytest in a `python:3.12-slim` container and publishes the JUnit report |
| Build image | `docker build -t task-api:jenkins-<build number>` |
| Scan with Trivy | `aquasec/trivy`, pinned, fails on fixable HIGH or CRITICAL vulnerabilities |
| Smoke test | starts the container and waits for `/health`, then removes it |

![Jenkins pipeline stages for build #2](docs/img/jenkins-pipeline-stages.png)

**Failure test.** To prove that Jenkins blocks a bad change, a commit broke `test_health` on purpose (build #4 turned red at the Tests stage: `assert {'status': 'ok'} == {'status': 'broken'}`, and every later stage was skipped, so no image was built). Its revert made build #5 green again:

![Jenkins builds 3 to 5: green, red, green](docs/img/jenkins-failure-test.png)

Jenkins uses the host's Docker daemon through the mounted socket. A `-v "$WORKSPACE:..."` mount would point to a path that doesn't exist on the host, so the test container shares the Jenkins volume with `--volumes-from`, and the smoke test calls `/health` from inside the API container.

## Security notes

- The container runs as a non-root user.
- The workflow starts with read-only permissions. Only the publish job gets `packages: write`.
- Logging in to the registry uses the short-lived `GITHUB_TOKEN`, so no secret is stored in the repository.
- The Trivy action is pinned to a full commit SHA, not a tag. Its version tags were hijacked in March 2026, and a tag can be moved while a commit SHA cannot.
- Dependabot checks Python packages, GitHub Actions and the base image every week. Updating the base image is the long-term fix for vulnerabilities like the `libzstd1` one.

## Repository structure

```text
.
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   ├── test_health.py
│   └── test_tasks.py
├── .github/
│   ├── workflows/
│   │   └── ci.yml           # test, docker, publish
│   └── dependabot.yml       # weekly pip, Actions and Docker updates
├── docs/img/               # screenshots used in this README
├── Jenkinsfile              # Jenkins pipeline: tests, build, Trivy, smoke test
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── CHANGELOG.md
├── .gitignore
├── pytest.ini
├── requirements.txt         # runtime dependencies
├── requirements-dev.txt     # runtime + test dependencies
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── README.md
```

## What I learned

- How Docker caches layers, and why the order of the `COPY` instructions matters.
- Why a container should not run as root.
- The difference between a healthcheck and "the process is still running".
- How to read a vulnerability report and decide what to fix.
- Why third-party actions should be pinned to a commit SHA.

## License

Released under the MIT License, see [LICENSE](LICENSE).
