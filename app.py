import streamlit as st
import math
import json

# =========================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 03
# =========================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# =========================================================
# SESSION STATE
# =========================================================

if "project" not in st.session_state:
    st.session_state.project = None


# =========================================================
# MATERIAL DATABASE
# =========================================================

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


# =========================================================
# HEADER
# =========================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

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


# =========================================================
# DASHBOARD
# =========================================================

if menu == "Dashboard":

    st.header("📊 Structural Engineering Dashboard")

    if st.session_state.project:

        project = st.session_state.project

        st.success(
            "Active Project: " + project["project_name"]
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Storeys",
                project["storeys"]
            )

        with c2:
            st.metric(
                "Concrete",
                project["concrete"]
            )

        with c3:
            st.metric(
                "Steel",
                project["steel"]
            )

    else:

        st.info(
            "No project is currently loaded."
        )

    st.subheader("🏗️ Engineering Workflow")

    st.write(
        "Architecture Plan → Structural Layout → "
        "Loads → Analysis → RCC Design → Foundation → "
        "QC → Drawings → BOQ/BBS → PDF Report"
    )

    st.divider()

    st.subheader("Engineer Control")

    st.info(
        "AI proposes → Engineering Engine calculates → "
        "Code checks → Engineer reviews → Engineer approves"
    )


# =========================================================
# NEW PROJECT
# =========================================================

elif menu == "New Project":

    st.header("📁 New Structural Project")

    with st.form("project_form"):

        st.subheader("Project Information")

        c1, c2 = st.columns(2)

        with c1:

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
                    "Mixed Use",
                    "Other"
                ]
            )

        with c2:

            storeys = st.number_input(
                "Number of Storeys",
                min_value=1,
                max_value=100,
                value=2
            )

            floor_height = st.number_input(
                "Typical Floor Height (m)",
                min_value=2.0,
                max_value=10.0,
                value=3.0,
                step=0.1
            )

            total_height = st.number_input(
                "Approx. Building Height (m)",
                min_value=2.0,
                max_value=500.0,
                value=6.0,
                step=0.1
            )

        st.divider()

        st.subheader("🧱 Materials")

        c1, c2 = st.columns(2)

        with c1:

            concrete = st.selectbox(
                "Concrete Grade",
                list(CONCRETE.keys()),
                index=1
            )

        with c2:

            steel = st.selectbox(
                "Reinforcement Grade",
                list(STEEL.keys()),
                index=2
            )

        exposure = st.selectbox(
            "Exposure Condition",
            [
                "Mild",
                "Moderate",
                "Severe",
                "Very Severe",
                "Extreme"
            ]
        )

        st.divider()

        st.subheader("🌍 Soil and Foundation")

        c1, c2 = st.columns(2)

        with c1:

            soil_type = st.selectbox(
                "Soil Type",
                [
                    "Rock",
                    "Gravel",
                    "Sand",
                    "Silty Soil",
                    "Clay",
                    "Filled Soil",
                    "Unknown"
                ]
            )

            sbc = st.number_input(
                "Assumed SBC (kN/m²)",
                min_value=0.0,
                value=150.0,
                step=10.0
            )

        with c2:

            water_table = st.number_input(
                "Water Table Depth (m)",
                min_value=0.0,
                value=5.0,
                step=0.1
            )

            foundation_type = st.selectbox(
                "Foundation Type",
                [
                    "Isolated Footing",
                    "Combined Footing",
                    "Strip Footing",
                    "Raft Foundation",
                    "Pile Foundation",
                    "To Be Determined"
                ]
            )

        st.divider()

        st.subheader("🌐 Seismic and Structural System")

        c1, c2 = st.columns(2)

        with c1:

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

        with c2:

            structural_system = st.selectbox(
                "Structural System",
                [
                    "RCC Moment Resisting Frame",
                    "RCC Frame + Shear Wall",
                    "Shear Wall System",
                    "Load Bearing",
                    "Steel Frame",
                    "Other"
                ]
            )

        st.divider()

        save_project = st.form_submit_button(
            "💾 SAVE PROJECT",
            use_container_width=True
        )

    if save_project:

        if project_name.strip() == "":

            st.error(
                "Project Name is required."
            )

        else:

            st.session_state.project = {

                "project_name": project_name,
                "client": client,
                "location": location,
                "building_use": building_use,
                "storeys": storeys,
                "floor_height_m": floor_height,
                "total_height_m": total_height,
                "concrete": concrete,
                "steel": steel,
                "exposure": exposure,
                "soil_type": soil_type,
                "sbc_kn_m2": sbc,
                "water_table_m": water_table,
                "foundation_type": foundation_type,
                "seismic_zone": seismic_zone,
                "structural_system": structural_system
            }

            st.success(
                "✅ Project saved successfully."
            )

            st.info(
                "Project data is now available "
                "to the engineering modules."
            )


# =========================================================
# PROJECT SUMMARY
# =========================================================

