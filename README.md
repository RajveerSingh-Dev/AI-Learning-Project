# ChronoAPK

Local-first Android APK static triage and mobile evidence timeline workspace for HACKDEFEND'26 Problem Statement #2. Parsing, deterministic scoring, correlation, persistence and report generation run locally; no threat-intelligence API is required.

## Requirements
- Python 3.11+
- Node.js 20+ and npm

## Run locally
Open two terminals from `chronoapk/`.

```bash
# Terminal 1 — backend
python -m venv .venv
source .venv/bin/activate             # Windows: .venv\\Scripts\\activate
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

```bash
# Terminal 2 — frontend
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```
Open the Vite URL (normally http://localhost:5173). The Vite dev proxy forwards `/api` to the local FastAPI service.

## Verify
From the project root, run timeline parser regression tests and build the frontend:

```bash
python -m pytest -q
cd frontend && npm run build
```

## Demo
Click **Load demo case** in the app. Or generate reproducible fixture files with:

```bash
python sample_data/generate_fixtures.py
```

Swagger docs are at http://localhost:8000/docs. The backend creates `backend/chronoapk.sqlite3` on first launch.

## API
- `POST /api/analyze/apk` multipart `file` — ZIP/APK metadata, permissions, components where manifest strings are parseable, embedded IOC strings, API indicators and explainable score.
- `POST /api/analyze/timeline` multipart `file` — JSON, CSV, or timestamped text/logcat normalization.
- `POST /api/correlate` JSON `{apk, events, case_name?}` — IOC correlation, attack chains, graph and case persistence.
- `POST /api/demo/seed` — seed bundled synthetic case.
- `GET /api/cases`, `GET /api/cases/{id}`, `GET /api/cases/{id}/export`.

## Analysis notes, verification & limitations
- APK analysis is static and never executes the uploaded app. It fingerprints bytes, reads ZIP/resource strings, and uses Androguard (when available) to decode manifest/DEX data, inventory methods, map method references, extract certificates, and emit BD-001 (potential device-identifier access) / BD-002 (potential location access) indicators. Androguard parsing is best-effort: malformed, obfuscated, or unsupported APKs may yield partial fields; the API returns parser notices. Install the declared dependencies in `backend/requirements.txt` for the expanded parser.
- BD-001/BD-002 are static leads—not proof of runtime behavior. Permissions, strings, and method references do not independently confirm that data was collected or transmitted.
- APK signing certificate extraction depends on Androguard successfully parsing the signing scheme and certificate. The demo certificate is synthetic and clearly fixture data.
- Timeline imports preserve records with missing/invalid timestamps in an unsequenced review bucket. Parseable timezone offsets normalize to UTC; timestamp-free/naive values are explicitly marked as assumed UTC. Exact duplicates are flagged and kept, not silently deleted. Original text, source artifact and row number are retained for review. This is not a forensic acquisition tool.
- Automated parser regression tests cover timezone conversion, invalid timestamps, duplicate retention, and naive-time annotation: `python -m pytest -q`.
- IOC graph relationships are based on extracted strings and supplied timeline data. They do not establish infrastructure attribution; no external intel/country/ASN lookup is enabled.
- The sample fixture is synthetic and uses documentation-reserved IP space (`198.51.100.0/24`) and a reserved `.example` domain. Risk scores are deterministic heuristic triage, not a malware verdict. Preserve original evidence independently and validate findings using appropriate forensic procedures.
