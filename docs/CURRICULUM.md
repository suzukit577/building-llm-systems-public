# Curriculum and design background

[日本語](ja/CURRICULUM.md) · [Documentation](README.md)

## Audience and purpose

Building LLM Systems explores which checks developers should implement in code when using a language model. Each chapter includes an experiment and a reference implementation.

Basic Python and web API experience is enough. No machine learning background is required. The designs are examples to examine. Each chapter distinguishes what an experiment established under its conditions from what remains unknown.

## The question behind the chapters

When model output cannot be used as received, what should the application own?

| Responsibility | What to check |
| --- | --- |
| Observation | Can we record inputs, outputs, evidence, state, usage and causes of failure? |
| Evaluation | Can we check contracts, task completion and critical failures against criteria set in advance? |
| Control | Can the application decide permissions, budgets, stopping, retries and storage outside the model? |

## Eight design questions

Each chapter stands alone. In sequence, they move from accepting one response to deciding whether to continue operating a system.

| Chapter | Design question | Application responsibilities |
| --- | --- | --- |
| 1. Probability, sampling and uncertainty | How do we test different outputs from identical inputs? | Run conditions and observation records |
| 2. Contracts and evaluation | When can we accept well-formed output? | Syntax, meaning and evidence checks |
| 3. Context, memory and state | What should we save and include in the current input? | State, selection, compression and deletion |
| 4. Retrieval and evidence | Which claims do the retrieved results support? | Provenance, period of validity and claim mapping |
| 5. Tools and side effects | Whose authority permits an external operation? | Authorization, approval, idempotency and audit |
| 6. Agent loops and control | When should iteration stop and where can it resume? | Budgets, terminal states and checkpoints |
| 7. Collaboration and handoffs | Did dividing work actually reduce failures? | Role contracts, typed handoffs and comparisons |
| 8. Production operations and human judgment | Who decides whether to release or stop? | Evidence for the decision, accountable people, staged rollout and recovery |

## Suggested reading order

The central question stays the same as the scope grows from individual outputs to operational decisions. Each stage adds observations, evaluations or controls needed to answer questions left open by the previous stage.

| Stage | Chapters | What to examine | What follows |
| --- | --- | --- | --- |
| Observe output and define acceptance | 1–2 | Distinguish variation, complete and incomplete responses, format and content checks. | Acceptance also depends on the state and evidence used. |
| Manage input state and evidence | 3–4 | Trace the selection and assembly of stored information and the links between retrieval and claims. | Even a well-supported proposal needs separate authorization to act. |
| Control actions and iteration | 5–6 | Separate proposal, authorization, approval and execution. Identify who owns budgets, stopping and resumption. | Dividing work adds responsibility for handoffs and failures. |
| Evaluate collaboration and operations | 7–8 | Examine handoff contracts, quality and cost comparisons and evidence for release or shutdown. | State what the fixed conditions established and what needs checking in use. |

Each conclusion specifies which inputs a rule accepts and how far that acceptance extends. Compare baseline and candidate on the same cases. Along with any reduction in critical failures, examine overrejection of valid inputs, incremental cost and latency. Mark unmeasured quantities as such.

Distinguish a single-input control experiment, computed fixed results, assumed `declared` results and live observations. In particular, Chapter 7 does not test the effects of running multiple agents. Results on registered cases cannot predict performance on unfamiliar inputs or after model updates.

This sequence connects the chapters without adding a cross-chapter evaluation job or a separate screen. Maintain chapter text and experiments in the existing content layer. The [project handoff](maintainers/PROJECT_HANDOFF.md#next-steps-and-completion-criteria) tracks review order and outstanding work.

## Inside a chapter

1. **Question.** Identify the current state, problem and decision.
2. **Explanation.** Follow the process, main theory, concrete examples and failures.
3. **Experiment design.** Choose what to vary, what to hold fixed and when to reject the design.
4. **Experiment.** Observe Python rules, fixed comparisons and optional live runs separately.
5. **Reference implementation.** Read the decision logic and tests.
6. **Evaluation.** Distinguish observations, checks of understanding and limits of applicability.

Expand the supplementary material on ontology, epistemology, normative reasoning, equations, detailed terms and implementation exercises after the main explanation to examine assumptions or implementation more closely.

## Three kinds of experiment

| Experiment | Data and connections | What you can check |
| --- | --- | --- |
| Single-input control | Fictional input, offline | How Python rules process one input |
| Fixed-case comparison | Fictional cases per chapter, offline | Whether the candidate reduces failures on registered cases |
| Repeated model calls | Ollama or OpenAI API with local SQLite storage | Differences in status, output, usage and latency across one to five calls in one batch, plus chapter-specific checks |

Fixed costs and latencies are relative values. They do not represent API prices or elapsed time. Passing registered cases cannot establish performance on unregistered input or the real distribution of use.

## Mathematics and philosophy

Equations make the relationship between a subject and its observable quantities precise. Each includes notation, assumptions, design use and limitations.

- **Ontology** asks which states, events and relationships represent the subject.
- **Epistemology** asks what observations establish and where generalization fails.
- **Normative reasoning** asks which losses, permissions and responsibilities guide the choice.

Tie the analysis to examples, fixed cases and specific responsibilities in code before drawing conclusions.

## References

- [OpenAI SDKs and CLI](https://developers.openai.com/api/docs/libraries)
- [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk)
- [MIT OpenCourseWare: Discrete Stochastic Processes](https://ocw.mit.edu/courses/6-262-discrete-stochastic-processes-spring-2011/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- [Google SRE: Embracing Risk](https://sre.google/sre-book/embracing-risk/)

## Follow one claim through Chapters 4–7

Try [a ¥9,000 rail ticket](GETTING_STARTED.md#travel-claims). In Chapter 4, find the policy in force on the travel date. In Chapter 5, decide who may approve the claim. In Chapter 6, interrupt the run and inspect what survives. In Chapter 7, decide whether four roles justified their extra time. Use Chapter 8 to ask what evidence is still missing before anyone could rely on the system.
