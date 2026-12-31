# Proposal

## Why

ZuAT duplicates path validation, file locking and document replacement already available in ZUUU. A changed plugin root can pass validation as a file, lock failures can look like contention, and failed writes can leave staged data in the registry.

## What Changes

- Install ZUUU with ZuAT and reuse its existing path, lock and write operations in that order.
- Reject artifact paths if the installed directory becomes a file during resolution.
- Distinguish contention from other lock failures and preserve nested transactions.
- Clean up failed document replacements and restrict new private registry documents to the owner on POSIX.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plugin-contribution-resolution` requires a directory when checking returned paths.
- `git-profile-registry` distinguishes lock failures and specifies how individual private documents are replaced.

## Impact

ZuAT's dependency metadata, lockfile, plugin readers, registry internals, tests and README change. The public entry points, optional CLI, history format, agent-native writes and recovery procedures stay in place. No ZPTF integration or data conversion is needed.
