# Design

## Context

`GitRegistry` currently combines private Git publication and indexing with profile operations, ownership evidence and native recovery. ZPTF's existing standalone journal starts a separate bare history. It cannot continue this checkout until `extract-git-journal-core` delivers the public checkout and explicit outcome paths. See the registry continuity scenarios in this change.

## Goals / Non-Goals

**Goals**

A caller continues using `zuat.pub` with a single selected registry. Each operation has one authoritative outcome. Existing operation IDs can still be used for lookup, recovery and forward reverts.

**Non-goals**

No agent-aware behavior moves into ZPTF. No second journal, new CLI surface, background scanning, bundle-store migration, automatic native retry or change to host authorization.

## Decisions

### Register the journal inside the private registry

Keep `gitcore/repository.py` as ZuAT's domain boundary. It creates a private `Registry(namespace="zuat")` and registers `GitJournal.checkout(...)` for the selected root. Use the public extension API only. Scope the handle and transaction to that registry. Root overrides must work without touching the user's ZPTF home or registering anything in a caller's registry. Preserve registry-free skill lookup.

Open the existing tree in place. Supply the original operation document names, ID format, private index and pending paths, lock location and authorized projection paths. Keep catalog, profiles, selected profile and projected agent files human-browsable. A fresh registry uses the same layout. Validate before writing and stop on inconsistent state. Running the old and new writers side by side would create ambiguous recovery and a second sequence.

### Keep meaning in ZuAT

| ZPTF GitJournal owns | ZuAT supplies or decides |
| --- | --- |
| Ordered publication, private Git commits, ID uniqueness and lookup | Existing event representation, stable IDs, force evidence and revert links |
| Lock lifetime, atomic document replacement, index validation and catch-up | Error translation, profile and catalog updates, folding asset evidence and artifact policies |
| Change comparison, deduplication and recording | Resolver selection, project scope, fingerprints, authority, completeness, redaction and permitted removals |
| Durable pending intent, interruption detection and matching completion | Preflight, verified result, whether evidence can be cleared, native rediscovery and explicit restoration |

Keep the application-specific fold in `gitcore/journal_index.py` and remove the generic index machinery it no longer owns. Preserve the existing encoding of full observations and deltas. Use the normalized evidence produced by `pub/observations.py` once per required check. Do not call public `status()` inside a journal observer, scan raw agent homes, store plugin sources or infer ownership from file presence. Only a complete scan can retire missing evidence in its own agent and project scope. Reading history remains passive.

### Use one command transaction

A profile switch first observes state and checks conflicts under the registry lock. A rejected preflight appends one rejected event. For a mutation, obtain the ID and persist sanitized intent before dispatch. Supply the verified result and final evidence to the same transaction. Preserve `success`, `rejected`, `partial`, `indeterminate` and `failed` even when public methods return normally. Only verified success selects a new profile. An observed outside edit may have its own observation ID.

Reuse the active transaction for nested operations. Keep pending update and plugin evidence available through restart until ZuAT has verified the correct native context. Match existing committed IDs before recovery to avoid duplicate completions. Preserve separate recovery and revert links where required. Never clear pending work solely because the journal opened.

### Consume a private build

Use the matching ZPTF checkout for local uv development and a built `zptf[git]` wheel for clean installation tests. Keep the dependency source project-relative for sibling checkouts and supply the matching private wheel alongside the ZuAT wheel for consumers. The checkout currently has no Git remote. Do not assume a public package, invent an upstream URL or embed a personal path in package metadata. Retain the direct GitPython dependency used by `utils/bundles/source.py` and reconcile its lock with the Git extra. Keep Click optional.

## Risks / Trade-offs

- A stale index can conceal external appends. Retain sequence validation, incremental catch-up, corruption recovery and the zero prior-document decode check on a fresh append.
- An incomplete scan can resemble removal. Test an external edit, partial scan and complete disappearance against one stable ID.
- Splitting publication and native verification can lose pending intent. Exercise abrupt exits before and after publication and recovery with an incorrect project context.

## Migration Plan

1. Build representative registries with the pre-change package in temporary homes. Record expected history, document bytes, selected profile, pending evidence and lookup results.
2. Run the ZPTF wheel against those fixtures before switching the writer. Prove that a non-agent host works without ZuAT installed.
3. Replace the private writer and index machinery, then exercise observations, lifecycle, reverts and recovery. Remove duplicated code as each responsibility moves.
4. Verify both base and CLI installations. Align the README and the private adapter wording in `openspec/config.yaml` with the delivered boundary.
5. If a compatibility check fails, hold the upgrade and use the previous package on the untouched original registry. Never discard accepted operations or rewrite history to roll back.
