# Chapter content standard

[日本語](../ja/maintainers/CONTENT_STANDARD.md) · [Documentation](../README.md)

## 1. Principles

Write each chapter so readers can follow the design decision on a first pass and return to assumptions or equations as needed. Connect API operations, assumptions, typical failures, observation methods and rejection criteria in one account. A feature list alone is insufficient. Use English for the application and chapters. Maintain the [Japanese edition](../ja/CHAPTERS.md) separately.

In the Japanese edition, use polite Japanese (です・ます調) for guidance, operating instructions and exercises. Concise declarative Japanese (である調) or noun phrases are acceptable for definitions, requirements, mathematical claims and design constraints. Keep one style per paragraph. Edit subjects, modifiers and terminology for natural phrasing as well as sentence endings.

## 2. Chapter structure

Make each chapter readable in this order.

1. **Question.** Describe the failure and the design issue to decide.
2. **Explanation.** Connect boundaries and decision criteria to concrete examples and failures.
3. **Experiment design.** Decide in advance what changes, what stays fixed and what constitutes failure.
4. **Design experiment.** Separate single-input control, fixed comparisons and optional live runs by purpose.
5. **Reference implementation.** Identify the source files, interface and tests that demonstrate the decision.
6. **Evaluation.** Distinguish observations, interpretation and limits of applicability.

Show the main problem, decision, examples and failures by default. Keep design rationale, formalization, assumptions, invariants, vocabulary, experimental validity and implementation exercises available as expandable details. Each chapter must stand alone.

### Explanations and diagrams

- Open each section with its question and the decision needed for the next experiment.
- Make headings and opening summaries convey the problem, decision and experiment to readers unfamiliar with the terminology.
- When a technical term is necessary, give a plain-language question or explanation first and put the term in parentheses. Avoid headings made solely of undefined abbreviations or untranslated terms.
- Introduce concepts as the running example encounters a problem. Avoid an opening list of abstractions.
- Use a diagram only if it shows an order, boundary, state transition or division of responsibilities more concisely than prose.
- Keep one level of abstraction per diagram. Give arrows one consistent meaning, such as execution order, data flow or state transitions.
- Immediately before or after a diagram, explain in one sentence what the separation lets readers observe or verify.
- Use tables to compare conditions or judgments with fixed labels. Use arrow diagrams for sequences, causal links or state transitions.
- Where table columns break on narrow screens, present the same information as a definition list or vertical sequence.
- Display natural numbers for chapters and steps. Do not pad them with zeros as in `第01章` or `01`.

### Connecting theory to examples

- **Ontology.** Define the subject as observable states, events and relationships. Avoid attributing human traits to internal model behavior.
- **Epistemology.** Explain what observations support, measurement error, unobserved cases and conditions that would refute a claim.
- **Normative reasoning.** Identify losses, permissions, responsibilities and affected parties. Technical metrics alone cannot settle the decision.
- For each conceptual question, identify a consequence for data structures, validation, state transitions or operational rules.
- Trace examples through input, boundary conditions, processing, observations and the final decision. Restating an abstraction is insufficient.
- A reader should be able to follow the problem, boundary, experiment and implementation without relying on previous chapters.

### Equations

- Write TeX in `analyticalFrame.formalization[].tex`. Do not substitute Unicode superscripts, subscripts or operators.
- Wrap variables, subscripts, operators and quantiles in inline `\(...\)` in prose. Avoid plain-text substitutes such as `σ²`, `C>1` and `p95`.
- Name each equation in the language of the chapter. Explain its variables, relationships and use in a design decision.
- Render TeX to HTML and MathML with KaTeX. Edit formulas in the chapter data first, then copy the exact TeX into the corresponding math blocks in the Japanese edition. The documentation test checks the sequence of formulas and reference URLs in each chapter.
- Fail validation for expressions KaTeX cannot parse in strict mode. Do not create image versions or manually maintained alternatives.
- Omit equations added merely to suggest rigor when they cannot be related to an observation method, conditions and limits.

### Handbook display

- Use the handbook as an index comparing the eight problems and questions. Avoid reproducing chapter text there.
- Link the list to each chapter and provide a return path.
- In `supports`, identify the claim or implementation boundary supported by each reference.
- Show reference URLs as clickable external links.
- Render summaries from chapter JSON without creating a separate handbook text.
- Register only existing files as implementation references. Keep planned features and exercises separate.

### Implementation exercises

- Begin with a reference implementation that passes its checks. Do not ask readers to fill gaps in unfinished application code.
- Strengthen one design decision. Specify target files and the contract to change.
- Explain the procedure and identify security boundaries and invariants to preserve, along with claims the exercise cannot support.
- Ask readers to add relevant normal, boundary and failure cases to tests.
- Give commands runnable from the repository root. Use `uv run` for Python.
- Define completion through observable external contracts, state transitions and test results. Writing code alone is insufficient.
- Separate extensions from required work. Use them to explore another decision or measurement limitation.

## 3. Experiment requirements

- Change one independent variable per experiment.
- Apply identical cases to the baseline and candidate.
- Include deliberately failing inputs as well as successes.
- Keep critical failures visible alongside averages.
- Distinguish model output from application guarantees in the interface.
- Record model name, input, settings, usage, latency and date and time.
- Preserve earlier results when a rerun differs.
- Specify the unit of analysis and population to which results should generalize.
- Decide sample size, case composition and repetition count before making the change.
- Fix the adoption or rejection rule before observing results.
- Identify at least two threats to internal and external validity.
- Identify at least two properties that passing cannot establish.

### Evaluation suite

- Provide one fixed baseline, at least two candidates and at least three fixed cases per chapter.
- Include relevant normal, boundary and critical failure cases. Apply the same set to baseline and candidates.
- Before observing results, fix the critical failure rules, cost cap, latency cap and required improvement on the server.
- Return expected and observed results and severity for each case alongside the overall pass rate.
- Never describe comparative cost or latency units as API charges or measured time.
- Do not generalize fixed-case passes to unregistered inputs or live model quality.

## 4. Claims and wording to avoid

- Avoid claiming a model internally understood, remembered or decided something.
- Framework adoption alone does not establish increased capability.
- Self-reported confidence does not give the probability that a claim is true.
- Do not present multiple agents as inherently superior to one.
- A citation alone cannot establish that a claim is supported.
- If a person must check something, name the accountable party, authority and evidence needed.
- Avoid repeated rhetorical contrasts in a chapter.
- Avoid adjectives such as “advanced,” “comprehensive,” “robust” and “essential” without verification criteria.
- Avoid restating one claim in the introduction, bullets and conclusion to add length.
- Let the evidence determine how many points to cover. Do not mechanically match list counts or sentence lengths.
- Use headings that name the subject, operation, observation or decision condition. Avoid abstract slogans as headings or quotations.

## 5. Code comments

Supplement docstrings and type names with brief comments where the code leaves the reason for a security boundary, transition, ordering constraint or failure response unclear. Avoid paraphrasing operations. Omit the final Japanese full stop from comments and docstrings.

Divide Python, TypeScript and TSX runtime modules by responsibility, reason to change, dependency, state lifecycle and test boundary. Line count is only a weak signal of complexity. Keep related content data, display and validation together where possible.
