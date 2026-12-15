# kona

[![ci](https://github.com/project-sekai-ctf/konata/actions/workflows/lint_test.yml/badge.svg)](https://github.com/project-sekai-ctf/konata/actions/workflows/lint_test.yml)
[![pypi](https://img.shields.io/pypi/v/konata.svg)](https://pypi.python.org/project/konata)
[![license](https://img.shields.io/github/license/project-sekai-ctf/konata.svg)](https://github.com/project-sekai-ctf/konata/blob/master/LICENSE)

kona is a CTF tool for managing challenges and deploying them across multiple CTF platforms. It aims to fix the problems we have experienced while hosting CTFs.

Please see [rCTF docs](https://rctf.osec.io/integrations/konata/) for the documentation.

## Pruning rCTF challenges

A full `kona sync` only warns about untracked challenges. Use `kona sync -d quals --prune`
only when that directory represents the entire rCTF scoreboard. After syncing, review the
target and IDs before confirming permanent deletion of the listed challenges and their solves.
Hidden challenges, manual entries and other rounds on the same site are also candidates.

Pruning requires an rCTF-only configuration and a full, nonempty sync with no skipped
challenges. Declining leaves the normal sync in place. Deletions run one by one and
cannot be rolled back if a later request fails.

## Acknowledgements

* [rcds](https://github.com/redpwn/rcds) - inspiration
* [idekctf](https://github.com/idekctf) (JoshL & Trixter) - rCTF api reference, inspiration
* [ctfcli](https://github.com/ctfd/ctfcli) - CTFd api reference, inspiration
