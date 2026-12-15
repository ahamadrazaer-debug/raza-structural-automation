import streamlit as st
import math
import json

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 04 - LOAD ENGINE
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# ============================================================
# MATERIAL DATABASE
# ============================================================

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

BAR_DIAMETERS = [8, 10, 12, 16, 20, 25, 28, 32, 36, 40]

# Typical unit weights - user editable in Load Engine
UNIT_WEIGHT = {
    "Reinforced Concrete": 25.0,
    "Brick Masonry": 20.0,
    "AAC Block": 7.0,
    "Cement Plaster": 20.0,
    "Floor Finish": 20.0,
    "Steel": 78.5
}

# ============================================================
# SESSION STATE
# ============================================================

if "project" not in st.session_state:
    st.session_state.project = {}

if "load_data" not in st.session_state:
    st.session_state.load_data = {}

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏗️ RAZA STRUCTURAL")
st.sidebar.caption("RAZA CONSULTANCY ASSOCIATES")
st.sidebar.caption("SHIVPUR VARANASI")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "New Project",
        "Project Summary",
        "Material Database",
        "Load Engine",
        "RCC Design",
        "Analysis",
        "Drawings",
        "BOQ / BBS",
        "Reports"
    ]
)

# ============================================================
# DASHBOARD
# ============================================================

if menu == "Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
    st.subheader("BUILD 04 — Load Engine")

    st.success("BUILD 01 + BUILD 02 + BUILD 03 + BUILD 04 Loaded")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Project", "Ready")

    with col2:
        st.metric("Materials", "Ready")

    with col3:
        st.metric("Load Engine", "BUILD 04")

    with col4:
        st.metric("Analysis", "Next")

    st.divider()

    st.markdown("""
    ### Structural Automation Workflow

    **Architecture → Project Data → Materials → Loads → Structural Model
    → Analysis → RCC Design → Foundation → Drawings → BOQ/BBS → Report**

    ### Current Build

    - ✅ BUILD 01 — Dashboard
    - ✅ BUILD 02 — Project Input
    - ✅ BUILD 03 — Material Database
    - 🚀 BUILD 04 — Load Engine
    - ⏳ BUILD 05 — Structural Model
    - ⏳ BUILD 06 — Analysis Engine
    """)

# ============================================================
# NEW PROJECT
# ============================================================

elif menu == "New Project":

    st.title("📋 New Project")

    st.info("Enter basic project information before load calculation.")

    col1, col2 = st.columns(2)

    with col1:

        project_name = st.text_input(
            "Project Name",
            value=st.session_state.project.get(
                "project_name", ""
            )
        )

        client = st.text_input(
            "Client",
            value=st.session_state.project.get(
                "client", ""
            )
        )

        location = st.text_input(
            "Location",
            value=st.session_state.project.get(
                "location", ""
            )
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Office",
                "Commercial",
                "Institutional",
                "Industrial",
                "Other"
            ]
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=100,
            value=int(
                st.session_state.project.get(
                    "storeys", 1
                )
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=10.0,
            value=float(
                st.session_state.project.get(
                    "floor_height", 3.0
                )
            ),
            step=0.1
        )

    with col2:

        concrete_grade = st.selectbox(
            "Concrete Grade",
            list(CONCRETE.keys())
        )

        steel_grade = st.selectbox(
            "Reinforcement Grade",
            list(STEEL.keys())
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

        soil_type = st.selectbox(
            "Soil Type",
            [
                "Sand",
                "Clay",
                "Silty Soil",
                "Rock",
                "Mixed Soil",
                "Other"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=10.0,
            max_value=2000.0,
            value=float(
                st.session_state.project.get(
                    "sbc", 150.0
                )
            ),
            step=5.0
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=float(
                st.session_state.project.get(
                    "water_table", 5.0
                )
            ),
            step=0.5
        )

    col3, col4 = st.columns(2)

    with col3:

        foundation_type = st.selectbox(
            "Foundation Type",
            [
                "Isolated Footing",
                "Combined Footing",
                "Strip Footing",
                "Raft Foundation",
                "Pile Foundation"
            ]
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            [
                "II",
                "III",
                "IV",
                "V"
            ]
        )

    with col4:

        structural_system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Frame + Shear Wall",
                "Load Bearing",
                "Steel Frame",
                "Other"
            ]
        )

    if st.button("💾 Save Project", type="primary"):

        st.session_state.project = {
            "project_name": project_name,
            "client": client,
            "location": location,
            "building_use": building_use,
            "storeys": storeys,
            "floor_height": floor_height,
            "building_height": storeys * floor_height,
            "concrete_grade": concrete_grade,
            "steel_grade": steel_grade,
            "exposure": exposure,
            "soil_type": soil_type,
            "sbc": sbc,
            "water_table": water_table,
            "foundation_type": foundation_type,
            "seismic_zone": seismic_zone,
            "structural_system": structural_system
        }

        st.success("Project saved successfully.")

