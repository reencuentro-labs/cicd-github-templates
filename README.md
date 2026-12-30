# CI/CD GitHub templates

Reusable building blocks for GitHub Actions. Components pass their own values, so nothing here belongs to a specific application.

## Layout

```text
ci/
├── core/
│   ├── security/         leaked secrets, dependencies, misconfigurations, workflows
│   ├── package/          packs the source once
│   └── setup-trivy/      used by other actions
├── python/
│   ├── lint/             Ruff
│   └── test/             pytest
└── docker/               builds, starts and scans the image
cd/
├── core/
│   ├── select-release/   finds a commit whose pipeline passed
│   ├── fetch-package/    downloads and unpacks the package
│   └── check-health/     waits for the web to answer
├── modal/
└── railway/
.github/workflows/
├── cicd-python-railway-modal.yml   build and staging
├── cd-railway-modal.yml            one deployment: Modal, then Railway
└── ci.yml                          tests this repository
```

The folders hold **actions**: the steps of a single task. The files in `.github/workflows` are **pipelines**: they arrange actions into jobs. GitHub only accepts reusable workflows directly in that folder, so their names carry the prefix `cicd-` or `cd-` instead.

## Rules

- **Application values** (names, paths, URLs, ports) are inputs, set in the component's pipeline.
- **Secrets** are stored as GitHub secrets in the component's repository and passed by name. They are never written in a file.
- **A new language** gets a folder in `ci/`. **A new deployment target** gets a folder in `cd/`.
- **A new combination** gets its own pipeline, instead of conditions in an existing one.
- Inside this repository, refer to actions and workflows with `$/`. It always resolves to the same commit of this repository.

## Usage

`.github/workflows/pipeline.yml` builds every pull request, and deploys `main` to staging:

```yaml
name: Pipeline
on:
  pull_request:
  push:
    branches: [main]
permissions:
  actions: read
  contents: read
jobs:
  main:
    uses: reencuentro-labs/cicd-github-templates/.github/workflows/cicd-python-railway-modal.yml@<commit-sha> # v1.0.0
    with:
      package-name: my-app
      package-paths: Dockerfile pyproject.toml uv.lock src inference
      health-paths: /health
      staging-url: ${{ vars.STAGING_URL }}
      railway-service: web
      modal-entrypoint: inference/deploy.py
    secrets:
      RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN_STAGING }}
      MODAL_TOKEN_ID: ${{ secrets.MODAL_TOKEN_ID }}
      MODAL_TOKEN_SECRET: ${{ secrets.MODAL_TOKEN_SECRET }}
```

`.github/workflows/production.yml` is started by hand, and only accepts commits whose pipeline passed, staging included:

```yaml
name: Production
on:
  workflow_dispatch:
    inputs:
      commit:
        description: Full commit to deploy. Empty deploys the latest that passed
        type: string
concurrency:
  group: production
permissions:
  actions: read
jobs:
  deploy:
    if: github.ref == 'refs/heads/main'
    uses: reencuentro-labs/cicd-github-templates/.github/workflows/cd-railway-modal.yml@<commit-sha> # v1.0.0
    with:
      package-name: my-app
      commit: ${{ inputs.commit }}
      url: https://example.com
      health-paths: /health
      railway-service: web
      modal-environment: main
      modal-entrypoint: inference/deploy.py
    secrets:
      RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
      MODAL_TOKEN_ID: ${{ secrets.MODAL_TOKEN_ID }}
      MODAL_TOKEN_SECRET: ${{ secrets.MODAL_TOKEN_SECRET }}
```

A component with other technologies can use single actions as steps:

```yaml
    steps:
      - uses: reencuentro-labs/cicd-github-templates/ci/core/security@<commit-sha> # v1.0.0
```

## Versions

Releases follow semantic versioning: removing or renaming an input, moving an action, or changing the package format is a major version. Components pin the full commit SHA and keep the version in a comment, so Dependabot can propose updates.

Dependabot does not update the versions of uv, Trivy, Gitleaks, zizmor, actionlint, Modal and the Railway CLI. Change those by hand, together with their checksums.
