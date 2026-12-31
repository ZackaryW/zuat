# git-profile-registry Specification

## Purpose

Define a private append-only journal that gives Zuat durable observations, named desired-state profiles, domain history, and forward-only reversibility without exposing Git workflows.

## Requirements

### Requirement: Private registry isolation
Zuat SHALL keep its journal and profile state beneath a selected Zuat application-data root, separate from user project repositories and native agent configuration roots. A destination override for testing or automation SHALL isolate all Zuat-controlled registry state beneath that selected root.

#### Scenario: Initialize private state
- **WHEN** Zuat first operates with an empty selected application-data root
- **THEN** it initializes its private registry without modifying a user project repository or native agent root

### Requirement: Hidden Git implementation
Zuat MAY use Git internally to persist journal and profile state, but SHALL NOT expose private journal branches, indexes, staging areas, commit hashes, refs, working-tree status, or Git recovery operations through its supported Python or CLI contracts. Caller-selected source revisions and resolved source commits MAY be exposed as source provenance under the applicable source-aware capability; they SHALL NOT identify or control the private journal.

#### Scenario: Inspect public state
- **WHEN** a caller requests Zuat status, profiles, or history
- **THEN** Zuat returns domain assets, profile names, operation identifiers, and lifecycle outcomes without requiring or exposing Git concepts

#### Scenario: Perform a domain mutation
- **WHEN** a caller installs, uninstalls, switches, forces, or reverts through a supported interface
- **THEN** Zuat performs any required internal Git work automatically without asking the caller to stage or commit

### Requirement: Concrete human-browsable registry projection
Zuat SHALL persist the private registry as a concrete checked-out tree with one top-level directory for each supported agent's latest bounded observation, concrete desired assets beneath `profiles/<profile>/<agent>/`, ordered operation documents beneath `operations/`, a compact stable-identity `catalog.json`, and a plain-text `selected-profile`. Zuat SHALL NOT use an `observations/` wrapper, `events/` directory, or monolithic `state.json` as the primary representation. Operation documents and index metadata SHALL reference concrete assets rather than duplicate their payloads.

#### Scenario: Inspect a fresh Claude observation
- **WHEN** Zuat observes manageable Claude skills and hook fragments in a fresh private registry
- **THEN** their normalized content appears beneath the top-level `claude` tree, the changed observation has an ordered document beneath `operations`, and the stable identities appear in `catalog.json`

#### Scenario: Keep unknown content outside desired state
- **WHEN** a completed observation discovers manageable content that is not a member of the selected profile
- **THEN** the content appears in the applicable top-level agent tree and remains absent from the selected profile tree

#### Scenario: Materialize desired profile content
- **WHEN** an asset is adopted or installed into a profile
- **THEN** its concrete desired representation appears beneath that profile's agent tree with adjacent stable-reference metadata

#### Scenario: Review an internal change
- **WHEN** a maintainer compares two internal journal commits
- **THEN** the checked-out tree identifies the concrete asset, profile, catalog entry, selected profile, or operation record that changed without requiring a serialized state-document decoder

### Requirement: Append-only changed-observation journal
Zuat SHALL automatically append an internal journal entry when a completed observation contains a normalized manageable state that differs from the preceding completed observation. Observation entries SHALL include stable asset references, authority classifications, fingerprints, and completeness evidence. An observation alone SHALL NOT silently add unauthoritative assets to the selected desired-state profile.

#### Scenario: Record changed native state
- **WHEN** an observation detects a changed, added, or removed manageable asset
- **THEN** Zuat appends one observation event describing the change while leaving desired profile membership unchanged

#### Scenario: Deduplicate unchanged observation
- **WHEN** a completed observation is equivalent to the immediately preceding completed observation
- **THEN** Zuat creates no duplicate observation event

#### Scenario: Record incomplete observation
- **WHEN** observation is partial or indeterminate
- **THEN** Zuat journals that completeness outcome without treating unobserved content as deleted or authoritative

