import streamlit as st
import pandas as pd

# ---------------------------------------------------------
# 1. CUSTOM CARD & HEADER STYLING
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    .centered-header {
        text-align: center;
    }
    .info-card {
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
# 2. HERO BANNER & CALL TO ACTION
# ---------------------------------------------------------
st.markdown(
    "<h2 class='centered-header'>Molecular Structure & Fingerprint Comparator</h2>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p class='centered-header' style='font-size: 1.15rem; opacity: 0.85; max-width: 850px; margin: 0 auto;'>"
    "An interactive cheminformatics platform for visualizing 2D and 3D chemical structures, inspecting molecular "
    "fingerprint bit keys, and quantifying structural similarity across multiple mathematical metrics."
    "</p>",
    unsafe_allow_html=True,
)

st.write("")
c_left, c_mid, c_right = st.columns([1.2, 1, 1.2])
with c_mid:
    if st.button("Go to Molecule Comparator", use_container_width=True, type="primary"):
        st.switch_page("pages/compare.py")

st.divider()

# ---------------------------------------------------------
# 3. WHAT THIS TOOL DOES
# ---------------------------------------------------------
st.subheader("What This Workbench Does")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="info-card">
            <h4>2D & 3D Structure Rendering</h4>
            <p>Converts SMILES strings into clean 2D skeletal diagrams and interactive, MMFF94 energy-minimized 3D conformers that scale smoothly across desktop and mobile screens.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="info-card">
            <h4>Fingerprint Key Decomposition</h4>
            <p>Extracts binary bit keys and separates them into <b>intersecting</b> (shared features), <b>non-intersecting</b> (all differences), and <b>unique bits</b> exclusive to each molecule.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="info-card">
            <h4>Multi-Metric Similarity Scoring</h4>
            <p>Evaluates molecular likeness using <b>Tanimoto</b>, <b>Dice</b>, and <b>Cosine</b> similarity across MACCS keys, Morgan circular fingerprints, and RDKit topological paths.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ---------------------------------------------------------
# 4. MOLECULAR FINGERPRINT KEYS EXPLAINED
# ---------------------------------------------------------
st.subheader("Molecular Fingerprints & Keys Explained")
st.write(
    "Molecular fingerprints convert 2D chemical graphs into fixed-length binary bit arrays (`1`s and `0`s). "
    "Each active bit (`1`) represents a specific structural feature or local atomic environment present in the molecule."
)

fp_col1, fp_col2 = st.columns(2)

with fp_col1:
    st.markdown("### MACCS Keys")
    st.info("**Type:** Dictionary-Based Substructure Keys (166 predefined structural queries)")
    st.markdown(
        """
        * **What they are:** **Molecular ACCess System (MACCS)** keys are a fixed set of 166 human-defined chemical questions (indexed `1` to `166` in RDKit's 167-bit vector).
        * **What each key means:** Every bit position maps to a specific, known functional group or structural rule—for example, whether the molecule contains a carbonyl group (`C=O`), a 6-membered aromatic ring, or a halogen atom.
        * **Intersecting vs. Non-Intersecting Keys:** 
          * **Intersecting MACCS keys** show the exact functional groups both molecules share.
          * **Non-intersecting keys** pinpoint the exact structural motifs that distinguish Molecule A from Molecule B.
        """
    )

with fp_col2:
    st.markdown("### Morgan Fingerprint Keys")
    st.info("**Type:** Circular / Extended-Connectivity Fingerprints (ECFP)")
    st.markdown(
        """
        * **What they are:** **Morgan Fingerprints** generate dynamic structural identifiers by inspecting circular atom neighborhoods rather than relying on a fixed dictionary.
        * **How the keys are generated:** Starting from every heavy atom, the algorithm iteratively expands outward up to a set **radius** (e.g., `radius = 2` bonds, equivalent to ECFP4). Each local atomic environment is hashed into a bit index (e.g., `0` to `2047`).
        * **Intersecting vs. Unique Bits:**
          * **Intersecting Morgan keys** indicate identical local atom-and-bond neighborhoods in both molecules.
          * **Unique bits** highlight chemical environments exclusive to only one compound.
        """
    )

st.divider()

# ---------------------------------------------------------
# 5. SIMILARITY METRICS EXPLAINED
# ---------------------------------------------------------
st.subheader("What the Similarity Metrics Mean")
st.write(
    "Similarity metrics compare the active bit sets of two molecules and return a normalized score between **0.0** (completely dissimilar) "
    "and **1.0** (identical fingerprint bit vectors). In the formulas below:"
)
st.markdown(
    """
    * **$a$** = Total number of active (`1`) bits in **Molecule A**
    * **$b$** = Total number of active (`1`) bits in **Molecule B**
    * **$c$** = Number of **intersecting** (shared) active bits in both **Molecule A and Molecule B**
    """
)

metrics_table = [
    {
        "Similarity Metric": "Tanimoto Similarity (Jaccard)",
        "Mathematical Formula": "c / (a + b - c)",
        "What It Means & When to Use It": "The standard benchmark in cheminformatics. It divides shared features by the total union of features across both molecules. It penalizes differences in molecular size heavily.",
    },
    {
        "Similarity Metric": "Dice Similarity (Sørensen)",
        "Mathematical Formula": "2c / (a + b)",
        "What It Means & When to Use It": "Places twice the weight on shared intersecting bits (2c) relative to the average bit count. It always produces a higher numerical value than Tanimoto for the same molecular pair.",
    },
    {
        "Similarity Metric": "Cosine Similarity (Ochiai)",
        "Mathematical Formula": "c / √(a × b)",
        "What It Means & When to Use It": "Treats both fingerprints as geometric vectors and measures the cosine of the angle between them. Useful when comparing a small fragment against a much larger molecule.",
    },
    {
        "Similarity Metric": "Morgan Similarity",
        "Mathematical Formula": "Tanimoto / Dice / Cosine on Morgan Bits",
        "What It Means & When to Use It": "Measures similarity based on circular atom neighborhoods. High Morgan similarity indicates strong local stereoelectronic and functional similarity.",
    },
    {
        "Similarity Metric": "RDKit Topological Similarity",
        "Mathematical Formula": "Tanimoto / Dice / Cosine on Path Bits",
        "What It Means & When to Use It": "Evaluates structural likeness across linear and branched bond paths (1 to 7 bonds long), capturing global scaffold and ring-chain connectivity.",
    },
]
