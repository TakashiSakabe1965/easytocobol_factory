\# CHANGELOG



\## v1.0.0 (2026-07-06)



Initial public baseline release.



\### Features



\- EASY → COBOL変換

\- FDREAD対応

\- NOOF対応

\- NOEXIT対応

\- ESCAPEZERO

\- GROUP MOVE対応

\- ORPHAN FILE対策

\- REDEFINES CLONE

\- UNIQUE PARAGRAPH

\- IBM Fixed Format出力

## v1.0.0 - V1.0 baseline fixed policy

- Fixed `easytocobol_factory_v1.0.py` as the official V1.0 baseline.
- Base source: V27.51.
- Adopted: FDREAD reinforcement, NOOF elimination, EXIT elimination policy, ESCAPEZERO, GROUP definition preservation, ORPHAN FILE detection, REDEFINES clone protection, unique paragraph name handling, IBM 72-column safety, and TXT output standardization.
- Not adopted in source: development history display, Stage Trace display, development-only comments, embedded version history, default LRECL assumptions, and unnecessary screen explanations.
- Development history is managed in `CHANGELOG.md`, not embedded in program source.
