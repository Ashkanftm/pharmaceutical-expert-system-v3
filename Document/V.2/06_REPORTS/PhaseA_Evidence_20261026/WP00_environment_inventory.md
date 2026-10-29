# WP-00 clean environment baseline record

Scope: read-only workspace/environment inventory and source identity evidence. No app implementation.

Acceptance: exact scope and source boundary, tool versions, repository identity/revision, dependency manifests, harness/commands, safe exclusion policy, path/size/hash snapshot and successful reread, authority and permissions evidence.

Observed: root is not a Git repository (git rev-parse exit 128); nested snapshot `.git` is not root identity. Git 2.55.0.windows.5, Node v24.21.0, npm 11.19.0 via npm.cmd. Python launchers failed with access denied. Root contains governance, source baseline, reports, change control, archives, snapshot, owner files and tools. No app manifest/lock/test harness established by bounded search.

Dependency policy: install nothing until approved stack, lockfile, registry/source, integrity and license policy are recorded. Pin direct/transitive dependencies and preserve hashes.

Test strategy: select harness only after stack/scope approval; deterministic local tests, simulated fixtures labelled, no untrusted scripts until reviewed; preserve exact command, environment and result.

Exclusions: `.env` and secret contents, credentials, generated/cache/binary artifacts, archive internals not verified, protected/original records unless read-only. No full source snapshot manifest completed because reliable bounded inclusion/exclusion enumeration was not available.

Risks/dependencies: S0-G0 authoritative reconciliation; archive source decision; owner/custodian scope; effective access boundaries; candidate and dependency manifests.

Status: NOT ACCEPTED; evidence incomplete.
