import streamlit as st
import pandas as pd

st.markdown(
    """
    <style>
    .centered-header {
        text-align: center;
    }
    .about-card {
        background-color: rgba(128, 128, 128, 0.08);
        padding: 1.4rem;
        border-radius: 10px;
        border: 1px solid rgba(128, 128, 128, 0.2);
        height: 100%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 1. HEADER & MISSION
# ---------------------------------------------------------
st.markdown("<h2 class='centered-header'>About This Cheminformatics Workbench</h2>", unsafe_allow_html=True)
st.markdown(
    "<p class='centered-header' style='font-size: 1.1rem; opacity: 0.85; max-width: 850px; margin: 0 auto;'>"
    "Built to bridge visual molecular inspection, bit-level fingerprint interpretability, and real-world bioactivity "
    "data in a single, lightweight web application."
    "</p>",
    unsafe_allow_html=True,
)

st.divider()

# ---------------------------------------------------------
# 2. COMPUTATIONAL METHODOLOGY
# ---------------------------------------------------------
st.subheader("Computational Pipeline & Methodology")

m_col1, m_col2, m_col3 = st.columns(3)

with m_col1:
    st.markdown(
        """
        <div class="about-card">
            <h4>Structure & 3D Conformers</h4>
            <p>Input SMILES strings are validated and canonicalized using <b>RDKit</b>. Explicit hydrogens are added prior to 3D coordinate embedding (ETKDG) and energy minimization via the <b>MMFF94</b> force field.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m_col2:
    st.markdown(
        """
        <div class="about-card">
            <h4>Fingerprint Bit Mapping</h4>
            <p>Substructure environments are hashed into binary bit vectors. The Substructure Explorer maps active Morgan bit indices back to their exact central atoms and bond radii.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m_col3:
    st.markdown(
        """
        <div class="about-card">
            <h4>Experimental Bioactivity</h4>
            <p>Each molecule's <b>Standard InChIKey</b> is queried against the public <b>EMBL-EBI ChEMBL REST API</b> to retrieve measured IC50 values and normalized pIC50 (pChEMBL) potency scores.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ---------------------------------------------------------
# 3. TECH STACK & DATA SOURCES
# ---------------------------------------------------------
st.subheader("Technology Stack & Data Sources")

tech_stack = [
    {"Component": "Frontend & Web Framework", "Tool / Source": "Streamlit (Python)", "Role": "Interactive UI, multi-page routing, and responsive 1440px layout"},
    {"Component": "Cheminformatics Engine", "Tool / Source": "RDKit", "Role": "SMILES parsing, 2D rendering, MMFF94 3D conformers, descriptors & fingerprints"},
    {"Component": "3D Molecular Viewer", "Tool / Source": "py3Dmol / 3Dmol.js", "Role": "Hardware-accelerated WebGL 3D molecular visualization"},
    {"Component": "Bioactivity Database", "Tool / Source": "ChEMBL API (EMBL-EBI)", "Role": "Live lookup of preferred compound names, ChEMBL IDs, and IC50/pIC50 assays"},
]
st.dataframe(pd.DataFrame(tech_stack), use_container_width=True, hide_index=True)

st.divider()

# ---------------------------------------------------------
# 4. DISCLAIMER, AUTHOR & CITATION
# ---------------------------------------------------------
col_disc, col_author = st.columns([1.2, 1])

with col_disc:
    st.subheader("⚠️ Scientific Disclaimer")
    st.info(
        "• **3D Conformers:** Generated 3D geometries represent low-energy gas-phase MMFF94 approximations and may differ from bioactive or solid-state crystal conformations.\n\n"
        "• **Research Use Only:** Physicochemical descriptors, similarity scores, and retrieved ChEMBL bioactivity records are intended strictly for educational and computational research purposes."
    )

with col_author:
    st.subheader("👤 Developer & Version Info")
    st.markdown(
        """
        * **Version:** `v1.0.0` (2026)
        * **Developer:** Mike Odeny
        * **Focus:** Cheminformatics, Molecular Modeling & Drug Discovery Tools
        """
    )
    st.code(
        "Odeny, O.M. (2026). Comprehensive Molecular Suite & Fingerprint Comparator (v1.0.0).",
        language="text",
    )