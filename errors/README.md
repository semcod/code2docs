# Error Catalog — semcod/code2docs

Consumer error catalog required by `wellmanifest/logs` for `semcod/code2docs`.

## Operational Error Surface (`code2docs/`)

| Exception | Source | Summary |
| --- | --- | --- |
| `RuntimeError` | `code2docs/generators/code2llm_gen.py` | Raised when the `code2llm` generator subprocess fails (`result.stderr`). |
| `ImportError` | `code2docs/sync/watcher.py` | Raised when optional filesystem watching dependencies are not installed. |
| `AttributeError` | `code2docs/__init__.py` | Raised for unknown lazy module attributes. |

## Runbook Registration Rule

Whenever `semcod/code2docs` introduces a custom structured error code `{CODE}`, register it in this catalog with a matching `errors/{CODE}.md` runbook.
