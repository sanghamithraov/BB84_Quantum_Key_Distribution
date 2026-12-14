# BEYOND THE CLASSICAL
## BB84 Quantum Key Distribution Simulator

An educational implementation of the BB84 quantum key distribution (QKD) protocol, built with Qiskit and Streamlit. It demonstrates qubit preparation and measurement, basis reconciliation, an intercept-resend eavesdropper, sample-based quantum bit error rate (QBER) estimation, and illustrative key post-processing.

> **Security notice:** This is an educational simulator, not a production-secure QKD system. Do not use it to generate or distribute real cryptographic keys. Its QBER sampling, privacy-amplification output-length estimate, key-verification mechanism, randomness, and classical-channel assumptions do not constitute a formal security proof or authenticated QKD implementation.

## Features

- BB84 qubit preparation and measurement using rectilinear (Z) and diagonal (X) bases.
- Basis reconciliation and sifted-key generation.
- Optional intercept-resend eavesdropper simulation.
- Sample-based QBER estimation and configurable threshold demonstration.
- Educational Hamming (7,4) error-reconciliation demonstration.
- Toeplitz hashing demonstration for privacy amplification.
- Local final-key comparison / verification demonstration.
- Streamlit interface with a cinematic 3D quantum-channel visualization.
- Security telemetry, key-lifecycle display, analytics, CSV export, and PDF experiment report.

## Project structure

```text
BB84_Quantum_Key_Distribution/
├── app.py
├── bb84.py
├── utils.py
├── eavesdropper.py
├── security_centre.py
├── observatory.py
├── error_correction.py
├── privacy_amplification.py
├── key_verification.py
├── quantum_observatory.py       # optional / alternative visualization, if retained
├── bb84_backup.py               # backup only; not the active protocol entry point
├── phase3_validation.py         # combined post-processing validation
├── phase4_validation.py         # application/integration validation
├── requirements.txt
├── .gitignore
└── README.md
```

The exact files may vary by project version. `app.py` is the Streamlit entry point. The active protocol path uses `bb84.py`, `utils.py`, and `eavesdropper.py`. Post-processing is handled by `error_correction.py`, `privacy_amplification.py`, and `key_verification.py`. The interface also uses `security_centre.py` and `observatory.py`.

## Requirements

- Python 3.12 is the project environment used for the recorded validation run. Other Python versions may work, but compatibility should be checked against the installed Qiskit and Streamlit releases.
- Internet access is needed to install packages. The 3D scene may load JavaScript libraries from external CDNs, so its full visualization may also require internet access.
- A modern browser with WebGL support is recommended.

## Setup on Windows

Open PowerShell or the VS Code terminal in the project directory.

### 1. Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

If Python 3.12 is unavailable, use another installed compatible Python version and verify dependency compatibility.

### 2. Activate it

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Check dependency consistency

```powershell
python -m pip check
```

The recorded project environment returned:

```text
No broken requirements found.
```

### 5. Run the application

```powershell
streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`. Open it in your browser.

## Using an existing virtual environment

If your existing project environment is working, activate it and run:

```powershell
python -m pip install -r requirements.txt
python -m pip check
streamlit run app.py
```

Do not delete your existing `venv` while the application is using it. You can create and test a new `.venv` separately before removing an old environment.

## Validation

The project includes validation scripts for the protocol and post-processing modules.

### Phase 3 — Cryptographic post-processing checks

Run:

```powershell
python phase3_validation.py
```

The recorded run reported all checks passed, including:
- Hamming (7,4) single-bit correction tests.
- Toeplitz output and seed-length checks.
- Deterministic output for the same input and public seed.
- Matching and mismatching final-key verification.
- A synthetic reconciliation → privacy-amplification → verification path.

The recorded integrated demonstration used a 140-bit input key, disclosed 60 parity bits, and produced a 64-bit illustrative output key. These values are test-run results, not fixed protocol guarantees.

### Phase 4 — Application and integration checks

Run:

```powershell
python phase4_validation.py
```

The recorded run reported:

```text
PHASE 4 SCRIPT SUMMARY: 34 PASS | 0 FAIL | 0 WARN
RESULT: AUTOMATED CHECKS COMPLETED; MANUAL BROWSER CHECKS REMAIN.
```

The recorded runtime checks included:
- Eve disabled: QBER 0.00%, accepted, 518 sifted bits.
- Eve enabled: QBER 20.00%, candidate rejected.
- Post-processing integration and mismatched-key rejection.
- CSV generation/parsing and PDF generation smoke tests.

These are results from one validation run. QBER and sifted-key values can vary between stochastic runs.

### Manual browser checks still required

The automated Phase 4 script does not control the browser or click Streamlit controls. Before release, manually:

1. Open `http://localhost:8501` and confirm the complete dashboard renders.
2. Check the 3D Alice/Bob/Eve scene, photon animation, and Bloch sphere.
3. Run a transmission with Eve disabled and inspect the displayed result.
4. Run a new transmission with Eve enabled and inspect the QBER and security verdict.
5. Confirm the visualization, telemetry, and security centre reflect the same completed run.
6. Inspect the key-lifecycle section, analytics, and transmission table.
7. Click the CSV and PDF download controls; open the downloaded files.
8. Check the browser console and Streamlit terminal for runtime errors.

The recorded automated results do not by themselves establish that every visual element or browser interaction has passed manual testing.

## Scientific and security limitations

- A finite sample QBER is an estimator. A low observed sample QBER does not prove that no eavesdropper is present.
- The educational threshold and sample fraction are not a complete finite-key security analysis. Any confidence interval describes sampling uncertainty; it is not a QKD security proof.
- The Hamming (7,4) module demonstrates single-bit correction per complete block. Multiple errors in a block may be miscorrected, and incomplete trailing blocks may remain unchanged. Parity disclosure also leaks information about the key.
- The privacy-amplification output-length estimate is a teaching heuristic, not a proven secure-key-length bound.
- A local SHA-256 comparison does not authenticate the classical channel or prevent a man-in-the-middle attack. Verification assumes the parties already have an authenticated way to compare tags; the simulator does not implement a complete classical-channel authentication protocol.
- A real QKD system requires a specified threat model, authenticated classical communication, appropriate and validated randomness, finite-key analysis, and broader security evaluation.

## Repository hygiene

Do not commit a virtual environment or local secrets. `.gitignore` excludes common environment, cache, generated-export, and editor files.

Before publishing, inspect the staged file list:

```powershell
git status --short
```

Ensure `venv/`, `.venv/`, `__pycache__/`, `.streamlit/secrets.toml`, environment files, and machine-specific files are not included. The current ignore rules also exclude generated PDF, CSV, and XLSX files; add a specific exception if a sample artifact is intentionally part of the repository. 


 Live Demo

Try BEYOND THE CLASSICAL here:

🌐 "Launch the BB84 Quantum Key Distribution Simulator" (https://sanghamithraov-bb84-quantum-key-distribution-app-sdpxxg.streamlit.app/)

The application is deployed using Streamlit Community Cloud and provides an interactive demonstration of the BB84 quantum key distribution protocol, including Alice–Bob communication, Eve's intercept-resend attack, QBER analysis, and educational cryptographic post-processing.

«Note: This is an educational simulator, not a production-secure QKD system.»

## License

Add a license file before presenting this project as open source. Until a license is added, reuse and redistribution permissions are not explicitly granted.
