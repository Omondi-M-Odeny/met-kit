import streamlit as st
import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

st.set_page_config(page_title="Chemical Curation | QSAR Studio", layout="wide")

# --- 1. Curation Logic ---
def curate_single_smiles(smiles: str, opts: dict) -> dict:
    record = {
        "Original_SMILES": str(smiles),
        "Standardized_SMILES": None,
        "InChIKey": None,
        "Status": "Valid",
        "Actions": []
    }
    
    mol = Chem.MolFromSmiles(str(smiles))
    if mol is None:
        record["Status"] = "Invalid SMILES"
        record["Actions"].append("Failed parsing")
        return record

    # Strip salts / keep largest fragment
    if opts["strip_salts"]:
        lfc = rdMolStandardize.LargestFragmentChooser()
        parent = lfc.choose(mol)
        if Chem.MolToSmiles(parent) != Chem.MolToSmiles(mol):
            record["Actions"].append("Salt stripped")
        mol = parent

    # Remove inorganics (no carbon atoms)
    if opts["remove_inorganics"]:
        if not any(atom.GetAtomicNum() == 6 for atom in mol.GetAtoms()):
            record["Status"] = "Removed (Inorganic)"
            record["Actions"].append("No carbon atoms")
            return record

    # Neutralize formal charges
    if opts["neutralize"]:
        uncharger = rdMolStandardize.Uncharger()
        uncharged = uncharger.uncharge(mol)
        if Chem.MolToSmiles(uncharged) != Chem.MolToSmiles(mol):
            record["Actions"].append("Neutralized")
        mol = uncharged

    # Canonicalize tautomers
    if opts["canonical_tautomer"]:
        enumerator = rdMolStandardize.TautomerEnumerator()
        taut = enumerator.Canonicalize(mol)
        if Chem.MolToSmiles(taut) != Chem.MolToSmiles(mol):
            record["Actions"].append("Tautomer unified")
        mol = taut

    # Remove stereochemistry (optional for 2D QSAR)
    if opts["remove_stereo"]:
        Chem.RemoveStereochemistry(mol)
        record["Actions"].append("Stereo flattened")

    record["Standardized_SMILES"] = Chem.MolToSmiles(mol, canonical=True)
    record["InChIKey"] = Chem.MolToInchiKey(mol)
    
    if not record["Actions"]:
        record["Actions"].append("Unchanged")
        
    return record


def get_demo_data() -> pd.DataFrame:
    return pd.DataFrame({
        "Compound_ID": ["CHEM_01", "CHEM_02", "CHEM_03", "CHEM_04", "CHEM_05", "CHEM_06", "CHEM_07"],
        "SMILES": [
            "CC(=O)Oc1ccccc1C(=O)[O-].[Na+]",  # Aspirin sodium salt
            "CC(=O)Oc1ccccc1C(=O)O",           # Aspirin duplicate
            "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",    # Caffeine (clean)
            "Oc1ccccn1",                       # 2-hydroxypyridine (tautomer)
            "O=c1cccc[nH]1",                   # 2-pyridone (tautomer duplicate)
            "INVALID_SMILES_STRING",           # Invalid entry
            "[Na+].[Cl-]"                      # Inorganic salt
        ],
        "pIC50": [6.45, 6.52, 5.10, 7.20, 8.95, 4.30, 5.00]
    })


# --- 2. UI Layout ---
st.title("Chemical Curation & Standardization")
st.markdown("Clean raw molecular datasets, remove salts, standardize tautomers, and resolve duplicates prior to descriptor calculation.")

col_upload, col_config = st.columns([1, 2], gap="large")

with col_upload:
    st.subheader("1. Load Dataset")
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
    use_demo = st.button("Load Messy Demo Dataset", use_container_width=True)

    if uploaded_file is not None:
        raw_df = pd.read_csv(uploaded_file)
        st.session_state["raw_df"] = raw_df
    elif use_demo:
        st.session_state["raw_df"] = get_demo_data()

    if "raw_df" in st.session_state:
        df = st.session_state["raw_df"]
        cols = df.columns.tolist()
        # Guess default SMILES column
        default_smi = next((c for c in cols if "smi" in c.lower()), cols[0])
        smiles_col = st.selectbox("SMILES Column", cols, index=cols.index(default_smi))
        
        act_options = ["None"] + [c for c in cols if c != smiles_col]
        activity_col = st.selectbox("Activity Column (Optional)", act_options)