# ============================================================
# PROJECT SUMMARY
# ============================================================

elif menu == "Project Summary":

    st.title("📊 Project Summary")

    if not st.session_state.project:

        st.warning("No project data found. Please create a project first.")

    else:

        p = st.session_state.project

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Project")

            st.write("**Project Name:**", p.get("project_name", "-"))
            st.write("**Client:**", p.get("client", "-"))
            st.write("**Location:**", p.get("location", "-"))
            st.write("**Building Use:**", p.get("building_use", "-"))
            st.write("**Storeys:**", p.get("storeys", "-"))
            st.write(
                "**Building Height:**",
                f'{p.get("building_height", 0):.2f} m'
            )

        with col2:

            st.subheader("Structural Data")

            st.write(
                "**Concrete:**",
                p.get("concrete_grade", "-")
            )

            st.write(
                "**Steel:**",
                p.get("steel_grade", "-")
            )

            st.write(
                "**Soil:**",
                p.get("soil_type", "-")
            )

            st.write(
                "**SBC:**",
                f'{p.get("sbc", 0):.2f} kN/m²'
            )

            st.write(
                "**Foundation:**",
                p.get("foundation_type", "-")
            )

            st.write(
                "**Seismic Zone:**",
                p.get("seismic_zone", "-")
            )

        st.divider()

        st.subheader("Download Project Data")

        project_json = json.dumps(
            p,
            indent=4
        )

        st.download_button(
            "⬇️ Download Project JSON",
            data=project_json,
            file_name="project_data.json",
            mime="application/json"
        )

# ============================================================
# MATERIAL DATABASE
# ============================================================

elif menu == "Material Database":

    st.title("🧱 Material Database")

    st.subheader("Concrete Grades")

    concrete_table = []

    for grade, fck in CONCRETE.items():

        concrete_table.append({
            "Grade": grade,
            "fck (MPa)": fck,
            "Reference": "IS 456"
        })

    st.table(concrete_table)

    st.subheader("Reinforcement Grades")

    steel_table = []

    for grade, fy in STEEL.items():

        steel_table.append({
            "Grade": grade,
            "fy (MPa)": fy,
            "Reference": "IS 1786"
        })

    st.table(steel_table)

    st.divider()

    st.subheader("🔩 Reinforcement Bar Area Calculator")

    col1, col2, col3 = st.columns(3)

    with col1:

        diameter = st.selectbox(
            "Bar Diameter (mm)",
            BAR_DIAMETERS
        )

    with col2:

        number_bars = st.number_input(
            "Number of Bars",
            min_value=1,
            max_value=100,
            value=4
        )

    with col3:

        area_one = math.pi * diameter ** 2 / 4
        total_area = area_one * number_bars

        st.metric(
            "Area / Bar",
            f"{area_one:.2f} mm²"
        )

        st.metric(
            "Total Ast",
            f"{total_area:.2f} mm²"
        )

    st.info(
        "Formula: Ab = πd²/4    |    Ast = Number of bars × Ab"
    )

    st.caption(
        "Reference framework: IS 456 and IS 1786. "
        "Applicable edition/amendments and project-specific provisions "
        "must be verified before final design."
    )

# ============================================================
# BUILD 04 - LOAD ENGINE
# ============================================================

