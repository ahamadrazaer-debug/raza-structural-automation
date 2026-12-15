import streamlit as st
import math
import json
import numpy as np

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 06 - STRUCTURAL ANALYSIS ENGINE
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# ============================================================
# DATABASE
# ============================================================

CONCRETE = {
    "M20": 20, "M25": 25, "M30": 30,
    "M35": 35, "M40": 40, "M45": 45, "M50": 50
}

STEEL = {
    "Fe415": 415, "Fe415D": 415,
    "Fe500": 500, "Fe500D": 500,
    "Fe550": 550, "Fe550D": 550,
    "Fe600": 600
}

BAR_DIAMETERS = [8, 10, 12, 16, 20, 25, 28, 32, 36, 40]

# ============================================================
# SESSION STATE
# ============================================================

if "project" not in st.session_state:
    st.session_state.project = {}

if "load_data" not in st.session_state:
    st.session_state.load_data = {}

if "structural_model" not in st.session_state:
    st.session_state.structural_model = {}

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}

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
        "Structural Model",
        "Analysis Engine",
        "RCC Design",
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
    st.subheader("BUILD 06 — Structural Analysis Engine")

    st.success(
        "BUILD 01 → BUILD 06 loaded successfully"
    )

    a, b, c, d = st.columns(4)

    with a:
        st.metric("Project", "Ready")

    with b:
        st.metric("Loads", "Ready")

    with c:
        st.metric("Model", "Ready")

    with d:
        st.metric("Analysis", "BUILD 06")

    st.divider()

    st.markdown("""
    ### Current Engineering Workflow

    **Architecture**
    ↓
    **Project Data**
    ↓
    **Material Database**
    ↓
    **Load Engine**
    ↓
    **Structural Model**
    ↓
    **Analysis Engine**
    ↓
    **RCC Design**
    ↓
    **Foundation**
    ↓
    **Drawings**
    ↓
    **BOQ / BBS**
    ↓
    **Final Report**
    """)

# ============================================================
# NEW PROJECT
# ============================================================

elif menu == "New Project":

    st.title("📋 New Project")

    c1, c2 = st.columns(2)

    with c1:

        project_name = st.text_input(
            "Project Name",
            st.session_state.project.get(
                "project_name", ""
            )
        )

        client = st.text_input(
            "Client",
            st.session_state.project.get(
                "client", ""
            )
        )

        location = st.text_input(
            "Location",
            st.session_state.project.get(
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
            1, 100,
            int(st.session_state.project.get("storeys", 2))
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0, 10.0,
            float(st.session_state.project.get("floor_height", 3.0)),
            step=0.1
        )

    with c2:

        concrete_grade = st.selectbox(
            "Concrete Grade",
            list(CONCRETE),
            index=1
        )

        steel_grade = st.selectbox(
            "Reinforcement Grade",
            list(STEEL),
            index=2
        )

        exposure = st.selectbox(
            "Exposure Condition",
            ["Mild", "Moderate", "Severe",
             "Very Severe", "Extreme"]
        )

        soil_type = st.selectbox(
            "Soil Type",
            ["Sand", "Clay", "Silty Soil",
             "Rock", "Mixed Soil", "Other"]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            10.0, 2000.0,
            float(st.session_state.project.get("sbc", 150.0)),
            step=5.0
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            0.0, 100.0,
            float(st.session_state.project.get("water_table", 5.0)),
            step=0.5
        )

    c3, c4 = st.columns(2)

    with c3:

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
            ["II", "III", "IV", "V"]
        )

    with c4:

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
            "storeys": int(storeys),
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

        st.warning("Create a project first.")

    else:

        p = st.session_state.project

        c1, c2 = st.columns(2)

        with c1:

            st.subheader("Project")

            for key in [
                "project_name",
                "client",
                "location",
                "building_use",
                "storeys",
                "building_height"
            ]:
                st.write(
                    f"**{key.replace('_', ' ').title()}:**",
                    p.get(key, "-")
                )

        with c2:

            st.subheader("Structural Data")

            for key in [
                "concrete_grade",
                "steel_grade",
                "soil_type",
                "sbc",
                "foundation_type",
                "seismic_zone",
                "structural_system"
            ]:
                st.write(
                    f"**{key.replace('_', ' ').title()}:**",
                    p.get(key, "-")
                )

        st.download_button(
            "⬇️ Download Project JSON",
            json.dumps(p, indent=4),
            "project_data.json",
            "application/json"
        )

