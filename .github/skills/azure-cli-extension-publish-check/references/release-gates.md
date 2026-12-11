# Azure CLI extension release gates

## Why these gates exist

Azure CLI extension publication involves separate systems:

1. The Content Understanding Toolkit builds and tests source code.
2. Package registries supply runtime dependencies.
3. A GitHub release hosts the extension wheel.
4. `Azure/azure-cli-extensions` registers that wheel in its public index.
5. The documentation pipeline installs the indexed wheel and discovers commands
   dynamically.

A source test can pass while the published extension fails because the source
test imports a newer local dependency. Test the release artifact both with
staged dependencies and with dependencies resolved as the documentation pipeline
resolves them.

## Gate definitions

### Dependency consistency

The extension wheel's `Requires-Dist` metadata is the contract used by pip and
the documentation publisher. Validate wheel metadata rather than trusting only
the source package file. Every imported API must exist in the minimum allowed
dependency version.

### Clean extension loading

Run Azure CLI with an isolated `AZURE_CONFIG_DIR`; otherwise an older installed
extension, development source, or cached dependency can produce a false result.
Debug output must not contain a skipped or failed extension load.

### Reference-document generation

The upstream generator dynamically loads extension commands. It can catch an
extension import error, print it, discover zero commands, and still let Sphinx
exit successfully. A valid build therefore requires all three:

- successful process exit;
- no load-error marker in the log;
- a positive command count and populated command XML.

Use the skill's `scripts/verify_refdoc_result.py` for the latter two checks.

### Help and examples

Every public command needs useful help and examples. Run both the normal medium
severity linter and the explicit `missing_command_example` rule. Reference-doc
generation proves discoverability, not help quality by itself.

### Published-resolution smoke test

After publishing required dependencies, install the extension into a fresh
environment without editable installs, `PYTHONPATH`, `PIP_FIND_LINKS`, or a
manual post-install dependency replacement. This closely simulates the
documentation publisher and customer installation.

### Public-index smoke test

After the Azure CLI index PR merges, install using only
`az extension add --name content-understanding` with a fresh
`AZURE_CONFIG_DIR`. A direct wheel URL or `--source` does not validate the index.

### Publisher package-source availability

When the documentation publisher resolves dependencies from a different source,
public registry availability is not sufficient. The release owner verifies
resolution against the publisher's source separately.

## Invalid evidence

Do not accept these as proof of publish readiness:

- Unit tests using repository source.
- Editable extension or dependency installations.
- A wheel test that forcibly replaces the version pip selected.
- Sphinx exit code zero with `FOUND 0 command(s)`.
- Successful index URL validation without loading extension commands.
- A direct wheel install relying on a private or local dependency unavailable to
  the documentation publisher.
- A direct wheel install presented as proof that the public index works.

## Failure interpretation

| Symptom | Likely cause | Required action |
| --- | --- | --- |
| Missing dependency enum, class, method, or module | Minimum dependency is too old, or required package is unpublished | Publish dependency, raise minimum, rebuild extension |
| `FOUND 0 command(s)` with load warning | Extension import failed and generator swallowed the error | Fix import/dependency and require a positive command count |
| Commands load but XML has no `clicommand` nodes | Refdoc discovery or help registration is incomplete | Check command source classification and help registration |
| Missing-command-example linter fails | Public commands lack examples | Add examples to extension help |
| Wheel URL check fails | Asset is absent, private, renamed, or stale | Publish an immutable public asset and update release metadata |
| Staged test passes; published test fails | Registry dependency skew or unavailable dependency | Correct publish ordering and constraints |
| Public registry passes; publisher resolution fails | Dependency version is not available to the publisher | Confirm publisher availability before registering the release |
| Direct wheel install passes; name install fails | Public index entry is missing, stale, or not propagated | Fix or wait for the index before claiming customer availability |

## Release ordering for coordinated packages

1. Finalize compatible versions and dependency ranges.
2. Build and validate candidate wheels together.
3. Publish dependencies.
4. Verify exact dependency versions are publicly resolvable.
5. Publish the validated extension wheel requiring those versions.
6. Validate the exact published extension with normal dependency resolution.
7. Generate and verify reference documentation.
8. Submit the Azure CLI extension-index release.
9. Install the extension by name from the merged public index.