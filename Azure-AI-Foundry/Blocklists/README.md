# Community blocklists for AI guardrails (Microsoft Foundry and others)

[![Blocklists tests](https://github.com/traoreamara/Azure/actions/workflows/blocklists.yml/badge.svg)](https://github.com/traoreamara/Azure/actions/workflows/blocklists.yml)
[![Lists: CC0 1.0](https://img.shields.io/badge/lists-CC0%201.0-lightgrey.svg)](LICENSE-CC0)
[![Scripts: MIT](https://img.shields.io/badge/scripts-MIT-blue.svg)](LICENSE-MIT)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

*[Français](README.fr.md) · English*

**Free, tested, ready-to-import blocklists that add a first line of defence to your
LLM apps:** block prompt injection and jailbreak attempts, and stop API keys, secrets,
personal data, data-exfiltration links and destructive shell commands from leaking
through model output.

- Import into **Microsoft Foundry / Azure OpenAI** content filters with the portal upload
  button or one script, and reuse in any platform that accepts term or regex lists.
- 64 patterns in 5 lists, each one covered by automated tests (must-block and
  must-not-block samples).
- Public domain (CC0) lists, open to contributions: new patterns and false-positive
  reports are welcome.

> **Status: draft.** Patterns are tested against sample inputs (see below),
> but not yet on a live Foundry resource.

## Contents

| File | Topic | Apply to | Entries |
|---|---|---|---|
| `csv/prompt-injection-fr-en.csv` | Prompt injection and jailbreak (EN + FR) | Prompt (input) | 23 |
| `csv/secrets-credentials.csv` | API keys, tokens, private keys, passwords | Mainly output, optionally input | 18 |
| `csv/pii-universal.csv` | Personal data with a universal format: email, IBAN (all countries), Visa / Mastercard / Amex cards, international phone numbers (+country code) | Output | 6 |
| `csv/output-exfiltration.csv` | Exfiltration through Markdown/HTML rendering (tracking images, `<script>`, `javascript:`) | Output | 5 |
| `csv/dangerous-commands.csv` | Destructive commands for agents (`rm -rf /`, `curl \| sh`, `DROP DATABASE`…) | Output | 12 |

Country-specific formats (social security numbers, national phone numbers, ID
documents…) are deliberately left out: a per-country list only makes sense if it
covers every country, otherwise it gives a false sense of protection.

The `description` column of each CSV is written in French.

## CSV format

UTF-8, comma-separated, one header row:

```csv
pattern,isRegex,description
\b(AKIA|ASIA)[0-9A-Z]{16}\b,true,AWS access key ID
DAN mode,false,Jailbreak DAN
```

- `pattern`: the exact term or the regular expression.
- `isRegex`: `true` or `false`, same as the field of the same name in the Foundry API.
- `description`: documentation only, ignored on import.

The columns follow the Foundry API fields (`pattern`, `isRegex`). The format
expected by the portal's CSV import is not publicly documented: if the portal asks
for different columns, simply remove or rename them.

## Limits

According to Microsoft's documentation (December 2026):

- Up to 10,000 terms per blocklist in Foundry / Azure OpenAI; several blocklists can be attached to the same filter.
- Up to 1,000 characters per term in Foundry, **128** in Azure AI Content Safety. Every pattern here is 128 characters or less, so it works in both.
- List names: only `0-9 A-Z a-z - . _ ~`.
- Terms become active about 5 minutes after being added.
- Patterns are case-sensitive by default, so regexes start with `(?i)` when case should be ignored.
- Anchors `^` and `$` may misbehave in streaming, so they are not used.
- In Foundry, blocklists only apply to Azure OpenAI models.

## Import into Microsoft Foundry

The script is optional: the portal is enough for a one-off import.

### Option 1: portal (simplest)

In the Foundry portal, open **Guardrails + controls**, **Blocklists** tab, create a
list, then use the import button to upload the CSV file (or add terms one by one).
If the portal expects columns other than `pattern,isRegex,description`, adjust the
file header.

### Option 2: script (automation, CI/CD, several resources)

```bash
pip install azure-identity requests
az login
python3 tools/import_to_foundry.py \
  --subscription <ID> --resource-group <RG> --account <RESOURCE> \
  csv/*.csv
```

Add `--dry-run` to print the calls without sending anything. The script creates one
blocklist per file (named after the file) through the `raiBlocklists` API.

### Then: attach the lists to a content filter

In **Content filters**, edit or create a filter, enable the blocklists you want on
the **input** (prompt) and/or **output** (completion) side as shown in the table,
then assign the filter to your deployments.

## Tests and contributions

`tools/build.py` holds the source of every list, with samples that must be blocked
and samples that must not. It regenerates the CSV files and fails if a pattern is
longer than 128 characters, if a regex is invalid, or if a sample fails:

```bash
python3 tools/build.py
```

Tests use Python's regex engine. Foundry's engine is not documented: test in your
own resource before going to production.

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md) to propose a pattern,
report a false positive or add a list.

## Caveats

- A blocklist is a simple safety net, not a complete defence. Combine it with
  Prompt Shields, category filters and application-side validation.
- The PII and secrets lists may block legitimate use (customer support, technical
  documentation). Apply them to output first and watch for false positives.
- Secret samples used in the tests are fake.

## License

- Lists (`csv/`): [CC0 1.0](LICENSE-CC0), public domain, no conditions.
- Scripts (`tools/`): [MIT](LICENSE-MIT).

These licenses apply to this folder and, for its contents, take precedence over the
license at the root of the repository.

## Sources

- [Use blocklists, Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/use-blocklists)
- [Use a blocklist, Azure AI Content Safety](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/how-to/use-blocklist)