with col_config:
    st.subheader("2. Standardization Protocol")
    c1, c2 = st.columns(2)
    with c1:
        opt_salts = st.checkbox("Strip Salts & Solvents", value=True, help="Retains largest organic fragment.")
        opt_inorg = st.checkbox("Remove Inorganics", value=True, help="Drops mixtures or molecules without carbon.")
        opt_neut = st.checkbox("Neutralize Charges", value=True, help="Protonates/deprotonates formal charges.")
    with c2:
        opt_taut = st.checkbox("Canonicalize Tautomers", value=True, help="Unifies tautomers using MolVS rules.")
        opt_stereo = st.checkbox("Flatten Stereochemistry", value=False, help="Useful when computing 2D-only descriptors.")
        opt_dupes = st.checkbox("Resolve Duplicates", value=True, help="Merges duplicate InChIKeys and checks activity variance.")

    if opt_dupes:
        max_diff = st.slider("Max allowed activity difference for merging duplicates (log units)", 0.1, 2.0, 0.5, 0.1)

    run_btn = st.button("Run Curation Pipeline", type="primary", disabled=("raw_df" not in st.session_state))


# --- 3. Execution & Results ---
if run_btn and "raw_df" in st.session_state:
    df = st.session_state["raw_df"].copy()
    opts = {
        "strip_salts": opt_salts,
        "remove_inorganics": opt_inorg,
        "neutralize": opt_neut,
        "canonical_tautomer": opt_taut,
        "remove_stereo": opt_stereo,
    }

    with st.spinner("Standardizing chemical structures..."):
        curated_records = [curate_single_smiles(s, opts) for s in df[smiles_col]]
        audit_df = pd.DataFrame(curated_records)
        audit_df["Actions"] = audit_df["Actions"].apply(lambda x: ", ".join(x))
        
        if activity_col != "None":
            audit_df["Activity"] = pd.to_numeric(df[activity_col], errors="coerce")

        # Separate valid molecules for duplicate checking
        valid_df = audit_df[audit_df["Status"] == "Valid"].copy()
        removed_count = len(audit_df) - len(valid_df)
        modified_count = len(valid_df[valid_df["Actions"] != "Unchanged"])
        dupe_count = 0

        if opt_dupes and not valid_df.empty:
            dupe_count = valid_df.duplicated(subset=["InChIKey"], keep=False).sum()
            
            if activity_col != "None":
                # Check variance among duplicates
                grouped = valid_df.groupby("InChIKey", as_index=False).agg(
                    Standardized_SMILES=("Standardized_SMILES", "first"),
                    Activity_Mean=("Activity", "mean"),
                    Activity_Range=("Activity", lambda x: x.max() - x.min()),
                    Count=("InChIKey", "count")
                )
                # Flag conflicting duplicates
                grouped["Duplicate_Note"] = np.where(
                    grouped["Count"] > 1,
                    np.where(grouped["Activity_Range"] <= max_diff, "Merged (Consistent)", "Flagged (Conflicting Activity)"),
                    "Unique"
                )
                clean_df = grouped[grouped["Duplicate_Note"] != "Flagged (Conflicting Activity)"].copy()
                clean_df = clean_df.rename(columns={"Activity_Mean": activity_col})
            else:
                clean_df = valid_df.drop_duplicates(subset=["InChIKey"])[["Standardized_SMILES", "InChIKey"]].copy()
        else:
            clean_df = valid_df.copy()

        # Save clean dataset to session state for downstream pages (2D/3D & Morgan Fingerprints)
        st.session_state["clean_qsar_df"] = clean_df
        st.session_state["audit_log_df"] = audit_df

# --- 4. Display Audit Dashboard & Downloads ---
if "audit_log_df" in st.session_state:
    audit_df = st.session_state["audit_log_df"]
    clean_df = st.session_state["clean_qsar_df"]

    st.divider()
    st.subheader("3. Curation Audit Summary")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Uploaded", len(audit_df))
    m2.metric("Final Clean Molecules", len(clean_df))
    m3.metric("Structures Modified", len(audit_df[audit_df["Actions"] != "Unchanged"]))
    m4.metric("Invalid / Inorganic Dropped", len(audit_df[audit_df["Status"] != "Valid"]))

    tab1, tab2 = st.tabs(["Final Clean Dataset (Ready for QSAR)", "Full Curation Audit Log"])

    with tab1:
        st.dataframe(clean_df, use_container_width=True)
        st.download_button(
            label="Download Clean CSV",
            data=clean_df.to_csv(index=False).encode("utf-8"),
            file_name="curated_qsar_dataset.csv",
            mime="text/csv",
            type="primary"
        )
        st.info("This cleaned dataset is saved in `st.session_state['clean_qsar_df']` and ready for your 2D/3D structure and Morgan fingerprint pages.")

    with tab2:
        st.dataframe(audit_df, use_container_width=True)
        st.download_button(
            label="Download Audit Report CSV",
            data=audit_df.to_csv(index=False).encode("utf-8"),
            file_name="curation_audit_log.csv",
            mime="text/csv"
        )