import streamlit as st
import math
import json

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 08 - RCC SLAB DESIGN ENGINE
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

BAR_DIAMETERS = [8, 10, 12, 16, 20, 25, 28, 32]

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

if "beam_design_results" not in st.session_state:
    st.session_state.beam_design_results = {}

if "slab_design_results" not in st.session_state:
    st.session_state.slab_design_results = {}


# ============================================================
# FUNCTIONS
# ============================================================

def bar_area(d):
    return math.pi * d * d / 4.0


def select_bars(ast_required, max_bars=20):

    for dia in BAR_DIAMETERS:

        n = max(
            2,
            math.ceil(
                ast_required /
                bar_area(dia)
            )
        )

        if n <= max_bars:

            return {
                "diameter_mm": dia,
                "number": n,
                "Ast_mm2": n * bar_area(dia)
            }

    dia = 32

    n = math.ceil(
        ast_required /
        bar_area(dia)
    )

    return {
        "diameter_mm": dia,
        "number": n,
        "Ast_mm2": n * bar_area(dia)
    }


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
        "RCC Beam Design",
        "RCC Slab Design",
        "RCC Column Design",
        "Foundation Design",
        "Drawings",
        "BOQ / BBS",
        "Reports"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if menu == "Dashboard":

    st.title(
        "🏗️ RAZA STRUCTURAL AUTOMATION"
    )

    st.subheader(
        "BUILD 08 — RCC Slab Design Engine"
    )

    st.success(
        "BUILD 01 → BUILD 08 loaded successfully."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Project", "Ready")

    with c2:
        st.metric("Analysis", "Ready")

    with c3:
        st.metric("Beam Design", "Done")

    with c4:
        st.metric("Slab Design", "BUILD 08")

    st.divider()

    st.markdown("""
    ### Structural Automation

    Architecture
    ↓
    Project
    ↓
    Loads
    ↓
    Structural Model
    ↓
    Analysis
    ↓
    Beam Design
    ↓
    **Slab Design**
    ↓
    Column Design
    ↓
    Foundation
    ↓
    Drawings
    ↓
    BOQ / BBS
    ↓
    Final Report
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
            1,
            100,
            int(
                st.session_state.project.get(
                    "storeys", 2
                )
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0,
            10.0,
            float(
                st.session_state.project.get(
                    "floor_height", 3.0
                )
            ),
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
            10.0,
            2000.0,
            float(
                st.session_state.project.get(
                    "sbc", 150
                )
            ),
            step=5.0
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            0.0,
            100.0,
            float(
                st.session_state.project.get(
                    "water_table", 5
                )
            ),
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

    if st.button(
        "💾 Save Project",
        type="primary"
    ):

        st.session_state.project = {
            "project_name": project_name,
            "client": client,
            "location": location,
            "building_use": building_use,
            "storeys": int(storeys),
            "floor_height": floor_height,
            "building_height":
                storeys * floor_height,
            "concrete_grade":
                concrete_grade,
            "steel_grade":
                steel_grade,
            "exposure":
                exposure,
            "soil_type":
                soil_type,
            "sbc":
                sbc,
            "water_table":
                water_table,
            "foundation_type":
                foundation_type,
            "seismic_zone":
                seismic_zone,
            "structural_system":
                structural_system
        }

        st.success(
            "Project saved successfully."
        )


# ============================================================
# PROJECT SUMMARY
# ============================================================

elif menu == "Project Summary":

    st.title("📊 Project Summary")

    if not st.session_state.project:

        st.warning(
            "Create a project first."
        )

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
                    f"**{key.replace('_',' ').title()}:**",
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
                    f"**{key.replace('_',' ').title()}:**",
                    p.get(key, "-")
                )

        st.download_button(
            "⬇️ Download Project JSON",
            json.dumps(
                p,
                indent=4
            ),
            "project_data.json",
            "application/json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif menu == "Material Database":

    st.title("🧱 Material Database")

    st.subheader("Concrete")

    st.table([
        {
            "Grade": k,
            "fck (MPa)": v,
            "Code": "IS 456"
        }
        for k, v in CONCRETE.items()
    ])

    st.subheader("Steel")

    st.table([
        {
            "Grade": k,
            "fy (MPa)": v,
            "Code": "IS 1786"
        }
        for k, v in STEEL.items()
    ])

    st.subheader("Bar Area")

    diameter = st.selectbox(
        "Bar Diameter (mm)",
        BAR_DIAMETERS
    )

    number = st.number_input(
        "Number of Bars",
        1,
        100,
        4
    )

    area = bar_area(
        diameter
    )

    st.metric(
        "Area / Bar",
        f"{area:.2f} mm²"
    )

    st.metric(
        "Total Ast",
        f"{area * number:.2f} mm²"
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif menu == "Load Engine":

    st.title(
        "⚙️ BUILD 04 — Load Engine"
    )

    slab_t = st.number_input(
        "Slab Thickness (mm)",
        75.0,
        1000.0,
        150.0
    )

    concrete_wt = st.number_input(
        "Concrete Unit Weight (kN/m³)",
        15.0,
        30.0,
        25.0
    )

    floor_finish = st.number_input(
        "Floor Finish (kN/m²)",
        0.0,
        10.0,
        1.0
    )

    ceiling = st.number_input(
        "Ceiling / Plaster (kN/m²)",
        0.0,
        5.0,
        0.5
    )

    live = st.number_input(
        "Live Load (kN/m²)",
        0.0,
        20.0,
        2.0
    )

    slab_self = (
        slab_t / 1000
    ) * concrete_wt

    dead = (
        slab_self +
        floor_finish +
        ceiling
    )

    service = (
        dead +
        live
    )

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

    if st.button(
        "💾 Save Load Data",
        type="primary"
    ):

        st.session_state.load_data = {

            "slab_self_weight":
                slab_self,

            "floor_finish":
                floor_finish,

            "ceiling":
                ceiling,

            "dead_load":
                dead,

            "live_load":
                live,

            "service_load":
                service
        }

        st.success(
            "Load data saved."
        )


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif menu == "Structural Model":

    st.title(
        "🏗️ BUILD 05 — Structural Model"
    )

    nx = st.number_input(
        "Number of X Grids",
        2,
        20,
        4
    )

    ny = st.number_input(
        "Number of Y Grids",
        2,
        20,
        4
    )

    sx = st.number_input(
        "X Grid Spacing (m)",
        1.0,
        20.0,
        4.0
    )

    sy = st.number_input(
        "Y Grid Spacing (m)",
        1.0,
        20.0,
        4.0
    )

    storeys = int(
        st.session_state.project.get(
            "storeys", 2
        )
    )

    h = float(
        st.session_state.project.get(
            "floor_height", 3.0
        )
    )

    nodes = []

    node_id = 1

    for level in range(
        storeys + 1
    ):

        for ix in range(
            int(nx)
        ):

            for iy in range(
                int(ny)
            ):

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
            level *
            int(nx) *
            int(ny)
            +
            ix *
            int(ny)
            +
            iy +
            1
        )

    columns = []

    for level in range(
        storeys
    ):

        for ix in range(
            int(nx)
        ):

            for iy in range(
                int(ny)
            ):

                columns.append({
                    "id":
                        f"C{len(columns)+1}",
                    "i":
                        nid(
                            level,
                            ix,
                            iy
                        ),
                    "j":
                        nid(
                            level + 1,
                            ix,
                            iy
                        ),
                    "type":
                        "COLUMN"
                })

    beams = []

    for level in range(
        1,
        storeys + 1
    ):

        for ix in range(
            int(nx) - 1
        ):

            for iy in range(
                int(ny)
            ):

                beams.append({
                    "id":
                        f"BX{len(beams)+1}",
                    "i":
                        nid(
                            level,
                            ix,
                            iy
                        ),
                    "j":
                        nid(
                            level,
                            ix + 1,
                            iy
                        ),
                    "type":
                        "BEAM",
                    "direction":
                        "X",
                    "span":
                        sx
                })

        for ix in range(
            int(nx)
        ):

            for iy in range(
                int(ny) - 1
            ):

                beams.append({
                    "id":
                        f"BY{len(beams)+1}",
                    "i":
                        nid(
                            level,
                            ix,
                            iy
                        ),
                    "j":
                        nid(
                            level,
                            ix,
                            iy + 1
                        ),
                    "type":
                        "BEAM",
                    "direction":
                        "Y",
                    "span":
                        sy
                })

    slabs = []

    for level in range(
        1,
        storeys + 1
    ):

        for ix in range(
            int(nx) - 1
        ):

            for iy in range(
                int(ny) - 1
            ):

                slabs.append({
                    "id":
                        f"S{len(slabs)+1}",
                    "level":
                        level,
                    "lx":
                        sx,
                    "ly":
                        sy
                })

    st.write(
        "Nodes:",
        len(nodes)
    )

    st.write(
        "Columns:",
        len(columns)
    )

    st.write(
        "Beams:",
        len(beams)
    )

    st.write(
        "Slabs:",
        len(slabs)
    )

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

    st.success(
        "Structural model ready."
    )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif menu == "Analysis Engine":

    st.title(
        "📐 BUILD 06 — Structural Analysis"
    )

    if not st.session_state.structural_model:

        st.warning(
            "Generate Structural Model first."
        )

    elif not st.session_state.load_data:

        st.warning(
            "Save Load Data first."
        )

    else:

        model = (
            st.session_state.structural_model
        )

        load = (
            st.session_state.load_data
        )

        dl = float(
            load.get(
                "dead_load", 0
            )
        )

        ll = float(
            load.get(
                "live_load", 0
            )
        )

        factored = (
            1.5 *
            (dl + ll)
        )

        sx = float(
            model["sx"]
        )

        sy = float(
            model["sy"]
        )

        beam_results = []

        for beam in model["beams"]:

            L = float(
                beam["span"]
            )

            if beam["direction"] == "X":
                tributary_width = sy / 2
            else:
                tributary_width = sx / 2

            w = (
                factored *
                tributary_width
            )

            V = (
                w * L / 2
            )

            M = (
                w * L * L / 8
            )

            beam_results.append({
                "Member":
                    beam["id"],
                "Direction":
                    beam["direction"],
                "Span":
                    L,
                "w":
                    w,
                "Vu":
                    V,
                "Mu":
                    M
            })

        st.dataframe(
            beam_results,
            use_container_width=True
        )

        st.session_state.analysis_results = {
            "beam_results":
                beam_results,
            "load_combination":
                "1.5(DL+LL)"
        }

        st.success(
            "Analysis results updated."
        )


# ============================================================
# RCC BEAM DESIGN
# ============================================================

elif menu == "RCC Beam Design":

    st.title(
        "🏗️ BUILD 07 — RCC Beam Design"
    )

    st.info(
        "BUILD 07 is complete. Beam design results are retained."
    )

    if st.session_state.beam_design_results:

        st.json(
            st.session_state.beam_design_results
        )

    else:

        st.info(
            "No saved beam design yet."
        )


# ============================================================
# BUILD 08 — RCC SLAB DESIGN
# ============================================================

elif menu == "RCC Slab Design":

    st.title(
        "🏗️ BUILD 08 — RCC SLAB DESIGN ENGINE"
    )

    st.caption(
        "Preliminary RCC slab design framework"
    )

    # --------------------------------------------------------
    # PANEL GEOMETRY
    # --------------------------------------------------------

    st.subheader(
        "1️⃣ Slab Panel Geometry"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        lx = st.number_input(
            "Short Span Lx (m)",
            1.0,
            20.0,
            4.0,
            step=0.1
        )

    with c2:

        ly = st.number_input(
            "Long Span Ly (m)",
            1.0,
            30.0,
            5.0,
            step=0.1
        )

    with c3:

        thickness = st.number_input(
            "Slab Thickness (mm)",
            75.0,
            500.0,
            150.0,
            step=5.0
        )

    aspect_ratio = (
        ly / lx
        if lx > 0
        else 0
    )

    if aspect_ratio >= 2.0:

        slab_type = "ONE-WAY SLAB"

    else:

        slab_type = "TWO-WAY SLAB"

    st.metric(
        "Lx/Ly Classification",
        slab_type
    )

    st.write(
        f"Aspect Ratio Ly/Lx = "
        f"**{aspect_ratio:.3f}**"
    )

    # --------------------------------------------------------
    # MATERIAL
    # --------------------------------------------------------

    st.subheader(
        "2️⃣ Material"
    )

    c1, c2 = st.columns(2)

    with c1:

        concrete_grade = st.selectbox(
            "Concrete Grade",
            list(CONCRETE),
            index=1
        )

    with c2:

        steel_grade = st.selectbox(
            "Reinforcement Grade",
            list(STEEL),
            index=2
        )

    fck = CONCRETE[
        concrete_grade
    ]

    fy = STEEL[
        steel_grade
    ]

    # --------------------------------------------------------
    # COVER
    # --------------------------------------------------------

    cover = st.number_input(
        "Clear Cover (mm)",
        10.0,
        60.0,
        20.0,
        step=5.0
    )

    trial_bar = st.selectbox(
        "Trial Main Bar Diameter (mm)",
        [8, 10, 12, 16]
    )

    d_eff = (
        thickness -
        cover -
        trial_bar / 2
    )

    st.metric(
        "Effective Depth",
        f"{d_eff:.1f} mm"
    )

    # --------------------------------------------------------
    # LOADS
    # --------------------------------------------------------

    st.subheader(
        "3️⃣ Slab Loads"
    )

    self_weight = (
        thickness /
        1000 *
        25
    )

    floor_finish = st.number_input(
        "Floor Finish (kN/m²)",
        0.0,
        10.0,
        1.0,
        step=0.1
    )

    ceiling_load = st.number_input(
        "Ceiling / Plaster (kN/m²)",
        0.0,
        5.0,
        0.5,
        step=0.1
    )

    live_load = st.number_input(
        "Live Load (kN/m²)",
        0.0,
        20.0,
        2.0,
        step=0.1
    )

    wall_load = st.number_input(
        "Additional Wall Load (kN/m²)",
        0.0,
        20.0,
        0.0,
        step=0.1
    )

    dead_load = (
        self_weight +
        floor_finish +
        ceiling_load +
        wall_load
    )

    service_load = (
        dead_load +
        live_load
    )

    factored_load = (
        1.5 *
        service_load
    )

    c1, c2, c3 = st.columns(3)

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

    with c3:

        st.metric(
            "Factored Load",
            f"{factored_load:.3f} kN/m²"
        )

    # --------------------------------------------------------
    # MOMENT
    # --------------------------------------------------------

    st.subheader(
        "4️⃣ Design Moment"
    )

    if slab_type == "ONE-WAY SLAB":

        # Conservative simply-supported one-way framework
        alpha_x = 1 / 8

        Mu = (
            alpha_x *
            factored_load *
            lx *
            lx
        )

        Mu_y = (
            0.25 *
            Mu
        )

    else:

        # Preliminary two-way coefficient framework
        alpha_x = 0.0625
        alpha_y = 0.0375

        Mu = (
            alpha_x *
            factored_load *
            lx *
            lx
        )

        Mu_y = (
            alpha_y *
            factored_load *
            lx *
            lx
        )

    st.write(
        f"**Design Moment X, Muₓ = "
        f"{Mu:.3f} kNm/m**"
    )

    st.write(
        f"**Design Moment Y, Muᵧ = "
        f"{Mu_y:.3f} kNm/m**"
    )

    # --------------------------------------------------------
    # FLEXURAL DESIGN X
    # --------------------------------------------------------

    st.subheader(
        "5️⃣ Main Reinforcement — X Direction"
    )

    Mu_Nmm = (
        Mu *
        1e6
    )

    b = 1000.0

    if fy <= 415:

        xu_max_d = 0.48

    elif fy <= 500:

        xu_max_d = 0.46

    else:

        xu_max_d = 0.44

    xu_max = (
        xu_max_d *
        d_eff
    )

    Ast_req_x = (
        Mu_Nmm /
        (
            0.87 *
            fy *
            (
                d_eff -
                0.42 *
                xu_max
            )
        )
    )

    Ast_min_x = (
        0.0012 *
        b *
        thickness
    )

    Ast_req_x = max(
        Ast_req_x,
        Ast_min_x
    )

    bars_x = select_bars(
        Ast_req_x
    )

    spacing_x = (
        1000 *
        bar_area(
            bars_x["diameter_mm"]
        ) /
        bars_x["Ast_mm2"]
    )

    spacing_x = min(
        spacing_x,
        300
    )

    spacing_x = (
        math.floor(
            spacing_x /
            25
        ) * 25
    )

    if spacing_x < 75:
        spacing_x = 75

    st.metric(
        "Required Ast X",
        f"{Ast_req_x:.1f} mm²/m"
    )

    st.write(
        f"**Provide: "
        f"Ø{bars_x['diameter_mm']} "
        f"@ {spacing_x:.0f} mm c/c**"
    )

    st.write(
        f"Provided Ast X = "
        f"**{bars_x['Ast_mm2']:.1f} mm²/m**"
    )

    # --------------------------------------------------------
    # DISTRIBUTION / Y STEEL
    # --------------------------------------------------------

    st.subheader(
        "6️⃣ Distribution Reinforcement — Y Direction"
    )

    Mu_y_Nmm = (
        Mu_y *
        1e6
    )

    Ast_req_y = (
        Mu_y_Nmm /
        (
            0.87 *
            fy *
            (
                d_eff -
                0.42 *
                xu_max
            )
        )
    )

    Ast_min_y = (
        0.0012 *
        b *
        thickness
    )

    Ast_req_y = max(
        Ast_req_y,
        Ast_min_y
    )

    bars_y = select_bars(
        Ast_req_y
    )

    spacing_y = (
        1000 *
        bar_area(
            bars_y["diameter_mm"]
        ) /
        bars_y["Ast_mm2"]
    )

    spacing_y = min(
        spacing_y,
        300
    )

    spacing_y = (
        math.floor(
            spacing_y /
            25
        ) * 25
    )

    if spacing_y < 75:
        spacing_y = 75

    st.metric(
        "Required Ast Y",
        f"{Ast_req_y:.1f} mm²/m"
    )

    st.write(
        f"**Provide: "
        f"Ø{bars_y['diameter_mm']} "
        f"@ {spacing_y:.0f} mm c/c**"
    )

    st.write(
        f"Provided Ast Y = "
        f"**{bars_y['Ast_mm2']:.1f} mm²/m**"
    )

    # --------------------------------------------------------
    # SHEAR
    # --------------------------------------------------------

    st.subheader(
        "7️⃣ One-Way Shear Check"
    )

    Vu = (
        factored_load *
        lx /
        2
    )

    tau_v = (
        Vu *
        1000 /
        (
            b *
            d_eff
        )
    )

    pt = (
        bars_x["Ast_mm2"] *
        100 /
        (
            b *
            d_eff
        )
    )

    if pt <= 0.15:

        tau_c = 0.28

    elif pt <= 0.50:

        tau_c = 0.36

    elif pt <= 1.00:

        tau_c = 0.48

    elif pt <= 1.50:

        tau_c = 0.56

    else:

        tau_c = 0.62

    st.write(
        f"Vu = **{Vu:.3f} kN/m**"
    )

    st.write(
        f"τv = **{tau_v:.4f} N/mm²**"
    )

    st.write(
        f"Preliminary τc = "
        f"**{tau_c:.3f} N/mm²**"
    )

    shear_pass = (
        tau_v <= tau_c
    )

    if shear_pass:

        st.success(
            "✅ Preliminary one-way shear check PASS"
        )

    else:

        st.error(
            "❌ One-way shear requires review."
        )

    # --------------------------------------------------------
    # DEFLECTION
    # --------------------------------------------------------

    st.subheader(
        "8️⃣ Deflection / Depth Check"
    )

    basic_ratio = (
        20
        if slab_type == "ONE-WAY SLAB"
        else 26
    )

    actual_ratio = (
        lx * 1000 /
        thickness
    )

    depth_check = (
        actual_ratio <=
        basic_ratio
    )

    st.write(
        f"Actual L/d = **{actual_ratio:.2f}**"
    )

    st.write(
        f"Basic reference ratio = "
        f"**{basic_ratio:.2f}**"
    )

    if depth_check:

        st.success(
            "✅ Preliminary depth check PASS"
        )

    else:

        st.warning(
            "⚠️ Depth/deflection requires detailed check."
        )

    # --------------------------------------------------------
    # BAR SPACING
    # --------------------------------------------------------

    st.subheader(
        "9️⃣ Reinforcement Spacing Check"
    )

    spacing_pass_x = (
        spacing_x <= 300
    )

    spacing_pass_y = (
        spacing_y <= 300
    )

    if spacing_pass_x:

        st.write(
            "✅ X-direction spacing acceptable."
        )

    else:

        st.write(
            "❌ X-direction spacing excessive."
        )

    if spacing_pass_y:

        st.write(
            "✅ Y-direction spacing acceptable."
        )

    else:

        st.write(
            "❌ Y-direction spacing excessive."
        )

    # --------------------------------------------------------
    # FINAL STATUS
    # --------------------------------------------------------

    st.subheader(
        "🔟 SLAB DESIGN STATUS"
    )

    checks = {

        "Main Steel X":
            bars_x["Ast_mm2"] >= Ast_req_x,

        "Distribution Steel Y":
            bars_y["Ast_mm2"] >= Ast_req_y,

        "Shear":
            shear_pass,

        "X Spacing":
            spacing_pass_x,

        "Y Spacing":
            spacing_pass_y,

        "Preliminary Depth":
            depth_check
    }

    for name, status in checks.items():

        if status:

            st.write(
                f"✅ {name}"
            )

        else:

            st.write(
                f"❌ {name}"
            )

    overall = all(
        checks.values()
    )

    if overall:

        st.success(
            "🏆 PRELIMINARY SLAB DESIGN — PASS"
        )

    else:

        st.warning(
            "⚠️ SLAB DESIGN — REVIEW REQUIRED"
        )

    # --------------------------------------------------------
    # DESIGN SUMMARY
    # --------------------------------------------------------

    st.subheader(
        "📋 Slab Reinforcement Summary"
    )

    st.table([
        {
            "Item":
                "Slab Type",
            "Result":
                slab_type
        },
        {
            "Item":
                "Thickness",
            "Result":
                f"{thickness:.0f} mm"
        },
        {
            "Item":
                "Main Steel X",
            "Result":
                f"Ø{bars_x['diameter_mm']} "
                f"@ {spacing_x:.0f} c/c"
        },
        {
            "Item":
                "Distribution Y",
            "Result":
                f"Ø{bars_y['diameter_mm']} "
                f"@ {spacing_y:.0f} c/c"
        },
        {
            "Item":
                "Clear Cover",
            "Result":
                f"{cover:.0f} mm"
        },
        {
            "Item":
                "Concrete",
            "Result":
                concrete_grade
        },
        {
            "Item":
                "Steel",
            "Result":
                steel_grade
        }
    ])

    # --------------------------------------------------------
    # SAVE DESIGN
    # --------------------------------------------------------

    design = {

        "build":
            "BUILD 08",

        "slab_type":
            slab_type,

        "geometry": {

            "Lx_m":
                lx,

            "Ly_m":
                ly,

            "thickness_mm":
                thickness,

            "effective_depth_mm":
                d_eff
        },

        "material": {

            "concrete":
                concrete_grade,

            "fck_MPa":
                fck,

            "steel":
                steel_grade,

            "fy_MPa":
                fy
        },

        "loads": {

            "self_weight":
                self_weight,

            "dead_load":
                dead_load,

            "live_load":
                live_load,

            "factored_load":
                factored_load
        },

        "moments": {

            "Mux_kNm_per_m":
                Mu,

            "Muy_kNm_per_m":
                Mu_y
        },

        "reinforcement": {

            "main_X":
                {
                    "diameter_mm":
                        bars_x["diameter_mm"],
                    "spacing_mm":
                        spacing_x,
                    "Ast_mm2_per_m":
                        bars_x["Ast_mm2"]
                },

            "distribution_Y":
                {
                    "diameter_mm":
                        bars_y["diameter_mm"],
                    "spacing_mm":
                        spacing_y,
                    "Ast_mm2_per_m":
                        bars_y["Ast_mm2"]
                }
        },

        "shear": {

            "Vu_kN_per_m":
                Vu,

            "tau_v":
                tau_v,

            "tau_c":
                tau_c
        },

        "checks":
            checks,

        "status":
            "PASS"
            if overall
            else "REVIEW",

        "code_framework": [
            "IS 456",
            "IS 1786"
        ],

        "note":
            "Preliminary slab design framework. "
            "Final design requires applicable IS-code "
            "edition/amendment verification, support "
            "conditions, moment coefficients, detailing "
            "and independent engineering verification."
    }

    if st.button(
        "💾 SAVE SLAB DESIGN",
        type="primary"
    ):

        st.session_state.slab_design_results = design

        st.success(
            "BUILD 08 slab design saved."
        )

    if st.session_state.slab_design_results:

        st.download_button(
            "⬇️ Download Slab Design JSON",
            json.dumps(
                st.session_state.slab_design_results,
                indent=4
            ),
            "RCC_slab_design_BUILD08.json",
            "application/json"
        )


# ============================================================
# COLUMN
# ============================================================

elif menu == "RCC Column Design":

    st.title(
        "🏢 RCC Column Design"
    )

    st.info(
        "BUILD 09 — RCC Column Design will be developed next."
    )


# ============================================================
# FOUNDATION
# ============================================================

elif menu == "Foundation Design":

    st.title(
        "🏠 Foundation Design"
    )

    st.info(
        "Foundation module will follow Column Design."
    )


# ============================================================
# DRAWINGS
# ============================================================

elif menu == "Drawings":

    st.title(
        "📐 Structural Drawings"
    )

    st.info(
        "Drawing automation will connect after design modules."
    )


# ============================================================
# BOQ / BBS
# ============================================================

elif menu == "BOQ / BBS":

    st.title(
        "📦 BOQ / BBS"
    )

    st.info(
        "BOQ/BBS will connect after design modules."
    )


# ============================================================
# REPORTS
# ============================================================

elif menu == "Reports":

    st.title(
        "📄 Structural Reports"
    )

    st.info(
        "Professional structural report generation will connect "
        "after analysis and design."
        )
