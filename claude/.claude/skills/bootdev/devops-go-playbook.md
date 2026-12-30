# Playbook: boot.dev DevOps path, in Go

The plan for working through boot.dev's DevOps Engineer Path
(https://www.boot.dev/tracks/devops) with Go as the only language. Read this at
the start of each new course, then use `course-mode.md` or the main `SKILL.md`
flow for the day-to-day work.

Path as listed on 2026-11-11: 16 courses and 4 projects. The page also links a
"DevOps Path (Python/Go)" variant (`/paths/devops?tech=python-golang`), which
has not been checked.

## Ground rules for the whole path

- **Go only.** The Python items are skipped for now. After every course that has
  Go is finished, the Python projects come back as Go rewrites.
- **One repository per course**, named after the course slug without the
  language suffix: `learn-go`, `learn-http-clients`, `learn-http-servers`. Each
  starts from `templates/CLAUDE.course.md` (courses) or the main `SKILL.md`
  bootstrap (guided projects).
- **The user writes the code.** Claude reviews, measures and keeps notes.
- **Every note is measured or labelled.** This is what made the Learn Go notes
  worth sharing.
- **Tie it to real work.** The user already runs Go on embedded Linux with AWS
  IoT, RabbitMQ and Aurora RDS. Spend review time on what is new to them (VPC,
  IAM design, ECS, Lambda, Kubernetes, web security), not on what they already
  ship.
- **No real accounts by accident.** For cloud courses, use a personal sandbox
  account with a budget alarm, never a work profile. Check `aws sts
  get-caller-identity` before anything that creates resources.

## The path, in order

| # | Item | Kind | Language on boot.dev | Plan |
|---|---|---|---|---|
| 1 | Learn Python for Beginners | course | Python | Skip. Learn Go covers the same ground. |
| 2 | Learn Linux | course | not stated | Course mode, notes only. Tie notes to systemd units, permissions and `journald` on embedded targets. |
| 3 | Build a BookBot | project | Python | Later: Go rewrite in project mode (`bufio.Scanner`, `unicode`, sorting map entries with `slices.SortFunc`). |
| 4 | Learn Git | course | not stated | Course mode, notes only. |
| 5 | Learn Object Oriented Programming | course | Python | Later, or skip: Learn Go chapters 5, 6 and 15 already cover encapsulation, interfaces, embedding and generics. |
| 6 | Build Asteroids | project | Python, Pygame | Later: Go rewrite in project mode with a Go 2D game library such as Ebitengine. |
| 7 | Personal Project 1 | project | any | Go. Pick something from the user's domain, for example a CAN log or MQTT traffic analyser. |
| 8 | **Learn Go** | course | Go | **Done 2026-11-11** (first run, now private `learn-go-backup`). **Redone 2026-12-30** from scratch in public `learn-go`, certificate in its README, notes page as an Artifact. |
| 9 | Learn HTTP Clients | course | Go | Course mode. Postponed: Learn Logging and Observability was taken first. |
| 10 | Learn SQL | course | SQL | Course mode. Compare with Postgres and Aurora where behavior differs. |
| 11 | Learn HTTP Servers | course | Go | Course or project mode, depending on how the course is built. Check at bootstrap. |
| 12 | Learn Docker | course | not stated | Course mode. Build the images from Go services. |
| 13 | Learn Logging and Observability | course | Go | **Started 2026-11-13**, before HTTP Clients. Repo `learn-logging-observability`, built on the `bootdotdev/linko-starter` project (course with a starter project, see `course-mode.md`). |
| 14 | Learn AWS | course | not stated | Course mode, sandbox account only. |
| 15 | Learn CI/CD | course | Go, GitHub Actions, Docker | Course mode. |
| 16 | Learn Kubernetes | course | not stated | Course mode, local cluster (kind or minikube). |
| 17 | Learn Web Security | course | Go | Course mode. |
| 18 | Learn AI Coding | course | not stated | Course mode, notes only unless it has code. |
| 19 | Capstone Project | project | any | Go. Project mode. |
| 20 | Learn How to Find a Programming Job | course | not stated | Optional. |

Language is taken from each item's title or URL slug on the path page. "Not
stated" means the page does not say.

## What to emphasise in each Go course

These are starting points for the review's production notes. Confirm each one
against the actual lessons before relying on it.

- **HTTP Clients:** client and transport timeouts (the zero `http.Client` has
  none), `context` deadlines on every request, closing and draining
  `resp.Body`, retries with backoff and jitter only for idempotent requests,
  `httptest.NewServer` for fixtures. Compare with the user's AWS IoT and OTA
  download paths.
- **HTTP Servers:** Go 1.22+ `ServeMux` method and path patterns, middleware as
  `func(http.Handler) http.Handler`, server timeouts (`ReadHeaderTimeout`),
  graceful shutdown with `Server.Shutdown`, request body limits, JSON error
  responses.
- **Docker:** multi-stage builds, `CGO_ENABLED=0` static binaries on `scratch`
  or distroless (Learn Go notes 1.7 and 12.8), `-trimpath -ldflags='-s -w'`,
  non-root user, build cache mounts for the Go module and build caches.
- **Logging and Observability:** `log/slog` with handlers and `With`, which the
  user already uses at work. New ground: metrics, tracing, and how log fields
  map to queries in a log backend.
- **AWS:** VPC, subnets, security groups, IAM policies and roles, ECS and
  Lambda. Skip IoT Core and RDS basics.
- **CI/CD:** the same gates as these repos (`gofmt -l .`, `go vet`,
  `go test -race`), golangci-lint pinned to a release new enough for the Go
  version (v2.15.0+ for Go 1.27; a rebuild does not help),
  `govulncheck ./...`, module and build caches.
- **Kubernetes:** probes, resource requests and limits against `GOMEMLIMIT` and
  `GOMAXPROCS`, graceful termination with `SIGTERM` and a shutdown deadline.
- **Web Security:** input validation at the boundary, `html/template` escaping,
  password hashing, session and token handling, and secrets kept out of logs
  (`slog.LogValuer` redaction, Learn Go 5.5).

## Workflow that worked in Learn Go

- Review and commit every lesson on its own, even trivial ones. Short reviews
  for short lessons.
- Quiz lessons need the user's screenshots, because the options are behind the
  login.
- Fetching a lesson gives text only. Read the course test files the user copies
  in; they are the real spec.
- Run the race detector on course code. The browser cannot, so course code can
  ship with races.
- Use `testing/synctest` (Go 1.25+) to turn sleep-based course tests into
  millisecond tests without changing what they check.
- Keep `CLAUDE.md` current, including tooling versions, so a session on another
  machine starts with the same rules. The redo moved between a desktop and a
  laptop mid-course (chapters 4 to 13 on the laptop); the repo, its
  `CLAUDE.md` and the notes carried everything needed to resume at 14.1.
- Measure in the scratchpad with its own `GOCACHE`, and gate every note claim
  on a run. A claim first written as "reasoned" was often cheap to measure and
  sometimes wrong; measuring before committing avoids amend churn.
- Fetch the lesson in a subagent while reading the files and running the gates
  in parallel; the two do not depend on each other.

## After the Go courses

Come back to items 1, 3, 5 and 6 as Go projects. Write a short spec for each
from the Python course's lessons, then run them in project mode (`SKILL.md`),
where unit tests for every feature are part of the definition of done.
