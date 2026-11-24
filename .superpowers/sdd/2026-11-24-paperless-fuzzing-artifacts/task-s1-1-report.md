# Task S1.1 Implementer Report

## Status

DONE_WITH_CONCERNS

Task S1.1 was implemented and committed. The repository/configuration baseline is recorded, but runtime Docker health could not be verified because the Docker Desktop Linux engine was not running.

## What was implemented

- Inspected the current branch, repository commit, remote, Paperless version metadata, fuzz harness, parser source, seed corpus, Docker Compose files, `README_NHOM10.md`, and existing working-tree changes.
- Added a reproducible Sprint 1 baseline manifest at `tests/fuzzing/artifacts/baseline-manifest.json`.
- Recorded branch `2312688_DuongVanMinh`, baseline commit `169b8f2b1c6b0eb34065f18a20a79d5483cbff22`, Paperless image/tag `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`, Compose project/services, actual parser mapping, 8 seed files with byte counts/SHA-256, configuration result, runtime blocker, and board/backlog ruling.
- Updated `README_NHOM10.md` only where the existing baseline was stale or incomplete: current branch/SHA, baseline-manifest link, and the four Compose services.
- Did not recreate or modify the existing harness, corpus, crash sample, minimized input, or report documents.
- Did not run a long fuzz campaign.

## TDD Evidence

TDD was not required for this task. The task added documentation/configuration artifacts only; no runtime code behavior was changed.

## Verification commands and exact outputs

### Repository and metadata inspection

Commands:

    git branch --show-current
    git rev-parse HEAD
    git describe --tags --always --dirty
    git log -1 --format='%H%n%ad%n%s' --date=iso-strict
    git remote -v

Relevant output:

    2312688_DuongVanMinh
    169b8f2b1c6b0eb34065f18a20a79d5483cbff22
    169b8f2b1-dirty
    169b8f2b1c6b0eb34065f18a20a79d5483cbff22
    2026-11-24T15:10:57+07:00
    origin https://github.com/2312709/KTPM_Nhom10_R08-K09.git (fetch)
    origin https://github.com/2312709/KTPM_Nhom10_R08-K09.git (push)

### Docker CLI and Compose configuration

Commands:

    docker --version
    docker compose version
    docker compose config --quiet
    docker compose config --services

Exact output:

    Docker version 29.8.2, build 7fc2dff
    Docker Compose version v5.6.0
    compose_exit=0
    broker
    db
    webserver
    seed-samples
    services_exit=0

### Runtime availability check

Commands:

    docker compose ps --all
    docker image inspect ghcr.io/paperless-ngx/paperless-ngx:2.12.1 --format '{{.Id}}'

Exact output:

    failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
    ps_exit=1
    docker: failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
    image_inspect_exit=1

### Manifest and corpus verification

Command:

    $manifest = Get-Content -Raw 'tests/fuzzing/artifacts/baseline-manifest.json' | ConvertFrom-Json
    # For each manifest seed: Test-Path, Get-FileHash -Algorithm SHA256, and byte-length comparison

Exact output:

    manifest_json=valid
    manifest_task=S1.1
    seed_count=8
    seed_manifest_check=pass

The post-commit verification repeated JSON parsing and all seed SHA-256 checks:

    manifest_json_and_seed_hashes=pass

### Diff and commit verification

Commands:

    git diff --cached --check
    git show --stat --oneline --decorate --no-renames HEAD
    git diff-tree --no-commit-id --name-status -r HEAD
    git diff HEAD^ HEAD --check
    git status --short --branch

Exact relevant output:

    staged_diff_check_exit=0
    c90188705 (HEAD -> 2312688_DuongVanMinh) docs(fuzzing): record Sprint 1 baseline
     README_NHOM10.md                               |  7 ++-
     tests/fuzzing/artifacts/baseline-manifest.json | 81 ++++++++++++++++++++++++++
     2 files changed, 86 insertions(+), 2 deletions(-)
    M README_NHOM10.md
    A tests/fuzzing/artifacts/baseline-manifest.json
    committed_diff_check_exit=0
    ## 2312688_DuongVanMinh...origin/2312688_DuongVanMinh [ahead 1]
     M .gitignore
    ?? docs/superpowers/

The remaining `.gitignore` modification and `docs/superpowers/` directory were pre-existing and were not included in the S1.1 implementation commit.

## Files changed by S1.1

Implementation commit `c901887055904d5ec26e0b8d5f9fa5eba1863835` changed:

- `tests/fuzzing/artifacts/baseline-manifest.json` — added baseline/manifest/verification ledger.
- `README_NHOM10.md` — corrected current branch/SHA and documented the baseline artifact and Compose service count.

This report is an additional SDD process artifact and is committed separately from the implementation.

## Self-review

- Scope: PASS. Only the manifest and necessary concise README baseline corrections were changed; existing fuzz artifacts were preserved.
- Reproducibility: PASS. The manifest includes exact commit/image/parser/corpus/hash/configuration data and records environment state.
- Accuracy: PASS with concern. Compose syntax validates and services are enumerated; runtime health and image availability remain unverified because the daemon is unavailable.
- Data integrity: PASS. All 8 listed seed files exist and match their recorded byte counts and SHA-256 values.
- Secret hygiene: PASS for the changed files. No secret was added; the manifest records identifiers and results only.
- Test behavior: NOT APPLICABLE. No code behavior was added and no long fuzz run was performed.
- Change isolation: PASS. The implementation commit contains exactly the two intended files.

