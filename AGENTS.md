# Project Guidance

## Project context

- This is a Python 3.13+ command-line application packaged with `uv` and `uv_build`.
- Keep project and tool configuration centralized in `pyproject.toml`; update `uv.lock` when dependency declarations change.
- Keep the README and user-facing help aligned with the behavior of the application.

## Python code

- Add type annotations to public functions and methods, and to internal interfaces where they improve clarity or static checking. Avoid untyped boundaries and use precise types instead of `Any` when practical.
- Write Google-style docstrings for public modules, classes, and functions. Explain purpose, arguments, return values, and exceptions where useful; do not restate the code.
- Keep modules and functions cohesive, with each owning a clear responsibility. Minimize coupling and pass dependencies explicitly when that makes behavior easier to test or change.
- Prefer straightforward designs. Use established design patterns when they solve a concrete problem, not as ceremony.
- Separate Click command parsing and Rich terminal presentation from application logic so core behavior can be called and tested independently.
- Use Click for command-line arguments, options, and commands. Use Rich for readable terminal output, progress, and diagnostics where it improves the user experience.
- Handle invalid user input and expected operational errors with clear, actionable messages. Do not hide unexpected failures behind broad exception handling.

## Tooling and common tasks

- Use the repository-root `Makefile` as the canonical entry point for common development tasks such as setup, lint, formatting, type checking, and tests. When introducing or changing these workflows, add or update Makefile targets and keep them consistent with `pyproject.toml` and `uv`.
- Use Ruff for linting and formatting, and `ty` for static type checking. Keep their configuration in `pyproject.toml`; avoid duplicate configuration in separate files unless a tool requires it.
- Use `uv` to manage the project environment, dependencies, and lockfile. Keep runtime dependencies separate from development-only tools where the project configuration supports it.
- Before considering a change complete, run the relevant Makefile checks. If a check cannot run, state why and what remains unverified.

## Tests

- Follow test-driven development for behavior changes: write a focused failing test first, implement the smallest change that makes it pass, then refactor while keeping the suite green.
- Add or update tests for behavior changes, including CLI behavior and error cases where relevant.
- Prefer focused unit tests for application logic and use CLI-level tests for command wiring, exit codes, and rendered output.
- Keep tests deterministic and independent of external services unless an integration test explicitly requires them.

## Domain modeling

- Use domain-driven design where the problem has meaningful business concepts or rules. Give those concepts clear names and keep their rules close to the domain logic.
- Keep the domain model independent of Click, Rich, persistence, and other delivery or infrastructure details; connect these through small application-level interfaces when needed.
- Avoid adding DDD layers, repositories, aggregates, or value objects without a concrete domain rule or boundary they clarify. Keep simple workflows simple.
