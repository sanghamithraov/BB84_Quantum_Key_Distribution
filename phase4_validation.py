"""
BEYOND THE CLASSICAL — Phase 4 integrated application validation

Place this file in the same folder as app.py and run:
    python phase4_validation.py

This script validates project structure, module imports, BB84 runtime behaviour,
the cryptographic post-processing path, and CSV/PDF dependency smoke tests.
It does NOT automate browser rendering or Streamlit button interaction.
Educational simulator validation only; not a production QKD security proof.
"""
from __future__ import annotations

import ast
import csv
import importlib
import io
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PASS_COUNT = 0
FAIL_COUNT = 0
WARN_COUNT = 0


def report(status: str, label: str, detail: str = "") -> None:
    global PASS_COUNT, FAIL_COUNT, WARN_COUNT
    if status == "PASS":
        PASS_COUNT += 1
        print(f"[PASS] {label}" + (f" — {detail}" if detail else ""))
    elif status == "WARN":
        WARN_COUNT += 1
        print(f"[WARN] {label}" + (f" — {detail}" if detail else ""))
    else:
        FAIL_COUNT += 1
        print(f"[FAIL] {label}" + (f" — {detail}" if detail else ""))


def import_module(name: str):
    try:
        module = importlib.import_module(name)
        report("PASS", f"Import {name}")
        return module
    except Exception as exc:
        report("FAIL", f"Import {name}", f"{type(exc).__name__}: {exc}")
        return None


