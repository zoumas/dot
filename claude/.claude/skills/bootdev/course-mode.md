# Course mode

Course mode is for boot.dev **courses**: lesson-by-lesson exercises that the user
solves in the browser and copies into a repository. Guided projects (one program
built over many lessons) use the main `SKILL.md` flow instead.

Distilled from the Learn Go course (`github.com/zoumas/learn-go`, 148 lessons,
completed 2026-11-11). Every rule below exists because something went wrong
without it.

## How to tell the modes apart

- Course slugs start with `learn-` (`learn-golang`, `learn-http-clients-golang`).
  Guided projects start with `build-` (`build-bookbot-python`).
- Inside a repository, its `CLAUDE.md` says which mode it uses. That wins.
- A lesson URL (`boot.dev/lessons/<uuid>`) does not say which kind it is. Use the
  repository's `CLAUDE.md`.

## Bootstrap (course URL, once per course)

1. Fetch the course page for the title, lesson count, chapter titles and goals.
2. Check the toolchain and note the exact versions (`go version`,
   `golangci-lint version`, `gopls version`). A linter or language server built
   with an older Go cannot read newer export data or newer syntax (see
   "Tooling traps" below).
3. Ask the user for the layout only if the template's default does not fit. The
   default is `chNN/lNN/` (numbers only) plus `notes/chNN.md`.
4. Create the module (`go mod init github.com/<user>/<repo>`) and lower the `go`
   line to the version the course targets, not the patch release `go mod init`
   writes.
5. Write `README.md`: one-paragraph description, course link, learning goals by
   chapter (say which goals were expanded from chapter titles), and a
   `## Progress` checklist with one box per chapter.
6. Write `CLAUDE.md` from `templates/CLAUDE.course.md`. Fill every
   `<placeholder>`; delete sections that do not apply.
7. Commit separately: `docs: add README with course goals`, then
   `docs: add project CLAUDE.md`.

## Course with a starter project

Some courses are not separate exercises. Most lessons change one program that
boot.dev already wrote, and the user clones its starter repository and works
locally. Learn Logging and Observability in Go is one (`bootdotdev/linko-starter`,
"Linko", a URL shortener). A lesson early in the course gives the clone URL;
fetching the course page does not.

Signs: a lesson says "clone the starter repo", or lessons are checked with
`bootdev run <id>` "from the root of your cloned repo".

Bootstrap differs from a plain course:

1. Do not create `chNN/lNN/` directories or a fresh module. The repository *is*
   the starter. If the course repository already exists with only README and
   `CLAUDE.md` commits that are not pushed, reset it onto the starter:
   `git remote add upstream <starter URL>`, `git fetch upstream`,
   `git checkout -B main upstream/main`, then write README and `CLAUDE.md`
   again on top. Keeping the starter's history lets a later starter fix be
   merged in. If those commits are already pushed, ask before rewriting.
2. Keep the starter's module path, even when it is not a GitHub path
   (`boot.dev/linko`). boot.dev's checks may rely on it.
3. Record a baseline of the starter in `CLAUDE.md`: gate results, lint counts,
   and races found by running the server built with `-race`. Later reviews use
   it to tell starter issues from new ones.
4. Starters can contain deliberate bugs that a later lesson finds with the
   course's tools (Linko does, and says "Don't" fix them). Those are not
   findings and must not be fixed early. Note them in the baseline; record in
   the notes how the lesson exposed each one.
5. The lesson number goes in the commit message only: `feat(N.M): ...` with the
   diff to the starter and the notes.

Review differs too: read `git diff` instead of a lesson directory, run the
program on a scratch data directory, exercise it with `curl`, and quote its
output. In a logging course the output is the feature. Run the race detector
against the running server, not only `go test`, because there may be no tests.
`templates/CLAUDE.course.md` has the plain-course layout; adapt its Layout,
Lesson kinds and Gates sections, as `learn-logging-observability/CLAUDE.md`
does.

## Three kinds of lesson

| Kind | What arrives | What to do |
|---|---|---|
| Code | Lesson URL, solution in `chNN/lNN/` | Full review, notes, `feat(N.M): ...` with the code and the notes |
| Quiz | Lesson URL plus screenshots of each question with the chosen answer | Record every question and correct answer, add notes, `docs(N.M): ...` |
| CLI | Lesson URL, `bootdev run <id>` steps | Check the toolchain claims the lesson makes, record what the check ran, commit any module the lesson created. `bootdev run <id>` only checks; `bootdev run -s <id>` submits. The user submits. |

