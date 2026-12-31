# Proposal

## Why

ZuAT can reuse ZPTF's GitJournal once ZPTF has extracted the journal mechanics that ZuAT relies on. Users must be able to upgrade and continue their existing history, including unresolved work, without coordinating two journals.

## What Changes

- Adopt the checked-out journal support from ZPTF's `extract-git-journal-core` through a private registration inside `gitcore/`. Keep `zuat.pub` and the optional CLI unchanged.
- Continue the selected registry in place. Preserve existing operation documents, IDs, sequence, profile trees, evidence, reversals and pending intent.
- Delegate Git publication, locking, event ordering, duplicate detection, index maintenance and durable pending records. Delete the replaced implementations once compatibility is verified.
- Keep discovery, normalization, redaction, ownership, conflict decisions, profile transitions, verification and native recovery in ZuAT. Only ZuAT can decide that a missing asset is gone or a mutation succeeded.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `git-profile-registry` gains an explicit continuity guarantee across upgrades for existing histories and interrupted operations.

## Impact

The integration affects private registry code, internal orchestration, package dependencies and lockfile, installation guidance, tests and the implementation boundary in OpenSpec configuration. Existing consumers keep their current calls. Upgrading requires a compatible private ZPTF build. No publication, change to another application's dependencies or live registry conversion is part of this work.
