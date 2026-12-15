import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import py3Dmol
from rdkit import Chem, DataStructs
from rdkit.Chem import AllChem, Draw, MACCSkeys, rdFingerprintGenerator

# ---------------------------------------------------------
# 1. PAGE CONFIG & CUSTOM 1440px CENTERED CSS
# ---------------------------------------------------------
st.set_page_config(page_title="Comparison Tool", layout="wide")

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

st.markdown("<h2 class='centered-header'>Molecular Comparison & Fingerprint Analyzer</h2>", unsafe_allow_html=True)
st.markdown("<p class='centered-header'>Compare 2D/3D structures, MACCS keys, Morgan fingerprints, and similarity metrics.</p>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. HELPER FUNCTIONS
# ---------------------------------------------------------
def render_3d_mol(mol, height=350):
    """Generates a 3D conformer that renders reliably and scales down on small screens."""
    mol_3d = Chem.AddHs(mol)
    AllChem.EmbedMolecule(mol_3d, AllChem.ETKDG())
    AllChem.MMFFOptimizeMolecule(mol_3d)
    mol_block = Chem.MolToMolBlock(mol_3d)

    # Pass a large integer width so py3Dmol builds a valid WebGL canvas
    viewer = py3Dmol.view(width=800, height=height)
    viewer.addModel(mol_block, "mol")
    viewer.setStyle({"stick": {}, "sphere": {"scale": 0.3}})
    viewer.zoomTo()
    
    # Override py3Dmol's fixed inline pixel width with responsive CSS
    html_content = f"""
    <style>
        body {{ margin: 0; padding: 0; overflow: hidden; }}
        div[id^="3dmolviewer_"] {{
            width: 100% !important;
            max-width: 100% !important;
            height: {height}px !important;
            position: relative !important;
        }}
        canvas {{
            width: 100% !important;
            height: 100% !important;
            object-fit: contain;
        }}
    </style>
    {viewer._make_html()}
    """
    return html_content

def get_bit_analysis(bits_a, bits_b):
    """Computes intersection, non-intersection, and unique bits for two bit sets."""
    set_a = set(bits_a)
    set_b = set(bits_b)
    intersecting = sorted(list(set_a.intersection(set_b)))
    non_intersecting = sorted(list(set_a.symmetric_difference(set_b)))
    unique_a = sorted(list(set_a - set_b))
    unique_b = sorted(list(set_b - set_a))
    return intersecting, non_intersecting, unique_a, unique_b

# ---------------------------------------------------------
# 3. USER INPUTS (SMILES & FINGERPRINT PARAMETERS)
# ---------------------------------------------------------
col_in1, col_in2 = st.columns(2)
with col_in1:
    smiles_a = st.text_input("Molecule A (SMILES)", value="CC(=O)OC1=CC=CC=C1C(=O)O", help="Default: Aspirin")
with col_in2:
    smiles_b = st.text_input("Molecule B (SMILES)", value="CC(=O)NC1=CC=C(O)C=C1", help="Default: Paracetamol")

with st.expander("⚙️ Morgan Fingerprint Settings", expanded=False):
    c1, c2 = st.columns(2)
    morgan_radius = c1.slider("Morgan Radius", min_value=1, max_value=4, value=2)
    morgan_nbits = c2.selectbox("Morgan Bit Vector Size", options=[512, 1024, 2048, 4096], index=2)

mol_a = Chem.MolFromSmiles(smiles_a)
mol_b = Chem.MolFromSmiles(smiles_b)

if not mol_a or not mol_b:
    st.error("Invalid SMILES string detected. Please enter valid SMILES for both molecules.")
    st.stop()

# ---------------------------------------------------------
# 4. 2D AND 3D STRUCTURE COMPARISON
# ---------------------------------------------------------
st.divider()
st.subheader("2D & 3D Structural Visualization")

col_vis1, col_vis2 = st.columns(2)

with col_vis1:
    st.markdown("### Molecule A")
    tab2d_a, tab3d_a = st.tabs(["2D Structure", "3D Conformer"])
    with tab2d_a:
        # Generate a crisp image, then cap its display width to 280px
        img_a = Draw.MolToImage(mol_a, size=(350, 300))
        st.image(img_a, width=280)
    with tab3d_a:
        components.html(render_3d_mol(mol_a), height=360)

with col_vis2:
    st.markdown("### Molecule B")
    tab2d_b, tab3d_b = st.tabs(["2D Structure", "3D Conformer"])
    with tab2d_b:
        img_b = Draw.MolToImage(mol_b, size=(350, 300))
        st.image(img_b, width=280)
    with tab3d_b:
        components.html(render_3d_mol(mol_b), height=360)

# ---------------------------------------------------------
# 5. FINGERPRINT GENERATION & SIMILARITY METRICS
# ---------------------------------------------------------
# MACCS Keys
maccs_a = MACCSkeys.GenMACCSKeys(mol_a)
maccs_b = MACCSkeys.GenMACCSKeys(mol_b)
maccs_on_a = list(maccs_a.GetOnBits())
maccs_on_b = list(maccs_b.GetOnBits())

# Morgan Fingerprints (Modern RDKit Generator)
mfp_gen = rdFingerprintGenerator.GetMorganGenerator(radius=morgan_radius, fpSize=morgan_nbits)
morgan_a = mfp_gen.GetFingerprint(mol_a)
morgan_b = mfp_gen.GetFingerprint(mol_b)
morgan_on_a = list(morgan_a.GetOnBits())
morgan_on_b = list(morgan_b.GetOnBits())

# RDKit Topological Fingerprints
rdk_gen = rdFingerprintGenerator.GetRDKitFPGenerator()
rdk_a = rdk_gen.GetFingerprint(mol_a)
rdk_b = rdk_gen.GetFingerprint(mol_b)

# Similarity Calculations
metrics_data = [
    {
        "Fingerprint Type": f"Morgan (Radius {morgan_radius}, {morgan_nbits} bits)",
        "Tanimoto Similarity": round(DataStructs.TanimotoSimilarity(morgan_a, morgan_b), 4),
        "Dice Similarity": round(DataStructs.DiceSimilarity(morgan_a, morgan_b), 4),
        "Cosine Similarity": round(DataStructs.CosineSimilarity(morgan_a, morgan_b), 4),
    },
    {
        "Fingerprint Type": "MACCS Keys (166 keys)",
        "Tanimoto Similarity": round(DataStructs.TanimotoSimilarity(maccs_a, maccs_b), 4),
        "Dice Similarity": round(DataStructs.DiceSimilarity(maccs_a, maccs_b), 4),
        "Cosine Similarity": round(DataStructs.CosineSimilarity(maccs_a, maccs_b), 4),
    },
    {
        "Fingerprint Type": "RDKit Topological Fingerprint",
        "Tanimoto Similarity": round(DataStructs.TanimotoSimilarity(rdk_a, rdk_b), 4),
        "Dice Similarity": round(DataStructs.DiceSimilarity(rdk_a, rdk_b), 4),
        "Cosine Similarity": round(DataStructs.CosineSimilarity(rdk_a, rdk_b), 4),
    },
]

st.divider()
st.subheader("Similarity Metrics Matrix")
df_metrics = pd.DataFrame(metrics_data)
st.dataframe(df_metrics, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 6. MACCS KEYS & MORGAN FINGERPRINT BIT ANALYSIS
# ---------------------------------------------------------
st.divider()
st.subheader("Fingerprint Keys & Bit Breakdown")

tab_maccs, tab_morgan = st.tabs(["MACCS Keys Breakdown", "Morgan Fingerprints Breakdown"])

# --- TAB 1: MACCS KEYS ---
with tab_maccs:
    m_inter, m_non_inter, m_uniq_a, m_uniq_b = get_bit_analysis(maccs_on_a, maccs_on_b)

    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric("Mol A Active Keys", len(maccs_on_a))
    mc2.metric("Mol B Active Keys", len(maccs_on_b))
    mc3.metric("Intersecting Keys", len(m_inter))
    mc4.metric("Non-Intersecting Keys", len(m_non_inter))

    with st.expander("View Exact MACCS Key Indices & Bit Vectors", expanded=True):
        st.write(f"**Intersecting MACCS Keys (Shared):** `{m_inter}`")
        st.write(f"**Non-Intersecting MACCS Keys (Symmetric Difference):** `{m_non_inter}`")
        st.write(f"**Unique Bits in Molecule A Only:** `{m_uniq_a}`")
        st.write(f"**Unique Bits in Molecule B Only:** `{m_uniq_b}`")
        st.text_area("Molecule A Full MACCS Bit String", maccs_a.ToBitString(), height=68)
        st.text_area("Molecule B Full MACCS Bit String", maccs_b.ToBitString(), height=68)

# --- TAB 2: MORGAN FINGERPRINTS ---
with tab_morgan:
    morg_inter, morg_non_inter, morg_uniq_a, morg_uniq_b = get_bit_analysis(morgan_on_a, morgan_on_b)

    mg1, mg2, mg3, mg4 = st.columns(4)
    mg1.metric("Mol A Active Bits", len(morgan_on_a))
    mg2.metric("Mol B Active Bits", len(morgan_on_b))
    mg3.metric("Intersecting Bits", len(morg_inter))
    mg4.metric("Non-Intersecting Bits", len(morg_non_inter))

    with st.expander("View Exact Morgan Bit Indices & Bit Vectors", expanded=True):
        st.write(f"**Intersecting Morgan Keys (Shared):** `{morg_inter}`")
        st.write(f"**Non-Intersecting Morgan Keys (Symmetric Difference):** `{morg_non_inter}`")
        st.write(f"**Unique Bits in Molecule A Only:** `{morg_uniq_a}`")
        st.write(f"**Unique Bits in Molecule B Only:** `{morg_uniq_b}`")
        st.text_area("Molecule A Full Morgan Bit String", morgan_a.ToBitString(), height=68)
        st.text_area("Molecule B Full Morgan Bit String", morgan_b.ToBitString(), height=68)