# Tasks

Use temporary homes and synthetic agent data throughout. For each behavior, verify the intended failure with focused `uv run pytest` tests and commit those tests locally. Implement, rerun the focused tests and broader suite, then commit green separately. Run documented examples and commit finished docs separately. Use zmem-author-commits for local commits.

## 1. Prove the upgrade path before switching writers

- [x] 1.1 Confirm ZPTF's `extract-git-journal-core` is available in the tested wheel. Draft and show the README upgrade example. Check that callers still use `zuat.pub` and see one history without supplying any registration.
- [x] 1.2 Create disposable pre-change fixtures with profile transitions, a revert, mixed full and delta observations, policies and a pending update. Verify expected document bytes, IDs, sequence, selection, policy and recovery evidence against the old package.
- [x] 1.3 Test the new wheel against copies of those fixtures before enabling it as writer. Prove in-place lookup, a single next append, isolation, preservation of old documents and refusal of a broken sequence. Document the tested compatibility boundary.
- [x] 1.4 Wire the private Git extra and update the uv lock. Test a fresh base install with the matching wheels, `uv pip check`, Click-free imports and bundle source access. Run the documented install steps without personal paths or a public ZPTF release.

## 2. Move generic machinery out of gitcore

- [x] 2.1 Register the checkout privately for each selected registry. Replace Git publication and lock machinery. Test root isolation, competing processes, nested transactions, private file permissions and failed writes. Verify no second history or global registration appears.
- [x] 2.2 Delegate IDs, ordering, reads and incremental indexing. Retain only the domain encoding and fold. Run journal and index tests for fresh appends with zero prior decodes, cache reuse, external appends, rebuilds and gaps. Verify the README's journal layout and lookup example.
- [x] 2.3 Route normalized evidence through one comparison and append path. Test an outside edit followed by two status calls, authority-only changes, partial evidence and complete removal within one project. Verify one event per change, no unintended adoption and no scans on history reads.

## 3. Preserve agent decisions and recovery

- [x] 3.1 Report explicit results from profile and lifecycle operations. Verify a rejected switch, an uncertain switch and a successful switch each record one matching outcome after restart. Test selection, forced changes, original IDs and forward reverts.
- [x] 3.2 Delegate intent storage and matching completion. Test abrupt exit around publication, wrong-context recovery, failed rediscovery and successful verification. Verify evidence survives until resolved, native mutations are never replayed and plugin code stays outside history.
- [x] 3.3 Remove superseded journal and marker implementations. Keep native checks, conflict decisions and evidence redaction in ZuAT. Update the README and private adapter guidance in `openspec/config.yaml`. Run the documented upgrade and recovery examples against saved fixtures.

## 4. Verify end to end

- [x] 4.1 Run `uv run pytest` and the existing cross-component Behave suite. Verify installed base and CLI workflows against the same upgraded registry, including passive history, skill lookup, a rejected switch and an older operation ID. Confirm public results contain no private Git details.
- [x] 4.2 Validate the change strictly and compare the upgraded history with the original fixture. Confirm only intended forward operations were added and no existing operation, unresolved intent or selected profile was lost.

## Workflow follow-up

- After implementation and verification, sync the ZuAT registry continuity delta and archive this change under ZuAT's normal workflow.
