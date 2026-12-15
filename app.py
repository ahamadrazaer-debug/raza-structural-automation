import streamlit as st
import math
import json

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 05 - STRUCTURAL MODEL ENGINE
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

# ============================================================
# SESSION STATE
# ============================================================

if "project" not in st.session_state:
    st.session_state.project = {}

if "load_data" not in st.session_state:
    st.session_state.load_data = {}

if "structural_model" not in st.session_state:
    st.session_state.structural_model = {}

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
    st.subheader("BUILD 05 — Structural Model Engine")

    st.success(
        "BUILD 01 + BUILD 02 + BUILD 03 + BUILD 04 + BUILD 05 Loaded"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Project", "Ready")

    with c2:
        st.metric("Materials", "Ready")

    with c3:
        st.metric("Loads", "Ready")

    with c4:
        st.metric("Structural Model", "BUILD 05")

    st.divider()

    st.markdown("""
    ### Structural Automation Workflow

    **Architecture**
    ↓  
    **Project Data**
    ↓  
    **Materials**
    ↓  
    **Loads**
    ↓  
    **Structural Model**
    ↓  
    **Analysis**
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
            ],
            index=0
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
            list(CONCRETE.keys()),
            index=1
        )

        steel_grade = st.selectbox(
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

    c1, c2 = st.columns(2)

    with c1:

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

    with c2:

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

        st.warning("No project data found.")

    else:

        p = st.session_state.project

        c1, c2 = st.columns(2)

        with c1:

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

        with c2:

            st.subheader("Structural Data")

            st.write("**Concrete:**", p.get("concrete_grade", "-"))
            st.write("**Steel:**", p.get("steel_grade", "-"))
            st.write("**Soil:**", p.get("soil_type", "-"))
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

        st.download_button(
            "⬇️ Download Project JSON",
            data=json.dumps(
                p,
                indent=4
            ),
            file_name="project_data.json",
            mime="application/json"
        )

# ============================================================
# MATERIAL DATABASE
# ============================================================

elif menu == "Material Database":

    st.title("🧱 Material Database")

    st.subheader("Concrete")

    st.table([
        {
            "Grade": grade,
            "fck (MPa)": value,
            "Reference": "IS 456"
        }
        for grade, value in CONCRETE.items()
    ])

    st.subheader("Reinforcement")

    st.table([
        {
            "Grade": grade,
            "fy (MPa)": value,
            "Reference": "IS 1786"
        }
        for grade, value in STEEL.items()
    ])

    st.divider()

    st.subheader("🔩 Bar Area Calculator")

    d = st.selectbox(
        "Bar Diameter (mm)",
        BAR_DIAMETERS
    )

    n = st.number_input(
        "Number of Bars",
        min_value=1,
        max_value=100,
        value=4
    )

    area = math.pi * d ** 2 / 4
    total = area * n

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "Area / Bar",
            f"{area:.2f} mm²"
        )

    with c2:
        st.metric(
            "Total Ast",
            f"{total:.2f} mm²"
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

        st.success("Load Engine active.")

        st.subheader("Slab Load")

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

        floor_finish = st.number_input(
            "Floor Finish Load (kN/m²)",
            min_value=0.0,
            max_value=10.0,
            value=1.0,
            step=0.1
        )

        ceiling_load = st.number_input(
            "Ceiling / Plaster Load (kN/m²)",
            min_value=0.0,
            max_value=5.0,
            value=0.5,
            step=0.1
        )

        live_load = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            max_value=20.0,
            value=2.0,
            step=0.1
        )

        st.subheader("Wall Load")

        wall_thickness = st.number_input(
            "Wall Thickness (mm)",
            min_value=50.0,
            max_value=1000.0,
            value=230.0,
            step=10.0
        )

        wall_height = st.number_input(
            "Wall Height (m)",
            min_value=0.5,
            max_value=10.0,
            value=float(
                p.get("floor_height", 3.0)
            ),
            step=0.1
        )

        wall_density = st.number_input(
            "Masonry Unit Weight (kN/m³)",
            min_value=5.0,
            max_value=30.0,
            value=20.0,
            step=0.5
        )

        wall_load = (
            wall_thickness / 1000
        ) * wall_height * wall_density

        st.metric(
            "Wall Load",
            f"{wall_load:.3f} kN/m"
        )

        st.subheader("Beam")

        beam_width = st.number_input(
            "Beam Width (mm)",
            min_value=100.0,
            max_value=1500.0,
            value=230.0,
            step=10.0
        )

        beam_depth = st.number_input(
            "Beam Depth (mm)",
            min_value=150.0,
            max_value=2000.0,
            value=450.0,
            step=10.0
        )

        beam_weight = (
            beam_width / 1000
        ) * (
            beam_depth / 1000
        ) * concrete_density

        st.metric(
            "Beam Self Weight",
            f"{beam_weight:.3f} kN/m"
        )

        dead_load = (
            slab_self_weight
            + floor_finish
            + ceiling_load
        )

        service_load = dead_load + live_load

        st.divider()

        c1, c2 = st.columns(2)

        with c1:
            st.metric(
                "Dead Load",
                f"{dead_load:.3f} kN/m²"
            )

        with c2:
            st.metric(
                "Service Load",
                f"{service_load:.3f} kN/m²"
            )

        st.info(
            "Load values must be verified against the applicable "
            "IS 875 provisions before final design."
        )

        if st.button("💾 Save Load Data", type="primary"):

            st.session_state.load_data = {
                "slab_self_weight": slab_self_weight,
                "floor_finish": floor_finish,
                "ceiling_load": ceiling_load,
                "live_load": live_load,
                "dead_load": dead_load,
                "service_load": service_load,
                "wall_load": wall_load,
                "beam_weight": beam_weight
            }

            st.success("Load data saved.")

# ============================================================
# BUILD 05 - STRUCTURAL MODEL
# ============================================================

elif menu == "Structural Model":

    st.title("🏗️ BUILD 05 — STRUCTURAL MODEL ENGINE")

    if not st.session_state.project:

        st.warning(
            "Please create and save a project first."
        )

    else:

        p = st.session_state.project

        st.success(
            "Structural Model Engine is active."
        )

        st.markdown("""
        ### Model Workflow

        **Grid → Nodes → Columns → Beams → Slabs → Supports → Load Path**
        """)

        st.divider()

        # ----------------------------------------------------
        # GRID INPUT
        # ----------------------------------------------------

        st.subheader("1️⃣ Grid Definition")

        c1, c2, c3 = st.columns(3)

        with c1:

            num_x = st.number_input(
                "Number of X Grids",
                min_value=2,
                max_value=30,
                value=4
            )

        with c2:

            num_y = st.number_input(
                "Number of Y Grids",
                min_value=2,
                max_value=30,
                value=4
            )

        with c3:

            grid_spacing_x = st.number_input(
                "Typical X Grid Spacing (m)",
                min_value=1.0,
                max_value=30.0,
                value=4.0,
                step=0.1
            )

        grid_spacing_y = st.number_input(
            "Typical Y Grid Spacing (m)",
            min_value=1.0,
            max_value=30.0,
            value=4.0,
            step=0.1
        )

        x_coords = [
            round(i * grid_spacing_x, 3)
            for i in range(int(num_x))
        ]

        y_coords = [
            round(i * grid_spacing_y, 3)
            for i in range(int(num_y))
        ]

        st.write("**X Grid Coordinates:**", x_coords)
        st.write("**Y Grid Coordinates:**", y_coords)

        # ----------------------------------------------------
        # STOREY INPUT
        # ----------------------------------------------------

        st.subheader("2️⃣ Storey Definition")

        num_storeys = int(
            p.get("storeys", 1)
        )

        floor_height = float(
            p.get("floor_height", 3.0)
        )

        storey_names = ["Ground Floor"]

        for i in range(1, num_storeys + 1):
            storey_names.append(
                f"Floor {i}"
            )

        storey_elevations = [
            round(i * floor_height, 3)
            for i in range(num_storeys + 1)
        ]

        storey_table = []

        for i, name in enumerate(storey_names):

            storey_table.append({
                "Storey": name,
                "Elevation (m)": storey_elevations[i]
            })

        st.table(storey_table)

        # ----------------------------------------------------
        # MEMBER SIZES
        # ----------------------------------------------------

        st.subheader("3️⃣ Preliminary Member Sizes")

        c1, c2, c3 = st.columns(3)

        with c1:

            column_b = st.number_input(
                "Column Width (mm)",
                min_value=150,
                max_value=1500,
                value=300,
                step=10
            )

        with c2:

            column_d = st.number_input(
                "Column Depth (mm)",
                min_value=150,
                max_value=1500,
                value=300,
                step=10
            )

        with c3:

            beam_b = st.number_input(
                "Beam Width (mm)",
                min_value=150,
                max_value=1000,
                value=230,
                step=10
            )

        beam_d = st.number_input(
            "Beam Depth (mm)",
            min_value=200,
            max_value=1500,
            value=450,
            step=10
        )

        slab_t = st.number_input(
            "Slab Thickness (mm)",
            min_value=75,
            max_value=500,
            value=150,
            step=5
        )

        # ----------------------------------------------------
        # NODE GENERATION
        # ----------------------------------------------------

        st.subheader("4️⃣ Generate Structural Nodes")

        nodes = []

        node_id = 1

        for level in range(num_storeys + 1):

            z = storey_elevations[level]

            for ix, x in enumerate(x_coords):

                for iy, y in enumerate(y_coords):

                    nodes.append({
                        "id": node_id,
                        "grid_x": ix + 1,
                        "grid_y": iy + 1,
                        "x": x,
                        "y": y,
                        "z": z,
                        "storey": level
                    })

                    node_id += 1

        st.write(
            f"Generated **{len(nodes)} structural nodes**."
        )

        if nodes:

            st.dataframe(
                nodes[:min(20, len(nodes))],
                use_container_width=True
            )

        # ----------------------------------------------------
        # NODE ID FUNCTION
        # ----------------------------------------------------

        def get_node_id(
            level,
            ix,
            iy,
            nx,
            ny
        ):

            return (
                level * nx * ny
                + ix * ny
                + iy
                + 1
            )

        # ----------------------------------------------------
        # COLUMN GENERATION
        # ----------------------------------------------------

        st.subheader("5️⃣ Generate Columns")

        columns = []

        member_id = 1

        for level in range(num_storeys):

            for ix in range(int(num_x)):

                for iy in range(int(num_y)):

                    start_node = get_node_id(
                        level,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    end_node = get_node_id(
                        level + 1,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    columns.append({
                        "id": f"C{member_id}",
                        "type": "COLUMN",
                        "i_node": start_node,
                        "j_node": end_node,
                        "section": (
                            f"{column_b}x{column_d} mm"
                        ),
                        "storey": level + 1
                    })

                    member_id += 1

        st.write(
            f"Generated **{len(columns)} columns**."
        )

        # ----------------------------------------------------
        # BEAM GENERATION
        # ----------------------------------------------------

        st.subheader("6️⃣ Generate Beams")

        beams = []

        beam_id = 1

        for level in range(1, num_storeys + 1):

            # X direction beams
            for ix in range(int(num_x) - 1):

                for iy in range(int(num_y)):

                    start_node = get_node_id(
                        level,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    end_node = get_node_id(
                        level,
                        ix + 1,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    beams.append({
                        "id": f"BX{beam_id}",
                        "type": "BEAM",
                        "direction": "X",
                        "i_node": start_node,
                        "j_node": end_node,
                        "section": (
                            f"{beam_b}x{beam_d} mm"
                        ),
                        "storey": level
                    })

                    beam_id += 1

            # Y direction beams
            for ix in range(int(num_x)):

                for iy in range(int(num_y) - 1):

                    start_node = get_node_id(
                        level,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    end_node = get_node_id(
                        level,
                        ix,
                        iy + 1,
                        int(num_x),
                        int(num_y)
                    )

                    beams.append({
                        "id": f"BY{beam_id}",
                        "type": "BEAM",
                        "direction": "Y",
                        "i_node": start_node,
                        "j_node": end_node,
                        "section": (
                            f"{beam_b}x{beam_d} mm"
                        ),
                        "storey": level
                    })

                    beam_id += 1

        st.write(
            f"Generated **{len(beams)} beams**."
        )

        # ----------------------------------------------------
        # SLAB PANEL GENERATION
        # ----------------------------------------------------

        st.subheader("7️⃣ Generate Slab Panels")

        slabs = []

        slab_id = 1

        for level in range(1, num_storeys + 1):

            for ix in range(int(num_x) - 1):

                for iy in range(int(num_y) - 1):

                    n1 = get_node_id(
                        level,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    n2 = get_node_id(
                        level,
                        ix + 1,
                        iy,
                        int(num_x),
                        int(num_y)
                    )

                    n3 = get_node_id(
                        level,
                        ix + 1,
                        iy + 1,
                        int(num_x),
                        int(num_y)
                    )

                    n4 = get_node_id(
                        level,
                        ix,
                        iy + 1,
                        int(num_x),
                        int(num_y)
                    )

                    lx = grid_spacing_x
                    ly = grid_spacing_y

                    slabs.append({
                        "id": f"S{slab_id}",
                        "type": "SLAB",
                        "storey": level,
                        "nodes": [
                            n1,
                            n2,
                            n3,
                            n4
                        ],
                        "lx_m": lx,
                        "ly_m": ly,
                        "thickness_mm": slab_t
                    })

                    slab_id += 1

        st.write(
            f"Generated **{len(slabs)} slab panels**."
        )

        # ----------------------------------------------------
        # SUPPORTS
        # ----------------------------------------------------

        st.subheader("8️⃣ Foundation Supports")

        supports = []

        for ix in range(int(num_x)):

            for iy in range(int(num_y)):

                supports.append({
                    "node": get_node_id(
                        0,
                        ix,
                        iy,
                        int(num_x),
                        int(num_y)
                    ),
                    "type": "FIXED",
                    "ux": 1,
                    "uy": 1,
                    "uz": 1,
                    "rx": 1,
                    "ry": 1,
                    "rz": 1
                })

        st.write(
            f"Generated **{len(supports)} foundation supports**."
        )

        # ----------------------------------------------------
        # MODEL QC
        # ----------------------------------------------------

        st.divider()

        st.subheader("9️⃣ Structural Model QC")

        node_ids = {
            node["id"]
            for node in nodes
        }

        qc_errors = []
        qc_warnings = []

        # Column connectivity
        for member in columns:

            if member["i_node"] not in node_ids:
                qc_errors.append(
                    f'{member["id"]}: i-node missing'
                )

            if member["j_node"] not in node_ids:
                qc_errors.append(
                    f'{member["id"]}: j-node missing'
                )

            if member["i_node"] == member["j_node"]:
                qc_errors.append(
                    f'{member["id"]}: zero-length column'
                )

        # Beam connectivity
        for member in beams:

            if member["i_node"] not in node_ids:
                qc_errors.append(
                    f'{member["id"]}: i-node missing'
                )

            if member["j_node"] not in node_ids:
                qc_errors.append(
                    f'{member["id"]}: j-node missing'
                )

            if member["i_node"] == member["j_node"]:
                qc_errors.append(
                    f'{member["id"]}: zero-length beam'
                )

        # Duplicate members
        connection_map = {}

        for member in columns + beams:

            key = tuple(
                sorted(
                    [
                        member["i_node"],
                        member["j_node"]
                    ]
                )
            )

            if key in connection_map:

                qc_errors.append(
                    f'Duplicate connection: {member["id"]}'
                )

            else:

                connection_map[key] = member["id"]

        # Storey warning
        if num_storeys > 10:

            qc_warnings.append(
                "Tall building: advanced seismic/wind modelling required."
            )

        if grid_spacing_x > 8 or grid_spacing_y > 8:

            qc_warnings.append(
                "Large grid spacing: verify beam/slab spans."
            )

        if not qc_errors:

            st.success(
                "MODEL QC PASSED — No basic connectivity errors found."
            )

        else:

            st.error(
                f"{len(qc_errors)} model error(s) found."
            )

            for error in qc_errors:

                st.write("❌", error)

        if qc_warnings:

            st.warning(
                f"{len(qc_warnings)} model warning(s)."
            )

            for warning in qc_warnings:

                st.write("⚠️", warning)

        # ----------------------------------------------------
        # MODEL SUMMARY
        # ----------------------------------------------------

        st.subheader("🔟 Model Summary")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric(
                "Nodes",
                len(nodes)
            )

        with c2:
            st.metric(
                "Columns",
                len(columns)
            )

        with c3:
            st.metric(
                "Beams",
                len(beams)
            )

        with c4:
            st.metric(
                "Slabs",
                len(slabs)
            )

        # ----------------------------------------------------
        # LOAD PATH
        # ----------------------------------------------------

        st.subheader("🔗 Structural Load Path")

        st.markdown("""
        **SLAB PANEL**
        
        ↓

        **BEAM**

        ↓

        **COLUMN**

        ↓

        **FOUNDATION SUPPORT**

        ↓

        **SOIL**
        """)

        # ----------------------------------------------------
        # SAVE MODEL
        # ----------------------------------------------------

        structural_model = {

            "model_info": {
                "project_name":
                    p.get("project_name", ""),
                "storeys":
                    num_storeys,
                "floor_height_m":
                    floor_height,
                "grid_x":
                    x_coords,
                "grid_y":
                    y_coords
            },

            "sections": {
                "column":
                    f"{column_b}x{column_d} mm",
                "beam":
                    f"{beam_b}x{beam_d} mm",
                "slab":
                    f"{slab_t} mm"
            },

            "nodes": nodes,

            "columns": columns,

            "beams": beams,

            "slabs": slabs,

            "supports": supports,

            "qc": {
                "errors": qc_errors,
                "warnings": qc_warnings
            },

            "load_path": [
                "SLAB",
                "BEAM",
                "COLUMN",
                "FOUNDATION",
                "SOIL"
            ],

            "code_framework": [
                "IS 456",
                "IS 875",
                "IS 1893",
                "IS 13920"
            ]
        }

        st.divider()

        if st.button(
            "💾 SAVE STRUCTURAL MODEL",
            type="primary"
        ):

            st.session_state.structural_model = (
                structural_model
            )

            st.success(
                "BUILD 05 structural model saved successfully."
            )

        if st.session_state.structural_model:

            model_json = json.dumps(
                st.session_state.structural_model,
                indent=4
            )

            st.download_button(
                "⬇️ Download Structural Model JSON",
                data=model_json,
                file_name="structural_model_BUILD05.json",
                mime="application/json"
            )

# ============================================================
# RCC DESIGN
# ============================================================

elif menu == "RCC Design":

    st.title("🏗️ RCC Design")

    st.info(
        "RCC Design Engine will use the Structural Model + Load Engine."
    )

    st.write("""
    Planned:

    • Slab Design
    • Beam Design
    • Column Design
    • Shear
    • Torsion
    • Development Length
    • Ductile Detailing
    • Footing Design
    """)

# ============================================================
# ANALYSIS
# ============================================================

elif menu == "Analysis":

    st.title("📐 Structural Analysis")

    st.info(
        "BUILD 06 will connect the structural model to the analysis engine."
    )

    st.write("""
    Planned:

    • Global stiffness model
    • Gravity analysis
    • Wind
    • Seismic
    • Modal analysis
    • Base shear
    • Storey drift
    • P-Δ
    • Member forces
    • Reactions
    • Structural QC
    """)

# ============================================================
# DRAWINGS
# ============================================================

elif menu == "Drawings":

    st.title("📐 Structural Drawings")

    st.info(
        "Drawing engine will use the approved structural model."
    )

# ============================================================
# BOQ / BBS
# ============================================================

elif menu == "BOQ / BBS":

    st.title("📦 BOQ / BBS")

    st.info(
        "BOQ/BBS will be generated after structural design."
    )

# ============================================================
# REPORTS
# ============================================================

elif menu == "Reports":

    st.title("📄 Structural Reports")

    st.info(
        "Professional structural report generation will follow the analysis/design modules."
    )
