# Contributing to Glimpse

## Commit Message Format

This project uses [Conventional Commits](https://www.conventionalcommits.org/) so that versions and the changelog can be made from them.

### Format
```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Types
- **feat**: A new feature (triggers minor version bump)
- **fix**: A bug fix (triggers patch version bump)
- **perf**: A performance improvement (triggers patch version bump)
- **refactor**: Code refactoring (triggers patch version bump)
- **docs**: Documentation changes (no version bump)
- **style**: Code style changes (no version bump)
- **test**: Adding or updating tests (no version bump)
- **chore**: Maintenance tasks (no version bump)
- **ci**: CI/CD changes (no version bump)
- **build**: Build system changes (no version bump)

### Breaking Changes
Add `BREAKING CHANGE:` in the footer or `!` after the type to trigger a major version bump.

### Examples
```
feat: add spacebar binding for play/pause timer
fix: resolve icon loading issue on Linux
feat!: redesign startup dialog (breaking change)
docs: update installation instructions
chore: update dependencies
```

## Releases

There are none at the moment. The workflow that built and published them was for the earlier Python app, and went away
with it. It comes back once the Blood version has a package. Until then a merge to `main` publishes nothing.

## Development workflow

1. Create a branch: `git checkout -b feat/my-feature`
2. Make your changes, and run the tests in `blood/`: `blood test`
3. Before you commit, run `blood check` and `blood lint`
4. Push the branch and open a pull request. The same commands run there.

[blood/README.md](blood/README.md) says how to build and run the app.
