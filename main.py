import streamlit as st

st.set_page_config(page_title="Met-Kit", layout="wide")

# 1. Register all 6 pages first
home_page = st.Page("pages/home.py", title="Home", default=True)
metabolite_page = st.Page("pages/app.py", title="Single")
compare_page = st.Page("pages/compare.py", title="Multiple")
clean_page = st.Page("pages/clean.py", title="Clean")
model_page = st.Page("pages/model.py", title="Model")
about_page = st.Page("pages/about.py", title="About")
analyze_page = st.Page("pages/analyze.py", title="Analyze")

# 2. Initialize st.navigation with position="hidden"
pg = st.navigation(
    [home_page, metabolite_page, compare_page, clean_page, model_page, about_page, analyze_page],
    position="hidden",
)

# 3. Custom CSS
st.markdown("""
    <style>
        header[data-testid="stHeader"] {
            display: none !important;
        }
        /* Hides the top-right toolbar (Fork, GitHub, Edit/Pen, and menu icons) */
        div[data-testid="stToolbar"] {
            display: none !important;
        }
        
        /* Hides the bottom-right Streamlit Cloud viewer badge if present */
        .viewerBadge_container__1QSob,
        .styles_viewerBadge__1yB5_,
        [data-testid="manage-app-button"] {
            display: none !important;
        }
        /* Hide Deploy button and top decoration line */
        [data-testid="stAppDeployButton"],
        [data-testid="stDecoration"] {
            display: none !important;
        }

        /* Make top header completely click-through and transparent */
        header[data-testid="stHeader"] {
            background: #fff !important;
            pointer-events: none !important;
        }

        /* Keep only the 3-dot menu clickable and visible on hover */
        [data-testid="stMainMenu"] {
            pointer-events: auto !important;
            opacity: 0 !important;
            transition: opacity 0.2s ease-in-out !important;
        }

        [data-testid="stMainMenu"]:hover {
            opacity: 1 !important;
        }

        /* Cap width at 1440px, center it, and reduce top padding */
        div[data-testid="stMainBlockContainer"] {
            max-width: 1440px !important;
            margin-left: auto !important;
            margin-right: auto !important;
            padding-top: 1rem !important;
        }

        /* Apply sticky positioning to the OUTER container holding the navbar */
        div[data-testid="stElementContainer"]:has(.st-key-navbar),
        div:has(> .st-key-navbar) {
            position: sticky !important;
            top: 0 !important;
            z-index: 999995 !important;
            background-color: var(--background-color) !important;
        }

        /* Style the inner navbar bar */
        .st-key-navbar {
            padding-top: 0.75rem !important;
            padding-bottom: 0.75rem !important;
            border-bottom: 1px solid rgba(128, 128, 128, 0.15) !important;
        }

        /* Keep navbar links close with a 20px gap */
        .st-key-navbar div[data-testid="stHorizontalBlock"] {
            gap: 20px !important;
            align-items: center !important;
        }

        /* Clean text-only navlinks (navbar + inside dropdown menu) */
        .st-key-navbar [data-testid="stPageLink-NavLink"],
        [data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"] {
            padding: 0 !important;
            margin: 0 !important;
            border: none !important;
            background-color: transparent !important;
            min-height: unset !important;
        }

        .st-key-navbar [data-testid="stPageLink-NavLink"]:hover,
        [data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"]:hover {
            background-color: transparent !important;
        }

        /* Active link turns blue (navbar + inside dropdown menu) */
        .st-key-navbar [data-testid="stPageLink-NavLink"][aria-current="page"],
        .st-key-navbar [data-testid="stPageLink-NavLink"][aria-current="page"] p,
        .st-key-navbar [data-testid="stPageLink-NavLink"][aria-current="page"] span,
        [data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"][aria-current="page"] p,
        [data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"][aria-current="page"] span {
            color: #0068c9 !important;
        }

        /* Remove ALL border, padding, and background from dropdown triggers */
        .st-key-navbar [data-testid="stPopover"] button,
        .st-key-navbar [data-testid="stPopover"] > div > button {
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
            padding: 0 !important;
            margin: 0 !important;
            min-height: unset !important;
            height: auto !important;
            line-height: inherit !important;
            color: inherit !important;
        }

        .st-key-navbar [data-testid="stPopover"] button:hover,
        .st-key-navbar [data-testid="stPopover"] button:focus,
        .st-key-navbar [data-testid="stPopover"] button:active {
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
            color: #000 !important;
        }

        /* Hides the hover link icon on ALL headings (h1-h6) */
        h1 a, h2 a, h3 a, h4 a, h5 a, h6 a,
        [data-testid="stHeaderActionElements"] {
            display: none !important;
        }
        /* Align all navbar items vertically on the exact same line */
        .st-key-navbar,
        .st-key-navbar > div,
        .st-key-navbar div[data-testid="stHorizontalBlock"] {
            gap: 20px !important;
            align-items: center !important;
        }

        /* Remove default vertical margins/heights from element wrappers inside navbar */
        .st-key-navbar [data-testid="stElementContainer"],
        .st-key-navbar [data-testid="stPopover"],
        .st-key-navbar [data-testid="stPopover"] > div,
        .st-key-navbar [data-testid="stPageLink"] {
            margin: 0 !important;
            padding: 0 !important;
            min-height: unset !important;
            display: flex !important;
            align-items: center !important;
        }

        /* Clean text-only navlinks (navbar + inside dropdown menu) */
        .st-key-navbar [data-testid="stPageLink-NavLink"],
        [data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"] {
            padding: 0 !important;
            margin: 0 !important;
            border: none !important;
            background-color: transparent !important;
            min-height: unset !important;
            height: auto !important;
            line-height: 1.5 !important;
        }

        /* Remove ALL border, padding, min-height, and inner margins from dropdown triggers */
        .st-key-navbar [data-testid="stPopover"] button {
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
            padding: 0 !important;
            margin: 0 !important;
            min-height: unset !important;
            height: auto !important;
            line-height: 1.5 !important;
            display: inline-flex !important;
            align-items: center !important;
            color: inherit !important;
        }

        /* Strip top/bottom margin from the text (<p>) and icon inside both links and popovers */
        .st-key-navbar [data-testid="stPopover"] button p,
        .st-key-navbar [data-testid="stPopover"] button div,
        .st-key-navbar [data-testid="stPageLink-NavLink"] p {
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.5 !important;
        }

        .st-key-navbar [data-testid="stPopover"] button:hover,
        .st-key-navbar [data-testid="stPopover"] button:focus,
        .st-key-navbar [data-testid="stPopover"] button:active {
            border: 0 !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
            color: #000 !important;
        }
    </style>
""", unsafe_allow_html=True)

# 4. Render persistent sticky navbar with dropdowns
with st.container(key="navbar", horizontal=True):
    st.page_link(home_page, label="Home")

    with st.popover("Analyze"):
        st.page_link(metabolite_page, label="Single")
        st.page_link(compare_page, label="Multiple")
        st.page_link(analyze_page, label="Analyze")

    with st.popover("Model"):
        st.page_link(clean_page, label="Clean")
        st.page_link(model_page, label="Model")

    st.page_link(about_page, label="About")

# 5. Execute the active subpage
pg.run()