### Requirement: Append-only lifecycle journal
Every install, adoption, uninstall, forced reconciliation, profile creation, profile switch, and revert SHALL append a domain operation event containing a stable operation identifier, requested intent, relevant before-and-after asset evidence, force policy, and verified outcome. Existing journal events SHALL never be amended or deleted by a later domain operation.

#### Scenario: Record a successful install
- **WHEN** installation converges and verification succeeds
- **THEN** Zuat appends an install event containing the affected profile and asset references

#### Scenario: Record a rejected mutation
- **WHEN** a domain mutation is rejected by validation, conflict detection, or verification
- **THEN** Zuat appends an outcome that preserves the attempted intent and diagnostic evidence without claiming convergence

### Requirement: Named desired-state profiles
Zuat SHALL expose profiles only as user-selected names representing desired agent asset state. Creating a profile SHALL derive its desired state from an explicitly selected existing profile or the current selected profile, and switching profiles SHALL reconcile selected native agent surfaces to the target desired state.

#### Scenario: Create a profile
- **WHEN** a caller creates a profile from the current selected profile
- **THEN** Zuat records a distinct named desired state without changing native agent surfaces

#### Scenario: List profiles
- **WHEN** a caller lists profiles
- **THEN** Zuat returns profile names and identifies the selected profile without exposing internal Git references

#### Scenario: Switch profiles
- **WHEN** a caller switches to a valid target profile and native preflight succeeds
- **THEN** Zuat reconciles the selected agents, verifies their outcomes, selects the target profile, and appends a profile-switch event

#### Scenario: Block a conflicting switch
- **WHEN** profile switching would overwrite or remove conflicting unauthoritative state without force
- **THEN** Zuat rejects the switch and reports the blocking asset references without selecting the target profile

### Requirement: Forced decisions are durable
An operation that uses force SHALL record the explicit force decision and the unauthoritative or conflicting state it displaced. Force SHALL authorize only the requested operation and SHALL NOT establish a global policy for future conflicts.

#### Scenario: Record forced reconciliation
- **WHEN** a caller forces a conflicting install, uninstall, or profile switch
- **THEN** the appended operation event records force and the affected before-and-after asset evidence

#### Scenario: Encounter a later conflict
- **WHEN** a later operation encounters different conflicting unauthoritative state
- **THEN** Zuat requires a new explicit force decision

### Requirement: Forward-only revert
Zuat SHALL revert a completed domain operation by appending and applying a new inverse operation. Revert SHALL reference a stable domain operation identifier, verify current preconditions, preserve all earlier history, and require force if intervening native drift would otherwise be overwritten or removed.

#### Scenario: Revert a completed install
- **WHEN** a caller reverts an install operation and current state satisfies its inverse preconditions
- **THEN** Zuat applies the corresponding uninstall intent and appends a new revert event that references the original operation

#### Scenario: Revert after conflicting drift
- **WHEN** an inverse operation would overwrite or remove intervening conflicting unauthoritative state without force
- **THEN** Zuat rejects the revert and reports the conflict while preserving current state and all journal history

#### Scenario: Revert a revert
- **WHEN** a caller selects a completed revert operation for reversal
- **THEN** Zuat treats it as another forward inverse operation and appends a new event

### Requirement: Domain history and internal recovery
Zuat SHALL provide domain history ordered by journal sequence and addressable by stable operation identifiers. After interruption or storage recovery, Zuat SHALL safely classify internal consistency or preserve pending recovery evidence without asking users to manipulate Git state or recover observation snapshots manually. Unresolved outcomes SHALL remain partial or indeterminate. Native verification or restoration SHALL use the applicable operation-specific orchestration and original context, with explicit restoration where required; reopening alone SHALL NOT automatically replay or retry interrupted native mutations or claim they succeeded.

#### Scenario: Inspect history
- **WHEN** a caller requests operation history
- **THEN** Zuat returns ordered domain events with operation kind, profile, affected asset references, force policy, and outcome

