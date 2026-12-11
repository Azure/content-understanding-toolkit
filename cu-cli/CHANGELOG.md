# Release History

## 0.1.0b4 (2026-12-11)

### Features Added

- `cu analyze` can choose a default analyzer automatically, based on the input file type. Set `CU_DEFAULT_ANALYZER` or a profile's `default_analyzer` to override the default; `--analyzer` still takes precedence.
- Choose Markdown or JSON with `--format md|json`. Use `--format both` to save both views from one analysis request; `--output-file NAME` writes `NAME.md` and `NAME.json`, while `--output-dir` creates both result files for each input.
- Markdown anchors are IDs in the generated Markdown that let an agent cite specific parts of the source document. Anchors are off by default. Use `--anchor-level coarse` for sections, tables, and figures, or `--anchor-level paragraph` to also include paragraphs outside tables and figures. Paragraphs inside a table or figure use its anchor.
- Ground an agent's answer in the source document without sending it the entire document: use `cu resolve RESULT.json ID... [--around N]` to retrieve the cited text, its page and bounding box, and optional surrounding content from the saved JSON. Use `cu render RESULT.json [--anchor-level LEVEL]` to recreate the Markdown from that JSON. Both commands run offline.
- After writing the output, `cu analyze` deletes the stored service result. Use `--delay-delete` to keep it available for up to 24 hours. If saving output fails, the result is kept and its operation ID is reported.

### Breaking Changes

- `cu analyze` no longer accepts `--json` or `--llm-input`; use `--format json` or `--format md`.

### Bugs Fixed

- `cu analyze` refuses an `--output-file` or `--output-dir` that would overwrite one of its local input files, including the `.md` file written by `--format both`.
- `cu analyze` detects output paths that are directories before starting analysis,
  including Markdown outputs inferred by `--format both`.

### Other Changes

- Requires `cu-cli-core>=0.1.0b4`.
- The standalone `cu` command is deprecated in favor of `azd ai cu`; use the latter for new workflows.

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
