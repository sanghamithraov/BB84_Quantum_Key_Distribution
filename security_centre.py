import streamlit as st


def render_security_centre(res, eve_active=False):

    st.markdown("---")
    st.markdown("## 🛡️ SECURITY ANALYSIS CENTRE")
    st.caption(
        "Quantum channel integrity • Sample-based error analysis"
    )

    sample_size = res.get("sample_size", 0)
    errors = res.get("sample_errors", res.get("errors", 0))
    qber = float(res.get("sample_qber", res.get("qber", 0)))
    threshold = float(res.get("threshold", 11.0))
    remaining = res.get("remaining_key_length", 0)
    accepted = res.get("key_accepted", qber <= threshold)

    # Security telemetry
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("SAMPLE SIZE", sample_size)
    c2.metric("SAMPLE ERRORS", errors)
    c3.metric("SAMPLE QBER", f"{qber:.2f}%")
    c4.metric("CANDIDATE KEY BITS", remaining)

    st.markdown("### CHANNEL INTEGRITY")

    # QBER visualisation
    st.progress(min(max(qber / 100, 0.0), 1.0))

    st.caption(
        f"Observed QBER: {qber:.2f}% | "
        f"Illustrative threshold: {threshold:.2f}%"
    )

    if accepted:
        st.success(
            "SAMPLE ACCEPTED — the observed QBER is within "
            "the configured threshold."
        )
    else:
        st.error(
            "SAMPLE REJECTED — the observed QBER exceeds "
            "the configured threshold."
        )

    # Eavesdropper status
    st.markdown("### EAVESDROPPER INTELLIGENCE")

    if eve_active:
        st.warning(
            "Eve's intercept-resend attack was enabled "
            "for this transmission."
        )
    else:
        st.info(
            "Eve's intercept-resend attack was disabled "
            "for this transmission."
        )

    # Sample comparison
    alice_sample = res.get("sample_alice", [])
    bob_sample = res.get("sample_bob", [])

    if alice_sample and bob_sample:
        st.markdown("### DISCLOSED SAMPLE COMPARISON")

        st.dataframe(
            {
                "Position": list(range(1, len(alice_sample) + 1)),
                "Alice": alice_sample,
                "Bob": bob_sample,
                "Match": [
                    "Yes" if a == b else "ERROR"
                    for a, b in zip(alice_sample, bob_sample)
                ],
            },
            use_container_width=True,
            hide_index=True,
        )

    st.caption(
        "Educational simulation only. Sample acceptance does not "
        "prove unconditional security. Error correction, privacy "
        "amplification, authenticated communication and finite-key "
        "analysis are not established by this dashboard."
    )