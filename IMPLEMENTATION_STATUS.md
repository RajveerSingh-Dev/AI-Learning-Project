# ChronoAPK milestone checklist

Status reflects the current local project only. A check mark in another project's checklist is not evidence of completion here.

| Milestone | Current status | Notes |
|---|---|---|
| APK metadata extraction | Implemented (best effort) | Androguard metadata and binary manifest when parsing succeeds; readable ZIP fallback. |
| SHA-256 fingerprinting | Implemented | Hash of original uploaded APK bytes. |
| URL/IP/domain extraction | Implemented (static/readable content) | No guarantee against obfuscation, encrypted strings, or unsupported packaging. |
| Manifest analysis | Implemented (Androguard best effort) | Fallback manifest regex does not decode binary XML itself. |
| DEX inventory | Implemented (Androguard best effort) | DEX file, method, and distinct class counts; capped method list in response. |
| Method invocation analysis | Implemented (Androguard best effort) | Static caller-to-callee references; not runtime execution traces. |
| Evidence correlation | Implemented | Package-aware install anchor and embedded IOC match within 10 minutes. |
| BD-001 | Implemented | Potential device-identifier access static lead; not a runtime finding. |
| BD-002 | Implemented | Potential location access with API-only / permission-only / both status. |
| FastAPI integration | Implemented | Upload, timeline, correlate, case, export, demo routes. |
| React + Vite APK interface | Implemented | APK inspector surfaces DEX/methods, behavior indicators, certificate and IOCs. |
| Certificate analysis | Implemented, parser-dependent | Uses Androguard certificate extraction plus cryptography parsing; real APK parsing can still fail. Synthetic demo cert is mock data. |
| C2 infrastructure analysis | Partial | Local graph links APK, certificate, permissions, IOC strings and matching observed events; no external ASN/country attribution. |
| Timeline implementation | Implemented with explicit uncertainty | JSON/CSV/text; UTC normalization; original timestamp/source ref/raw line; invalid events retained in unsequenced bucket; duplicates flagged and kept. Naive timestamps are marked assumed UTC. |
| Automated timeline + risk tests | Implemented | Regression tests cover offsets, invalid timestamps, duplicate retention, naive timestamps, BD indicators, and scoring. |
| Final combined browser verification | Partial | Frontend production build, backend smoke tests, and API integration checks passed. Full hands-on verification against a variety of real APKs and browsers remains needed. |
| GitHub repository upload | External action required | No GitHub account/repository was supplied or upload performed. Push the project after reviewing secrets and licensing. |
| Team onboarding | External action required | Coordinate with Rajveer Singh, Srishti, Vishavjit Singh, and Simran. |
| Proposal/PPT submission | Prepared, not submitted | ChronoAPK presentation exists as a local file; submission to the event portal is not confirmed. |

## Validation run in this workspace
- `python -m pytest -q`: 4 tests passed.
- `npm run build` in `frontend/`: successful Vite production build.
- FastAPI timeline upload smoke test: six demo events normalized successfully.
- Invalid/non-APK upload smoke test: degraded with a clear parser warning instead of crashing.

For actual forensic use, test with known APKs in an isolated environment, compare the output with independent tooling, preserve original evidence separately, and record acquisition chain-of-custody details.
