import streamlit as st
import json

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# -----------------------------
# SESSION DATA
# -----------------------------
if "project" not in st.session_state:
    st.session_state.project = None

# -----------------------------
# HEADER
# -----------------------------
st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption("RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI")

st.divider()

# -----------------------------
# SIDEBAR
# -----------------------------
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

# =========================================================
# DASHBOARD
# =========================================================
if menu == "Dashboard":

    st.header("📊 Structural Engineering Dashboard")

    if st.session_state.project:
        p = st.session_state.project

        st.success(f"Active Project: {p['project_name']}")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Storeys", p["storeys"])

        with c2:
            st.metric("Concrete", p["concrete"])

        with c3:
            st.metric("Steel", p["steel"])

    else:
        st.info("No project is currently loaded.")

    st.subheader("🏗️ Engineering Workflow")

    st.markdown("""
    **Architecture Plan**
    
    ↓
    
    **Structural Layout**
    
    ↓
    
    **Load Calculation**
    
    ↓
    
    **Structural Analysis**
    
    ↓
    
    **RCC Design**
    
    ↓
    
    **Foundation Design**
    
    ↓
    
    **Safety / QC**
    
    ↓
    
    **DWG / DXF + BBS + BOQ + PDF Report**
    """)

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

        st.subheader("Foundation / Soil")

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

        st.subheader("Seismic / Structural System")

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

        submitted = st.form_submit_button(
            "💾 SAVE PROJECT",
            use_container_width=True
        )

    if submitted:

        if not project_name.strip():
            st.error("Please enter the Project Name.")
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
                f"Project '{project_name}' saved successfully."
            )

            st.info(
                "This project data will be used by the upcoming "
                "Load, RCC Design, Analysis and Foundation modules."
            )

# =========================================================
# PROJECT SUMMARY
# =========================================================
elif menu == "Project Summary":

    st.header("📋 Project Summary")

    if not st.session_state.project:

        st.warning("No project has been created yet.")

    else:

        p = st.session_state.project

        st.success(
            f"ACTIVE PROJECT: {p['project_name']}"
        )

        st.subheader("Project Information")

        data = {
            "Project Name": p["project_name"],
            "Client": p["client"],
            "Location": p["location"],
            "Building Use": p["building_use"],
            "Storeys": p["storeys"],
            "Floor Height": f"{p['floor_height_m']} m",
            "Total Height": f"{p['total_height_m']} m",
            "Concrete": p["concrete"],
            "Steel": p["steel"],
            "Exposure": p["exposure"],
            "Soil": p["soil_type"],
            "SBC": f"{p['sbc_kn_m2']} kN/m²",
            "Water Table": f"{p['water_table_m']} m",
            "Foundation": p["foundation_type"],
            "Seismic Zone": p["seismic_zone"],
            "Structural System": p["structural_system"]
        }

        st.table(data)

        project_json = json.dumps(
            p,
            indent=4
        )

        st.download_button(
            "⬇️ Download Project Data",
            project_json,
            file_name="raza_project.json",
            mime="application/json"
        )

# =========================================================
# RCC DESIGN
# =========================================================
elif menu == "RCC Design":

    st.header("🧱 RCC DESIGN")

    st.info(
        "RCC calculation engines will be connected here."
    )

    st.button("Beam Design")
    st.button("Slab Design")
    st.button("Column Design")
    st.button("Footing Design")

# =========================================================
# ANALYSIS
# =========================================================
elif menu == "Analysis":

    st.header("📊 STRUCTURAL ANALYSIS")

    st.info(
        "Load calculation and structural analysis engine "
        "will be connected here."
    )

    st.button("Load Calculator")
    st.button("Structural Model")
    st.button("Safety / QC Check")

# =========================================================
# DRAWINGS
# =========================================================
elif menu == "Drawings":

    st.header("📐 STRUCTURAL DRAWINGS")

    st.info(
        "Automatic structural drawing generation will be "
        "added after the design engine."
    )

    st.write("Planned outputs:")
    st.write("• Foundation Layout")
    st.write("• Column Layout")
    st.write("• Beam Layout")
    st.write("• Slab Reinforcement")
    st.write("• Staircase Details")
    st.write("• Sections")
    st.write("• DXF / DWG")

# =========================================================
# BOQ / BBS
# =========================================================
elif menu == "BOQ / BBS":

    st.header("📊 BOQ / BBS")

    st.info(
        "Quantity and Bar Bending Schedule engine will be "
        "connected after structural design."
    )

# =========================================================
# REPORTS
# =========================================================
elif menu == "Reports":

    st.header("📄 ENGINEERING REPORT")

    st.info(
        "Final PDF structural