Fetching the lesson URL returns the lesson text only. Starter code, tests,
expected output and quiz options are behind the login. Say so when the exact
output matters, and wait for the screenshots on a quiz before committing.

## Review a code lesson

1. Fetch the lesson text. In parallel: `git status --short`, then `cat -A` every
   new file, so whitespace and tabs are exact.
2. Gates: `gofmt -l .` silent, `go vet ./...`, `go test -race ./...`,
   `golangci-lint run ./chNN/...`. Run the race detector on anything with
   goroutines even when the course test passes: the browser runs Go as
   WebAssembly, where `-race` does not exist, so course code can ship with races
   (Learn Go 13.3 did).
3. Review with `go-review`. Order: correctness, then spec mismatches, then idiom,
   then naming. "No findings" is a valid review.
4. Explain the spec when the user is stuck. A wording trap is common: "one entry
   per recipient" meant one per input element, not per unique address (15.7).
   Read the course test to settle it; the test is the spec.
5. Add the production note: where the lesson simplifies what real code does,
   tied to the user's domain (embedded Linux, CAN, AWS IoT, concurrent
   pipelines, RabbitMQ backends).

## What is not a finding in course mode

- Style warnings from starter or test code (`var x T = v` gives ST1023, an
  `if`/`else if` chain gives QF1003). Mention once, then leave them.
- Missing tests. **Do not suggest extra tests** in course mode; the course
  supplies its own. This overrides the "unit tests for every lesson" rule in
  `SKILL.md`. Copy the course's test file in when it exists.
- Spec-mandated choices, such as error strings that start with "error ...".
  Point out the Go convention and say the spec requires otherwise.
- A finding the user declined. Do not repeat it in the next review.

A bug in the course's own code **is** worth fixing, with a note: patch it in the
repo copy and record why (13.3 moved `count++` above the send to fix a race;
13.8 wrapped the test in `testing/synctest`).

## Notes

`notes/chNN.md` starts with `# Chapter N: Title`. Each lesson is
`## N.M Lesson Title`. Quiz lessons list `Quiz:` (question, then **answer**),
then `Notes:`.

- **Measure every claim before writing it.** Sizes, outputs, error text, vet
  and lint messages, allocation counts, timings. Write a throwaway program in
  the scratchpad, run it, and quote the output exactly. In Learn Go, several
  chapter 1 notes, a 14.4 performance claim and a 15.9 syntax example were
  wrong until measured.
- Start a measured claim with `Measured:`. Label anything not run as
  "reasoned, not measured", or cite the doc it comes from (`go doc`, the spec).
- When an earlier note is wrong, say so plainly and fix it. Unpushed commit:
  amend. Pushed commit (`git branch -r --contains <sha>` prints a branch): new
  commit such as `docs(1.5): correct conversion note`.
- Keep notes about runtime behavior, the memory model, idioms, version changes
  (Go 1.22 loop variables, 1.23 timers, 1.26 `new(expr)`, 1.27 generic methods
  and promoted fields in literals) and production practice. Skip anything the
  lesson already says.

## Tooling traps seen in Learn Go

- golangci-lint older than the Go toolchain fails with
  `export data version 5 is greater than maximum supported version 4`. Use a
  build made with the same Go.
- gopls built with an older Go rejects newer syntax in the editor while the CLI
  compiles fine. Check `go version $(which gopls)` and the Mason copy.
- A CLI lesson that runs `go mod init` inside the repo creates a nested module.
  `go vet ./...` from the root skips it silently, so run the gates inside it.
- Background commands that fetch modules can hang offline. Prefer measuring
  with code already in the module cache.

## End of course

1. Tick the last chapter in the README in the same commit as the last lesson.
2. Build the notes page with `~/.claude/skills/bootdev/tools/notes_page/build.py`
   (its docstring has the full command; it was used for the Learn Go page and
   reproduces it byte for byte). Write the output to the scratchpad, read every
   chapter file, then publish it with the Artifact tool. The notes may contain
   U+FFFD on purpose; the script writes it as `&#xFFFD;`, because the Artifact
   tool rejects a raw one.
3. Update `CLAUDE.md`'s progress line, and add the certificate to the README if
   the user has one.
4. Update this file and `devops-go-playbook.md` with what the course taught
   about the workflow.
