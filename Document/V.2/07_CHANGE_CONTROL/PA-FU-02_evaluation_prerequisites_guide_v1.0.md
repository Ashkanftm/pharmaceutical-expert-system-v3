# PA-FU-02 Evaluation Prerequisites — Plain-Language Guide

Record ID: PA-FU-02-EVAL-PREREQUISITES-2026-10-23-01
Version: 1.0
Status: REQUIREMENT EXPLANATION ONLY — no evaluation authorized
Authority: Owner request for detailed explanation; DCR-PA-FU-002
Purpose: Explain the information required to define and authorize a separate application evaluation

## What “application candidate” means

An application candidate is the one specific build that would be evaluated. A product or project name alone is not enough: source code, configuration, dependencies, models/providers, and data can change behavior. The evaluation must identify the exact candidate so another reviewer can tell what was examined and reproduce the same scope.

Example placeholders:

- Candidate name/build: [application name] / [release or build ID]
- Source identity: [repository revision or source archive ID]
- Source hash: [SHA-256 of source snapshot or release artifact]
- Configuration/dependency identity: [configuration hash], [lockfile/SBOM hash]
- If applicable: [model/provider/version], [prompt/policy/index/data snapshot IDs and hashes]

Record only components relevant to the acceptance criteria. Hashes bind evidence to exact bytes; they do not prove the candidate is correct or safe.

## Information needed before evaluation

| Needed item | Plain-language meaning | Example or placeholder | Why it is needed |
|---|---|---|---|
| Candidate identity | Exact build and all behavior-affecting inputs in scope | [candidate ID], [release], [source SHA-256], [config hash] | Prevents results from being attributed to a different build. |
| Test scope | Which approved acceptance IDs and measurable criteria IDs are in this run, and what is excluded | [AC-01, AC-10]; [EV-01, EV-10]; exclusions [IDs + reason] | Approved criteria are not all automatically in scope; explicit scope prevents unsupported claims. |
| Intended-use boundary | The task and user population the evaluation represents | [permitted use]; [not evaluated] | A result applies only to the stated use and conditions. |
| Environment | Exact operating system, runtime, dependency versions, hardware, network/services, permissions, and relevant settings | [OS/build], [runtime], [dependency lock hash], [service/model endpoint] | Environment changes can change output, reliability, privacy, and reproducibility. |
| Tasks and fixtures | Versioned cases, prompts, expected outcomes, labels, and data used | [fixture-set ID/version/hash], [case count], [sampling method] | A named, fixed set makes the evaluation repeatable and its coverage inspectable. |
| Data rights | Evidence that each dataset/fixture may be used for this purpose, with allowed storage, access, retention, and deletion | [owner/license/consent or contract], [permitted purpose], [expiry/retention] | Possession of data does not establish permission to use or retain it. Unknown rights must be resolved before execution. |
| Numeric methods and thresholds | Exact metric, calculation, aggregation, threshold, and treatment of missing/failed cases | [metric], [method], [minimum/maximum], [confidence/sample rule] | A measurable pass line must be chosen before seeing results; otherwise the evaluator could move the goalposts. |
| Evaluator | Named person or accountable role, competence, and relationship to implementation | [name/role], [relevant competence], [independent of candidate author: yes/no + rationale] | Shows who performed the work and whether independent assessment is needed. |
| Reviewer/acceptor | Named independent, domain, security, privacy, or other reviewer as required; separately named acceptance authority | [reviewer/role], [acceptor/role], [review scope] | Execution, independent assessment, and acceptance are different responsibilities. One person cannot count as an independent reviewer of their own work. |
| Execution authorization | Who permits which actions, on which candidate/environment/data, for what time and limits | [authorizer], [allowed actions], [resources], [start/stop conditions] | A test plan is not permission to access systems, data, or external services. |
| Evidence and stop rules | Where plans, logs, raw outputs, deviations, and results will be stored; when to stop | [controlled evidence path], [retention], [stop conditions] | Preserves an auditable result and prevents work from exceeding its authorization. |

## Criteria-specific thresholds to settle

The approved measurable-criteria register identifies threshold-dependent items. At minimum, record the applicable values and method for:

- **AC-10 retrieval:** required retrieval metric(s), query/task population, aggregation rule, and numeric minimum.
- **AC-12 workload:** workload definition, baseline, sample window, load/concurrency, and numeric target or tolerance.
- **AC-09 case-specific tolerances:** each case, measured quantity, units, allowed range/tolerance, and exception rule.
- **AC-17 / AC-18 quality:** quality dimensions, scoring rubric, minimum floor, aggregation, and allowed tolerance.

The current records do not supply all these numeric values. They must be set by the authorized decision-maker/evaluation owner with suitable technical or domain input, then recorded before execution. Do not infer a pass line from observed results.

## What the owner may delegate, and what must be evidenced

The owner may delegate, within the owner's actual project authority, preparation of the candidate inventory, test-plan draft, criterion mapping, environment description, fixture inventory, threshold proposal, evaluator selection, review coordination, and execution of a bounded work package. Delegations should name the delegate, scope, limits, and accountable acceptor.

Delegation does not replace evidence. Before execution, the record must still contain the exact candidate/version/hashes, test scope, environment, fixture/data identities and rights, predeclared thresholds and methods, evaluator/reviewer roles, permitted actions, evidence location, and stop conditions. These facts cannot be guessed or supplied after the result to make it appear reproducible.

Permission controlled by another data owner, service provider, system administrator, institution, contract, or applicable law must be evidenced from that source. This project delegation does not create those permissions. If rights or authority are uncertain, hold the affected activity.

Scientific-semantic or intended-use validation is separate from routine software acceptance. It needs a stated intended use, qualified domain reviewers, suitable evidence, and explicit authorization. No such validation is authorized by this guide.

## Fill-in authorization template

- Candidate/build:
- Source snapshot/revision and SHA-256:
- Configuration/dependency/model/provider/prompt/index identities and hashes, if applicable:
- Intended use and explicit exclusions:
- In-scope AC IDs:
- In-scope EV IDs:
- Environment:
- Fixture/task-set ID, version, hash, size, sampling method:
- Data owner/right basis and permitted purpose:
- Metric/method/aggregation and predeclared threshold for each applicable criterion:
- Evaluator and competence:
- Independent/domain/security/privacy reviewer and review scope:
- Acceptance authority:
- Execution authorizer and delegated scope:
- Allowed systems, data, network access, tools, and actions:
- Evidence path and retention:
- Stop conditions and escalation route:
- Separate scientific/intended-use validation authorization, if applicable:

## Present status

No candidate or complete evaluation package is identified in the current workspace. No tests were run. Evaluation remains BLOCKED until the required information is evidenced and a separate execution authorization is recorded.
