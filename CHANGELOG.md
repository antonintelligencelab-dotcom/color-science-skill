# Changelog

## 0.6.0 (2026-12-29, first public release, beta)

- Every warning printed by the measuring tool now has its own `warnings:` line in the answer, word for word. Before, an assistant could shorten the line and lose one.
- A `CHANGE` verdict means one control on one target, even when you name several problems. The rest waits until that step is checked.
- The whole answer, section labels included, comes in the language you write in.
- The skill says how to install the two Python packages when they are missing, and continues with observations.
- README with two worked examples on film frames under a free license.

The scripts keep their own version numbers (`measure_roi` 0.4.2-beta.1, `capability_check` 0.5.0-beta.1) because their code has not changed in this release.
