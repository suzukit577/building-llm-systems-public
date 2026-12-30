# Documentation standard

[日本語](../ja/maintainers/DOCUMENTATION_STANDARD.md) · [Documentation](../README.md)

This standard applies to all current Building LLM Systems documentation. Use it to review new documents, updates accompanying code changes, generated materials and portfolio descriptions.

## 1. Audience and layout

Choose one main audience per document.

| Category | Location | Purpose |
| --- | --- | --- |
| Portfolio entry | `/README.md` | Purpose, implementation evidence, representative decisions and quick start |
| Navigation | `/docs/README.md` | Find current documents by task |
| Reader guides | `/docs/*.md` | Setup, curriculum, architecture, security and quality |
| Maintainer guides | `/docs/maintainers/*.md` | Standards, policies and handoff |
| Compliance evidence | `/docs/compliance/*.md` | Dated inventories, licenses and vulnerability decisions |
| Japanese editions | `/docs/ja/` | Japanese overview, index and corresponding guides |
| Generated artifacts | `/output/<format>/` | Distributable files regenerated from their inputs |

Maintainer and compliance documents are also public in a public repository. Exclude secrets, customer names, credentials and nonpublic request IDs.

## 2. Required navigation

- Link the root README to `docs/README.md`.
- Link the documentation index to every current Markdown document under `docs/`. Link the Japanese index to all Japanese editions.
- Put new documents in the appropriate directory and add them to the index in the same commit.
- Use relative links. Update incoming references in the same commit when moving a document.

## 3. Where to edit each topic

Avoid maintaining the same details in multiple places. A summary may link to the document that explains the details.

| Topic | File to consult or update |
| --- | --- |
| Purpose and implemented features | `README.md` |
| Setup and local data | `docs/GETTING_STARTED.md` |
| Background and chapter organization | `docs/CURRICULUM.md` |
| Runtime boundaries and records | `docs/ARCHITECTURE.md` |
| Trade-offs and framework choices | `docs/ENGINEERING_DECISIONS.md` |
| Security and data handling | `docs/SECURITY.md` |
| Latest verification and limitations | `docs/QUALITY.md` |
| Exact dependency versions | `package.json` and lockfiles. The inventory records a particular date. |
| English chapter text and formulas | `src/building_llm_systems/content/chapters.json` |
| Japanese chapter text | Edit both the [reading edition](../ja/CHAPTERS.md) and the app text in `frontend/src/chapters.ja.json` alongside the English text. Keep control labels in `frontend/src/messages.ja.json`. If a condition, formula or source differs, check the chapter data against the implementation and cited reference, then correct the affected edition. |

## 4. Portfolio descriptions

- Explain how the handbook, experiments and reference implementation support the design of observable, testable and controllable software around uncertain, fallible models.
- Connect assumptions, observations, failures and limitations to repository evidence. Avoid presenting an established methodology, a unique solution or a production guarantee.
- Do not describe the project as a personal learning project or learning log.
- Reserve “learning” for reader activities such as reading, experimentation and implementation exercises.
- Distinguish implemented behavior, exercises, plans and past implementations.
- List only frameworks imported by the source in the technology stack.
- Give the verification date or relevant file for test counts, audit results, model names, versions and retention periods.
- Avoid unconditional guarantees such as “secure,” “production-ready” and “complete.”
- Recapture screenshots from the current UI. Exclude secrets, local paths and development indicators.
- Preserve unverified items as limitations in the quality record.

## 5. README structure

Use this order as a starting point.

1. Project name and one-sentence purpose
2. Evidence from the current UI
3. Problem and approach
4. Implemented features
5. Architecture and engineering decisions
6. Chapters
7. Quick start
8. Quality evidence and limitations
9. Documentation links
10. License

Keep internal handoffs, long dependency tables and full setup instructions outside the README.

## 6. Writing conventions

- Give each paragraph one topic. Make headings specific enough to locate information.
- Write the root README and primary reader, maintainer and compliance guides in English. Link each to its Japanese edition under `docs/ja/` and back. Use `docs/ja/README.md` for the project overview and `docs/ja/index.md` for the documentation index.
- In the Japanese overview, teaching materials and detailed guides, write headings, table headers, steps and decision rationales in Japanese.
- Preserve official project names, identifiers, API and standard names and source titles in English where appropriate.
- In Japanese, introduce technical terms in Japanese first. Include English on first use only where needed. Format English identifiers as `code style` or Japanese followed by the English term in parentheses.
- Describe observable behavior and trade-offs directly. Avoid promotional adjectives and repeated rhetorical contrasts.
- Avoid repeating a claim in the introduction, list and conclusion. Link a summary to the detailed explanation.
- Do not add content merely to equalize item counts or sentence lengths. Let facts and issues determine the list.
- Avoid abstract slogans and decorative quotations. Use headings that identify a process, observable quantity or decision condition.
- Define notation, assumptions, design use and limits for each formula. Mathematical notation does not increase the scope of a guarantee.
- Use inline TeX `\(...\)` for symbols in prose to preserve the same glyphs and subscripts as displayed equations.
- Reserve numbered headings for long-lived specifications. Omit them in short guides.
- Use uppercase snake case for current document filenames except `docs/ja/index.md`. Use lowercase kebab case for assets.
- Use the retired name `workshop` only in historical explanations.

## 7. Updates by type of change

| Change | Required documentation work |
| --- | --- |
| User-visible behavior | Check the README summary, relevant guides and screenshots. |
| Routes, records or data flow | Check architecture and security. |
| Chapter content | Check curriculum, content tests, handbook and chapter pages. |
| Dependency or model | Check decisions, security, inventory and compliance records. |
| Tests or operational evidence | Update dates and results in the quality record. |
| New document | Choose the appropriate directory and update the index. |
| Retired document | Redirect links and record the reason for removal so it is traceable in Git history. |

## 8. Automated checks and review

`tests/documentation.test.ts` checks required documents, index entries, relative links and retired paths. Review this standard directly as well. Automated checks cannot fully assess writing quality or duplication of information.