elif menu == "Load Engine":

    st.title("⚙️ BUILD 04 — LOAD ENGINE")

    st.success(
        "Load Engine is active. Calculate basic gravity loads and store the load summary."
    )

    if not st.session_state.project:

        st.warning(
            "Please create and save a project first."
        )

    else:

        p = st.session_state.project

        st.subheader("Project Information")

        info1, info2, info3, info4 = st.columns(4)

        with info1:
            st.metric(
                "Building",
                p.get("project_name", "-")
            )

        with info2:
            st.metric(
                "Storeys",
                p.get("storeys", 0)
            )

        with info3:
            st.metric(
                "Concrete",
                p.get("concrete_grade", "-")
            )

        with info4:
            st.metric(
                "Seismic Zone",
                p.get("seismic_zone", "-")
            )

        st.divider()

        # ----------------------------------------------------
        # SLAB LOAD
        # ----------------------------------------------------

        st.subheader("1️⃣ Slab Load")

        c1, c2, c3 = st.columns(3)

        with c1:

            slab_thickness = st.number_input(
                "Slab Thickness (mm)",
                min_value=75.0,
                max_value=1000.0,
                value=150.0,
                step=5.0
            )

        with c2:

            concrete_density = st.number_input(
                "Concrete Unit Weight (kN/m³)",
                min_value=15.0,
                max_value=30.0,
                value=25.0,
                step=0.5
            )

        with c3:

            slab_self_weight = (
                slab_thickness / 1000
            ) * concrete_density

            st.metric(
                "Slab Self Weight",
                f"{slab_self_weight:.3f} kN/m²"
            )

        # ----------------------------------------------------
        # FLOOR FINISH
        # ----------------------------------------------------

        st.subheader("2️⃣ Floor Finish Load")

        floor_finish = st.number_input(
            "Floor Finish Load (kN/m²)",
            min_value=0.0,
            max_value=10.0,
            value=1.0,
            step=0.1
        )

        # ----------------------------------------------------
        # CEILING / PLASTER
        # ----------------------------------------------------

        ceiling_load = st.number_input(
            "Ceiling / Plaster Load (kN/m²)",
            min_value=0.0,
            max_value=5.0,
            value=0.5,
            step=0.1
        )

        # ----------------------------------------------------
        # LIVE LOAD
        # ----------------------------------------------------

        st.subheader("3️⃣ Live Load")

        live_load_options = {
            "Residential": 2.0,
            "Office": 2.5,
            "Commercial": 4.0,
            "Institutional": 3.0,
            "Industrial": 5.0,
            "Other": 2.0
        }

        default_live = live_load_options.get(
            p.get("building_use", "Residential"),
            2.0
        )

        live_load = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            max_value=20.0,
            value=float(default_live),
            step=0.1
        )

        st.caption(
            "Live load must be selected/verified from the applicable occupancy "
            "category and current IS 875 Part 2 provisions."
        )

        # ----------------------------------------------------
        # WALL LOAD
        # ----------------------------------------------------

        st.subheader("4️⃣ Wall Load")

        w1, w2, w3, w4 = st.columns(4)

        with w1:

            wall_thickness = st.number_input(
                "Wall Thickness (mm)",
                min_value=50.0,
                max_value=1000.0,
                value=230.0,
                step=10.0
            )

        with w2:

            wall_height = st.number_input(
                "Wall Height (m)",
                min_value=0.5,
                max_value=10.0,
                value=float(
                    p.get("floor_height", 3.0)
                ),
                step=0.1
            )

        with w3:

            wall_density = st.number_input(
                "Masonry Unit Weight (kN/m³)",
                min_value=5.0,
                max_value=30.0,
                value=20.0,
                step=0.5
            )

        with w4:

            wall_load = (
                wall_thickness / 1000
            ) * wall_height * wall_density

            st.metric(
                "Wall Load",
                f"{wall_load:.3f} kN/m"
            )

        # ----------------------------------------------------
        # BEAM
        # ----------------------------------------------------

        st.subheader("5️⃣ Beam Self Weight")

        b1, b2 = st.columns(2)

        with b1:

            beam_width = st.number_input(
                "Beam Width (mm)",
                min_value=100.0,
                max_value=1500.0,
                value=230.0,
                step=10.0
            )

            beam_depth = st.number_input(
                "Beam Overall Depth (mm)",
                min_value=150.0,
                max_value=2000.0,
                value=450.0,
                step=10.0
            )

        with b2:

            beam_self_weight = (
                beam_width / 1000
            ) * (
                beam_depth / 1000
            ) * concrete_density

            st.metric(
                "Beam Self Weight",
                f"{beam_self_weight:.3f} kN/m"
            )

        # ----------------------------------------------------
        # COLUMN
        # ----------------------------------------------------

        st.subheader("6️⃣ Column Self Weight")

        c1, c2, c3 = st.columns(3)

        with c1:

            column_width = st.number_input(
                "Column Width (mm)",
                min_value=150.0,
                max_value=2000.0,
                value=300.0,
                step=10.0
            )

        with c2:

            column_depth = st.number_input(
                "Column Depth (mm)",
                min_value=150.0,
                max_value=2000.0,
                value=300.0,
                step=10.0
            )

        with c3:

            column_self_weight = (
                column_width / 1000
            ) * (
                column_depth / 1000
            ) * concrete_density * float(
                p.get("floor_height", 3.0)
            )

            st.metric(
                "Column Weight / Storey",
                f"{column_self_weight:.3f} kN"
            )

        # ----------------------------------------------------
        # PARAPET
        # ----------------------------------------------------

        st.subheader("7️⃣ Parapet Load")

        pp1, pp2, pp3 = st.columns(3)

        with pp1:

            parapet_thickness = st.number_input(
                "Parapet Thickness (mm)",
                min_value=50.0,
                max_value=1000.0,
                value=115.0,
                step=5.0
            )

        with pp2:

            parapet_height = st.number_input(
                "Parapet Height (m)",
                min_value=0.3,
                max_value=5.0,
                value=1.0,
                step=0.1
            )

        with pp3:

            parapet_load = (
                parapet_thickness / 1000
            ) * parapet_height * wall_density

            st.metric(
                "Parapet Load",
                f"{parapet_load:.3f} kN/m"
            )

        # ----------------------------------------------------
        # TOTAL AREA LOAD
        # ----------------------------------------------------

        st.divider()

        st.subheader("📊 Gravity Load Summary")

        total_dead_area_load = (
            slab_self_weight
            + floor_finish
            + ceiling_load
        )

        total_service_area_load = (
            total_dead_area_load
            + live_load
        )

        s1, s2, s3 = st.columns(3)

        with s1:

            st.metric(
                "Dead Area Load",
                f"{total_dead_area_load:.3f} kN/m²"
            )

        with s2:

            st.metric(
                "Live Area Load",
                f"{live_load:.3f} kN/m²"
            )

        with s3:

            st.metric(
                "Service Area Load",
                f"{total_service_area_load:.3f} kN/m²"
            )

        # ----------------------------------------------------
        # LOAD COMBINATIONS
        # ----------------------------------------------------

        st.subheader("🔢 Basic Load Combinations")

        combo_1 = (
            1.5 *
            (
                total_dead_area_load
                + live_load
            )
        )

        combo_2 = (
            1.2 *
            (
                total_dead_area_load
                + live_load
            )
        )

        combo_3 = (
            1.5 *
            total_dead_area_load
        )

        combo_4 = (
            0.9 *
            total_dead_area_load
        )

        combination_table = [
            {
                "Combination": "1.5(DL + LL)",
                "Load": f"{combo_1:.3f} kN/m²"
            },
            {
                "Combination": "1.2(DL + LL)",
                "Load": f"{combo_2:.3f} kN/m²"
            },
            {
                "Combination": "1.5DL",
                "Load": f"{combo_3:.3f} kN/m²"
            },
            {
                "Combination": "0.9DL",
                "Load": f"{combo_4:.3f} kN/m²"
            }
        ]

        st.table(combination_table)

        st.warning(
            "These are basic gravity combinations for the BUILD 04 framework. "
            "Wind/seismic combinations and the complete version-specific "
            "combination set will be implemented in the analysis engine."
        )

        # ----------------------------------------------------
        # LOAD PATH
        # ----------------------------------------------------

        st.subheader("🔗 Load Path")

        st.markdown("""
        **SLAB**
        ↓  
        **BEAM**
        ↓  
        **COLUMN**
        ↓  
        **FOUNDATION**
        ↓  
        **SOIL**
        """)

        # ----------------------------------------------------
        # SAVE LOAD DATA
        # ----------------------------------------------------

        if st.button(
            "💾 Save Load Calculation",
            type="primary"
        ):

            st.session_state.load_data = {

                "slab": {
                    "thickness_mm": slab_thickness,
                    "unit_weight": concrete_density,
                    "self_weight_kn_m2": slab_self_weight
                },

                "floor_finish_kn_m2": floor_finish,

                "ceiling_plaster_kn_m2": ceiling_load,

                "live_load_kn_m2": live_load,

                "wall": {
                    "thickness_mm": wall_thickness,
                    "height_m": wall_height,
                    "unit_weight": wall_density,
                    "load_kn_m": wall_load
                },

                "beam": {
                    "width_mm": beam_width,
                    "depth_mm": beam_depth,
                    "self_weight_kn_m": beam_self_weight
                },

                "column": {
                    "width_mm": column_width,
                    "depth_mm": column_depth,
                    "height_m": p.get(
                        "floor_height", 3.0
                    ),
                    "weight_kn_per_storey": column_self_weight
                },

                "parapet": {
                    "thickness_mm": parapet_thickness,
                    "height_m": parapet_height,
                    "load_kn_m": parapet_load
                },

                "summary": {
                    "dead_area_load_kn_m2":
                        total_dead_area_load,
                    "live_area_load_kn_m2":
                        live_load,
                    "service_area_load_kn_m2":
                        total_service_area_load
                },

                "combinations": {
                    "1.5(DL+LL)": combo_1,
                    "1.2(DL+LL)": combo_2,
                    "1.5DL": combo_3,
                    "0.9DL": combo_4
                },

                "references": [
                    "IS 875 Part 1",
                    "IS 875 Part 2"
                ]
            }

            st.success(
                "Load calculation saved successfully."
            )

        # ----------------------------------------------------
        # DOWNLOAD
        # ----------------------------------------------------

        if st.session_state.load_data:

            load_json = json.dumps(
                st.session_state.load_data,
                indent=4
            )

            st.download_button(
                "⬇️ Download Load Data JSON",
                data=load_json,
                file_name="load_data_BUILD04.json",
                mime="application/json"
            )

        st.caption(
            "Engineering note: unit weights, occupancy loads, "
            "load combinations and code clauses must be verified "
            "against the applicable project code edition/amendments "
            "before issuing construction documents."
        )

