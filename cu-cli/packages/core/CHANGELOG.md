# Release History

## 0.1.0b4 (2026-12-11)

### Features Added

- Added `cu_cli_core.rich_markdown` to render analysis results as Markdown with
  optional `cu-anchor` comments (`page`, `coarse`, or `paragraph`) and to resolve
  anchors back to page, bounding box, and text.
- Added `AnalyzeResponse.operation_id` and `delete_analysis_result()` for
  best-effort deletion of a stored analysis result on the service.
- Added the `--format`, `--anchor-level`, and `--delay-delete` analyze argument
  specifications for frontends, and the `CU_DEFAULT_ANALYZER` environment variable.

### Bugs Fixed

- Replaced SHA-1 with SHA-256 for deterministic output filename collision
  suffixes.

## 0.1.0b3 (2026-09-14)

### Features Added

- Added shared LLM-ready analysis result rendering for official Content
  Understanding command-line frontends.

## 0.1.0b2 (2026-09-11)

### Features Added

- Added shared command and argument specifications for official Content
  Understanding command-line frontends.
- Added shared infrastructure project generation and packaged canonical azd and
  Bicep templates.
- Added shared model selection and postprovision operations.
- Added shared analysis report serialization and diagnostic readiness checks.

### Bugs Fixed

- Improved redaction of credentials and sensitive URL query values in
  diagnostic failures.

## 0.1.0b1 (2026-09-04)

### Features Added

- Initial release of the framework-neutral operations and contracts shared by
  official Azure Content Understanding command-line frontends.