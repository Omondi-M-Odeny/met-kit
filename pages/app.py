import io
import base64
import math
import requests
import py3Dmol
import pandas as pd
import streamlit as st
from rdkit import Chem
from rdkit.Chem import AllChem, Draw, MACCSkeys, Descriptors, rdMolDescriptors, inchi

st.markdown(
    """
    <style>
    /* Shrinks the main metric value font size (default is ~2.25rem / 36px) */
    [data-testid="stMetricValue"] {
        font-size: 1.25rem !important;
        line-height: 1.3 !important;
    }

    /* Optional: Slightly adjusts the metric title label above the value */
    [data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_chembl_bioactivity(inchikey: str):
    try:
        mol_url = f"https://ebi.ac.uk{inchikey}"
        molecules = requests.get(mol_url, timeout=6).json().get("molecules", ())
        if not molecules:
            return None, None, ()

        chembl_id = molecules[0].get("molecule_chembl_id")
        pref_name = molecules[0].get("pref_name") or "N/A"
        act_url = f"https://ebi.ac.uk{chembl_id}&standard_type=IC50&limit=10"
        activities = requests.get(act_url, timeout=6).json().get("activities", ())

        records = []
        for act in activities:
            val = act.get("standard_value")
            units = act.get("standard_units")
            pic50 = act.get("pchembl_value")
            if pic50 is None and val is not None and units == "nM":
                try:
                    if float(val) > 0:
                        pic50 = round(9 - math.log10(float(val)), 2)
                except ValueError:
                    pass
            if val is not None:
                records.append({
                    "Target": act.get("target_pref_name", "Unknown Target"),
                    "IC50 Value": f"{val} {units or ''}".strip(),
                    "pIC50 (pChEMBL)": pic50 if pic50 is not None else "N/A",
                    "Assay ID": act.get("assay_chembl_id", "N/A"),
                })
        return chembl_id, pref_name, records
    except Exception:
        return None, None, ()


st.markdown("<h2 style='text-align: center;'>Comprehensive Molecular Suite</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>2D, 3D, Chemical Identities, Bioactivity (IC50/pIC50), MACCS Keys & Morgan Fingerprints</p>", unsafe_allow_html=True)

smiles_input = st.text_input("Enter a valid SMILES string:", value="CC(=O)OC1=CC=CC=C1C(=O)O")
analyze_btn = st.button("Analyze Molecule", use_container_width=True)

if (analyze_btn or smiles_input) and smiles_input:
    mol = Chem.MolFromSmiles(smiles_input.strip())

    if mol is None:
        st.error("Invalid SMILES string. Please check your chemical syntax.")
        st.stop()

    # ---------------------------------------------------------
    # MOLECULAR IDENTITY & PHYSICOCHEMICAL DESCRIPTORS
    # ---------------------------------------------------------
    formula = rdMolDescriptors.CalcMolFormula(mol)
    exact_mw = Descriptors.ExactMolWt(mol)
    avg_mw = Descriptors.MolWt(mol)
    canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
    inchi_str = inchi.MolToInchi(mol)
    inchikey_str = inchi.MolToInchiKey(mol)
    logp = Descriptors.MolLogP(mol)
    tpsa = rdMolDescriptors.CalcTPSA(mol)
    hbd = rdMolDescriptors.CalcNumHBD(mol)
    hba = rdMolDescriptors.CalcNumHBA(mol)
    rot_bonds = rdMolDescriptors.CalcNumRotatableBonds(mol)

    with st.spinner("Fetching experimental IC50 / pIC50 data from ChEMBL..."):
        chembl_id, pref_name, bio_records = fetch_chembl_bioactivity(inchikey_str)

    st.divider()
    st.subheader("Molecular Identity & Physicochemical Profile")

    id1, id2, id3, id4, id5 = st.columns(5)
    id1.metric("Molecular Formula", formula)
    id2.metric("Molecular Weight", f"{avg_mw:.4f} g/mol")
    id3.metric("Exact Mass", f"{exact_mw:.4f} Da")
    id4.metric("cLogP", f"{logp:.2f}")
    id5.metric("TPSA", f"{tpsa:.2f} Å²")

    sub1, sub2, sub3, sub4, sub5 = st.columns(5)
    sub1.metric("Preferred Name", pref_name if pref_name else "Not in ChEMBL")
    sub2.metric("ChEMBL ID", chembl_id if chembl_id else "N/A")
    sub3.metric("H-Bond Donors", hbd)
    sub4.metric("H-Bond Acceptors", hba)
    sub5.metric("Rotatable Bonds", rot_bonds)

    with st.expander("Standard Chemical Identifiers (Canonical SMILES, InChI, InChIKey)", expanded=False):
        st.write(f"**Canonical SMILES:** `{canonical_smiles}`")
        st.write(f"**InChIKey:** `{inchikey_str}`")
        st.write(f"**Standard InChI:** `{inchi_str}`")

    # ---------------------------------------------------------
    # MULTI-VIEW TABS
    # ---------------------------------------------------------
    tab1, tab2, tab3, tab4, tab5 = st.tabs(("🖼️ 2D Blueprint", "🌐 3D Interactive", "💊 IC50 & pIC50", "🔢 MACCS Keys", "🧬 Morgan Fingerprints"))

    with tab1:
        st.subheader("2D Structure Graphic")
        img = Draw.MolToImage(mol, size=(300, 300))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        img_str = base64.b64encode(buf.getvalue()).decode()
        st.markdown(f'<div style="text-align: center; padding: 15px 0;"><img src="data:image/png;base64,{img_str}" style="max-width: 280px; width: 100%; border-radius: 4px;" /></div>', unsafe_allow_html=True)

    with tab2:
        st.subheader("Interactive 3D Mesh Environment")
        mol_3d = AllChem.AddHs(Chem.Mol(mol), addCoords=True)
        AllChem.EmbedMolecule(mol_3d, randomSeed=42)
        AllChem.MMFFOptimizeMolecule(mol_3d)
        mol_block = Chem.MolToMolBlock(mol_3d)

        # Build viewer via py3Dmol (embeds 3Dmol.js directly without external CDN issues)
        viewer = py3Dmol.view(width=800, height=400)
        viewer.addModel(mol_block, "mol")
        viewer.setStyle({"stick": {}, "sphere": {"scale": 0.28}})
        viewer.zoomTo()

        # Force responsive 100% width and trigger a resize event when Tab 2 becomes visible
        html_3d = f"""
        <style>
            body {{ margin: 0; padding: 0; overflow: hidden; }}
            div[id^="3dmolviewer_"] {{
                width: 100% !important;
                max-width: 100% !important;
                height: 400px !important;
                position: relative !important;
            }}
            canvas {{
                width: 100% !important;
                height: 100% !important;
            }}
        </style>
        {viewer._make_html()}
        <script>
            setTimeout(function() {{
                window.dispatchEvent(new Event('resize'));
            }}, 150);
        </script>
        """
        st.components.v1.html(html_3d, height=410)
        st.caption("🖱️ Click and drag to spin structure. Pinch or scroll wheel scales zoom.")

    with tab3:
        st.subheader("Experimental IC50 & pIC50 Bioactivity (ChEMBL)")
        if bio_records:
            st.dataframe(pd.DataFrame(bio_records), use_container_width=True, hide_index=True)
        else:
            st.info("No experimental IC50 records found in ChEMBL for this exact InChIKey.")

        st.divider()
        st.subheader("🧮 Interactive IC50 ↔ pIC50 Converter")
        c1, c2 = st.columns(2)
        with c1:
            ic50_nm = st.number_input("Enter IC50 (nM):", min_value=0.0001, value=100.0, step=10.0)
            st.metric("Calculated pIC50", f"{9.0 - math.log10(ic50_nm):.2f}")
        with c2:
            pic50_val = st.number_input("Enter pIC50:", min_value=0.0, max_value=15.0, value=7.0, step=0.1)
            st.metric("Calculated IC50 (nM)", f"{10 ** (9.0 - pic50_val):.2f} nM")

    with tab4:
        st.subheader("MACCS Structural Keys (166-bit Vector)")
        maccs_fp = MACCSkeys.GenMACCSKeys(mol)
        st.code(maccs_fp.ToBitString(), language="text")
        active_maccs = list(maccs_fp.GetOnBits())
        st.metric("Total Active (On) Structural Keys", len(active_maccs))
        st.write(f"**Active Bit Positions:** `{active_maccs}`")

    with tab5:
        col_t, col_c = st.columns((1.4, 1))
        with col_c:
            n_bits = st.radio("Bit Vector Size:", options=(512, 1024, 2048, 4096), index=2, horizontal=True)
        with col_t:
            st.subheader(f"Morgan Circular Fingerprint ({n_bits}-bit)")

        bit_info = {}
        morgan_fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=n_bits, bitInfo=bit_info)
        active_morgan = list(morgan_fp.GetOnBits())
        st.code(morgan_fp.ToBitString(), language="text")

        m1, m2 = st.columns(2)
        m1.metric("Total Active (On) Morgan Keys", len(active_morgan))
        m2.metric("Bit Vector Length", f"{n_bits} bits")
        st.write(f"**Active Bit Positions:** `{active_morgan}`")

        st.divider()
        st.subheader("🔍 Morgan Bit Substructure Explorer")
        if active_morgan:
            e1, e2 = st.columns((1, 1.5))
            with e1:
                sel_bit = st.selectbox("Select an Active Bit Key:", options=active_morgan)
                envs = bit_info[sel_bit]
                st.write(f"**Bit `{sel_bit}` Occurrences:** `{len(envs)}`")
                for idx, (a_idx, rad) in enumerate(envs, 1):
                    st.write(f"- Match {idx}: Center **{mol.GetAtomWithIdx(a_idx).GetSymbol()}** (Index `{a_idx}`), Radius **`{rad}`**")
                st.caption("🔵 Blue = Center atom | 🟡 Yellow = Aromatic | ⚪ Gray = Aliphatic")
            with e2:
                bit_img = Draw.DrawMorganBit(mol, sel_bit, bit_info, molSize=(350, 280), useSVG=False)
                if isinstance(bit_img, bytes):
                    b64 = base64.b64encode(bit_img).decode()
                    st.markdown(f'<div style="text-align: center;"><img src="data:image/png;base64,{b64}" style="max-width: 300px; width: 100%; border-radius: 6px;" /></div>', unsafe_allow_html=True)
                elif isinstance(bit_img, str):
                    st.markdown(f'<div style="text-align: center;">{bit_img}</div>', unsafe_allow_html=True)
                else:
                    b_buf = io.BytesIO()
                    bit_img.save(b_buf, format="PNG")
                    b64 = base64.b64encode(b_buf.getvalue()).decode()
                    st.markdown(f'<div style="text-align: center;"><img src="data:image/png;base64,{b64}" style="max-width: 300px; width: 100%; border-radius: 6px;" /></div>', unsafe_allow_html=True)
