import pandas as pd
import streamlit as st
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors
from rdkit.Chem.MolStandardize import rdMolStandardize

st.markdown(
    """
    <style>
    section[data-testid="stMain"] > div[data-testid="stMainBlockContainer"] {
        max-width: 1440px !important;
        padding: 1rem 20px !important;
        margin: 0 auto !important;
    }
    .centered-header {
        text-align: center;
    }
    /* Forces the Streamlit HTML iframe to stay within mobile screen bounds */
    iframe {
        width: 100% !important;
        max-width: 100% !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Silence RDKit console warnings
RDLogger.DisableLog("rdApp.*")

# Cache RDKit standardizers so they initialize only once
@st.cache_resource
def get_standardizers():
    return (
        rdMolStandardize.Uncharger(),
        rdMolStandardize.LargestFragmentChooser(),
        rdMolStandardize.TautomerEnumerator(),
    )


def clean_smiles(
    smiles: str,
    remove_salts: bool = True,
    neutralize: bool = True,
    canonicalize_tautomer: bool = False,
    remove_stereo: bool = False,
) -> tuple[str | None, float | None]:
    """
    Cleans and standardizes a single SMILES string.
    Returns (canonical_smiles, exact_mol_weight) or (None, None) if invalid.
    """
    if not isinstance(smiles, str) or not smiles.strip():
        return None, None

    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        return None, None

    uncharger, lfc, tautomer_enumerator = get_standardizers()

    try:
        # 1. Disconnect metals, normalize functional groups, reionize
        mol = rdMolStandardize.Cleanup(mol)

        # 2. Strip salts, counterions, and solvents
        if remove_salts:
            mol = lfc.choose(mol)

        # 3. Neutralize formal charges
        if neutralize:
            mol = uncharger.uncharge(mol)

        # 4. Canonicalize tautomers (note: strips stereochemistry in RDKit)
        if canonicalize_tautomer:
            mol = tautomer_enumerator.Canonicalize(mol)

        clean_smi = Chem.MolToSmiles(
            mol,
            canonical=True,
            isomericSmiles=not remove_stereo,
        )
        mol_wt = round(Descriptors.MolWt(mol), 4)
        return clean_smi, mol_wt
    except Exception:
        return None, None


@st.cache_data(show_spinner=False)
def process_dataset(
    df: pd.DataFrame,
    smiles_col: str,
    remove_salts: bool,
    neutralize: bool,
    canonicalize_tautomer: bool,
    remove_stereo: bool,
    drop_invalid: bool,
    drop_duplicates: bool,
    calc_mw: bool,
) -> tuple[pd.DataFrame, dict]:
    """Batch-cleans a DataFrame and returns the processed DataFrame and summary stats."""
    initial_count = len(df)
    res_df = df.copy()

    cleaned_results = res_df[smiles_col].apply(
        lambda s: clean_smiles(
            s,
            remove_salts=remove_salts,
            neutralize=neutralize,
            canonicalize_tautomer=canonicalize_tautomer,
            remove_stereo=remove_stereo,
        )
    )

    res_df["cleaned_smiles"] = [r[0] for r in cleaned_results]
    if calc_mw:
        res_df["molecular_weight"] = [r[1] for r in cleaned_results]

    invalid_count = int(res_df["cleaned_smiles"].isna().sum())
    if drop_invalid:
        res_df = res_df.dropna(subset=["cleaned_smiles"])

    before_dedup = len(res_df)
    if drop_duplicates:
        res_df = res_df.drop_duplicates(subset=["cleaned_smiles"])
    duplicate_count = before_dedup - len(res_df)

    stats = {
        "initial": initial_count,
        "invalid": invalid_count,
        "duplicates": duplicate_count,
        "final": len(res_df),
    }
    return res_df.reset_index(drop=True), stats


# ==========================================
# PAGE UI
# ==========================================
st.title("SMILES Cleaner & Standardizer")
st.caption("Standardize chemical structures, strip salts/solvents, neutralize charges, and deduplicate datasets.")

col_input, col_settings = st.columns([2, 1], gap="large")

with col_settings:
    st.subheader("Standardization Options")
    remove_salts = st.checkbox("Strip salts & solvents (Largest fragment)", value=True)
    neutralize = st.checkbox("Neutralize formal charges", value=True)
    canonicalize_tautomer = st.checkbox(
        "Canonicalize tautomers",
        value=False,
        help="Collapses tautomers into a single canonical form. Note: removes E/Z and chiral tags.",
    )
    remove_stereo = st.checkbox("Remove stereochemistry", value=False)
    calc_mw = st.checkbox("Append Molecular Weight (Da)", value=True)

    st.divider()
    st.subheader("Filtering")
    drop_invalid = st.checkbox("Remove invalid SMILES", value=True)
    drop_duplicates = st.checkbox("Remove duplicate structures", value=True)

with col_input:
    input_mode = st.radio(
        "Input Source",
        ["Upload CSV / Excel", "Paste SMILES List"],
        horizontal=True,
    )

    raw_df = None
    smiles_col = None

    if input_mode == "Upload CSV / Excel":
        uploaded_file = st.file_uploader(
            "Upload your dataset",
            type=["csv", "xlsx", "xls"],
        )
        if uploaded_file is not None:
            if uploaded_file.name.endswith(".csv"):
                raw_df = pd.read_csv(uploaded_file)
            else:
                raw_df = pd.read_excel(uploaded_file)

            # Auto-detect likely SMILES column
            default_idx = 0
            for idx, col in enumerate(raw_df.columns):
                if "smiles" in col.lower():
                    default_idx = idx
                    break

            smiles_col = st.selectbox(
                "Select the SMILES column",
                options=raw_df.columns.tolist(),
                index=default_idx,
            )
    else:
        sample_text = (
            "CC(=O)[O-].[Na+]\n"
            "CC(=O)O\n"
            "CN1C=NC2=C1C(=O)N(C(=O)N2C)C\n"
            "invalid_smiles_string\n"
            "C[C@H](N)C(=O)O"
        )
        pasted_text = st.text_area(
            "Enter SMILES (one per line)",
            value=sample_text,
            height=180,
        )
        lines = [line.strip() for line in pasted_text.splitlines() if line.strip()]
        if lines:
            raw_df = pd.DataFrame({"raw_smiles": lines})
            smiles_col = "raw_smiles"

# Run cleaning pipeline
if raw_df is not None and smiles_col is not None:
    st.divider()
    if st.button("Clean Structures", type="primary"):
        with st.spinner("Standardizing molecules..."):
            cleaned_df, stats = process_dataset(
                df=raw_df,
                smiles_col=smiles_col,
                remove_salts=remove_salts,
                neutralize=neutralize,
                canonicalize_tautomer=canonicalize_tautomer,
                remove_stereo=remove_stereo,
                drop_invalid=drop_invalid,
                drop_duplicates=drop_duplicates,
                calc_mw=calc_mw,
            )

        # Save to session_state so pages/model.py can access it directly if needed
        st.session_state["cleaned_dataset"] = cleaned_df

        # Summary Metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Initial Rows", stats["initial"])
        m2.metric("Invalid SMILES", stats["invalid"])
        m3.metric("Duplicates Found", stats["duplicates"])
        m4.metric("Final Clean Rows", stats["final"])

        # Preview & Download
        st.subheader("Cleaned Dataset Preview")
        st.dataframe(cleaned_df, use_container_width=True)

        csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Cleaned CSV",
            data=csv_bytes,
            file_name="metkit_cleaned_smiles.csv",
            mime="text/csv",
        )