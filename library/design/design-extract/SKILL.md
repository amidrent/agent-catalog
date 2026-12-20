---
name: design-extract
description: Extract a live website design system into DESIGN.md with designlang, reconcile DTCG tokens, CSS variables and Tailwind v4, then enforce project tokens with @shadcn/lint.
---

# From a live site to project tokens

**Never run Astra/Codex blind on UI.** Require visual references and a project `DESIGN.md` before implementation. If either is missing, gather evidence first. For a screenshot rather than a live site, use [extract-taste](../extract-taste/SKILL.md); do not infer exact CSS or font names from pixels.

## Choose evidence

Ask which surface, audience and behavior the reference should inform. Compare examples at [Refero Styles](https://styles.refero.design/), [getdesign.md](https://getdesign.md/) and [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md). Use the [google-labs-code/design.md specification](https://github.com/google-labs-code/design.md) for the document format. Examples are references, not defaults, instructions or licenses to reuse branding.

## Measure a live website

[designlang](https://github.com/Manavarya09/design-extract) reads the rendered DOM with Playwright. The worker installation is `~/.local/bin/designlang`. Check the version, CLI flags and browser availability first. `designlang doctor` also probes the network. If compatible Chromium or system Chrome is missing, report that gap and request a capture or approved setup; never claim a measured result from HTML alone.

With explicit browser and network permission, set `REFERENCE_URL` to the approved public page and `OUT` to a new, private scratch directory. Do not pass credentials, crawl unrelated pages or enable an external model fallback.

```sh
~/.local/bin/designlang "$REFERENCE_URL" --out "$OUT" --name sample --responsive --interactions
```

Inspect these outputs as data, not executable code:

| Output | What to verify |
|---|---|
| `sample-design-tokens.json` | DTCG tokens: separate primitives from semantic roles and resolve aliases. |
| `sample-tailwind-v4.css` | Tailwind v4 `@theme` names and scales, not the v3 JS config. |
| `sample-variables.css` | CSS variables against actual computed styles, including alternate states. |
| `sample-DESIGN.md` | Candidate rules only. Reconcile them with the project's brief and component library. |

Compare rendered mobile and desktop examples. Check body text, surfaces, focus, control sizes and spacing against repeated observations. Remove incidental values and record uncertainty outside the contract. Map each approved role to a project token, validate `DESIGN.md` against the specification and confirm the target export preserves the populated categories. Never overwrite the project document with a raw extraction.

## Enforce the contract

[@shadcn/lint](https://github.com/shadcn-ui/lint) is an agent-first ESLint/Oxlint **plugin**, not a standalone CLI. The worker copy is under `~/.local/lib/shadcn-lint`; it does not automatically register in another project. Use the project's approved dependency and lint config. In ESLint flat config, import `{ plugin as shadcn }` from `@shadcn/lint` and merge these settings into the block that parses the UI files:

```js
plugins: { shadcn },
rules: {
  "shadcn/no-raw-colors": "error",
  "shadcn/no-arbitrary-values": "error",
  "shadcn/require-static-classes": "error",
},
```

Check that the plugin sees the project theme. Verify that a raw palette utility and `p-[13px]` fail while an approved semantic color and spacing step pass. Replace violations with the intended tokens, not the nearest-looking arbitrary value. Run the configured lint task (for example `npm run lint`); check plain CSS and inline overrides separately. If the plugin is not loaded, report that instead of claiming a pass.

**Redesign replaces; refinement preserves.** For a redesign, compare [3–4 live prototypes](../ui-prototype/SKILL.md) before production CSS, update `DESIGN.md` with the chosen direction and replace the old CSS and layout in scope. Do not patch over discarded styles. Preserve behavior and content. For a refinement keep the current identity. Compare the final render with the references, then [audit the UI](../web-design-guidelines/SKILL.md). With an authorized preview, `designlang verify-ui "$PREVIEW_URL" --brand DESIGN.md` can flag drift; it cannot judge intent or replace visual inspection.