# ============================================================
# MATERIAL DATABASE
# ============================================================

elif menu == "Material Database":

    st.title("🧱 Material Database")

    st.subheader("Concrete Grades")

    st.table([
        {
            "Grade": k,
            "fck (MPa)": v,
            "Code": "IS 456"
        }
        for k, v in CONCRETE.items()
    ])

    st.subheader("Steel Grades")

    st.table([
        {
            "Grade": k,
            "fy (MPa)": v,
            "Code": "IS 1786"
        }
        for k, v in STEEL.items()
    ])

    st.subheader("🔩 Bar Area Calculator")

    d = st.selectbox(
        "Bar Diameter (mm)",
        BAR_DIAMETERS
    )

    n = st.number_input(
        "Number of Bars",
        1, 100, 4
    )

    area = math.pi * d * d / 4

    st.metric(
        "Area / Bar",
        f"{area:.2f} mm²"
    )

    st.metric(
        "Total Ast",
        f"{area*n:.2f} mm²"
    )

# ============================================================
# LOAD ENGINE
# ============================================================

elif menu == "Load Engine":

    st.title("⚙️ BUILD 04 — Load Engine")

    if not st.session_state.project:

        st.warning("Create a project first.")

    else:

        p = st.session_state.project

        slab_t = st.number_input(
            "Slab Thickness (mm)",
            75.0, 1000.0, 150.0, step=5.0
        )

        concrete_wt = st.number_input(
            "Concrete Unit Weight (kN/m³)",
            15.0, 30.0, 25.0, step=0.5
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0, 10.0, 1.0, step=0.1
        )

        ceiling = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            0.0, 5.0, 0.5, step=0.1
        )

        live = st.number_input(
            "Live Load (kN/m²)",
            0.0, 20.0, 2.0, step=0.1
        )

        slab_self = slab_t / 1000 * concrete_wt

        dead = slab_self + floor_finish + ceiling

        service = dead + live

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Slab Self Weight",
                f"{slab_self:.3f} kN/m²"
            )

        with c2:
            st.metric(
                "Dead Load",
                f"{dead:.3f} kN/m²"
            )

        with c3:
            st.metric(
                "Service Load",
                f"{service:.3f} kN/m²"
            )

        if st.button("💾 Save Load Data", type="primary"):

            st.session_state.load_data = {
                "slab_self_weight": slab_self,
                "floor_finish": floor_finish,
                "ceiling": ceiling,
                "dead_load": dead,
                "live_load": live,
                "service_load": service
            }

            st.success("Load data saved.")

# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif menu == "Structural Model":

    st.title("🏗️ BUILD 05 — Structural Model")

    if not st.session_state.project:

        st.warning("Create a project first.")

    else:

        p = st.session_state.project

        nx = st.number_input(
            "Number of X Grids",
            2, 20, 4
        )

        ny = st.number_input(
            "Number of Y Grids",
            2, 20, 4
        )

        sx = st.number_input(
            "X Grid Spacing (m)",
            1.0, 20.0, 4.0
        )

        sy = st.number_input(
            "Y Grid Spacing (m)",
            1.0, 20.0, 4.0
        )

        storeys = int(
            p.get("storeys", 2)
        )

        h = float(
            p.get("floor_height", 3.0)
        )

        nodes = []

        node_id = 1

        for level in range(storeys + 1):

            for ix in range(int(nx)):

                for iy in range(int(ny)):

                    nodes.append({
                        "id": node_id,
                        "x": ix * sx,
                        "y": iy * sy,
                        "z": level * h,
                        "level": level
                    })

                    node_id += 1

        def nid(level, ix, iy):

            return (
                level * int(nx) * int(ny)
                + ix * int(ny)
                + iy
                + 1
            )

        columns = []

        for level in range(storeys):

            for ix in range(int(nx)):

                for iy in range(int(ny)):

                    columns.append({
                        "id": f"C{len(columns)+1}",
                        "i": nid(level, ix, iy),
                        "j": nid(level+1, ix, iy),
                        "type": "COLUMN"
                    })

        beams = []

        for level in range(1, storeys + 1):

            for ix in range(int(nx)-1):

                for iy in range(int(ny)):

                    beams.append({
                        "id": f"BX{len(beams)+1}",
                        "i": nid(level, ix, iy),
                        "j": nid(level, ix+1, iy),
                        "type": "BEAM",
                        "direction": "X",
                        "span": sx
                    })

            for ix in range(int(nx)):

                for iy in range(int(ny)-1):

                    beams.append({
                        "id": f"BY{len(beams)+1}",
                        "i": nid(level, ix, iy),
                        "j": nid(level, ix, iy+1),
                        "type": "BEAM",
                        "direction": "Y",
                        "span": sy
                    })

        slabs = []

        for level in range(1, storeys+1):

            for ix in range(int(nx)-1):

                for iy in range(int(ny)-1):

                    slabs.append({
                        "id": f"S{len(slabs)+1}",
                        "level": level,
                        "lx": sx,
                        "ly": sy
                    })

        st.write("Nodes:", len(nodes))
        st.write("Columns:", len(columns))
        st.write("Beams:", len(beams))
        st.write("Slabs:", len(slabs))

        st.session_state.structural_model = {
            "nodes": nodes,
            "columns": columns,
            "beams": beams,
            "slabs": slabs,
            "nx": int(nx),
            "ny": int(ny),
            "sx": sx,
            "sy": sy,
            "storeys": storeys,
            "height": h
        }

        st.success("Structural model ready.")

