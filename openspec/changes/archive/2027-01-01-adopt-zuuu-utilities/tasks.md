# Tasks

## 1. Plugin paths

- [x] 1.1 Draft the README changes, add an artifact lookup test for a directory replaced by a file, and commit the test after pytest shows the unsafe result.
- [x] 1.2 Add ZUUU with uv and adopt f3 across plugin readers. Verify the lockfile and plugin tests, then commit the passing implementation.

## 2. Registry locking

- [x] 2.1 Test lock resource failures, contention, nesting and errors in protected work. Commit the tests after pytest shows the incorrect busy result.
- [x] 2.2 Adopt u6 and translate only acquisition contention. Verify registry, bundle and process recovery tests and commit the passing implementation.

## 3. Private documents

- [x] 3.1 Test text and JSON formatting, permissions and failed replacement cleanup. Commit the tests after pytest demonstrates the leftover file.
- [x] 3.2 Adopt u2 in both private writers. Verify the registry suite and unchanged native writes, commit the implementation, then review and commit the README separately.

## 4. Integration

- [x] 4.1 Run the full locked pytest and Behave suites, exercise installed base and CLI wheels, validate the change strictly and check the final diff and local commits.
