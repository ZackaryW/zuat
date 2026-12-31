# zuat
zack's useful agent tooling

Zuat observes and reconciles coding-agent assets through `zuat.pub`. Global
skills and hooks have recoverable content snapshots; plugins are tracked by
reference, never by copying their sources into the journal.

Use Python 3.12 or later and Git. For development, keep compatible
`zuat` and `zptf` checkouts side by side. From the ZuAT root run
`uv sync` for Python or `uv sync --extra cli` for the Click CLI.
The workspace uses the sibling ZPTF checkout in editable mode.

For a separate installation, build both private wheels from matching
revisions. From the ZuAT root with an active virtual environment and
an empty wheel directory, run

```bash
uv build --wheel ../zptf --out-dir dist
uv build --wheel --out-dir dist
uv pip install dist/zptf-*.whl dist/zuat-*.whl
uv pip check
```

For the CLI, replace the install line with
`uv pip install dist/zptf-*.whl "$(ls dist/zuat-*.whl)[cli]"`.
The base install includes GitJournal and ZUUU. It leaves Click optional.

```python
from zuat.pub import AssetSelector, PluginRef, Zuat

with Zuat(root="./agent-state") as state:
    inventory = state.discover_plugins("claude")
    bundled = state.list_assets(AssetSelector("claude", provider="plugin"))
    # Lifecycle helpers: install_plugin(ref), update_plugin(ref), remove_plugin(ref).
    ref = PluginRef("claude", "review@team")
```

```console
zuat plugin --agent claude discover --available --json
zuat list-assets --agent claude --kind skill --provider global
```

An exact plugin revision is `(agent_kind, plugin_id, version)`. Scope and opaque
project context remain separate. `home` selects the native user home;
`project_root` selects a project. Source `trust`, `trust_project`, and ownership
`force` are independent permissions, not substitutes for one another.

## Continue an existing registry

Use the same registry root after upgrading. ZuAT registers GitJournal
privately and continues the existing history in place.

```python
from zuat.pub import Zuat

with Zuat(root="./agent-state") as state:
    events = state.history().history
    for event in events:
        print(event.operation_id, event.kind.value, event.outcome.value)
```

To find an earlier operation, use its original ID. For example,
`next(event for event in events if event.operation_id == saved_id)`
returns the corresponding result without inspecting native assets.
Revert links and profile selection survive the upgrade. A gap in the
sequence blocks the upgrade. Keep the original files for inspection.

Before dispatching a native change, GitJournal commits its start ID to
the private registry. The result commit uses the same ID. Only the result
appears in `state.history()`. An interrupted operation can have a start
without a result. The start records an attempt, so always verify the
native state before deciding how to recover.

For an existing registry named `pending` with an interrupted asset
update, check its recovery ID without repeating the update.

```python
from zuat.pub import Zuat

with Zuat(root="./pending") as state:
    result = state.status()
    if result.data.get("recovery_required"):
        print(result.data["pending_operation_id"])
```

Use `restore_all` with the original project and selector to restore an
interrupted asset update. For plugins, `recover_plugins()` rediscovers
the installed state. Unverified evidence stays private until resolved.

## Journal storage and compatibility

Each operation is one document under `operations/` in the private registry.
Observations append `observe-delta` events that record only added or changed
evidence, the prior evidence of changed or removed assets, and the identifiers
removed by a complete observation. Earlier full-snapshot `observe` events stay
readable and fold into the same latest observation.

The live registry lock prevents competing writers from dispatching work
at the same time. A competing process gets a busy error immediately.
Nested work on the same handle shares the lock. GitJournal publishes
operation documents atomically. ZuAT replaces the selected profile
atomically. On POSIX, both use owner-only permissions for new files.

GitJournal maintains a disposable index at `.git/zuat/journal-index.json`.
A current index and the ordered filenames answer sequence, ID membership,
latest observation and policy queries without decoding prior operations.
Looking up one result reads only that document. An outdated index catches
up from the new entries. A missing or damaged index rebuilds from history.

