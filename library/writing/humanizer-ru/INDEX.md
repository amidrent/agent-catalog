# Humanizer-RU (primary Russian prose editor)

- [Catalog guide](SKILL.md)
- [Local editorial overrides](edit-log.md)
- [Catalog metadata](catalog.json)

## Reviewed sources

- [MIT license and attribution](vendor/LICENSE)
- [Upstream workflow](vendor/skills/humanizer-ru/SKILL.md)
- [Upstream edit log template](vendor/skills/humanizer-ru/edit-log.md)
- [Pattern catalog (67 RU patterns)](vendor/skills/humanizer-ru/references/catalog.md)
- [Audit mode](vendor/skills/humanizer-ru/references/audit.md)
- [Argument checks](vendor/skills/humanizer-ru/references/argument.md)
- [Chat wrapper rules](vendor/skills/humanizer-ru/references/chat-wrapper.md)
- [Review guide](vendor/skills/humanizer-ru/references/review.md)
- [Scanner guide](vendor/skills/humanizer-ru/references/scan.md)

## Offline scanner scripts (CLI only, no MCP)

- [CLI scanner](vendor/skills/humanizer-ru/scripts/scan.py)
- [Scripts package](vendor/skills/humanizer-ru/scripts/__init__.py)
- [Metrics package](vendor/skills/humanizer-ru/scripts/humanizer_metrics/__init__.py)
- [Burstiness metrics](vendor/skills/humanizer-ru/scripts/humanizer_metrics/burstiness.py)
- [Editorial readiness](vendor/skills/humanizer-ru/scripts/humanizer_metrics/editorial.py)
- [Fact lock extractor](vendor/skills/humanizer-ru/scripts/humanizer_metrics/facts.py)
- [Lexical diversity](vendor/skills/humanizer-ru/scripts/humanizer_metrics/lexical.py)
- [Markdown masking](vendor/skills/humanizer-ru/scripts/humanizer_metrics/markdown.py)
- [Pattern markers](vendor/skills/humanizer-ru/scripts/humanizer_metrics/markers.py)
- [Unused MCP adapter](vendor/skills/humanizer-ru/scripts/humanizer_metrics/mcp_server.py)
- [Morphology stats](vendor/skills/humanizer-ru/scripts/humanizer_metrics/morphology.py)
- [Repeat detector](vendor/skills/humanizer-ru/scripts/humanizer_metrics/repeats.py)
- [Cleanliness score](vendor/skills/humanizer-ru/scripts/humanizer_metrics/score.py)
- [Structure stats](vendor/skills/humanizer-ru/scripts/humanizer_metrics/structure.py)