# ============================================================
# RCC DESIGN
# ============================================================

elif menu == "RCC Design":

    st.title("🏗️ RCC Design")

    st.info(
        "RCC Design Engine will use Project Data + Material Database + Load Engine."
    )

    st.write("BUILD 05/06 onward: Beam, Slab, Column and Footing design.")

# ============================================================
# ANALYSIS
# ============================================================

elif menu == "Analysis":

    st.title("📐 Structural Analysis")

    st.info(
        "Analysis Engine will be connected after the Structural Model module."
    )

    st.write("""
    Planned analysis:

    - 3D structural model
    - Gravity analysis
    - Wind analysis
    - Seismic analysis
    - Storey drift
    - Base shear
    - Member forces
    - Reactions
    - P-Δ
    - Structural QC
    """)

# ============================================================
# DRAWINGS
# ============================================================

elif menu == "Drawings":

    st.title("📐 Structural Drawings")

    st.info(
        "Drawing generation module will be connected after structural design."
    )

    st.write("""
    Planned outputs:

    - Grid plan
    - Foundation layout
    - Column layout
    - Beam layout
    - Slab reinforcement
    - Staircase
    - Sections
    - Structural details
    - DXF/DWG
    """)

# ============================================================
# BOQ / BBS
# ============================================================

elif menu == "BOQ / BBS":

    st.title("📦 BOQ / BBS")

    st.info(
        "BOQ and Bar Bending Schedule will be generated after design results."
    )

# ============================================================
# REPORTS
# ============================================================

elif menu == "Reports":

    st.title("📄 Structural Reports")

    st.info(
        "Professional structural report generation will be connected after analysis."
    )

    st.write("""
    Planned report:

    1. Project information
    2. Design basis
    3. Material data
    4. Loads
    5. Load combinations
    6. Structural analysis
    7. RCC design
    8. Foundation design
    9. Safety checks
    10. Drawings
    11. BOQ/BBS
    12. Engineer approval section
    """)
