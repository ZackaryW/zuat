# Spec Delta

## ADDED Requirements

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
