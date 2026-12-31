# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Private document replacement

Zuat SHALL publish each private registry text or JSON document as a complete file. A failed replacement SHALL leave the previous document intact and remove the temporary file. Replacement documents SHALL retain the registry's existing text format and restrict access to the owner on POSIX.

#### Scenario: Replacement fails

- **WHEN** a replacement fails while saving an existing registry document
- **THEN** the previous bytes remain readable, the error reaches the caller and no temporary document remains

#### Scenario: Read a new registry document

- **WHEN** Zuat writes a profile selection or a JSON document
- **THEN** the document uses UTF-8 and platform line endings
- **AND** on POSIX the document grants no group or other permissions
