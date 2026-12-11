# CU CLI [DEPRECATED]

<a id="deprecation-warning"></a>

> [!WARNING]
> **Deprecated: migrate to `azd ai cu`.**
>
> This `cu-cli` and its associated Azure CLI extension (`az cu`) are deprecated and will no longer be maintained except for security fixes. **All other future updates will be delivered exclusively through `azd ai cu`**, the new Azure Developer CLI (`azd`) extension.
>
> **[Get started with the new CLI at aka.ms/cu-cli](https://aka.ms/cu-cli).**
>
> Benefits of moving to `azd ai cu`:
> - **Faster command-line performance**, including cold starts and warm starts.
> - **Still open source.**
> - **Standard `azd env` support** to manage separate development, test, and production environments.
> - **More new features are planned** for `azd ai cu`.
>
> The instructions below describe the deprecated CLI. For the new CLI and migration guidance, visit **[aka.ms/cu-cli](https://aka.ms/cu-cli)**.

`cu` is the preview command-line interface for Azure Content Understanding in
Foundry Tools. Use it to provision the required Microsoft Foundry resource,
optionally deploy selected supported large language models (LLMs) and embeddings
models, configure Content Understanding defaults, analyze local files, manage
analyzers, and manage local configuration. Analyze inputs can also be supplied
as HTTPS or Azure Blob SAS URLs.

> [!IMPORTANT]
> CU CLI is in preview. Commands and package contracts may change before general
> availability.

## Quickstart

```bash
pip install cu-cli
export CU_ENDPOINT=https://<resource>.services.ai.azure.com/   # az login is enough (or CU_API_KEY=…)

# Uncomment the following to use a sample file
# curl -L https://raw.githubusercontent.com/Azure-Samples/azure-ai-content-understanding-assets/main/document/financial_table_and_chart.pdf -o doc.pdf

cu analyze doc.pdf                                             # Markdown → stdout
cu analyze doc.pdf --format both --output-file doc             # doc.md + doc.json from one call
```

`cu analyze` picks the analyzer by file type (`prebuilt-documentSearch` for documents) and
prints LLM-ready Markdown: text, tables, a document summary and a description of every figure.
`--format both` also writes the complete JSON, which keeps the page and bounding box of every
element. For an agent, write the outputs to files: it can `grep`/`head` the Markdown for the
parts it needs instead of loading the whole document into its context.

To point back to the source, add `--anchor-level coarse` (sections, tables, figures) or
`--anchor-level paragraph` (also paragraphs outside tables and figures). The Markdown then carries anchors such as
`<!-- cu-anchor: p3 -->`: a letter for the element type (`s` section, `t` table, `f` figure,
`p` paragraph) and its index in the JSON result, so `p3` is the fourth paragraph. Paragraphs
inside a table or figure are cited through that table or figure. `cu resolve` turns an anchor
into page, bounding box and text; `cu render` re-creates the Markdown from the saved JSON. Both
run locally, without calling the service.

| I want to… | Command | You get |
| --- | --- | --- |
| Read a document as Markdown | `cu analyze doc.pdf` | Text, tables, summary and figure descriptions. Default analyzer: `prebuilt-documentSearch`. |
| …and cite any paragraph later | `cu analyze doc.pdf --anchor-level paragraph --format both --output-file doc` | `doc.md` with an anchor per paragraph and `doc.json`, from one call. Both paths are printed on stdout. |
| Page + bbox + context of an anchor | `cu resolve doc.json p3 --around 1` | Page, bounding box (inches), text, and the block before and after. |
| Markdown again from the saved JSON | `cu render doc.json --anchor-level coarse` | The Markdown at any anchor level, without a new analysis. |
| Cheapest OCR + layout, no LLM | `cu analyze doc.pdf -a prebuilt-layout` | Markdown + tables, no summary or figure descriptions. `-a prebuilt-read` for text only. |
| Which fields are in here? | `cu analyze doc.pdf -a prebuilt-documentFields` | Key/value pairs proposed by the model. |
| Extract fields (invoice, receipt, ID…) | `cu analyze invoice.pdf -a prebuilt-invoice --format json` | Typed fields with confidence, bounding box (`source`) and span. See all [prebuilt analyzers](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/prebuilt-analyzers). |
| Extract *my* fields | `cu analyzer schema create --from-sample f.pdf …` → `cu analyzer create` | A custom analyzer. See [Create a custom analyzer](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#create-a-custom-analyzer). |
| Batch a folder | `cu analyze --source docs/ --format both --output-dir out/ --yes` | `NAME.result.md` and `NAME.result.json` per input in `out/`; every written path is printed on stdout, one per line. |

Audio and video give a timestamped transcript in the Markdown; cite by time there (`cu resolve`
is for documents and images). Once the output is written, `cu analyze` deletes the result on the
service, which would otherwise keep it for up to 24 hours (`--delay-delete` keeps it). No endpoint yet? See
[Install](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#install) and [Connect to Microsoft Foundry](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#connect-to-microsoft-foundry-and-check-setup).

## Content Understanding concepts

Content Understanding processes unstructured content, including documents,
images, audio, and video, into structured output for automation, analytics, and
search workflows. It is a Foundry Tool that you access through a Microsoft
Foundry resource in Azure.

The Content Understanding documentation uses these terms:

- A **file** is the input. It can be a document, image, audio file, video, or
  other [supported file type](https://learn.microsoft.com/azure/ai-services/content-understanding/service-limits#input-file-limits).
- An **analyzer** defines how Content Understanding processes a file and
  extracts content and structured fields.
- An **analyzer result** is the output from processing a file. It can include
  extracted Markdown content, structured fields, and modality-specific details.
- A **prebuilt analyzer** is a ready-to-use analyzer supplied by Content
  Understanding for common content extraction, search, and domain scenarios.
- A **custom analyzer** is an analyzer you define for your scenario. It uses a
  base analyzer for a content type and a field schema that describes the
  structured fields to extract.

CU CLI lets you configure a Microsoft Foundry resource, select an analyzer,
submit local files or HTTPS URLs, and save analyzer results without calling the
REST API directly.

Further reading:

- [What is Content Understanding?](https://learn.microsoft.com/azure/ai-services/content-understanding/overview)
- [Content Understanding terminology](https://learn.microsoft.com/azure/ai-services/content-understanding/glossary)

<a id="install"></a>

## Install [DEPRECATED]

> **[DEPRECATED]** These installation instructions are for the deprecated CU CLI, which will only receive security fixes. See the [deprecation warning at the beginning of this README](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#deprecation-warning) and migrate to [`azd ai cu`](https://aka.ms/cu-cli).

Requirements:

- Python 3.10 or later
- [Azure CLI](https://aka.ms/azcli) for login and resource discovery
- [Azure Developer CLI](https://aka.ms/azd) only when using `cu infra generate`

Install CU CLI in a virtual environment to keep its dependencies separate from
other Python packages. Activate the environment again in each new shell before
running `cu`.

On Windows using PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade cu-cli
cu --version
cu --help
```

On Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade cu-cli
cu --version
cu --help
```

macOS includes an unrelated system command named `cu`. Use the equivalent
`cu-cli` executable on macOS:

```bash
cu-cli --help
```

## Connect to Microsoft Foundry and check setup

> **[DEPRECATED]** These provisioning instructions are for the deprecated CU CLI, which will only receive security fixes. See the [deprecation warning at the beginning of this README](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#deprecation-warning) and migrate to [`azd ai cu`](https://aka.ms/cu-cli).

You need a Microsoft Foundry resource endpoint. LLM-based prebuilt analyzers and
custom analyzers also need supported LLM and embeddings deployments plus Content
Understanding defaults. If any of these are missing, follow the complete
[Microsoft Foundry provisioning guide](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/provisioning.md).

A CU CLI profile is local configuration for one Microsoft Foundry resource. It
stores the endpoint, authentication method, API version, and optional model
deployment mappings; it is not an Azure resource. For a ready resource,
configure the automatically available `default` profile. With Microsoft Entra
ID authentication:

```bash
cu profile set endpoint https://<resource-name>.services.ai.azure.com/
cu profile set auth_mode login
az login
cu doctor
```

Alternatively, use a resource key:

```bash
cu profile set endpoint https://<resource-name>.services.ai.azure.com/
cu profile set api_key <key>
cu doctor
```

The API key is redacted by `cu profile get` and `cu profile show`. `cu doctor`
checks the API version, endpoint, authentication, service connectivity, and
Content Understanding defaults. It exits nonzero when a required check fails,
so it can serve as a readiness gate.

## Use `cu` and `az cu` interchangeably

The standalone CU CLI and the Azure CLI extension are two frontends over the
same `cu-cli-core` operations. Install either frontend, or install both and move
between them for the same analyzer, analysis, defaults, profile, diagnostics,
and infrastructure-generation workflows.

Both frontends read and write the same `[cu]` profile settings in the active
Azure CLI configuration file (`~/.azure/config` by default, or the file under
`AZURE_CONFIG_DIR`). An endpoint, API version, default analyzer, active profile,
or model-deployment mapping saved with one frontend is immediately available to
the other. For example:

```bash
# Save the endpoint with the standalone frontend.
cu profile set endpoint https://<resource-name>.services.ai.azure.com/

# Use the same default profile with the Azure CLI extension.
az cu analyzer list --output table

# Change the default analyzer with the Azure CLI extension.
az cu profile set --key default_analyzer --value prebuilt-layout

# Use that setting with the standalone frontend.
cu analyze ./document.pdf
```

The command names and capabilities overlap, but frontend conventions differ:

| Standalone CU CLI | Azure CLI extension |
| --- | --- |
| Starts commands with `cu` (`cu-cli` on macOS). | Starts commands with `az cu`. |
| Supports standalone positional shortcuts and Rich/JSON output options. | Uses explicit options plus global Azure CLI `--output`, `--query`, and `--subscription`. |
| Uses the profile's `auth_mode` and can use a saved API key. | Always uses the active `az login` identity; shared API keys and `auth_mode` do not override Azure CLI host authentication. |

Run `cu <command> --help` or `az cu <command> --help` when translating a command
between frontends. Profile values are shared; authentication sessions are not,
so sign in with `az login` before using `az cu`. For Azure CLI-specific
installation and command examples, see the
[Azure Content Understanding extension README](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/packages/azure-cli-extension/README.md).

## Supported Content Understanding API versions

Content Understanding API version. Known versions: 2025-11-01 (GA) and
2026-06-01-preview (preview); any YYYY-MM-DD-preview version is also accepted.

CU CLI defaults to `2025-11-01`. Override the version with `cu profile set
api_version <version>`, the `--api-version` flag, or the `CU_API_VERSION`
environment variable; run `cu profile show` to see the active profile's
configured version.

The preview API adds capabilities beyond the GA version. CU CLI returns
result-based capabilities, such as document metadata and signatures, through
the normal analysis result without dedicated CLI options. Inline analysis is
the only preview capability that requires a new CU CLI option:
`cu analyze --inline` runs supported analysis synchronously and returns the
result directly instead of using the default long-running-operation (LRO)
polling flow.

```bash
cu analyze --inline --api-version 2026-06-01-preview document.pdf --analyzer prebuilt-layout
```

Save the preview version to a profile to avoid passing `--api-version` on every
call: `cu profile set api_version 2026-06-01-preview`. Pin to `2025-11-01` for
production workloads that don't need preview capabilities.

Further reading:

- [What's new in the `2026-06-01-preview` API](https://learn.microsoft.com/azure/ai-services/content-understanding/whats-new#july-2026)
- Run `cu analyze --help` for all analyze options.

## Use prebuilt analyzers

List the prebuilt analyzers available to the configured resource:

```bash
cu analyzer list
```

Start with the `prebuilt-layout` content extraction analyzer. It extracts text,
paragraphs, tables, figures, and document structure without requiring a language
model or embeddings model. `-a` is the short form of `--analyzer`:

```bash
# Generate Markdown from the analyzer result with the CU SDK's to_llm_input().
cu analyze ./document.pdf -a prebuilt-layout
```

Analyze a remote file with `--url` without downloading it through the CLI.
Quote URLs that contain SAS query parameters so the shell preserves `&` characters:

```bash
cu analyze --url "https://storage.example.net/container/video.mp4?sv=<version>&sp=r&sig=<signature>" \
  --analyzer prebuilt-videoSearch
```

Repeat `--url` for multiple URLs and specify `--output-dir` for their results.
`--url` cannot be combined with positional inputs, `--file`, or `--source`.
Positional URLs remain available as a standalone shortcut.

Remote inputs require HTTPS. Use a short-lived, read-only SAS and avoid placing
production SAS URLs in shared shell history. CU CLI removes URL query strings
from its status output and reports, while sending the original URL to Content
Understanding unchanged.

Markdown generated by the Content Understanding SDK's `to_llm_input()` helper is
the default output format. The helper formats field extraction results as
Markdown with YAML frontmatter so they can be used as generative AI model input.
Use `--format json` to return the complete analyzer result as JSON. See the
[Content Understanding SDK `to_llm_input()` helper](https://learn.microsoft.com/azure/ai-services/content-understanding/whats-new#april-2026).

`--anchor-level coarse|paragraph` adds anchors (`<!-- cu-anchor: p3 -->`) to the Markdown and
`--format both --output-file NAME` writes `NAME.md` and `NAME.json` from one service call.
`cu resolve` turns an anchor back into page, bounding box and surrounding text, and `cu render`
re-creates the Markdown from the JSON, both without calling the service:

```bash
cu analyze ./document.pdf --anchor-level paragraph --format both --output-file document
cu resolve document.json p3 --around 1
cu render document.json --anchor-level coarse
```

Without `--analyzer`, `cu analyze` uses `CU_DEFAULT_ANALYZER`, the profile's
`default_analyzer`, or — by file type — `prebuilt-documentSearch` for documents
and `prebuilt-imageSearch` / `-audioSearch` / `-videoSearch` otherwise. Once the
output is written, the result is deleted on the service; if that fails, a warning
names the operation id (the service deletes it after 24 hours anyway).

Domain-specific prebuilt analyzers, such as `prebuilt-invoice`, extract a
defined set of structured fields. They require the model setup described in
[Deploy models and configure defaults](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/provisioning.md#deploy-models-and-configure-defaults):

```bash
cu analyze ./invoice.pdf --analyzer prebuilt-invoice --format json
```

The command returns an analyzer result. Use `--format json` when you want the
structured result as JSON.

Analyze several files into one output directory. `--pattern` requires
`--source`, because a positional path can be either a file or a directory and
`--pattern` only makes sense once a directory is named explicitly:

```bash
cu analyze --source ./documents --pattern "*.pdf" --output-dir ./results
```

Each result is written under `./results` and keeps the input path relative to
`./documents`. For example, `./documents/invoice-01.pdf` produces
`./results/invoice-01.pdf.result.md`. Markdown results use the
`.result.md` suffix; `--format json` produces `.result.json` files instead, and
`--format both` writes both.

Further reading:

- [Prebuilt analyzers](https://learn.microsoft.com/azure/ai-services/content-understanding/concepts/prebuilt-analyzers)
- [Supported input files and service limits](https://learn.microsoft.com/azure/ai-services/content-understanding/service-limits#input-file-limits)
- Run `cu analyze --help` for input, output, overwrite, concurrency, and reporting options.

## Create a custom analyzer

A custom analyzer lets you define the structured fields needed by your
application. Its analyzer schema identifies a base analyzer for the content type
and includes a field schema that describes the field names, value types, and
generation methods.

Custom analyzers require supported model deployments and configured Content
Understanding defaults. Confirm the model-to-deployment mappings before creating
the analyzer:

```bash
# Show the Content Understanding defaults configured on the resource.
cu defaults show
```

If the required mappings are missing, follow
[Configure defaults manually](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/provisioning.md#configure-defaults-manually)
to configure them. Then generate a starter analyzer schema from a representative
file:

```bash
# Generate a schema from a representative document.
cu analyzer schema create \
  --from-sample ./invoice.pdf \
  --output-file ./invoice-schema.json

# Review and update the generated schema for your extraction requirements,
# then create the analyzer.
cu analyzer create --name invoice_v1 --schema ./invoice-schema.json

# Run the analyzer against the sample and summarize whether fields were returned
# and any confidence values supplied by the service. This is not an accuracy
# benchmark and does not compare the result with labeled ground truth.
cu analyzer test invoice_v1 ./invoice.pdf

cu analyze ./invoice.pdf --analyzer invoice_v1 --format json
```

Schema generation preserves existing files by default. Pass `--force` only when
you intentionally want to replace the selected `--output-file`.

Further reading:

- [Create a custom analyzer](https://learn.microsoft.com/azure/ai-services/content-understanding/tutorial/create-custom-analyzer)
- [CU CLI recipes](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/recipes/README.md)
- [Supported generative models](https://learn.microsoft.com/azure/ai-services/content-understanding/service-limits#supported-generative-models)
- Run `cu analyzer --help` for analyzer management and testing commands.

## Command overview

| Command | Purpose |
| --- | --- |
| `cu analyze` | Analyze local files or HTTPS URLs and return analyzer results. |
| `cu resolve` | Turn Markdown anchors into page, bounding box and text from a saved JSON result (offline). |
| `cu render` | Re-create the Markdown from a saved JSON result at any anchor level (offline). |
| `cu analyzer` | List, show, create, copy, delete, and test analyzers; create and validate local analyzer schemas. |
| `cu defaults` | Read or configure Content Understanding defaults that map models to deployments. |
| `cu profile` | Manage local CU CLI endpoint, authentication, API, and model settings. |
| `cu infra generate` | Generate an azd/Bicep project used to provision a Microsoft Foundry resource and configure Content Understanding. Run `azd up` to provision it. |
| `cu doctor` | Verify the active CU CLI profile, authentication, and model readiness. |
| `cu env-var` | Inspect supported environment-variable overrides. |

Every command provides examples:

```bash
cu profile --help
cu analyzer copy --help
cu infra generate --help
```

<a id="cu-cli-usage-guide"></a>

## CU CLI usage guide [DEPRECATED]

> **[DEPRECATED]** This usage guide is for the deprecated CU CLI, which will only receive security fixes. See the [deprecation warning at the beginning of this README](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/README.md#deprecation-warning) and migrate to [`azd ai cu`](https://aka.ms/cu-cli).

Use this README for installation, resource connection, and the first successful
analysis. For Azure provisioning, see the
[Microsoft Foundry provisioning guide](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/provisioning.md). For detailed
operational guidance, see the
[CU CLI usage guide](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/usage-guide.md). It explains:

- CU CLI profile resolution and environment-variable overrides
- safe batch previews, output handling, and machine-readable reports
- analyzer schema, lifecycle, testing, and cross-resource copy workflows
- Content Understanding defaults and troubleshooting

## Recipes

[CU CLI recipes](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/recipes/README.md)
provide task-focused, end-to-end
procedures with verification, troubleshooting, and rollback guidance. Current
recipes include:

- [Migrate schema-only custom analyzers from `2025-11-01` to `2026-06-01-preview`](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/recipes/migrate-schema-only-analyzers-2025-11-01-to-2026-06-01-preview.md)

## More information

- [Azure Content Understanding documentation](https://aka.ms/cu-doc)
- [Support](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/SUPPORT.md)
- [Contributing](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/CONTRIBUTING.md)

The standalone distribution is `cu-cli`. It depends on the separately built
`cu-cli-core` implementation package in this same product tree. `cu-cli-core`
is an internal implementation boundary for official CU command-line frontends;
install and use `cu-cli` rather than importing the core package directly.

## Telemetry

CU CLI adds `cu-cli/<version>` to the standard Azure SDK `User-Agent` header on
requests to the Azure Content Understanding service. Microsoft uses this
identifier to understand CU CLI adoption. CU CLI does not add customer content
or separate usage and analytics events to this telemetry.

To remove the `cu-cli/<version>` identifier, set `CU_TELEMETRY=off` (also
accepts `0`, `false`, or `no`) before running CU CLI. The Azure SDK continues to
send its standard `User-Agent` as part of service requests. See the repository
[data collection notice](https://github.com/Azure/content-understanding-toolkit#data-collection)
for more information.

## Use multiple profiles

If you work with multiple resources, create named profiles and either activate
one or select it per command:

```bash
cu profile create dev
cu profile set endpoint https://<dev-resource>.services.ai.azure.com/ --name dev
cu profile create prod
cu profile set endpoint https://<prod-resource>.services.ai.azure.com/ --name prod

cu profile set-active dev
cu analyzer list
cu analyzer list --profile prod
cu doctor --profile prod
```

See the [CU CLI profile usage guide](https://github.com/Azure/content-understanding-toolkit/blob/main/cu-cli/docs/usage-guide.md#cu-cli-profiles) for
profile resolution and environment-variable overrides.
