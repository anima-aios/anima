# Contributing to Anima AIOS

Thank you for your interest in contributing to Anima AIOS!

## Branch Model

We use a **master + develop** branch model:

- **master** — Stable releases (protected, requires PR + CR)
- **develop** — Development branch (protected, requires PR)
- **feature/*** — Feature branches (e.g., `feature/v6.2.4-hook-system`)

## Development Workflow

### 1. Create Feature Branch

```bash
git checkout develop
git checkout -b feature/v6.2.4-your-feature
```

### 2. Develop and Commit

```bash
git add .
git commit -m "feat: implement your feature"
```

### 3. Push and Create PR

```bash
git push origin feature/v6.2.4-your-feature
```

Then create a Pull Request to `develop` branch.

### 4. Code Review

Wait for CR approval before merging.

## Release Process

### 1. Merge develop to master

```bash
git checkout master
git merge develop
git tag v6.2.4
git push origin master --tags
```

### 2. Create Release

- Update CHANGELOG.md
- Create Gitee Release with changelog
- Announce to users

## Code Standards

- TypeScript strict mode
- ESLint + Prettier
- Functions ≤ 50 lines
- Self-explanatory naming
- Tests required for new features

## Documentation

- Update docs for new features
- Keep CHANGELOG.md up to date
- Add examples for complex features

---

_Architecture can only evolve, never degenerate._
_First be honest, then iterate. Code must live up to its promises._
