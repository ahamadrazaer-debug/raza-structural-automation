import streamlit as st
import json

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

if "project" not in st.session_state:
    st.session_state.project = None


# =========================
# HEADER
# =========================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption("RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI")

st.divider()


# =========================
# SIDEBAR
# =========================

st.sidebar.title("MAIN MENU")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "New Project",
        "Project Summary",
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

        st.info("No project is currently loaded.")

    st.subheader("Engineering Workflow")

    st.write(
        "Architecture Plan → Structural Layout → "
        "Loads → Analysis → RCC Design → Foundation "
        "→ QC → Drawings → BOQ/BBS → Report"
    )


# =========================
# NEW PROJECT
# =========================

elif menu == "New Project":

    st.header("New Structural Project")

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

        st.subheader("Materials")

        c1, c2 = st.columns(2)

        with c1:

            concrete = st.selectbox(
                "Concrete Grade",
                [
                    "M20",
                    "M25",
                    "M30",
                    "M35",
                    "M40",
                    "M45",
                    "M50"
                ],
                index=1
            )

        with c2:

            steel = st.selectbox(
                "Reinforcement Grade",
                [
                    "Fe415",
                    "Fe415D",
                    "Fe500",
                    "Fe500D",
                    "Fe550",
                    "Fe550D",
                    "Fe600"
                ],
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

        st.subheader("Soil and Foundation")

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

        st.subheader("Seismic and Structural System")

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
            "SAVE PROJECT",
            use_container_width=True
        )

    if save_project:

        if project_name.strip() == "":

            st.error(
                "Please enter the Project Name."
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
                "Project saved successfully."
            )

            st.info(
                "Project data is now available to the "
                "engineering modules."
            )


# =========================
# PROJECT SUMMARY
# =========================

elif menu == "Project Summary":

    st.header("Project Summary")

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

        st.write(
            "Client:",
            project["client"]
        )

        st.write(
            "Location:",
            project["location"]
        )

        st.write(
            "Building Use:",
            project["building_use"]
        )

        st.write(
            "Storeys:",
            project["storeys"]
        )

        st.write(
            "Floor Height:",
            str(project["floor_height_m"]) + " m"
        )

        st.write(
            "Total Height:",
            str(project["total_height_m"]) + " m"
        )

        st.write(
            "Concrete:",
            project["concrete"]
        )

        st.write(
            "Steel:",
            project["steel"]
        )

        st.write(
            "Exposure:",
            project["exposure"]
        )

        st.write(
            "Soil:",
            project["soil_type"]
        )

        st.write(
            "SBC:",
            str(project["sbc_kn_m2"]) + " kN/m²"
        )

        st.write(
            "Water Table:",
            str(project["water_table_m"]) + " m"
        )

        st.write(
            "Foundation:",
            project["foundation_type"]
        )

        st.write(
            "Seismic Zone:",
            project["seismic_zone"]
        )

        st.write(
            "Structural System:",
            project["structural_system"]
        )

        st.download_button(
            "Download Project JSON",
            data=json.dumps(
                project,
                indent=4
            ),
            file_name="raza_project.json",
            mime="application/json"
        )


# =========================
# RCC DESIGN
# =========================

elif menu == "RCC Design":

    st.header("RCC DESIGN")

    st.info(
        "RCC design engines will be connected "
        "after the project database."
    )

    st.button("Beam Design")
    st.button("Slab Design")
    st.button("Column Design")
    st.button("Footing Design")


# =========================
# ANALYSIS
# =========================

elif menu == "Analysis":

    st.header("STRUCTURAL ANALYSIS")

    st.info(
        "Load and structural analysis engines "
        "will be added in the next build."
    )

    st.button("Load Calculator")
    st.button("Structural Model")
    st.button("Safety / QC Check")


# =========================
# DRAWINGS
# =========================

elif menu == "Drawings":

    st.header("STRUCTURAL DRAWINGS")

    st.info(
        "Automatic structural drawings will be "
        "connected after the design engine."
    )

    st.write("Foundation Layout")
    st.write("Column Layout")
    st.write("Beam Layout")
    st.write("Slab Reinforcement")
    st.write("Staircase Details")
    st.write("Sections")
    st.write("DXF / DWG")


# =========================
# BOQ / BBS
# =========================

elif menu == "BOQ / BBS":

    st.header("BOQ / BBS")

    st.info(
        "BOQ and Bar Bending Schedule will be "
        "generated from verified design results."
    )


# =========================
# REPORTS
# =========================

elif menu == "Reports":

    st.header("ENGINEERING REPORT")

    st.info(
        "Final PDF structural calculation report "
        "will be generated from verified results."
    )


st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "Engineer-Controlled Design Workflow"
        )