elif menu == "Project Summary":

    st.header("📋 Project Summary")

    if st.session_state.project is None:

        st.warning(
            "No project has been created yet."
        )

    else:

        project = st.session_state.project

        st.success(
            "ACTIVE PROJECT: "
            + project["project_name"]
        )

        st.subheader("Project Information")

        data = {
            "Project Name": project["project_name"],
            "Client": project["client"],
            "Location": project["location"],
            "Building Use": project["building_use"],
            "Storeys": project["storeys"],
            "Floor Height": (
                str(project["floor_height_m"]) + " m"
            ),
            "Total Height": (
                str(project["total_height_m"]) + " m"
            ),
            "Concrete": project["concrete"],
            "Steel": project["steel"],
            "Exposure": project["exposure"],
            "Soil": project["soil_type"],
            "SBC": (
                str(project["sbc_kn_m2"])
                + " kN/m²"
            ),
            "Water Table": (
                str(project["water_table_m"])
                + " m"
            ),
            "Foundation": project["foundation_type"],
            "Seismic Zone": project["seismic_zone"],
            "Structural System": (
                project["structural_system"]
            )
        }

        for key, value in data.items():

            st.write(
                "**" + key + ":**",
                value
            )

        st.divider()

        st.download_button(
            "⬇️ Download Project Data",
            data=json.dumps(
                project,
                indent=4
            ),
            file_name="raza_project.json",
            mime="application/json"
        )


# =========================================================
# MATERIAL DATABASE
# =========================================================

elif menu == "Material Database":

    st.header("🧱 RCC MATERIAL DATABASE")

    st.caption(
        "Material library for the RCC engineering engine"
    )

    # -------------------------
    # CONCRETE
    # -------------------------

    st.subheader("Concrete Grades")

    concrete_rows = []

    for grade, fck in CONCRETE.items():

        concrete_rows.append(
            {
                "Grade": grade,
                "fck (N/mm²)": fck
            }
        )

    st.table(concrete_rows)

    st.divider()

    # -------------------------
    # STEEL
    # -------------------------

    st.subheader("Reinforcement Steel Grades")

    steel_rows = []

    for grade, fy in STEEL.items():

        steel_rows.append(
            {
                "Grade": grade,
                "fy (N/mm²)": fy
            }
        )

    st.table(steel_rows)

    st.divider()

    # -------------------------
    # BAR AREA
    # -------------------------

    st.subheader("🔩 Reinforcement Bar Area Calculator")

    diameter = st.selectbox(
        "Select Bar Diameter (mm)",
        BAR_DIAMETERS
    )

    bar_area = (
        math.pi * diameter ** 2 / 4
    )

    st.metric(
        "Bar Area",
        f"{bar_area:.2f} mm²"
    )

    st.latex(
        r"A_b = \frac{\pi d^2}{4}"
    )

    # -------------------------
    # MULTIPLE BAR AREA
    # -------------------------

    st.subheader(
        "Total Steel Area"
    )

    number_of_bars = st.number_input(
        "Number of Bars",
        min_value=1,
        max_value=100,
        value=4
    )

    total_area = (
        number_of_bars * bar_area
    )

    st.metric(
        "Total Ast",
        f"{total_area:.2f} mm²"
    )

    st.divider()

    # -------------------------
    # CODE REFERENCES
    # -------------------------

    st.subheader("📚 Code References")

    st.write(
        "**RCC Design:** IS 456:2000"
    )

    st.write(
        "**Reinforcement Steel:** IS 1786:2008"
    )

    st.info(
        "Code edition, amendments and applicable "
        "clauses will be controlled in the dedicated "
        "code database before production design."
    )


# =========================================================
# RCC DESIGN
# =========================================================

elif menu == "RCC Design":

    st.header("🧱 RCC DESIGN")

    st.info(
        "RCC design engines are not connected yet."
    )

    st.write(
        "Upcoming modules:"
    )

    st.write("• Beam Design")
    st.write("• Slab Design")
    st.write("• Column Design")
    st.write("• Footing Design")
    st.write("• Staircase Design")


# =========================================================
# ANALYSIS
# =========================================================

elif menu == "Analysis":

    st.header("📊 STRUCTURAL ANALYSIS")

    st.info(
        "Analysis engine will be connected "
        "after the load engine."
    )

    st.write("• Load Calculation")
    st.write("• Structural Model")
    st.write("• Gravity Analysis")
    st.write("• Seismic Analysis")
    st.write("• Wind Analysis")
    st.write("• Drift Check")
    st.write("• P-Delta Check")
    st.write("• Model QC")


# =========================================================
# DRAWINGS
# =========================================================

elif menu == "Drawings":

    st.header("📐 STRUCTURAL DRAWINGS")

    st.info(
        "Drawing engine will be connected "
        "after design calculations."
    )

    st.write("• Foundation Layout")
    st.write("• Column Layout")
    st.write("• Beam Layout")
    st.write("• Slab Reinforcement")
    st.write("• Staircase Details")
    st.write("• Sections")
    st.write("• DXF")
    st.write("• DWG")


# =========================================================
# BOQ / BBS
# =========================================================

elif menu == "BOQ / BBS":

    st.header("📊 BOQ / BBS")

    st.info(
        "BOQ and Bar Bending Schedule will be "
        "generated from verified design results."
    )

    st.write("• Concrete Quantity")
    st.write("• Reinforcement Quantity")
    st.write("• Formwork Quantity")
    st.write("• Bar Bending Schedule")


# =========================================================
# REPORTS
# =========================================================

elif menu == "Reports":

    st.header("📄 ENGINEERING REPORT")

    st.info(
        "Final PDF report will be generated "
        "from verified engineering calculations."
    )

    st.write("• Project Information")
    st.write("• Design Codes")
    st.write("• Loads")
    st.write("• Analysis")
    st.write("• RCC Design")
    st.write("• Foundation")
    st.write("• Reinforcement")
    st.write("• BOQ / BBS")
    st.write("• Safety / QC")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "Engineer-Controlled Design Workflow"
    )
