# PA-00B-011 Environment and Reproduction

Observed environment: Windows PowerShell 5.1; .NET System.IO.Compression and System.Xml available; Git 2.55.0. Python/py launcher invocation has failed in prior recorded attempts and is not relied upon. No application dependency manifest or lockfile was identified in the documentary snapshot. The prior target V.2 Git query found no repository; the separate snapshot repository is the documentary revision.

Reproduction: use the preserved PowerShell/.NET ZIP/XML method described in ECR-PA-00B-011. Recompute the package hash with Get-FileHash SHA256; compare all snapshot hashes against the sorted manifest; check Git HEAD and clean status. The source archive remains a read-only input.

Excluded: credentials, secrets, .env values, caches, transient logs, generated runtime state and parent-project Git metadata. This is documentary evidence, not an executable release or application runtime reproduction.
