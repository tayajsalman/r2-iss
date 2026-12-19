import streamlit as st
from calculator import calculate_r2_iss

def main():
    st.set_page_config(
        page_title="R2-ISS Staging Calculator",
        page_icon="🏥",
        layout="centered",
        initial_sidebar_state="collapsed"
    )

    # Force light theme
    st.markdown("""
        <script>
            var elements = window.parent.document.getElementsByTagName('html');
            elements[0].setAttribute('data-theme', 'light');
        </script>
        """, unsafe_allow_html=True)

    # Add this to your existing CSS to ensure text visibility
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        :root {
            /* Use Streamlit's CSS variables for theming */
            --primary-color: var(--primary-color, #2563eb);
            --background-color: var(--background-color, #ffffff);
            --secondary-background-color: var(--secondary-background-color, #f8fafc);
            --text-color: var(--text-color, #0F172A);
            --font: 'Inter', sans-serif;
        }

        /* Update component styles to use theme variables */
        .main-header {
            padding: 2rem 0;
            margin: 1rem 0 2rem 0;
        }

        .header-title {
            color: var(--text-color);
            font-family: var(--font);
            font-size: 2.25rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            margin-bottom: 0.5rem;
            text-align: center;
        }

        .header-subtitle {
            color: var(--text-color);
            opacity: 0.8;
            font-size: 1.1rem;
            text-align: center;
            font-weight: 400;
        }

        .content-card {
            background: var(--background-color);
            padding: 2rem;
            border-radius: 12px;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(0, 0, 0, 0.1);
            margin-bottom: 1.5rem;
        }

        .section-title {
            color: var(--text-color);
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid rgba(0, 0, 0, 0.1);
        }

        /* Radio and Checkbox containers */
        .stRadio > div, .stCheckbox > div {
            background: var(--secondary-background-color);
            padding: 0.75rem 1rem;
            border-radius: 8px;
            border: 1px solid rgba(0, 0, 0, 0.1);
            margin: 0.5rem 0;
            transition: all 0.2s ease;
        }

        .stRadio > div:hover, .stCheckbox > div:hover {
            border-color: var(--primary-color);
            background: color-mix(in srgb, var(--primary-color) 10%, var(--secondary-background-color));
        }

        /* Results section */
        .breakdown-item {
            background: var(--secondary-background-color);
            color: var(--text-color);
            padding: 1rem;
            border-radius: 6px;
            margin-bottom: 0.5rem;
            border-left: 4px solid var(--primary-color);
        }

        /* Stage display - keep original colors for risk levels */
        .stage-display {
            padding: 2rem;
            border-radius: 8px;
            text-align: center;
            margin-bottom: 1.5rem;
            color: white !important;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }

        .stage-display .stage-title {
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }

        .stage-display .stage-points {
            font-size: 1.1rem;
            opacity: 0.9;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }

        /* Footer */
        .footer {
            text-align: center;
            padding-top: 2rem;
            margin-top: 3rem;
            border-top: 1px solid rgba(0, 0, 0, 0.1);
            color: var(--text-color);
            opacity: 0.8;
        }

        .footer p {
            margin: 0.5rem 0;
            font-size: 0.875rem;
        }

        /* Table styles */
        .stTable {
            color: var(--text-color);
        }

        /* Info boxes */
        .stAlert {
            color: var(--text-color);
            background: var(--secondary-background-color);
        }
        </style>
    """, unsafe_allow_html=True)

    # Header
    st.markdown("""
        <div class="main-header">
            <div class="header-title">R2-ISS Staging Calculator</div>
            <div class="header-subtitle">Prognostic staging for newly diagnosed multiple myeloma</div>
        </div>
    """, unsafe_allow_html=True)

    with st.expander("About R2-ISS"):
        st.markdown("""
            R2-ISS estimates prognosis at diagnosis in **newly diagnosed multiple myeloma**.
            It is not a diagnostic tool or a treatment recommendation.
            Use baseline results and confirm the applicable lab reference range.

            Sources: [D’Agostino et al., JCO 2022, Table 2](https://doi.org/10.1200/JCO.21.02614)
            (R2-ISS) and [Greipp et al., JCO 2005](https://doi.org/10.1200/JCO.2005.04.242)
            (ISS).
        """)

    # Main content
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    
    # Split into two columns for inputs and results
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown('<div class="section-title">Clinical Parameters</div>', unsafe_allow_html=True)
        b2m = st.number_input("Serum β2-microglobulin (mg/L)", min_value=0.0,
                               value=None, format="%.3f")
        st.caption("Below **3.5 mg/L** meets the β2M requirement for ISS I. "
                   "At **5.5 mg/L or higher**, ISS is III regardless of albumin.")
        albumin = st.number_input("Serum albumin (g/dL)", min_value=0.0,
                                   value=None, format="%.3f")
        st.caption("ISS I also requires albumin of **3.5 g/dL or higher**. "
                   "If β2M is below 3.5 mg/L but albumin is below 3.5 g/dL, ISS is II.")
        ldh = st.number_input("Your LDH result (U/L)", min_value=0.0,
                               value=None, format="%.3f")
        ldh_uln = st.number_input("Lab LDH upper limit of normal (U/L)",
                                   min_value=0.0, value=None, format="%.3f",
                                   help="Use the highest number in the LDH reference range on the report. "
                                        "This is not a second measurement.")
        st.caption("**Example:** If your report says LDH **250 U/L** with a reference range "
                   "of **120–240 U/L**, enter **250** in the first box and **240** in the second. "
                   "Only a result above the range adds 1 point.")

        st.markdown('<div class="section-title">Cytogenetic Abnormalities</div>',
                    unsafe_allow_html=True)
        options = ("Detected", "Not detected", "Unknown / not tested")
        del17p = st.selectbox("del(17p)", options, index=None)
        t414 = st.selectbox("t(4;14)", options, index=None)
        gain1q = st.selectbox("1q gain or amplification", options, index=None)

    with col2:
        st.markdown('<div class="section-title">Point Breakdown</div>', unsafe_allow_html=True)
        flags = (del17p, t414, gain1q)
        if any(v is None for v in (b2m, albumin, ldh, ldh_uln, *flags)):
            st.info("Enter all baseline results to calculate the stage.")
        elif "Unknown / not tested" in flags:
            st.warning("R2-ISS not calculated: one or more cytogenetic results are unknown.")
        else:
            try:
                results = calculate_r2_iss(
                    b2m, albumin, ldh, ldh_uln, *(v == "Detected" for v in flags)
                )
            except ValueError as exc:
                st.warning(str(exc))
            else:
                colors = {
                    "I": ("#059669", "#047857"),
                    "II": ("#ca8a04", "#a16207"),
                    "III": ("#ea580c", "#c2410c"),
                    "IV": ("#b91c1c", "#991b1b"),
                }
                start, end = colors[results.r2_iss_stage.split()[1]]
                st.markdown(f"""
                    <div class="stage-display" style="background: linear-gradient(135deg, {start}, {end})">
                        <div class="stage-title">{results.r2_iss_stage}</div>
                        <div class="stage-points">Total Points: {results.total_points:g}</div>
                    </div>
                """, unsafe_allow_html=True)
                if results.iss_stage == "I":
                    iss_reason = (f"β2M {b2m:g} mg/L is below 3.5 and albumin "
                                  f"{albumin:g} g/dL is at least 3.5.")
                elif results.iss_stage == "III":
                    iss_reason = f"β2M {b2m:g} mg/L is at least 5.5, regardless of albumin."
                elif b2m < 3.5:
                    iss_reason = (f"β2M {b2m:g} mg/L is below 3.5, but albumin "
                                  f"{albumin:g} g/dL is below 3.5.")
                else:
                    iss_reason = (f"β2M {b2m:g} mg/L is at least 3.5 but below 5.5, "
                                  "regardless of albumin.")
                points_label = "point" if results.iss_points == 1 else "points"
                iss_message = (f"ISS Stage {results.iss_stage}: {results.iss_points:g} "
                               f"{points_label}. {iss_reason}")
                for message in (iss_message, *results.breakdown_messages[1:]):
                    st.markdown(f'<div class="breakdown-item">{message}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Reference Guide section
    st.markdown('<div class="content-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">R2-ISS Stage Reference</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        data = {
            "Stage": ["R2-ISS I", "R2-ISS II", "R2-ISS III", "R2-ISS IV"],
            "Points": ["0", "0.5 - 1", "1.5 - 2.5", "3 - 5"]
        }
        st.table(data)
        
    with col2:
        st.info("""
            **Scoring Components:**
            - ISS I / II / III: 0 / 1 / 1.5 points
            - LDH above the lab upper limit: 1 point
            - Cytogenetic abnormalities
                - del(17p): 1 point
                - t(4;14): 1 point
                - 1q gain/amp: 0.5 points
        """)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
        <div class="footer">
            <p>© 2024 R2-ISS Calculator | Developed by Taya Salman</p>
            <p>Educational decision support. Verify inputs and staging independently before clinical use.</p>
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
