# Spec Delta

## MODIFIED Requirements

### Requirement: Safe runtime artifact resolution

Artifact resolution SHALL use a verified installed plugin root from the agent's current native evidence. Each returned path SHALL resolve within that root directory, including after resolving symbolic links and traversal segments. Missing roots, escaping paths, unavailable plugins, and stale exact-revision references SHALL return explicit unresolved or rejected results. Available catalog entries alone SHALL NOT be treated as installed artifact providers.

#### Scenario: Escaping extension result

- **WHEN** an extension returns a path whose resolved target lies outside the verified plugin root
- **THEN** Zuat rejects that path and does not expose or ingest the external contents

#### Scenario: Plugin root moves

- **WHEN** a plugin revision remains installed but its native runtime directory changes
- **THEN** a fresh resolution uses the current verified root without depending on a persisted runtime path

#### Scenario: Stale revision reference

- **WHEN** a contribution reference targets version A but the installation now contains version B
- **THEN** exact resolution reports the stale reference rather than returning B's contents as A

#### Scenario: Plugin root replaced during lookup

- **WHEN** an artifact locator returns the root itself after a regular file replaces the installed directory
- **THEN** Zuat reports `unsafe-artifact-path` and returns no effective paths