# ============================================================
# BUILD 06 ANALYSIS ENGINE
# ============================================================

elif menu == "Analysis Engine":

    st.title("📐 BUILD 06 — STRUCTURAL ANALYSIS ENGINE")

    if not st.session_state.structural_model:

        st.warning(
            "First generate the Structural Model in BUILD 05."
        )

    elif not st.session_state.load_data:

        st.warning(
            "First save Load Data in BUILD 04."
        )

    else:

        model = st.session_state.structural_model
        load = st.session_state.load_data
        project = st.session_state.project

        st.success(
            "BUILD 05 Structural Model connected to BUILD 04 Load Engine."
        )

        # ----------------------------------------------------
        # ANALYSIS INPUTS
        # ----------------------------------------------------

        st.subheader("1️⃣ Analysis Settings")

        c1, c2, c3 = st.columns(3)

        with c1:

            beam_live_factor = st.number_input(
                "Live Load Factor",
                0.0, 5.0, 1.0, step=0.1
            )

        with c2:

            concrete_density = st.number_input(
                "Concrete Density (kN/m³)",
                15.0, 30.0, 25.0, step=0.5
            )

        with c3:

            elastic_modulus = st.number_input(
                "E of Concrete (MPa)",
                10000.0,
                50000.0,
                25000.0,
                step=1000.0
            )

        # ----------------------------------------------------
        # LOAD CASES
        # ----------------------------------------------------

        st.subheader("2️⃣ Load Cases")

        dl = float(
            load.get("dead_load", 0.0)
        )

        ll = float(
            load.get("live_load", 0.0)
        )

        st.write(
            f"**DL = {dl:.3f} kN/m²**"
        )

        st.write(
            f"**LL = {ll:.3f} kN/m²**"
        )

        combo_1 = 1.5 * (dl + ll)

        combo_2 = 1.2 * (dl + ll)

        combo_3 = 1.5 * dl

        st.subheader("3️⃣ Load Combinations")

        st.table([
            {
                "Combination": "1.5(DL + LL)",
                "Load (kN/m²)": round(combo_1, 3)
            },
            {
                "Combination": "1.2(DL + LL)",
                "Load (kN/m²)": round(combo_2, 3)
            },
            {
                "Combination": "1.5DL",
                "Load (kN/m²)": round(combo_3, 3)
            }
        ])

        # ----------------------------------------------------
        # SLAB TO BEAM LOAD DISTRIBUTION
        # ----------------------------------------------------

        st.subheader(
            "4️⃣ Slab → Beam Tributary Load Distribution"
        )

        sx = float(model["sx"])
        sy = float(model["sy"])

        slab_load = combo_1

        beam_results = []

        for beam in model["beams"]:

            span = float(
                beam["span"]
            )

            if beam["direction"] == "X":

                tributary_width = sy / 2

            else:

                tributary_width = sx / 2

            line_load = (
                slab_load *
                tributary_width
            )

            reaction = (
                line_load *
                span /
                2
            )

            moment = (
                line_load *
                span ** 2 /
                8
            )

            shear = (
                line_load *
                span /
                2
            )

            beam_results.append({
                "Member": beam["id"],
                "Direction": beam["direction"],
                "Span (m)": round(span, 3),
                "Tributary Width (m)":
                    round(tributary_width, 3),
                "Line Load (kN/m)":
                    round(line_load, 3),
                "End Reaction (kN)":
                    round(reaction, 3),
                "Vmax (kN)":
                    round(shear, 3),
                "Mmax (kNm)":
                    round(moment, 3)
            })

        st.dataframe(
            beam_results,
            use_container_width=True
        )

        # ----------------------------------------------------
        # COLUMN LOAD
        # ----------------------------------------------------

        st.subheader(
            "5️⃣ Column Axial Load Estimation"
        )

        column_results = []

        nx = int(model["nx"])
        ny = int(model["ny"])

        for column in model["columns"]:

            i_node = column["i"]
            j_node = column["j"]

            # Find coordinates
            ni = next(
                x for x in model["nodes"]
                if x["id"] == i_node
            )

            nj = next(
                x for x in model["nodes"]
                if x["id"] == j_node
            )

            level = int(
                nj["level"]
            )

            x_index = round(
                ni["x"] / sx
            )

            y_index = round(
                ni["y"] / sy
            )

            # Tributary area
            tx = sx / 2
            ty = sy / 2

            if x_index == 0 or x_index == nx-1:
                tx = sx / 2

            else:
                tx = sx

            if y_index == 0 or y_index == ny-1:
                ty = sy / 2

            else:
                ty = sy

            tributary_area = tx * ty

            floor_load = (
                combo_1 *
                tributary_area
            )

            # Approximate cumulative gravity load
            cumulative = (
                floor_load *
                (model["storeys"] - level + 1)
            )

            column_results.append({
                "Column": column["id"],
                "Storey": level,
                "Tributary Area (m²)":
                    round(tributary_area, 3),
                "Estimated Axial Load (kN)":
                    round(cumulative, 3)
            })

        st.dataframe(
            column_results,
            use_container_width=True
        )

        # ----------------------------------------------------
        # FOUNDATION REACTIONS
        # ----------------------------------------------------

        st.subheader(
            "6️⃣ Foundation Reaction Summary"
        )

        foundation_results = []

        for result in column_results:

            foundation_results.append({
                "Column": result["Column"],
                "Axial Reaction (kN)":
                    result["Estimated Axial Load (kN)"],
                "SBC (kN/m²)":
                    project.get("sbc", 150.0),
                "Preliminary Required Area (m²)":
                    round(
                        result["Estimated Axial Load (kN)"] /
                        float(project.get("sbc", 150.0)),
                        3
                    )
            })

        st.dataframe(
            foundation_results,
            use_container_width=True
        )

        # ----------------------------------------------------
        # STOREY LOAD
        # ----------------------------------------------------

        st.subheader(
            "7️⃣ Storey Gravity Load"
        )

        storey_loads = []

        for level in range(
            1,
            int(model["storeys"]) + 1
        ):

            area = (
                (nx - 1) *
                sx *
                (ny - 1) *
                sy
            )

            total = combo_1 * area

            storey_loads.append({
                "Storey": level,
                "Floor Area (m²)":
                    round(area, 3),
                "Factored Gravity Load (kN)":
                    round(total, 3)
            })

        st.table(storey_loads)

        # ----------------------------------------------------
        # BASIC DRIFT FRAMEWORK
        # ----------------------------------------------------

        st.subheader(
            "8️⃣ Storey Drift / Stability Framework"
        )

        lateral_load = st.number_input(
            "Preliminary Lateral Load (kN)",
            min_value=0.0,
            max_value=100000.0,
            value=0.0,
            step=10.0
        )

        if lateral_load > 0:

            total_height = (
                model["storeys"] *
                model["height"]
            )

            approximate_drift = (
                lateral_load *
                total_height ** 3
            ) / (
                12 *
                elastic_modulus *
                1e3
            )

            drift_ratio = (
                approximate_drift /
                total_height
            )

            st.metric(
                "Approximate Displacement",
                f"{approximate_drift:.6f} m"
            )

            st.metric(
                "Approximate Drift Ratio",
                f"{drift_ratio:.6f}"
            )

        else:

            st.info(
                "Wind/seismic lateral analysis is not yet activated. "
                "It will be connected to the code-based lateral load engine."
            )

        # ----------------------------------------------------
        # ANALYSIS QC
        # ----------------------------------------------------

        st.subheader(
            "9️⃣ Analysis QC"
        )

        qc = []

        if len(model["nodes"]) == 0:
            qc.append(
                "No structural nodes."
            )

        if len(model["beams"]) == 0:
            qc.append(
                "No beams."
            )

        if len(model["columns"]) == 0:
            qc.append(
                "No columns."
            )

        if dl <= 0:
            qc.append(
                "Dead load is zero."
            )

        if ll < 0:
            qc.append(
                "Live load cannot be negative."
            )

        if float(project.get("sbc", 0)) <= 0:
            qc.append(
                "SBC is invalid."
            )

        if not qc:

            st.success(
                "Basic analysis QC PASSED."
            )

        else:

            st.error(
                f"{len(qc)} QC issue(s) found."
            )

            for item in qc:
                st.write("❌", item)

        # ----------------------------------------------------
        # GOVERNING BEAM
        # ----------------------------------------------------

        st.subheader(
            "🔟 Governing Beam Result"
        )

        if beam_results:

            governing_moment = max(
                beam_results,
                key=lambda x: x["Mmax (kNm)"]
            )

            governing_shear = max(
                beam_results,
                key=lambda x: x["Vmax (kN)"]
            )

            c1, c2 = st.columns(2)

            with c1:

                st.metric(
                    "Maximum Beam Moment",
                    f'{governing_moment["Mmax (kNm)"]:.3f} kNm'
                )

                st.write(
                    "Member:",
                    governing_moment["Member"]
                )

            with c2:

                st.metric(
                    "Maximum Beam Shear",
                    f'{governing_shear["Vmax (kN)"]:.3f} kN'
                )

                st.write(
                    "Member:",
                    governing_shear["Member"]
                )

        # ----------------------------------------------------
        # SAVE ANALYSIS
        # ----------------------------------------------------

        analysis_results = {

            "analysis_type":
                "Preliminary Gravity Analysis",

            "load_cases": {
                "DL": dl,
                "LL": ll
            },

            "load_combinations": {
                "1.5(DL+LL)": combo_1,
                "1.2(DL+LL)": combo_2,
                "1.5DL": combo_3
            },

            "beam_results":
                beam_results,

            "column_results":
                column_results,

            "foundation_results":
                foundation_results,

            "storey_loads":
                storey_loads,

            "qc":
                qc,

            "code_framework": [
                "IS 456",
                "IS 875 Part 1",
                "IS 875 Part 2",
                "IS 1893",
                "IS 13920"
            ],

            "status":
                "PRELIMINARY - ENGINEER VERIFICATION REQUIRED"
        }

        st.divider()

        if st.button(
            "💾 SAVE ANALYSIS RESULTS",
            type="primary"
        ):

            st.session_state.analysis_results = (
                analysis_results
            )

            st.success(
                "BUILD 06 analysis results saved."
            )

        if st.session_state.analysis_results:

            st.download_button(
                "⬇️ Download Analysis JSON",
                json.dumps(
                    st.session_state.analysis_results,
                    indent=4
                ),
                "analysis_results_BUILD06.json",
                "application/json"
            )

        st.warning("""
        IMPORTANT ENGINEERING LIMITATION:

        This BUILD 06 module is a preliminary gravity-analysis
        framework. It does NOT yet perform a full 3D finite-element/
        matrix-stiffness seismic or wind analysis.

        Do not use these preliminary results alone to certify a
        structure as safe for construction.

        Full global stiffness analysis, modal analysis, wind,
        seismic, P-Delta, irregularity checks and code-based
        design checks will be developed in subsequent builds.
        """)

# ============================================================
# RCC DESIGN
# ============================================================

elif menu == "RCC Design":

    st.title("🏗️ RCC Design")

    st.info(
        "BUILD 07 — RCC Beam Design will connect to BUILD 06."
    )

    st.write("""
    Planned:

    • Flexure
    • Shear
    • Torsion
    • Development length
    • Reinforcement selection
    • Ductile detailing
    """)

# ============================================================
# DRAWINGS
# ============================================================

elif menu == "Drawings":

    st.title("📐 Structural Drawings")

    st.info(
        "Drawing generation will use approved design results."
    )

# ============================================================
# BOQ / BBS
# ============================================================

elif menu == "BOQ / BBS":

    st.title("📦 BOQ / BBS")

    st.info(
        "BOQ/BBS will be connected after RCC design."
    )

# ============================================================
# REPORTS
# ============================================================

elif menu == "Reports":

    st.title("📄 Structural Reports")

    st.info(
        "Professional structural report generation will be connected after analysis/design."
        )
