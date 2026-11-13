# <repo-name>: working conventions

<!-- Template for a boot.dev course repo (course mode). Replace every <placeholder>
     and delete this comment. Keep the file free of secrets and machine-only paths. -->

## Roles

- The user writes every solution. Claude teaches and reviews: explains concepts, reviews code, finds bugs. Claude does not write lesson solutions unless asked.
- The user writes Go professionally (embedded Linux, IoT telematics, concurrent data processing, AWS IoT, RabbitMQ backends). Skip beginner explanations. Explain what is new or easy to get wrong: runtime behavior, the memory model, idioms, how the course's answer differs from production code, and recent Go version changes.
- <Course-specific focus, for example: "In this course, spend time on VPC, IAM design, ECS and Lambda, which the user has not covered at work. AWS IoT and RDS basics need no detail.">

## Course

- <Course title>, boot.dev: <https://www.boot.dev/courses/slug> (<N> lessons, <M> chapters).
- Mode: **course** (see the `bootdev` skill's `course-mode.md`). Lessons are exercises solved in the browser and copied into this repo.
- Part of the boot.dev DevOps path, done in Go. <Note any non-Go parts and how they are handled.>

## Layout

- Module: `github.com/<user>/<repo>`. Go <version>.
- `chNN/lNN/`: one directory per chapter, one nested directory per lesson, numbers only (for example `ch01/l01`).
- `notes/chNN.md`: notes for each chapter, updated as lessons are reviewed. They feed the notes page at the end of the course.
- <Extra directories, for example nested modules created by CLI lessons, Docker files, Terraform.>

## Lesson workflow

1. The user pastes a lesson URL. Fetch it for the requirements. Starter code, expected output and quiz options are behind the login, so the fetch returns only the lesson text. If the exact output matters, say it could not be checked, or ask the user to paste it.
2. Read the user's solution in full (`cat -A` shows whitespace exactly). Run the gates, `golangci-lint run`, and the program itself. Run the race detector where concurrency is involved.
3. Review with the `go-review` skill. Report correctness first, then spec mismatches, then idiom, then naming. Add the production note, tied to the user's domain where it helps.
4. Verify every claim in a note by running it in the scratchpad before writing it down. When an earlier note is wrong, say so plainly and fix it.
5. Append the lesson to `notes/chNN.md` as `## N.M <Lesson Title>`. For quizzes, record each question and the correct answer, then the notes.
6. Commit after the gates pass. Code lesson: `feat(N.M): ...` with the lesson directory and the notes. Quiz lesson: `docs(N.M): ...` with the notes only.
7. Quiz lessons: fetch the lesson text, then wait for the user's screenshots before committing.
8. Last lesson of a chapter: tick the chapter in the README's Progress list in the same commit.

Pace: review and commit every lesson on its own. Keep reviews of trivial lessons short.

Style warnings that come from the course's starter or test code (for example staticcheck S1021, ST1023, QF1003) are not findings. Mention them once and leave them.

## Git

- The user pushes. Claude commits only.
- Never amend or rewrite a commit that is on `origin/main`. Check with `git branch -r --contains <sha>`. Fix a pushed note with a new commit.

## Tooling

- Go <version>, golangci-lint <version>, gopls <version>. Linters and gopls must be built with the same Go as the toolchain, or they reject newer export data and syntax.
- <Course-specific tools: Docker, kubectl, AWS CLI, Terraform, a local database. Note versions and how to run them without touching real cloud accounts.>

## Progress

Chapters <none> done. `git log --oneline` and `notes/chNN.md` are the source of truth.

## Tests

- boot.dev provides tests in later lessons. Copy them in when they exist.
- Do not suggest extra tests. Write tests only when the user and Claude are the ones writing them.

## Gates before every commit

- `gofmt -l .` prints nothing
- `go vet ./...`
- `go test -race ./...`
- <Extra gates, for example `go test -short ./...` with no network, `docker build`, `terraform validate`.>

## Commits

- `<type>(<chapter>.<lesson>): <what changed>`, for example `feat(3.4): add retry with backoff`, or `docs(3.5): add quiz notes`.
- Use the body only for a non-obvious reason.

## End of course

1. Publish the chapter notes as one shareable Artifact page (the skill's `tools/notes_page`).
2. Update the `bootdev` skill's `course-mode.md` and `devops-go-playbook.md` with what this course taught about the workflow.
