# Source note — Deleted But Not Gone

This challenge shipped **no local files**. Its source is the public repository
referenced in `README.md`:

```
https://github.com/jacklachan/baker-street-casebook
```

A full checkout of the working tree is stored in `baker-street-casebook/`
and the complete git history is preserved in `baker-street-casebook.bundle`
(a standard git bundle). To restore a fully working repository with history:

```bash
git clone baker-street-casebook.bundle restored-casebook
cd restored-casebook
```

Full history is essential — the challenge hint ("He never was one for history")
refers to secrets removed in earlier commits.

The current `flag.txt` is a decoy; the real path is through the commit history
(e.g. the removed hardcoded debug token in commit `74c065b` and its predecessor
`efdbbd8`). Use `git log --all`, `git show <commit>`, and
`git log --all -S<needle>` on the cloned copy.