## Blockers and rulings

1. **Docker runtime blocker:** Docker CLI/Compose are installed, but the Docker Desktop Linux engine is not running. Ruling: do not claim containers, image availability, service health, or web access until `docker compose ps --all` and image inspection pass. Re-run before S1.5/Overnight Run 1.
2. **Board/backlog availability:** No Trello/Jira/Discord board was available through this workspace. Ruling: the external team must record the board URL, Sprint Goal, and A/B/C/D owners before Sprint 1 review; this repository task cannot invent that evidence.
3. **Version discrepancy:** The runtime image is pinned to Paperless `2.12.1`, while the checked-out source reports version `3.2.1`. Ruling: retain both facts explicitly in the manifest and do not silently claim they are the same build. Image/source alignment needs a later team decision before a definitive runtime campaign.
4. **Upstream tag SHA:** The README-declared upstream tag SHA was not found as a local tag/ref. Ruling: preserve it as a declared-but-unverified value; verify against the upstream tag before finalizing the campaign.
5. **Parser scope:** The actual source target is `paperless.parsers.text.TextDocumentParser`; the existing harness writes all bytes as `text/plain` temporary files. Ruling: do not change the harness in S1.1; Sprint 1 documentation must not claim native PDF/image parsing from these seeds.

## Commit

- Implementation commit: `c901887055904d5ec26e0b8d5f9fa5eba1863835` — `docs(fuzzing): record Sprint 1 baseline`
- Report commit: created separately after this report is verified.

## Fix Round 1 — Reviewer Findings

### Findings addressed

1. Added `tests/fuzzing/artifacts/sprint-1-backlog.md` as a repository-visible planning artifact. It records the Sprint Goal, Day 1 checklist, and Owner A/B/C/D assignments without claiming that Trello/Jira/Discord exists.
2. Updated `README_NHOM10.md` to document `2312688_DuongVanMinh` as the current branch and explicitly retain `nhom10-qa-fuzzing` only as a historical alias.
3. Documented in both the manifest and README that Compose intentionally declares no separate `worker` service. The requested worker check maps to the task-queue/consumer/scheduler processes provided inside the `webserver` image, with the corresponding repository service files listed.
4. Added source evidence for `source_version_in_repository` in the manifest: `src/paperless/version.py:3`, command `Get-Content src/paperless/version.py -TotalCount 5`, and the observed version line.
5. Clarified that the manifest commit is the pre-S1.1 implementation baseline and documented the SHA convention: corpus SHA-256 values use uppercase hexadecimal; Git commit SHA uses lowercase hexadecimal.

### Files changed in fix round 1

- `tests/fuzzing/artifacts/sprint-1-backlog.md` — added repository-visible Sprint 1 planning and ownership record.
- `README_NHOM10.md` — corrected current branch wording and documented worker architecture mapping.
- `tests/fuzzing/artifacts/baseline-manifest.json` — added baseline role, source-version evidence, worker mapping, and hash convention.
- This report — appended this fix-round record.

### Focused verification

Command:

    $ErrorActionPreference='Stop'
    # Parse baseline JSON; verify all manifest seed files and SHA-256 values;
    # verify worker=false and version evidence path/line; verify backlog owners;
    # run docker compose config --quiet; check README tokens; run git diff --check

Exact output:

    ---MANIFEST/CORPUS---
    manifest_json=valid
    seed_hashes=8/8 pass
    worker_mapping=explicit no separate Compose service
    source_version_evidence=src/paperless/version.py:3
    ---BACKLOG---
    backlog=Owner A/B/C/D + Sprint Goal + Day 1 pass
    ---COMPOSE---
    compose_config_exit=0
    ---README---
    README_branch_alias_and_worker_tokens=pass
    ---DIFF---
    warning: in the working copy of 'tests/fuzzing/artifacts/baseline-manifest.json', LF will be replaced by CRLF the next time Git touches it
    diff_check_exit=0

No fuzz campaign, Docker startup, source-code change, or unrelated-file change was made in this fix round.

## Fix Round 2 — Stale Ruling and Typo Evidence

- Updated only `board_and_backlog.ruling` in `tests/fuzzing/artifacts/baseline-manifest.json` to reference `tests/fuzzing/artifacts/sprint-1-backlog.md` as the repository-visible ownership record while retaining the unavailable external-board statement.
- Fixed the missing closing backtick in the report's recorded branch value.

Focused verification commands and output:

    $m = Get-Content -Raw 'tests/fuzzing/artifacts/baseline-manifest.json' | ConvertFrom-Json
    if ($m.board_and_backlog.ruling -notmatch 'tests/fuzzing/artifacts/sprint-1-backlog.md' -or $m.board_and_backlog.ruling -notmatch 'No Trello/Jira/Discord external board was available') { throw 'ruling mismatch' }
    if ($m.seed_corpus.Count -ne 8) { throw 'seed manifest count mismatch' }
    Write-Output 'manifest_json=valid'
    Write-Output 'board_ruling=repository backlog referenced; external board unavailable retained'
    Write-Output 'seed_count=8'

    manifest_json=valid
    board_ruling=repository backlog referenced; external board unavailable retained
    seed_count=8

    git diff --check
    diff_check_exit=0

No fuzz campaign or unrelated-file change was made in fix round 2.
