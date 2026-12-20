# BSU teacher portal

- [Teacher workflow and confirmation steps](SKILL.md)
- [Portal sections and data formats](cabinet-map.md)
- [Individual plan guide](individual-plan-guide.md)
- [Lesson card guide](lesson-card-guide.md)
- [Public sources guide](public-sources.md)
- [Catalog metadata and offline operation](catalog.json)

Synced from `bsu-cabinet-skill` v0.3.0 (`8c2c4684da390c55333b41496dfacd600e0797e4`).

The catalog supports offline HTML parsing on both `worker` and `laptop`. Each host needs its own verified `bsu-dump` binding.
Run `catalog run bsu-cabinet parse -- sample.html` on a synthetic table and check the JSON headers and cell values.
If the tool is unbound, stop at `needs-binding`. Never install tools, sign in, or contact the portal during lookup or parsing.

Live portal work requires separate authorization, private credentials, and a valid session.
Preview each proposed change, obtain explicit owner confirmation, and verify the saved result by reading it back.
Keep credentials, portal data, and audit logs outside the repository.
