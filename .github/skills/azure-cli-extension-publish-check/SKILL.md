---
name: azure-cli-extension-publish-check
description: 'Validate the Content Understanding Azure CLI extension before publishing or registering it in the public extension index. Use when preparing an extension release, checking publish readiness, debugging ext doc publishing or reference-document generation, validating a wheel, or submitting an Azure/azure-cli-extensions index PR.'
argument-hint: '<extension-wheel-or-release-version>'
---

# Azure CLI Extension Publish Check

`az cu` is deprecated. Use this checklist for maintenance releases of the
existing Azure CLI extension, not for standalone `cu` or `azd ai cu` releases.

Validate the built release artifact and its normally resolvable dependencies,
not only repository source. This workflow prevents publishing an extension that
passes unit tests but cannot load in Azure CLI or the extension documentation
pipeline.

The toolkit repository owns the extension source and release. Upstream Azure CLI
policy, index, linter, and reference-document tooling live in a sibling
`azure-cli-extensions` checkout. Set `AZURE_CLI_EXTENSIONS_REPO` when that
checkout is not at `../azure-cli-extensions` relative to the toolkit repository.

## Safety and repository rules

- Preserve unrelated working-tree changes in both repositories.
- Work in temporary directories with isolated Python and Azure CLI configuration.
- Never expose credentials, tokens, signed URLs, or Azure configuration.
- Do not edit upstream `src/index.json` manually. Azure CLI release automation
  owns index updates.
- Do not add linter exclusions merely to make a release pass; justify any
  necessary exclusion explicitly.

## Non-negotiable release model

Run two different validations:

1. **Staged-artifact validation** installs the candidate extension and candidate
   dependency wheels together. This proves the intended artifacts are compatible.
2. **Published-artifact validation** installs the exact uploaded extension wheel
   while resolving dependencies from the registries available to the doc
   publisher and customers. This detects missing or stale published dependencies.

Neither validation substitutes for the other. Editable installs, repository
`PYTHONPATH`, and forcibly replacing a dependency after installation invalidate
the published-artifact test.

## Procedure

### 1. Establish release inputs

1. Inspect git status in the toolkit and upstream Azure CLI extension repositories.
2. Record the wheel, version, release URL, minimum Azure CLI version, and runtime
   dependency requirements.
3. Record candidate versions for dependencies released alongside the extension.
4. Confirm each extension requirement includes the corresponding candidate.
5. Compare extension imports with the minimum allowed dependency versions. If a
   used symbol is absent from the minimum, raise the minimum before proceeding.
6. Confirm `azext_metadata.json`, package metadata, history, and release
   documentation agree.

Stop if versions or dependency ranges are inconsistent.

### 2. Run toolkit tests and policy checks

From the toolkit repository, run the extension tests and release checks, including:

- `bash cu-cli/scripts/ci.sh`;
- `cu-cli/scripts/validate_extension_wheel.sh` against the minimum and latest
  supported Azure CLI versions;
- `cu-cli/scripts/validate_extension_azdev.sh` using the sibling upstream checkout.

Also run upstream index validation and external-source URL validation when
preparing the index PR. These checks are necessary but not sufficient. Source
tests can import a newer local dependency and miss registry skew.

### 3. Build and inspect release artifacts

1. Build clean wheel(s), without stale `build/`, `dist/`, or egg-info content.
2. Run `python -m twine check` on distributions.
3. Inspect the extension wheel's `METADATA`, especially `Requires-Dist`.
4. Inspect wheel contents for `azext_metadata.json`, command registration,
   parameter registration, and help registration modules.
5. Do not patch wheel contents after building.

### 4. Validate staged artifacts in isolation

Create a fresh virtual environment and temporary `AZURE_CONFIG_DIR`. Install the
minimum supported Azure CLI and then the latest Azure CLI in separate environments.
Install the extension wheel and resolve coordinated dependencies from the
directory containing candidate wheels. Verify:

- `az extension show --name content-understanding` succeeds;
- `az cu --help --debug` exits successfully;
- debug output contains no extension load failure or traceback;
- representative nested help succeeds;
- imported dependency versions and locations are the candidate wheels.

### 5. Generate official reference documentation

Use the sibling Azure CLI extensions repository's
`scripts/refdoc/generate.py` and `scripts/refdoc/README.md`. Run the generator
against the candidate wheel, capture the complete combined output, and retain
generated XML in a temporary directory.

The generator can exit zero after an extension import failure. Exit code alone
is therefore insufficient. Run this skill's
[`verify_refdoc_result.py`](./scripts/verify_refdoc_result.py) against the log
and output directory. The check must prove:

- no `Unable to load extension`, traceback, or import failure;
- a nonzero number of discovered extension commands;
- generated XML exists;
- XML contains at least one `clicommand` node under `az cu`.

### 6. Validate published artifacts

After publishing required dependencies but before registering the release in the
public index:

1. Create another clean environment with no repository paths or local wheel links.
2. Install the exact public release wheel while resolving dependencies normally
   from customer-visible registries.
3. Repeat command loading and reference-document generation.
4. Verify imported dependency versions satisfy the intended minimum and contain
   every API used by the extension.
5. Verify the wheel URL is immutable, public, and available without authentication.

After the index PR merges, perform a final customer-path smoke test with a fresh
`AZURE_CONFIG_DIR` and `az extension add --name content-understanding`. Do not
use `--source` for this final check.

### 7. Confirm publisher dependency resolution

If the documentation publisher uses a different package source from the public
registry, the release owner must verify that the published wheel resolves and
loads there too. External contributors do not need access to that source.

### 8. Report the verdict

Return `PASS`, `FAIL`, or `BLOCKED` with evidence and exact artifact versions for:

- repository tests;
- version and dependency consistency;
- wheel metadata and contents;
- minimum/latest Azure CLI staged installation;
- command loading;
- reference-document command count and XML;
- linter, style, and examples;
- published dependency resolution;
- publisher dependency resolution, when separate from public resolution (release owner);
- public wheel URL;
- public-index installation after merge.

Overall readiness is `PASS` only when every applicable gate passes. Never claim
success from a source-tree test or a zero-command documentation build.

Read [`release-gates.md`](./references/release-gates.md) for rationale and
failure interpretation.