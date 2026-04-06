# CHECKLIST

## Identity

- baseline id: `hbn-local-poc-20260406`
- route: `import`
- owner stage: `baseline`

## Core

- [x] baseline object and route are explicit
- [x] dataset / split and metric contract are explicit enough to judge comparability
- [x] `PLAN.md` captures the command path, expected outputs, acceptance condition, and fallback
- [ ] smoke decision is explicit:
  - fresh smoke rerun is under monitoring through an import-time diagnostic after two silent-start launches
- [ ] real validation/run decision is explicit:
  - keep the current closed-loop sw-like single artifact as audited evidence first, then decide whether a rerun is still worth the cost after smoke trust is established
- [x] expected result files and required metrics are checked
- [ ] baseline is accepted, blocked, or waived with a durable note

## Closeout

- [ ] concise `1-2` sentence baseline summary written
- [ ] next stage named explicitly

## Optional Expansion

- [ ] paper source identified
- [x] repo source identified
- [ ] paper read enough to restate the core method faithfully
- [x] repo read enough to identify the real entrypoints
- [x] main files to inspect or modify listed
- [x] working directory confirmed
- [x] environment route chosen
- [x] key dependencies checked
- [ ] model / data download path confirmed
- [ ] fallback source recorded for critical downloads
- [x] monitoring cadence started
- [x] health signals confirmed
- [x] any execution deviation reflected back into `PLAN.md`
- [ ] verification note written