After a registry records its first `observe-delta`, earlier Zuat versions reject
it with a registry error rather than misreading it. Upgrade every tool that
shares a registry (for example Powerspec's pinned Zuat) together.

Python hosts can subclass `ZuatExtension`, call `register_extension(instance)`, and
call `artifact_status`, `resolve_artifacts`, `set_artifact_policy`, or
`clear_artifact_policy`. Locators receive immutable, transient installed context.
Returned paths must resolve within the verified plugin directory. If a file
replaces that directory during lookup, `artifact_status` reports
`unsafe-artifact-path` and returns no paths. Policy controls Zuat resolution
only and cannot enable a natively disabled plugin.

Native plugin capabilities differ. Kimi and Antigravity currently support discovery,
not lifecycle mutation; Antigravity plugins are read from `~/.gemini/config/plugins`
and `config.json` without running `agy`. The inspected Claude and Codex managers do not support exact-version
restoration; Pi supports verified pinned npm versions. Missing identity/version
evidence remains unresolved, and unavailable revisions never fall back to latest.
Failed provider discovery is incomplete and does not ingest potentially
plugin-owned skill directories as global content. Uncertain mutations retain
pending evidence; `state.recover_plugins()` rediscovers state without replaying
the mutation, using the original project context where required.

Native-format fixtures, limitations, and verification evidence are recorded in
`openspec/changes/archive/2026-09-05-model-plugin-provider-revisions/`.

## Source-aware skills and hooks

Shared-hook inspection keeps receipt identity, recorded baseline, observed content,
and source equality separate. A valid stale receipt with a unique complete group
already matching the source reports `conflict`, `owned=True`, and
`source_matches=True`. Partial, duplicate, or competing groups report
`indeterminate`; independently validated baseline evidence may remain available,
but it never grants permission to mutate an unresolved target. Neighboring
declarations are excluded and relative group order remains significant.

Explicit `update_asset(asset, force=True, receipt_only=True)` can repair that stale receipt without
rewriting native bytes or changing modification time. Its result has
`changed=True`, `native_changed=False`, and `ownership_changed=True`. Ordinary
content updates report their actual effects; current no-ops report all three
flags false and create no mutation event. Reinspect after completion. Restore the
returned operation ID to recover the previous content, receipt, and profile
baseline separately, including the original conflict. Receipt-only restoration
also leaves unchanged native content untouched. Interrupted updates remain
visible through `status()` with a recovery ID; use `restore_all` in the original
context rather than editing private receipts.

Source-group installation now rejects unresolved same-event declarations,
duplicate matches, and competing ownership even with force, instead of appending
potentially duplicate callbacks. A stale receipt requires targeted reconciliation.

The optional `receipt_only` guard is available on both the stateful and module-level
`update_asset` APIs and defaults to false. It requires a valid owned shared-hook
group that still matches the source inside the operation. It rejects missing,
unowned, outdated, ambiguous, and non-shared-hook targets; it does not grant force
authorization by itself. A current matching owned group remains a no-op. Consumers
offering receipt repair should use this guard so a concurrent restoration of old
hooks cannot turn a previously inspected receipt conflict into content replacement.

If a valid receipt remains after the entire native hook group is deleted,
source-driven `install` recreates the group once absence is verified. Missing
event keys do not prove that hooks are current. Reinstallation preserves unrelated
settings and other events, verifies the recreated group, and repeating it does not
duplicate callbacks. A partially missing or ambiguous group still requires explicit
resolution rather than guessing which declarations to replace.
Uniquely matching unowned groups can still be explicitly installed/adopted without
rewriting the native document; verified absent groups can be installed while
preserving unrelated events and settings.

Explicit array locators do not authorize positional overwrites. If hooks move,
ZuAT follows their verified identities; it rejects duplicates rather than choosing
one by index. This replaces the previous forced positional restoration behavior.
Concurrent changes during publication are rechecked. Unsafe compensation preserves
the other writer's content/receipt and retains a pending operation; a failure after
an event was written adds forward failure history instead of rewriting that event.

| Inspection | Consumer action |
| --- | --- |
| Current | Reuse |
| Outdated | Unforced targeted update |
| Exact unowned match | Explicit install/adopt |
| Verified absent | Install |
| Source-matching owned conflict | Explicitly authorized forced targeted update |
| Indeterminate or unsupported | Stop and report diagnostics |

Run `uv run python examples/shared_hook_reconciliation.py` for an isolated public
API example covering these decisions, reopen, and restoration. Powerspec's
follow-up must adopt exact unowned matches, remove its indeterminate-install
fallback, expose explicit hook-repair authorization without silently broadening
skill-only force, and pin a verified ZuAT revision. Its integration tests should
cover stale receipts and rejection without duplicate callbacks.

The public Python additions are:

```python
Zuat.inspect_asset(asset: AssetInput) -> AssetInspection
Zuat.update_asset(asset: AssetInput, *, force: bool = False) -> OperationResult
```

`asset.source` is required. Its native identity must agree with any supplied
`name`, `locator`, and `asset_ref`. These operations address one independent
skill or one unambiguously owned hook source, not a bundled plugin contribution.
Compound hook sources retain their declared group and preserve unrelated hooks.
Each agent keeps its native formats and scope restrictions; Kimi project hooks
remain unsupported.

Antigravity stores hooks as named entries (`{"<name>": {"SessionStart": [...]}}`) in
`~/.gemini/config/hooks.json` or `<project>/.agents/hooks.json`. A source file must
be `<name>.json` whose only top-level key is `<name>`; the name is the ownership
identity, so there are no positional groups. A duplicated top-level name, a
non-object document, or a non-object entry is `indeterminate`, even with force.
Antigravity skills install to `~/.gemini/config/skills` or `<project>/.agents/skills`.

`SUPPORTED_AGENTS` now ends with `antigravity`. Requests and commands that omit
agents select every supported agent, so they include Antigravity; pass agents
explicitly to keep a narrower scope.

`AssetInspection` is frozen and reports `classification`, identity and optional
`asset_ref`, source/observed/baseline SHA-256 fingerprints, `owned`, immutable
`ownership_evidence`, `source_matches`, `completeness`, and `diagnostics`.
Missing evidence is `None`, not a fabricated fingerprint.

| Classification | Meaning |
| --- | --- |
| `absent` | Safely resolved target does not exist. |
| `current` | Valid ownership and installed content matches the source. |
| `outdated` | Installed content matches its owned baseline, but source differs. |
| `conflict` | Installed content differs from the owned baseline, even if it matches the new source. |
| `unowned` | Independent native content exists without ownership; matching bytes do not adopt it. |
| `unsupported` | Requested native scope/kind/provider is not supported. |
| `indeterminate` | Identity, source, receipt or provider evidence is insufficient or invalid. |

Inspection does not adopt, rewrite native files/profiles, or append lifecycle
history. An independently verified owned target remains inspectable if unrelated
plugin discovery fails; unknown-provider targets remain indeterminate.

Update accepts `outdated` by default. `conflict` and `unowned` require explicit
`force=True`; force does not bypass invalid receipts, ambiguous hooks, provider
boundaries or path validation. `current` returns `data["changed"] == False`
without a mutation event. Missing targets must be installed separately.

```python
from zuat.pub import AssetInput, AssetSelector, Zuat

asset = AssetInput("claude", "skill", scope="project", source="./package/reviewer")
with Zuat(root="./agent-state", home="./test-home", project_root="./project") as state:
    inspection = state.inspect_asset(asset)
    if inspection.classification == "outdated":
        updated = state.update_asset(asset)
        if updated.ok:
            restored = state.restore_all(
                updated.operation_id,
                AssetSelector("claude", kind="skill", scope="project"),
                force=True,
            )
```

Restoration appends a transition and recovers actual pre-update content and
ownership, including explicitly overwritten local/unowned content. It does not
reset Git history. Failed updates attempt verified compensation; uncertain
outcomes retain pending recovery intent. Restoring an interrupted update requires
the original project context and preserves evidence when that context is absent.
`status()` reports pending updates as partial, with the recovery operation ID in
`data["pending_operation_id"]`; pass that ID to `restore_all` after reopening.

Module-level `inspect_asset` and `update_asset` accept keyword-only `root`,
`home`, `project_root`, and `trust_project=False` (`update_asset` also accepts
`force=False`). Existing lifecycle, inventory and profile helpers forward the
same runtime context. Project assets require an explicit `project_root`; their
references, receipts and projections remain distinct across projects sharing a
registry. User assets remain shared. Applying a mixed-context profile retains
other projects and reports them in `data["coverage"]["excluded_asset_refs"]`.
Context-free earlier project state is rejected with fresh-registry guidance;
there is no automatic conversion or history rewrite.

Run `python examples/source_asset_lifecycle.py` for a complete, temporary-home
install/inspect/update/reopen/restore/remove demonstration using only `zuat.pub`.
It needs neither Click nor agent-router. Native plugin-manager availability is
still required where the selected agent's provider inspection depends on it.

This does not replace ZPP's dependency, translate its source objects, migrate
predecessor ownership, remove old hooks, or manage consumer `.gitignore` policy.

## Read-only installed-skill lookup

```python
from zuat.pub import SkillLocation, locate_skill

locate_skill(agent, name, *, cwd, home=None, selected=None) -> SkillLocation
```

Answers "which installed copy of skill `name` does `agent` use when invoked from
`cwd`?" without a registry. It never creates or updates Zuat state, installs,
adopts, copies or executes anything, runs a native command, or fetches sources. It
does not import `Zuat`. `agent` is required (`codex`, `claude`, `kimi`, `pi`, `antigravity`); no
agent is inferred or searched implicitly. `home` selects the native home for
isolated tests. `name` is the name declared in `SKILL.md`, which may differ from
its folder. Only that file's metadata is read, never the skill's other resources.

`SkillLocation` is frozen. `outcome` is exactly one of:

| Outcome | Meaning |
| --- | --- |
| `located` | `root` (canonical installed directory), `entrypoint`, `scope`, `provider` (`global`) and `provenance` are set. |
| `missing` | No searched location holds a skill with that declared name. |
| `unresolved` | Several copies or an unmodeled location make the host's choice unknowable; `candidates` lists every copy. |
| `unsupported` | Unknown agent, plugin-qualified name (`plugin:skill`), or a symlinked skill for an agent without verified symlink support. |
| `invalid` | A folder named for the skill has no readable `SKILL.md` or valid metadata, or `selected` is not a candidate. |

`provenance` is `single-candidate`, `native-rule`, `native-config`, or
`caller-evidence`. Expected outcomes are returned, never raised. Unrelated broken
skills never affect a lookup.

Selection follows only verified native behavior (host documentation checked
2026-10-01); Zuat's recorded install scope or profile never influences it:

| Agent | Searched from `cwd` | Same name in several places |
| --- | --- | --- |
| Claude | `~/.claude/skills`; `.claude/skills` in `cwd` and parents up to the repository root; symlinks followed | user beats project; the same name at two project levels is unresolved |
| Codex | `~/.codex/skills`, `~/.agents/skills`; `.agents/skills` in `cwd` and parents to the repository root; symlinks followed | never chosen by Zuat; unresolved unless `[[skills.config]] enabled = false` in `~/.codex/config.toml` leaves one (`native-config`) |
| Kimi | `~/.kimi-code/skills`, `~/.agents/skills`; `.kimi-code/skills`, `.agents/skills` at the project root (nearest `.git` ancestor) | project beats user; two copies in one scope are unresolved; symlinks unsupported |
| Pi | `~/.pi/agent/skills`, `~/.agents/skills`; `.pi/skills`, `.agents/skills` in `cwd` and parents | unresolved (documented "first found wins" order is not yet verified against Pi's source); symlinks unsupported |
| Antigravity | `~/.gemini/config/skills`, `~/.gemini/antigravity-cli/skills`, legacy `~/.gemini/antigravity/skills`; `skills` under `.agents`, `.agent`, `_agents` or `_agent` in `cwd` and parents to the repository root | project beats user; two copies in one scope or at two project levels are unresolved; symlinks unsupported |

When the host already reported which copy it loaded, pass that path (the skill
directory or its `SKILL.md`) as `selected`. It is accepted only if it is a real
candidate for that agent and directory, and is never replaced by another copy.

Limitations: plugin-provided skills, Claude skills in subdirectories that load
lazily during a session, bundled/built-in skills, and `KIMI_CODE_HOME` are not
modeled. Locations Zuat does not model but could shadow a copy are checked, and a
match there makes the result `unresolved` naming that location: Claude's managed
settings directory, Codex's `/etc/codex/skills`, Kimi's `extra_skill_dirs`, and
directories declared by Antigravity `skills.json` files (workspace and
`~/.gemini/config`, following `inherits`; an unreadable declaration also makes the
result unresolved). Antigravity built-in skills are not modeled. Pi's package,
settings and `--skill` sources are not yet checked.

Run `python examples/installed_skill_lookup.py` for a complete example that uses
only a temporary home and project.

## Managed bundles and extensions

The base Python package provides these methods on `Zuat` and equivalent helpers
exported from `zuat.pub`:

```python
build_bundle(source, *, name=None, revision="HEAD") -> BundleBuild
get_bundle(bundle_id) -> BundleRecord
list_bundles() -> tuple[BundleRecord, ...]
resolve_bundle(bundle_id, *, build_revision=None, agent) -> Path
bootstrap_bundle(bundle_id, *, build_revision=None, agents=None,
                 trust=False, force=False) -> BundleOperationResult
add_bundle(source, *, name=None, revision="HEAD", agents=None,
           trust=False, force=False) -> BundleOperationResult
doctor_bundle(bundle_id, *, agents=None) -> BundleDiagnostics
remove_bundle(bundle_id, *, agents=None, purge=False) -> BundleOperationResult
```

`Zuat(..., bundle_root=None)` selects an independent compiler store, defaulting
to `<home>/.zuat` (the current user's home when omitted). Module-level helpers
accept `root`, `home`, `bundle_root`, `project_root`, and `trust_project` context.
`root`/`ZUAT_HOME` still select the existing Git registry; neither store may
contain the other. Callers use public handles, not the private index layout.

Sources are working-tree directories or explicit HTTPS Git URLs; `git+file://`
URLs select local Git repositories, including their requested commit/ref. Git
fetches have a bounded timeout, no interactive credentials, checkout filters,
hooks, submodules, or source build scripts. Credential-bearing URLs are rejected.
Skill frontmatter requires a name and description. Normalized names must be
unique; nested skill payloads, links, reparse points and special files are rejected.
Git inputs with case-colliding paths or reserved Windows names are rejected rather
than silently dropping support files during portable materialization.
Input capture is bounded to 10,000 files / 100 MiB and checks concurrent changes.

Builds retain validated skill/support bytes and agent-specific manifests. Content
and renderer inputs determine an immutable build revision. Repeated equivalent
builds reuse it, preserving the original build's provenance. For Git inputs,
`BundleBuild.source_revision` retains the requested branch, tag, `HEAD`, or commit
selector alongside the resolved `source_commit`; both are `None` for local inputs.
This metadata survives reopening the compiler store and is not added to tracking
history. Missing/modified output raises `BundleOutputError`, never a silent
rebuild. `BundleBuildError`, `BundleStoreError`, and `BundleNotFoundError` are other
typed `BundleError` failures. Generated bodies and local source bindings live
only in the compiler store, not Git history, profiles, or recovery records.

Bootstrap is user-scope only. Codex and Claude use automatically registered local
catalogs; Pi uses a registered local package route. Pi's generated-directory path
is transient routing, not its durable plugin ID, and arbitrary third-party local
packages do not acquire a bundle identity from their manifest name alone. Kimi
and Antigravity bootstrap are unsupported: there is no loose-skill fallback. Durable Pi bundle IDs
are not native install paths; use `bootstrap_bundle` to install a selected build.
Omitted agent selection
uses supported available managers; no available manager is a non-success result.
Native availability, format/version support and discovery failures remain explicit.

`trust=True` is required for generated local-source bootstrap. `force=True` does
not grant trust or adopt foreign installations. For an existing managed target,
Zuat attempts an update; only explicit force permits bounded removal followed by
one install attempt. Failure after deletion can leave the target absent. There is
no automatic retry, reconciliation daemon, cross-agent transaction, compensating
rollback, or guaranteed restoration from retained bundle builds. Removal retains
the registration while any owned target is unresolved, and unregisters after
verified absence. Default removal retains generated files.

`add_bundle` is the short path: build once, then bootstrap that exact revision.
It returns the ordinary bootstrap result, including its bundle ID and independent
target outcomes. A failed bootstrap leaves the successful build registered.

`doctor_bundle` checks retained output integrity and native manager availability
for selected agents (default: all supported build agents). Its typed `checks`
report `kind`, `agent`, `status`, optional build revision, and safe reason codes;
`ok` is false if any check is unhealthy. It neither repairs output nor changes
native configuration, recorded attempts, or journal history. It does not certify
that the bundle is installed/current; `status` remains historical.

Use `remove_bundle(id, purge=True)` to remove all registered targets and then
delete that bundle's generated build/catalog trees. Purge rejects agent filters,
links and reparse points; failed native removal preserves outputs. Filesystem
cleanup failure raises `BundleCleanupError`, retaining the registration and
absent-target evidence so the same explicit call can be retried. Successful
cleanup reports `outputs_removed=True`. This deletes generated files, not source
trees, other bundles, native caches or history; rebuilding requires the source.
Native marketplace registrations remain and their compiler paths can be recreated
by a later build/bootstrap. There is no orphan-output sweep or generation GC;
choose purge before unregistering if you want generated files removed.

Results report each target independently (`success`, `current`, `unsupported`,
`unavailable`, `failed`, `indeterminate`, or verified `absent` on removal).
`installed_version` and `activation` describe native observations separately
from the requested build. `get_bundle`/`list_bundles` show **historical** attempts,
not live status; interrupted attempts remain indeterminate on reopen without
replaying native commands. `result.ok` means all selected targets succeeded or
are current/verified absent; it is not an atomic all-agent guarantee.

An extension is ordinary explicitly supplied Python, not an automatic loader:

```python
from pathlib import Path
from zuat.pub import PluginArtifactContext, Zuat, ZuatExtension

class ReviewTools(ZuatExtension):
    identifier = "review-tools"
    version = "1"  # Extension contract, not a native plugin version.

    def locate_artifacts(self, context: PluginArtifactContext) -> tuple[Path, ...]:
        return (context.runtime_root / "skills/reviewer/SKILL.md",)

    def bootstrap(self, state: Zuat, source: Path):
        return state.add_bundle(source, name="review-tools", agents=("claude",), trust=True)

# Registration itself does not build, install, invoke locators or persist code.
with Zuat() as state:
    extension = ReviewTools()
    state.register_extension(extension)
    # Explicit invocation, when wanted:
    # result = extension.bootstrap(state, Path("./my-skills"))
```

`locate_artifacts` is optional and defaults to `()`. Registration validates bounded
`identifier`/`version` metadata and captures the bound locator. Re-registering the
same unchanged instance is idempotent; conflicting instances or changed metadata
are rejected. Module-level `register_extension` supplies defaults for future
services only. Service registrations stay local and must be supplied again after
restart. Artifact eligibility still requires current native evidence, version,
activation, host policy and containment. No extension code is loaded from `.zuat`.

```console
zuat bundle build ./my-skills --name review-tools --json
zuat bundle add ./my-skills --name review-tools --agent claude --trust --json
zuat bundle list --json
zuat bundle status <bundle-id> --json
zuat bundle doctor <bundle-id> --agent claude --json
zuat bundle bootstrap <bundle-id> --agent claude --trust --force --json
zuat bundle remove <bundle-id> --agent claude --json
zuat bundle remove <bundle-id> --purge --json
zuat --root ./tracking bundle --home ./test-home --bundle-root ./compiler list
```

Use `build --revision` for a Git ref and `bootstrap --build-revision` for a retained
compiled revision. `add --revision` builds and bootstraps a Git ref in one call.
Doctor and operation failures return nonzero exits in human and JSON formats.
Run `python examples/managed_bundle.py --agent claude` for a
complete public-API build/reopen/bootstrap/artifact/remove example. It uses only
temporary native homes and requires the selected native executable, not Click or
predecessor packages. Compiler attribution is included in the packaged
`zuat/utils/bundles/NOTICE`.
