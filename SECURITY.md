# Security Policy

## Supported versions

Only the latest version on `main`, and the `latest` image on GitHub Container Registry, are supported.

## Reporting a vulnerability

Please do not open a public issue for a security problem.
Use GitHub's private vulnerability reporting: Security tab, then "Report a vulnerability".

I aim to acknowledge a report within 7 days.

## Good practices in this repository

- No secrets in the code: `.env` files are ignored by Git.
- Docker image: slim base, OS packages upgraded at build time, and a non-root user.
- Every image is scanned with Trivy in CI, and the build fails on fixable HIGH or CRITICAL vulnerabilities.
- Third-party actions are pinned to a commit SHA when a tag cannot be trusted.
- The workflow is read-only by default, and the registry login uses the short-lived `GITHUB_TOKEN`.
- Dependencies, GitHub Actions and the base image are kept up to date automatically with Dependabot.
