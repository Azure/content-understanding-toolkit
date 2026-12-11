# Release History

## 0.1.0b4 (2026-12-11)

### Features Added

- `cu analyze` no longer requires a configured analyzer: without `--analyzer` it uses `CU_DEFAULT_ANALYZER`, the profile `default_analyzer`, or a default by file type (`prebuilt-documentSearch` for documents, `prebuilt-imageSearch` / `-audioSearch` / `-videoSearch` otherwise).
- `--anchor-level page|coarse|paragraph` (default `page`, no anchors) adds `<!-- cu-anchor: s3 -->` anchors before sections, tables and figures (`coarse`) and also before paragraphs outside tables and figures (`paragraph`; those are cited through the table or figure anchor). Removing the anchors yields the default Markdown.
- `--format md|json|both` selects the view. `--format both --output-file NAME` writes `NAME.md` and `NAME.json` from one service call; with `--output-dir` every input gets both `.result.md` and `.result.json`. Written file paths are printed to stdout, one per line.
- Added `cu resolve RESULT.json ID... [--around N]` to turn anchors into page, bounding box, text and neighbouring blocks without a service call.
- Added `cu render RESULT.json [--anchor-level LEVEL]` to re-create the Markdown from a saved JSON result without a service call.
- The analysis result is deleted on the service once all output files are written. If the delete fails, a warning names the operation id; if writing fails, the result is kept (24 hours) and its operation id reported. `--delay-delete` skips the delete and leaves the result to expire on the service after 24 hours.

### Breaking Changes

- `cu analyze` no longer accepts `--json` or `--llm-input`; use `--format json` or `--format md`.

### Bugs Fixed

- `cu analyze` refuses an `--output-file` or `--output-dir` that would overwrite one of its local input files, including the `.md` file written by `--format both`.

### Other Changes

- Requires `cu-cli-core>=0.1.0b4`.

## 0.1.0b3 (2026-09-14)

### Bugs Fixed

- Minor bug fixes.

## 0.1.0b2 (2026-09-11)

### Features Added

- Added HTTPS and Azure Blob SAS URL inputs to `cu analyze` through repeatable
  `--url` options or standalone positional shortcuts, including URL-based analysis
  for large audio and video files without downloading them through the CLI.
- Improved redaction of sensitive URL query values in analysis reports, service
  errors, and diagnostic output.

## 0.1.0b1 (2026-09-04)

### Features Added

- Initial release of CU CLI for using Azure Content Understanding from the terminal.
- Added `cu infra generate` to generate an azd/Bicep project used to provision a new or existing Microsoft Foundry resource, optionally deploy supported models, and configure Content Understanding defaults.
- Added `cu profile` to manage named profiles, resource endpoints, authentication, API versions, and model mappings.
- Added `cu doctor` to diagnose authentication, resource connectivity, and model readiness.
- Added `cu env-var` to document supported environment variables and inspect currently configured values with sensitive values redacted.
- Added `cu analyze` to process documents, images, audio, and video individually or in concurrent batches using prebuilt or custom analyzers, with Markdown or service JSON output.
- Added `cu analyzer` to list, inspect, create, copy, test, and delete analyzers, and to generate and validate local analyzer schemas.
- Added `cu defaults` to view and configure model-to-deployment mappings.
- Added `cu upgrade` to check for and explicitly install newer CU CLI releases; upgrades are never automatic.
- Added support for the `2025-11-01` GA API and the `2026-06-01-preview` API.
