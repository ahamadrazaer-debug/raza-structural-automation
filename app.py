import streamlit as st
import math

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

if "project" not in st.session_state:
    st.session_state.project = None


# =========================
# MATERIAL DATABASE
# =========================

CONCRETE = {
    "M20": 20,
    "M25": 25,
    "M30": 30,
    "M35": 35,
    "M40": 40,
    "M45": 45,
    "M50": 50
}

STEEL = {
    "Fe415": 415,
    "Fe415D": 415,
    "Fe500": 500,
    "Fe500D": 500,
    "Fe550": 550,
    "Fe550D": 550,
    "Fe600": 600
}

BAR_DIAMETERS = [
    8, 10, 12, 16, 20, 25, 28, 32, 36, 40
]


# =========================
# HEADER
# =========================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.divider()


# =========================
# SIDEBAR
# =========================

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "New Project",
        "Project Summary",
        "Material Database",
        "RCC Design",
        "Analysis",
        "Drawings",
        "BOQ / BBS",
        "Reports"
    ]
)


# =========================
# DASHBOARD
# =========================

if menu == "Dashboard":

    st.header("Structural Engineering Dashboard")

    if st.session_state.project:

        p = st.session_state.project

        st.success(
            "Active Project: " + p["project_name"]
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Storeys", p["storeys"])
        c2.metric("Concrete", p["concrete"])
        c3.metric("Steel", p["steel"])

    else:

        st.info("No project is currently loaded.")

    st.subheader("Engineering Workflow")

    st.write(
        "Architecture → Structural Layout → Loads → "
        "Analysis → RCC Design → Foundation → QC → "
        "Drawings → BOQ/BBS → Report"
    )


# =========================
# NEW PROJECT
# =========================

elif menu == "New Project":

    st.header("📁 New Structural Project")

    with st.form("project_form"):

        project_name = st.text_input(
            "Project Name *"
        )

        client = st.text_input(
            "Client Name"
        )

        location = st.text_input(
            "Project Location"
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Institutional",
                "Industrial",
                "Mixed Use"
            ]
        )

        storeys = st.number_input(
            "Number of Storeys",
            1,
            100,
            2
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0,
            10.0,
            3.0
        )

        concrete = st.selectbox(
            "Concrete Grade",
            list(CONCRETE.keys()),
            index=1
        )

        steel = st.selectbox(
            "Reinforcement Grade",
            list(STEEL.keys()),
            index=2
        )

        exposure = st.selectbox(
            "Exposure",
            [
                "Mild",
                "Moderate",
                "Severe",
                "Very Severe",
                "Extreme"
            ]
        )

        soil = st.selectbox(
            "Soil Type",
            [
                "Rock",
                "Gravel",
                "Sand",
                "Silt",
                "Clay",
                "Filled Soil",
                "Unknown"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            0.0,
            2000.0,
            150.0
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            [
                "II",
                "III",
                "IV",
                "V",
                "To Be Confirmed"
            ]
        )

        structural_system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Frame + Shear Wall",
                "Shear Wall System",
                "Load Bearing",
                "Other"
            ]
        )

        save = st.form_submit_button(
            "SAVE PROJECT",
            use_container_width=True
        )

    if save:

        if project_name.strip() == "":

            st.error("Project Name is required.")

        else:

            st.session_state.project = {
                "project_name": project_name,
                "client": client,
                "location": location,
                "building_use": building_use,
                "storeys": storeys,
                "floor_height": floor_height,
                "concrete": concrete,
                "steel": steel,
                "exposure": exposure,
                "soil": soil,
                "sbc": sbc,
                "seismic_zone": seismic_zone,
                "structural_system": structural_system
            }

            st.success(
                "Project saved successfully."
            )


# =========================
# PROJECT SUMMARY
# =========================

elif menu == "Project Summary":

    st.header("📋 Project Summary")

    if not st.session_state.project:

        st.warning("No project available.")

    else:

        p = st.session_state.project

        for key, value in p.items():

            st.write(
                "**" + key.replace("_", " ").title() + ":**",
                value
            )


# =========================
# MATERIAL DATABASE
# =========================

elif menu == "Material Database":

    st.header("🧱 RCC MATERIAL DATABASE")

    st.subheader("Concrete")

    for grade, fck in CONCRETE.items():

        st.write(
            grade,
            "→ fck =",
            fck,
            "N/mm²"
        )

    st.divider()

    st.subheader("Reinforcement Steel")

    for grade, fy in STEEL.items():

        st.write(
            grade,
            "→ fy =",
            fy,
            "N/mm²"
        )

    st.divider()

    st.subheader("Reinforcement Bar Area")

    diameter = st.selectbox(
        "Select Bar Diameter (mm)",
        BAR_DIAMETERS
    )

    area = math.pi * diameter**2 / 4

    st.metric(
        "Bar Area",
        f"{area:.2f} mm²"
    )

    st.caption(
        "Area calculated as Ab = πd²/4"
    )

    st.info(
        "Code database foundation: IS 456 + IS 1786. "
        "Code version and amendment control will be "
        "added before production design calculations."
    )


# =========================
# RCC DESIGN
# =========================

elif menu == "RCC Design":

    st.header("🧱 RCC DESIGN")

    st.info(
        "Beam, slab, column and footing design "
        "engines will be connected next."
    )


# =========================
# ANALYSIS
# =========================

elif menu == "Analysis":

    st.header("📊 STRUCTURAL ANALYSIS")

    st.info(
        "Load and structural analysis engine "
        "will be connected after the material layer."
    )


# =========================
# DRAWINGS
# =========================

elif menu == "Drawings":

    st.header("📐 STRUCTURAL DRAWINGS")

    st.info(
        "DXF/DWG generation will be connected "
        "after design and detailing engines."
    )


# =========================
# BOQ / BBS
# =========================

elif menu == "BOQ / BBS":

    st.header("📊 BOQ / BBS")

    st.info(
        "Quantity and BBS engine will be connected "
        "after structural design."
    )


# =========================
# REPORTS
# =========================

elif menu == "Reports":

    st.header("📄 ENGINEERING REPORT")

    st.info(
        "PDF report engine will be connected "
        "after verified calculations."
    )


st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "Engineer-Controlled Engineering Workflow"
    )
