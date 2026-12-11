# Release History

## 0.1.0b4 (2026-12-11)

### Features Added

- Added shared helpers to render saved analysis results as Markdown with
  optional anchors, and to look up anchor IDs as page, bounding box, and text.
- Added `operation_id` to `AnalyzeResponse` and the `delete_analysis_result()`
  helper so frontends can delete a stored analysis result after saving it.
- Added shared analyzer-default configuration through `CU_DEFAULT_ANALYZER`.

### Compatibility

- Output filename collision suffixes now use SHA-256 instead of SHA-1. Existing
  collision-suffixed results may not be recognized by `--on-existing skip`,
  causing those inputs to be analyzed again.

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