def main() -> int:
    print("\n====================================================")
    print(" PHASE 4 — FULL APPLICATION INTEGRATION VALIDATION")
    print("====================================================\n")
    print(f"Project folder: {ROOT}\n")

    # 1. Project structure and source integrity
    required_files = [
        "app.py", "bb84.py", "utils.py", "eavesdropper.py",
        "error_correction.py", "privacy_amplification.py",
        "key_verification.py", "security_centre.py", "observatory.py",
    ]
    missing = []
    for filename in required_files:
        if (ROOT / filename).is_file():
            report("PASS", f"Project file exists: {filename}")
        else:
            report("FAIL", f"Project file exists: {filename}")
            missing.append(filename)

    app_path = ROOT / "app.py"
    app_source = ""
    if app_path.is_file():
        try:
            app_source = app_path.read_text(encoding="utf-8")
            ast.parse(app_source, filename=str(app_path))
            report("PASS", "app.py syntax parses")
        except Exception as exc:
            report("FAIL", "app.py syntax parses", f"{type(exc).__name__}: {exc}")

        for token, description in [
            ("streamlit", "Streamlit application reference"),
            ("run_bb84", "BB84 engine integration"),
            ("render_security_centre", "Security centre integration"),
            ("reconcile_keys", "Error correction integration"),
            ("toeplitz_hash", "Privacy amplification integration"),
            ("verify_final_keys", "Key verification integration"),
            ("create_experiment_pdf", "PDF report generator"),
            ("download_button", "Streamlit download controls"),
        ]:
            report(
                "PASS" if token in app_source else "WARN",
                description,
                "found in app.py" if token in app_source else "not found by static scan",
            )

    # 2. Import active project modules
    modules = {}
    for name in [
        "utils", "eavesdropper", "bb84", "error_correction",
        "privacy_amplification", "key_verification",
        "security_centre", "observatory",
    ]:
        module = import_module(name)
        if module is not None:
            modules[name] = module

    # 3. Actual BB84 runtime tests using the project's quantum functions
    bb84 = modules.get("bb84")
    normal_result = None
    eve_result = None
    if bb84 is not None and hasattr(bb84, "run_bb84"):
        try:
            normal_result = bb84.run_bb84(n=1000, eve_enabled=False)
            qber = float(normal_result["sample_qber"])
            accepted = bool(normal_result["key_accepted"])
            ok = (
                qber == 0.0
                and accepted
                and len(normal_result["remaining_alice"])
                    == len(normal_result["remaining_bob"])
            )
            report(
                "PASS" if ok else "FAIL",
                "BB84 runtime — Eve OFF",
                f"QBER={qber:.2f}%, accepted={accepted}, "
                f"sifted={normal_result['sifted_length']}",
            )
        except Exception as exc:
            report("FAIL", "BB84 runtime — Eve OFF", f"{type(exc).__name__}: {exc}")

        try:
            eve_result = bb84.run_bb84(n=1000, eve_enabled=True)
            qber = float(eve_result["sample_qber"])
            accepted = bool(eve_result["key_accepted"])
            if qber > 0 and not accepted:
                report(
                    "PASS", "BB84 runtime — Eve ON",
                    f"QBER={qber:.2f}%, candidate rejected",
                )
            else:
                report(
                    "WARN", "BB84 runtime — Eve ON",
                    f"QBER={qber:.2f}%, accepted={accepted}; "
                    "sampling variation or threshold outcome needs review",
                )
        except Exception as exc:
            report("FAIL", "BB84 runtime — Eve ON", f"{type(exc).__name__}: {exc}")
    else:
        report("FAIL", "BB84 runtime tests", "bb84.run_bb84 is unavailable")

    # 4. Post-processing integration on a sufficiently long clean candidate key
    try:
        if normal_result is None:
            raise RuntimeError("Normal BB84 run did not produce a result.")

        rec_mod = modules["error_correction"]
        pa_mod = modules["privacy_amplification"]
        kv_mod = modules["key_verification"]

        alice_key = list(normal_result["remaining_alice"])
        bob_key = list(normal_result["remaining_bob"])
        if len(alice_key) < 32:
            raise RuntimeError(
                f"Candidate key too short for integration smoke test: {len(alice_key)} bits"
            )

        rec = rec_mod.reconcile_keys(alice_key, bob_key)
        if not rec["keys_match"]:
            raise RuntimeError("Hamming reconciliation did not produce matching keys.")
        report("PASS", "Pipeline — error reconciliation", 
               f"{rec['errors_corrected']} corrected; "
               f"{rec['disclosed_parity_bits']} parity bits disclosed")

        out_len = pa_mod.estimate_output_length(
            len(alice_key), rec["disclosed_parity_bits"], 16
        )
        if out_len < 1:
            raise RuntimeError("Illustrative privacy-amplification output length is zero.")

        alice_hash = pa_mod.toeplitz_hash(alice_key, out_len)
        bob_hash = pa_mod.toeplitz_hash(
            rec["corrected_bob_key"], out_len, alice_hash["seed_bits"]
        )
        report(
            "PASS" if len(alice_hash["output_bits"]) == out_len
                    and alice_hash["output_bits"] == bob_hash["output_bits"]
            else "FAIL",
            "Pipeline — Toeplitz privacy amplification",
            f"{len(alice_key)} input bits → {out_len} illustrative output bits",
        )

        verified = kv_mod.verify_final_keys(
            alice_hash["output_bits"], bob_hash["output_bits"]
        )
        report(
            "PASS" if verified["keys_match"] and verified["status"] == "VERIFIED"
            else "FAIL",
            "Pipeline — final key verification",
            verified["status"],
        )

        altered = bob_hash["output_bits"].copy()
        altered[0] ^= 1
        mismatch = kv_mod.verify_final_keys(alice_hash["output_bits"], altered)
        report(
            "PASS" if not mismatch["keys_match"] and mismatch["status"] == "MISMATCH"
            else "FAIL",
            "Pipeline — mismatched final key rejection",
            mismatch["status"],
        )
    except Exception as exc:
        report("FAIL", "End-to-end cryptographic pipeline", f"{type(exc).__name__}: {exc}")
        traceback.print_exc()

    # 5. Export dependency smoke tests (no files are written to the project)
    try:
        import pandas as pd
        frame = pd.DataFrame({"sequence": [1, 2], "bit": [0, 1]})
        csv_text = frame.to_csv(index=False)
        parsed = list(csv.DictReader(io.StringIO(csv_text)))
        report(
            "PASS" if len(parsed) == 2 and parsed[1]["bit"] == "1" else "FAIL",
            "CSV export dependency smoke test",
            "pandas CSV generated and parsed in memory",
        )
    except Exception as exc:
        report("FAIL", "CSV export dependency smoke test", f"{type(exc).__name__}: {exc}")

    try:
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer)
        doc.build([Paragraph("BB84 Phase 4 PDF smoke test", getSampleStyleSheet()["BodyText"])])
        report(
            "PASS" if buffer.getvalue().startswith(b"%PDF") else "FAIL",
            "PDF export dependency smoke test",
            f"generated {len(buffer.getvalue())} bytes in memory",
        )
    except Exception as exc:
        report("FAIL", "PDF export dependency smoke test", f"{type(exc).__name__}: {exc}")

    # 6. Report limitations that require a human/browser session
    print("\n--- MANUAL BROWSER CHECKS STILL REQUIRED ---")
    print("[MANUAL] Open http://localhost:8501 and confirm the complete dashboard renders.")
    print("[MANUAL] Check 3D Alice/Bob/Eve scene, photon animation and Bloch sphere.")
    print("[MANUAL] Click the simulation controls with Eve OFF and Eve ON.")
    print("[MANUAL] Confirm UI telemetry and security centre match the latest run.")
    print("[MANUAL] Click CSV and PDF downloads and open the downloaded files.")
    print("[MANUAL] Check browser console and Streamlit terminal for runtime errors.")

    print("\n--- SECURITY SCOPE ---")
    print("This validates educational simulator behaviour, not production QKD security.")
    print("The output-length estimator is illustrative, not a finite-key security proof.")
    print("SHA-256 key tags do not authenticate the classical channel.")
    print("Hamming (7,4) is a teaching reconciliation code, not production QKD correction.")

    print("\n====================================================")
    print(f"PHASE 4 SCRIPT SUMMARY: {PASS_COUNT} PASS | {FAIL_COUNT} FAIL | {WARN_COUNT} WARN")
    print("====================================================")
    if FAIL_COUNT:
        print("RESULT: REVIEW FAILURES BEFORE ACCEPTANCE.")
        return 1
    print("RESULT: AUTOMATED CHECKS COMPLETED; MANUAL BROWSER CHECKS REMAIN.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
