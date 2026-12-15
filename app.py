import streamlit as st
import math
import json

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 07 - RCC BEAM DESIGN ENGINE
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

if "beam_design_results" not in st.session_state:
    st.session_state.beam_design_results = {}


# ============================================================
# FUNCTIONS
# ============================================================

def bar_area(d):
    return math.pi * d * d / 4.0


def required_bars(ast_required, diameter):
    return max(
        2,
        math.ceil(ast_required / bar_area(diameter))
    )


def provided_ast(number, diameter):
    return number * bar_area(diameter)


def select_bars(ast_required):

    for d in BAR_DIAMETERS:

        n = required_bars(
            ast_required,
            d
        )

        if n <= 8:

            ast = provided_ast(
                n,
                d
            )

            if ast >= ast_required:
                return {
                    "diameter": d,
                    "number": n,
                    "ast": ast
                }

    return {
        "diameter": 40,
        "number": math.ceil(
            ast_required / bar_area(40)
        ),
        "ast": math.ceil(
            ast_required / bar_area(40)
        ) * bar_area(40)
    }


def select_stirrups(required_spacing, width):

    options = [8, 10, 12]

    for dia in options:

        if required_spacing >= 75:

            spacing = min(
                required_spacing,
                300,
                width
            )

            return {
                "diameter": dia,
                "spacing": math.floor(spacing / 25) * 25
            }

    return {
        "diameter": 8,
        "spacing": 75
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

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

    st.subheader(
        "BUILD 07 — RCC Beam Design Engine"
    )

    st.success(
        "BUILD 01 → BUILD 07 loaded successfully."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Project", "Ready")

    with c2:
        st.metric("Loads", "Ready")

    with c3:
        st.metric("Analysis", "Ready")

    with c4:
        st.metric("RCC Beam", "BUILD 07")

    st.divider()

    st.markdown("""
    ### Structural Automation Workflow

    Architecture
    ↓
    Project Input
    ↓
    Materials
    ↓
    Loads
    ↓
    Structural Model
    ↓
    Analysis
    ↓
    **RCC Beam Design**
    ↓
    Slab Design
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
                "project_name",
                ""
            )
        )

        client = st.text_input(
            "Client",
            st.session_state.project.get(
                "client",
                ""
            )
        )

        location = st.text_input(
            "Location",
            st.session_state.project.get(
                "location",
                ""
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
                    "storeys",
                    2
                )
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0,
            10.0,
            float(
                st.session_state.project.get(
                    "floor_height",
                    3.0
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
                    "sbc",
                    150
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
                    "water_table",
                    5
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
            [
                "II",
                "III",
                "IV",
                "V"
            ]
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

            "project_name":
                project_name,

            "client":
                client,

            "location":
                location,

            "building_use":
                building_use,

            "storeys":
                int(storeys),

            "floor_height":
                floor_height,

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

            st.subheader(
                "Project Information"
            )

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

            st.subheader(
                "Structural Information"
            )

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

    st.subheader(
        "Concrete"
    )

    st.table([
        {
            "Grade": grade,
            "fck (MPa)": strength,
            "Reference": "IS 456"
        }
        for grade, strength
        in CONCRETE.items()
    ])

    st.subheader(
        "Reinforcement"
    )

    st.table([
        {
            "Grade": grade,
            "fy (MPa)": strength,
            "Reference": "IS 1786"
        }
        for grade, strength
        in STEEL.items()
    ])

    st.subheader(
        "Bar Area Calculator"
    )

    diameter = st.selectbox(
        "Diameter (mm)",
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
        "Ceiling/Plaster (kN/m²)",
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
            "storeys",
            2
        )
    )

    h = float(
        st.session_state.project.get(
            "floor_height",
            3.0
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

                    "id":
                        node_id,

                    "x":
                        ix * sx,

                    "y":
                        iy * sy,

                    "z":
                        level * h,

                    "level":
                        level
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
            iy
            +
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

        "nodes":
            nodes,

        "columns":
            columns,

        "beams":
            beams,

        "slabs":
            slabs,

        "nx":
            int(nx),

        "ny":
            int(ny),

        "sx":
            sx,

        "sy":
            sy,

        "storeys":
            storeys,

        "height":
            h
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
                "dead_load",
                0
            )
        )

        ll = float(
            load.get(
                "live_load",
                0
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

        nx = int(
            model["nx"]
        )

        ny = int(
            model["ny"]
        )

        st.success(
            "BUILD 06 analysis connected."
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
# BUILD 07 RCC BEAM DESIGN
# ============================================================

elif menu == "RCC Beam Design":

    st.title(
        "🏗️ BUILD 07 — RCC BEAM DESIGN ENGINE"
    )

    st.caption(
        "IS 456 based preliminary RCC beam design framework"
    )

    # --------------------------------------------------------
    # CHECK INPUT
    # --------------------------------------------------------

    if not st.session_state.analysis_results:

        st.warning(
            "First run BUILD 06 Analysis Engine."
        )

    else:

        analysis = (
            st.session_state.analysis_results
        )

        beam_results = analysis.get(
            "beam_results",
            []
        )

        if not beam_results:

            st.warning(
                "No beam analysis results available."
            )

        else:

            # ------------------------------------------------
            # SELECT BEAM
            # ------------------------------------------------

            st.subheader(
                "1️⃣ Select Beam"
            )

            beam_names = [
                x["Member"]
                for x in beam_results
            ]

            selected_beam = st.selectbox(
                "Beam Member",
                beam_names
            )

            selected = next(
                x for x in beam_results
                if x["Member"] ==
                selected_beam
            )

            Mu_analysis = float(
                selected["Mu"]
            )

            Vu_analysis = float(
                selected["Vu"]
            )

            # ------------------------------------------------
            # SECTION
            # ------------------------------------------------

            st.subheader(
                "2️⃣ Beam Section"
            )

            c1, c2, c3 = st.columns(3)

            with c1:

                b = st.number_input(
                    "Beam Width b (mm)",
                    150.0,
                    1000.0,
                    230.0,
                    step=10.0
                )

            with c2:

                D = st.number_input(
                    "Overall Depth D (mm)",
                    250.0,
                    1500.0,
                    450.0,
                    step=10.0
                )

            with c3:

                cover = st.number_input(
                    "Clear Cover (mm)",
                    20.0,
                    100.0,
                    40.0,
                    step=5.0
                )

            c4, c5 = st.columns(2)

            with c4:

                stirrup_dia = st.selectbox(
                    "Stirrup Diameter (mm)",
                    [8, 10, 12]
                )

            with c5:

                main_bar_dia = st.selectbox(
                    "Trial Main Bar Diameter",
                    [12, 16, 20, 25, 28, 32]
                )

            d_eff = (
                D -
                cover -
                stirrup_dia -
                main_bar_dia / 2
            )

            st.metric(
                "Effective Depth d",
                f"{d_eff:.1f} mm"
            )

            # ------------------------------------------------
            # MATERIAL
            # ------------------------------------------------

            st.subheader(
                "3️⃣ Material"
            )

            c1, c2 = st.columns(2)

            with c1:

                concrete_grade = st.selectbox(
                    "Concrete",
                    list(CONCRETE),
                    index=1
                )

            with c2:

                steel_grade = st.selectbox(
                    "Main Reinforcement",
                    list(STEEL),
                    index=2
                )

            fck = float(
                CONCRETE[
                    concrete_grade
                ]
            )

            fy = float(
                STEEL[
                    steel_grade
                ]
            )

            # ------------------------------------------------
            # DESIGN MOMENT
            # ------------------------------------------------

            st.subheader(
                "4️⃣ Design Actions"
            )

            Mu_input = st.number_input(
                "Design Moment Mu (kNm)",
                min_value=0.0,
                value=round(
                    Mu_analysis,
                    3
                ),
                step=1.0
            )

            Vu_input = st.number_input(
                "Design Shear Vu (kN)",
                min_value=0.0,
                value=round(
                    Vu_analysis,
                    3
                ),
                step=1.0
            )

            # ------------------------------------------------
            # FLEXURE
            # ------------------------------------------------

            st.subheader(
                "5️⃣ Flexural Design"
            )

            Mu_Nmm = (
                Mu_input *
                1e6
            )

            # Preliminary limiting moment coefficient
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

            Mu_lim = (
                0.36 *
                fck *
                b *
                xu_max *
                (
                    d_eff -
                    0.42 * xu_max
                )
            )

            if Mu_lim > 0:

                Ast_required = (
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

            else:

                Ast_required = 0

            # Minimum tension steel
            Ast_min = (
                0.85 *
                b *
                d_eff /
                fy
            )

            Ast_required = max(
                Ast_required,
                Ast_min
            )

            # ------------------------------------------------
            # BAR SELECTION
            # ------------------------------------------------

            reinforcement = select_bars(
                Ast_required
            )

            Ast_provided = (
                reinforcement["ast"]
            )

            # Approximate neutral axis
            xu = (
                0.87 *
                fy *
                Ast_provided /
                (
                    0.36 *
                    fck *
                    b
                )
            )

            Mu_capacity = (
                0.87 *
                fy *
                Ast_provided *
                (
                    d_eff -
                    0.42 * xu
                )
            ) / 1e6

            flexure_pass = (
                Mu_capacity >= Mu_input
            )

            c1, c2, c3 = st.columns(3)

            with c1:

                st.metric(
                    "Required Ast",
                    f"{Ast_required:.1f} mm²"
                )

            with c2:

                st.metric(
                    "Provided Ast",
                    f"{Ast_provided:.1f} mm²"
                )

            with c3:

                st.metric(
                    "Moment Capacity",
                    f"{Mu_capacity:.2f} kNm"
                )

            st.write(
                f"**Selected Main Steel:** "
                f"{reinforcement['number']} "
                f"Ø{reinforcement['diameter']} mm"
            )

            if flexure_pass:

                st.success(
                    "✅ FLEXURE — PRELIMINARY PASS"
                )

            else:

                st.error(
                    "❌ FLEXURE — FAIL / RE-DESIGN"
                )

            # ------------------------------------------------
            # SHEAR
            # ------------------------------------------------

            st.subheader(
                "6️⃣ Shear Design"
            )

            tau_v = (
                Vu_input *
                1000 /
                (
                    b *
                    d_eff
                )
            )

            # Preliminary conservative framework
            pt = (
                Ast_provided *
                100 /
                (
                    b *
                    d_eff
                )
            )

            # Approximate concrete shear strength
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

            # Size factor
            size_factor = min(
                1.0,
                (400 / d_eff) ** 0.25
            )

            tau_c_design = (
                tau_c *
                size_factor
            )

            st.write(
                f"**Nominal Shear Stress τv:** "
                f"{tau_v:.3f} N/mm²"
            )

            st.write(
                f"**Preliminary τc:** "
                f"{tau_c_design:.3f} N/mm²"
            )

            shear_ok = (
                tau_v <=
                tau_c_design
            )

            if shear_ok:

                st.success(
                    "Concrete shear capacity framework "
                    "indicates preliminary adequacy."
                )

                stirrup_status = (
                    "Minimum shear reinforcement / "
                    "detailing to be provided."
                )

            else:

                st.warning(
                    "Shear reinforcement required."
                )

                stirrup_status = (
                    "Designed stirrup reinforcement required."
                )

            # ------------------------------------------------
            # STIRRUP DESIGN
            # ------------------------------------------------

            st.subheader(
                "7️⃣ Stirrup Selection"
            )

            fyv = fy

            # Minimum shear reinforcement framework
            Asv_min = (
                0.4 *
                b /
                fyv
            )

            # For 2-legged stirrup
            Asv_8 = (
                2 *
                bar_area(8)
            )

            Asv_10 = (
                2 *
                bar_area(10)
            )

            Asv_12 = (
                2 *
                bar_area(12)
            )

            if shear_ok:

                chosen_stirrup = 8
                Asv = Asv_8

            else:

                # Simplified shear reinforcement spacing
                Vus = max(
                    0,
                    (
                        Vu_input -
                        tau_c_design *
                        b *
                        d_eff /
                        1000
                    )
                )

                if Vus > 0:

                    spacing_8 = (
                        0.87 *
                        fyv *
                        Asv_8 *
                        d_eff /
                        (
                            Vus *
                            1000
                        )
                    )

                    spacing_10 = (
                        0.87 *
                        fyv *
                        Asv_10 *
                        d_eff /
                        (
                            Vus *
                            1000
                        )
                    )

                    spacing_12 = (
                        0.87 *
                        fyv *
                        Asv_12 *
                        d_eff /
                        (
                            Vus *
                            1000
                        )
                    )

                    if spacing_8 >= 75:

                        chosen_stirrup = 8
                        Asv = Asv_8
                        spacing = spacing_8

                    elif spacing_10 >= 75:

                        chosen_stirrup = 10
                        Asv = Asv_10
                        spacing = spacing_10

                    else:

                        chosen_stirrup = 12
                        Asv = Asv_12
                        spacing = spacing_12

                else:

                    chosen_stirrup = 8
                    Asv = Asv_8
                    spacing = 300

            if shear_ok:

                spacing = min(
                    300,
                    D
                )

            spacing = (
                max(
                    75,
                    min(
                        spacing,
                        300
                    )
                )
            )

            spacing = (
                math.floor(
                    spacing / 25
                ) * 25
            )

            st.write(
                f"**Recommended Preliminary Stirrup:** "
                f"2-Leg Ø{chosen_stirrup} @ {spacing:.0f} mm c/c"
            )

            # ------------------------------------------------
            # DEVELOPMENT LENGTH
            # ------------------------------------------------

            st.subheader(
                "8️⃣ Development Length"
            )

            # Bond stress framework
            if concrete_grade in [
                "M20",
                "M25"
            ]:

                tau_bd = 1.2

            elif concrete_grade in [
                "M30",
                "M35"
            ]:

                tau_bd = 1.5

            else:

                tau_bd = 1.7

            if steel_grade.startswith(
                "Fe"
            ):

                tau_bd = (
                    tau_bd *
                    1.6
                )

            ld = (
                main_bar_dia *
                0.87 *
                fy /
                (
                    4 *
                    tau_bd
                )
            )

            st.metric(
                "Development Length",
                f"{ld:.0f} mm"
            )

            # ------------------------------------------------
            # DETAILING
            # ------------------------------------------------

            st.subheader(
                "9️⃣ Preliminary Detailing"

            )

            st.write(
                f"Bottom Main Steel: "
                f"{reinforcement['number']} "
                f"Ø{reinforcement['diameter']} mm"
            )

            st.write(
                f"Stirrups: "
                f"2-Leg Ø{chosen_stirrup} "
                f"@ {spacing:.0f} mm c/c"
            )

            st.write(
                f"Clear Cover: "
                f"{cover:.0f} mm"
            )

            st.write(
                f"Development Length: "
                f"{ld:.0f} mm minimum framework"
            )

            # ------------------------------------------------
            # FINAL STATUS
            # ------------------------------------------------

            st.subheader(
                "🔟 BEAM DESIGN STATUS"
            )

            checks = {

                "Flexure":
                    flexure_pass,

                "Minimum Steel":
                    Ast_provided >= Ast_min,

                "Shear":
                    tau_v <=
                    5.0,

                "Section":
                    b >= 150 and
                    D >= 250,

                "Effective Depth":
                    d_eff > 0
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
                    "PRELIMINARY BEAM DESIGN — PASS"
                )

            else:

                st.warning(
                    "BEAM DESIGN — REVIEW / REDESIGN REQUIRED"
                )

            # ------------------------------------------------
            # SAVE
            # ------------------------------------------------

            design = {

                "member":
                    selected_beam,

                "section": {

                    "b_mm":
                        b,

                    "D_mm":
                        D,

                    "d_mm":
                        d_eff,

                    "cover_mm":
                        cover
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

                "actions": {

                    "Mu_kNm":
                        Mu_input,

                    "Vu_kN":
                        Vu_input
                },

                "flexure": {

                    "Ast_required_mm2":
                        Ast_required,

                    "Ast_provided_mm2":
                        Ast_provided,

                    "bars":
                        reinforcement,

                    "Mu_capacity_kNm":
                        Mu_capacity
                },

                "shear": {

                    "tau_v":
                        tau_v,

                    "tau_c":
                        tau_c_design
                },

                "stirrups": {

                    "diameter_mm":
                        chosen_stirrup,

                    "spacing_mm":
                        spacing
                },

                "development_length_mm":
                    ld,

                "checks":
                    checks,

                "status":
                    "PASS"
                    if overall
                    else "REVIEW",

                "code_framework": [
                    "IS 456",
                    "IS 13920",
                    "IS 1786"
                ],

                "note":
                    "Preliminary engineering design. "
                    "Applicable code edition/amendments "
                    "and independent verification required."
            }

            if st.button(
                "💾 SAVE BEAM DESIGN",
                type="primary"
            ):

                st.session_state.beam_design_results = design

                st.success(
                    "Beam design saved successfully."
                )

            if st.session_state.beam_design_results:

                st.download_button(
                    "⬇️ Download Beam Design JSON",
                    json.dumps(
                        st.session_state.beam_design_results,
                        indent=4
                    ),
                    "RCC_beam_design_BUILD07.json",
                    "application/json"
                )


# ============================================================
# PLACEHOLDER MODULES
# ============================================================

elif menu == "RCC Slab Design":

    st.title(
        "🏗️ RCC Slab Design"
    )

    st.info(
        "BUILD 08 — RCC Slab Design will be developed next."
    )


elif menu == "RCC Column Design":

    st.title(
        "🏢 RCC Column Design"
    )

    st.info(
        "BUILD 09 — RCC Column Design will be developed next."
    )


elif menu == "Foundation Design":

    st.title(
        "🏠 Foundation Design"
    )

    st.info(
        "Foundation module will follow Column Design."
    )


elif menu == "Drawings":

    st.title(
        "📐 Structural Drawings"
    )

    st.info(
        "Drawing automation will connect after design modules."
    )


elif menu == "BOQ / BBS":

    st.title(
        "📦 BOQ / BBS"
    )

    st.info(
        "BOQ/BBS will connect after RCC design."
    )


elif menu == "Reports":

    st.title(
        "📄 Structural Reports"
    )

    st.info(
        "Professional report generation will connect after "
        "analysis and design modules."
            )