#### Scenario: Resume after interruption
- **WHEN** Zuat starts after an interrupted mutation
- **THEN** it preserves pending evidence for operation-specific recovery or records an indeterminate recovery event requiring fresh observation, reports unresolved state, and exposes no partially accepted profile update as successful

### Requirement: Serialized profile transitions
Zuat SHALL serialize journal and profile mutations within one selected application-data root. It SHALL report contention only when another operation holds the lock and propagate unrelated failures. A profile transition SHALL become selected only after the required native outcomes are verified; partial or indeterminate outcomes SHALL remain visible in history without being reported as successful convergence.

#### Scenario: Concurrent mutation attempt
- **WHEN** a second process attempts a journal or profile mutation while another mutation holds the registry lock
- **THEN** Zuat immediately rejects the attempt as busy without interleaving the operations

#### Scenario: Verification fails during transition
- **WHEN** a native mutation cannot be verified as converged
- **THEN** Zuat records the failure or uncertain outcome and does not report the target profile transition as successful

#### Scenario: Locking fails for another reason

- **WHEN** the system cannot acquire a registry lock because its locking resources are exhausted
- **THEN** the caller receives the underlying error and the mutation does not run

#### Scenario: Nested transaction fails

- **WHEN** work inside a nested registry operation reports an I/O failure
- **THEN** the original failure reaches the caller and another operation may acquire the lock when the outer transaction ends

### Requirement: Incremental journal reads
Within one open registry, Zuat SHALL decode each operation document at most once while that document is unchanged, so repeated history reads during one operation do not re-decode the whole journal. Each history read SHALL still reflect the operation documents currently on disk, including ones appended by another process or registry handle, and SHALL still reject a non-contiguous sequence.

#### Scenario: Repeated reads reuse decoded events
- **WHEN** history is read twice through the same open registry and no operation document changed in between
- **THEN** the second read returns the same events without decoding any operation document again

#### Scenario: Only appended documents are decoded
- **WHEN** a new operation is appended after history was read through the same open registry
- **THEN** the next history read decodes only the new operation document and returns every event in sequence order

#### Scenario: External appends are visible
- **WHEN** another registry handle or process appends an operation document after this handle has read history
- **THEN** this handle's next history read includes the appended event

#### Scenario: Gaps are still rejected
- **WHEN** an operation document is removed so the on-disk sequence is no longer contiguous
- **THEN** the next history read fails with a registry error instead of returning cached events

### Requirement: Catalog lookup without journal replay
Looking up a stable asset reference by identifier SHALL resolve against the persisted catalog alone and SHALL NOT replay the operation journal.

#### Scenario: Known reference resolves from the catalog
- **WHEN** an asset reference identifier present in the catalog is looked up
- **THEN** the matching reference is returned without reading any operation document

#### Scenario: Unknown reference is rejected
- **WHEN** an identifier absent from the catalog is looked up
- **THEN** a registry error reports the unknown asset reference

### Requirement: Delta observation events
A new observation event SHALL record only evidence that differs from the folded prior observation: added or changed evidence after the observation, prior evidence of changed or removed assets, and identifiers of removed assets. It SHALL NOT repeat unchanged evidence. Removal SHALL be recorded only for complete observations, within the observed agents and context.

#### Scenario: Unchanged assets are not repeated
- **WHEN** a complete observation of 30 assets differs from the prior observation by one changed fingerprint
- **THEN** the appended observation event carries evidence for that one asset only

#### Scenario: Removal is recorded for complete observations
- **WHEN** a complete observation no longer contains an asset of an observed agent and context that the prior observation contained
- **THEN** the event records that asset's identifier as removed together with its prior evidence

#### Scenario: Partial observation never removes
- **WHEN** a partial observation omits a previously observed asset
- **THEN** the event records no removal and the folded latest observation still contains that asset

### Requirement: Legacy observation compatibility
Zuat SHALL fold existing full-snapshot observation events and new delta observation events into the same latest observation. New delta events SHALL use a distinct operation kind, so earlier Zuat versions reject them with an error instead of misreading them.

