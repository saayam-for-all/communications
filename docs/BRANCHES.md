# Communications: branch policy

> **Proposed**, modeled on the [spatial branch policy](https://github.com/saayam-for-all/spatial/blob/test/docs/BRANCHES.md). The `test` and `dev` branches do not exist here yet; a Team Lead needs to create them and set `test` as the default.

| Branch | Role | Who writes | Who merges |
| --- | --- | --- | --- |
| `test` | Default branch; day-to-day integration | Engineers, through feature / fix / docs / ci branches | Peer review |
| `dev` | Stabilized integration, promoted from `test` | Team Lead | Team Lead |
| `main` | Release line, promoted from `dev` | Team Lead | Team Lead |

## Engineer workflow

1. `git fetch origin && git switch test && git pull` (use `main` until `test` exists)
2. Create a branch: `feature/...`, `fix/...`, `docs/...` or `ci/...`
3. Open a pull request into `test` (into `main` until `test` exists)
4. CI must pass before review
