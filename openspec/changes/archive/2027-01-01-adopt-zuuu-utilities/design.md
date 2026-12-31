# Design

## Context

The base library reads plugin resources and maintains a private Git registry. Both the registry and the bundle store use the same nonblocking lock. Two helpers publish text and JSON at 13 call sites. See the proposal for the observed failures.

## Goals / Non-Goals

Keep Python and CLI results consistent while removing the duplicate filesystem operations. Preserve the existing journal, profile layout and operation recovery. Leave native asset durability, Git history and all sibling libraries unchanged.

## Decisions

1. Declare `zuuu>=26.12.1` as a base dependency with uv. Optional loading would defer installation failures into core plugin and journal operations. Verify base imports independently of the Click extra.
2. Use `zuuu.f3.resolve_within` for existing plugin paths. A lexical check would miss symlinks that leave the directory. Continue to verify native installation evidence in ZuAT and translate invalid artifact results at the existing service boundary.
3. Enter `zuuu.u6.exclusive_lock` inside a narrow exception handler. Translate acquisition contention into `RegistryLockedError`. Catching around the entire transaction would mislabel unrelated I/O failures. Leave the stable lock path, mutex and nesting depth in their current owners.
4. Use `zuuu.u2.atomic_write` for private registry text. Send formatted JSON through the same text writer. Keep directory creation, UTF-8 encoding, native newline translation, sorted keys, indentation and trailing newline. Private documents may use owner-only temporary file permissions. The permission-preserving variant would propagate wider access. Native writes need their own link handling and file sync.

## Risks / Trade-offs

- Shared POSIX access → document the owner-only mode for newly written private documents. Leave existing files alone until rewritten.
- Windows line endings and lock behavior → use platform-aware assertions and preserve native newline translation. Exercise real contention and distinguish failures inside the transaction.
- Interrupted updates → verify cleanup, prior document readability, index reconstruction and process-exit recovery. Atomic visibility alone cannot guarantee power-loss durability.

## Migration Plan

Ship the dependency with the first use. Adopt the remaining utilities in independent commits. No document conversion is needed. Reverting the implementation and dependency changes preserves the same readable registry layout.