#### Scenario: Mixed journal folds consistently
- **WHEN** a journal contains full-snapshot observation events followed by delta observation events
- **THEN** the latest observation equals what folding the equivalent full snapshots would produce

#### Scenario: Delta events are distinguishable in history
- **WHEN** domain history is read after a delta observation was appended
- **THEN** that event reports the delta observation kind and its delta evidence

### Requirement: Derived journal index
Zuat SHALL maintain a private, derived journal index outside the browsable registry tree. It SHALL answer next sequence, operation lookup and existence, latest observation identity, latest observation, and latest artifact policy without decoding operation documents. The journal SHALL remain the only source of truth.

#### Scenario: Index answers without decoding
- **WHEN** a fresh registry handle looks up the latest observation and an operation by identifier while the index is current
- **THEN** both answers are returned without decoding any operation document other than the one requested

#### Scenario: Index stays outside the browsable tree
- **WHEN** a maintainer inspects the checked-out registry tree or its internal commits
- **THEN** no index document appears among the projected files

### Requirement: Self-healing journal index
Every index read SHALL validate the index against the operation documents on disk. A stale index SHALL catch up by folding only the newer documents. A missing, corrupt, or inconsistent index SHALL be rebuilt from the journal. Neither path SHALL change journal history.

#### Scenario: Catch up after an external append
- **WHEN** another handle or an earlier Zuat version appended operations that the index does not yet cover
- **THEN** the next query folds only those operations and returns results that include them

#### Scenario: Rebuild a damaged index
- **WHEN** the index document is deleted, unreadable, or its watermark does not match the journal
- **THEN** the next query rebuilds the index from the journal and returns the same answers a full replay would produce

#### Scenario: Gaps are still rejected
- **WHEN** an operation document is missing so the journal sequence is not contiguous
- **THEN** index validation fails with a registry error rather than serving index answers

### Requirement: Private document replacement

Zuat SHALL publish each private registry text or JSON document as a complete file. A failed replacement SHALL leave the previous document intact and remove the temporary file. Replacement documents SHALL retain the registry's existing text format and restrict access to the owner on POSIX.

#### Scenario: Replacement fails

- **WHEN** a replacement fails while saving an existing registry document
- **THEN** the previous bytes remain readable, the error reaches the caller and no temporary document remains

#### Scenario: Read a new registry document

- **WHEN** Zuat writes a profile selection or a JSON document
- **THEN** the document uses UTF-8 and platform line endings
- **AND** on POSIX the document grants no group or other permissions

### Requirement: Registry continuity across upgrades

ZuAT SHALL continue a supported existing registry in place as one authoritative history. An upgrade SHALL preserve operation IDs, sequence, outcomes, profile selection and unresolved recovery evidence. If the selected history cannot be safely continued, ZuAT SHALL report the problem without starting a replacement history or modifying native assets.

#### Scenario: Continue an existing history

- **GIVEN** a registry containing prior profile operations, observations and a revert
- **WHEN** the upgraded application reads history and creates a new profile
- **THEN** prior events and their references remain unchanged and readable by their original IDs
- **AND** the creation follows the previous sequence exactly once in the same history
- **AND** the previously selected profile remains selected

#### Scenario: Retain a rejected result after reopening

- **WHEN** a profile switch fails preflight after an upgrade and the registry is reopened
- **THEN** history contains one rejected switch for that attempt with the same ID returned to the caller
- **AND** no successful switch is recorded for that attempt

#### Scenario: Preserve an unresolved update

- **GIVEN** an interrupted update awaiting confirmation of native state
- **WHEN** the upgraded application reopens the registry without enough evidence to resolve the update
- **THEN** the original intent and prior evidence remain available for recovery in the original context
- **AND** the application neither repeats the mutation nor reports success

#### Scenario: Reject a broken sequence

- **WHEN** the upgraded application encounters a gap in the selected registry's operation sequence
- **THEN** it reports the inconsistency and leaves the existing operations and native assets intact
- **AND** the caller does not receive an empty replacement history
