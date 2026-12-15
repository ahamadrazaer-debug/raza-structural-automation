import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 13 - BBS & REINFORCEMENT DETAILING ENGINE
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "project": {},
    "load_data": {},
    "structural_model": {},
    "analysis_results": {},
    "beam_design": {},
    "slab_design": {},
    "column_design": {},
    "foundation_design": {},
    "safety_qc": {},
    "drawing_data": {},
    "bbs_data": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPERS
# ============================================================

def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return default


def save_json(data):
    return json.dumps(
        data,
        indent=2,
        default=str
    ).encode("utf-8")


def bar_area(dia):
    return math.pi * dia ** 2 / 4


def unit_weight(dia):
    # kg/m = d²/162
    return dia ** 2 / 162


def status_badge(status):
    if status == "PASS":
        st.success("✅ PASS")
    elif status == "REVIEW":
        st.warning("⚠️ REVIEW")
    elif status == "FAIL":
        st.error("❌ FAIL")
    else:
        st.info("ℹ️ " + str(status))


def get_project():
    return st.session_state.get("project", {})


def get_model():
    return st.session_state.get("structural_model", {})


# ============================================================
# HEADER
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption("RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI")
st.caption("BUILD 13 • BBS & Reinforcement Detailing Engine")


# ============================================================
# SIDEBAR
# ============================================================

module = st.sidebar.radio(
    "Engineering Modules",
    [
        "🏠 Dashboard",
        "📁 Project",
        "🧱 Material Database",
        "⬇️ Load Engine",
        "🏗️ Structural Model",
        "📊 Analysis Engine",
        "🧮 RCC Beam Design",
        "🧱 RCC Slab Design",
        "🏛️ RCC Column Design",
        "🟫 Foundation Design",
        "🛡️ Safety & QC",
        "📐 Structural Drawings",
        "📋 BBS & Reinforcement"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if module == "🏠 Dashboard":

    st.subheader("RAZA STRUCTURAL AUTOMATION")

    project = get_project()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Project",
        project.get("project_name", "Not Defined")
    )

    c2.metric(
        "Storeys",
        project.get("storeys", "—")
    )

    c3.metric(
        "Concrete",
        project.get("concrete", "—")
    )

    c4.metric(
        "Steel",
        project.get("steel", "—")
    )

    st.markdown("---")

    st.subheader("Engineering Workflow")

    steps = [
        "1. Architecture Input",
        "2. Project Data",
        "3. Material Database",
        "4. Load Engine",
        "5. Structural Model",
        "6. Structural Analysis",
        "7. RCC Beam Design",
        "8. RCC Slab Design",
        "9. RCC Column Design",
        "10. Foundation Design",
        "11. Safety & QC",
        "12. Structural Drawings",
        "13. BBS & Reinforcement",
        "14. BOQ",
        "15. Final Structural Report",
        "16. DXF/DWG"
    ]

    for step in steps:
        st.write("• " + step)

    st.info(
        "BUILD 13 adds reinforcement quantity and "
        "Bar Bending Schedule automation."
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📁 Project":

    st.subheader("📁 Project Input & Summary")

    project = get_project()

    with st.form("project_form"):

        project_name = st.text_input(
            "Project Name",
            project.get("project_name", "")
        )

        client = st.text_input(
            "Client",
            project.get("client", "")
        )

        location = st.text_input(
            "Location",
            project.get(
                "location",
                "Varanasi, Uttar Pradesh"
            )
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Office",
                "Institutional",
                "Other"
            ]
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=50,
            value=safe_int(
                project.get("storeys", 2),
                2
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=8.0,
            value=safe_float(
                project.get("floor_height", 3.0),
                3.0
            )
        )

        building_height = storeys * floor_height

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
                index=3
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

        with c2:

            soil = st.selectbox(
                "Soil Type",
                [
                    "Sand",
                    "Silty Sand",
                    "Clay",
                    "Silty Clay",
                    "Rock",
                    "Filled Soil"
                ]
            )

            sbc = st.number_input(
                "Assumed SBC (kN/m²)",
                min_value=25.0,
                max_value=1000.0,
                value=safe_float(
                    project.get("sbc", 150),
                    150
                )
            )

            water_table = st.number_input(
                "Water Table Depth (m)",
                min_value=0.0,
                max_value=100.0,
                value=safe_float(
                    project.get("water_table", 5),
                    5
                )
            )

        foundation = st.selectbox(
            "Foundation Type",
            [
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile Foundation"
            ]
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            ["II", "III", "IV", "V"]
        )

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

        submitted = st.form_submit_button(
            "💾 Save Project"
        )

    if submitted:

        st.session_state.project = {
            "project_name": project_name,
            "client": client,
            "location": location,
            "building_use": building_use,
            "storeys": int(storeys),
            "floor_height": floor_height,
            "building_height": building_height,
            "concrete": concrete,
            "steel": steel,
            "exposure": exposure,
            "soil": soil,
            "sbc": sbc,
            "water_table": water_table,
            "foundation": foundation,
            "seismic_zone": seismic_zone,
            "structural_system": structural_system
        }

        st.success(
            "Project saved successfully."
        )

    if project:

        st.subheader("Project Summary")

        st.json(project)

        st.download_button(
            "⬇️ Download Project JSON",
            data=save_json(project),
            file_name="project_BUILD13.json",
            mime="application/json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.subheader("🧱 Material Database")

    concrete_df = pd.DataFrame({
        "Grade": [
            "M20",
            "M25",
            "M30",
            "M35",
            "M40",
            "M45",
            "M50"
        ],
        "fck (MPa)": [
            20,
            25,
            30,
            35,
            40,
            45,
            50
        ]
    })

    steel_df = pd.DataFrame({
        "Grade": [
            "Fe415",
            "Fe415D",
            "Fe500",
            "Fe500D",
            "Fe550",
            "Fe550D",
            "Fe600"
        ],
        "fy (MPa)": [
            415,
            415,
            500,
            500,
            550,
            550,
            600
        ]
    })

    st.write("### Concrete")
    st.dataframe(
        concrete_df,
        use_container_width=True
    )

    st.write("### Reinforcement Steel")
    st.dataframe(
        steel_df,
        use_container_width=True
    )

    st.write("### Bar Area & Unit Weight")

    dia = st.number_input(
        "Bar Diameter (mm)",
        min_value=6.0,
        max_value=50.0,
        value=12.0
    )

    st.metric(
        "Area",
        f"{bar_area(dia):.2f} mm²"
    )

    st.metric(
        "Unit Weight",
        f"{unit_weight(dia):.3f} kg/m"
    )

    st.info(
        "Bar weight formula used: d²/162 kg/m."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⬇️ Load Engine":

    st.subheader("⬇️ Load Engine")

    st.info(
        "Preliminary gravity load engine — IS 875 framework."
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        slab_thickness = st.number_input(
            "Slab Thickness (mm)",
            100,
            400,
            125
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0,
            10.0,
            1.0
        )

    with c2:

        ceiling_plaster = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            0.0,
            5.0,
            0.5
        )

        live_load = st.number_input(
            "Live Load (kN/m²)",
            0.0,
            20.0,
            2.0
        )

    with c3:

        wall_thickness = st.number_input(
            "Wall Thickness (mm)",
            100,
            500,
            230
        )

        wall_height = st.number_input(
            "Wall Height (m)",
            2.0,
            6.0,
            3.0
        )

    slab_self_weight = (
        25.0 * slab_thickness / 1000
    )

    wall_load_per_m = (
        20.0 *
        wall_thickness / 1000 *
        wall_height
    )

    dl = (
        slab_self_weight +
        floor_finish +
        ceiling_plaster
    )

    factored = 1.5 * (
        dl + live_load
    )

    st.metric(
        "Slab Self Weight",
        f"{slab_self_weight:.2f} kN/m²"
    )

    st.metric(
        "Basic DL",
        f"{dl:.2f} kN/m²"
    )

    st.metric(
        "Wall Load",
        f"{wall_load_per_m:.2f} kN/m"
    )

    st.metric(
        "Factored Area Load",
        f"{factored:.2f} kN/m²"
    )

    st.session_state.load_data = {
        "slab_self_weight": slab_self_weight,
        "floor_finish": floor_finish,
        "ceiling_plaster": ceiling_plaster,
        "live_load": live_load,
        "wall_load_per_m": wall_load_per_m,
        "basic_dl": dl,
        "factored_area_load": factored
    }


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏗️ Structural Model":

    st.subheader("🏗️ Structural Model Engine")

    c1, c2 = st.columns(2)

    with c1:

        nx = st.number_input(
            "Grid Lines X",
            2,
            20,
            4
        )

        ny = st.number_input(
            "Grid Lines Y",
            2,
            20,
            4
        )

        sx = st.number_input(
            "Grid Spacing X (m)",
            2.0,
            15.0,
            4.0
        )

        sy = st.number_input(
            "Grid Spacing Y (m)",
            2.0,
            15.0,
            4.0
        )

    with c2:

        storeys = st.number_input(
            "Storeys",
            1,
            30,
            safe_int(
                get_project().get("storeys", 2),
                2
            )
        )

        floor_h = st.number_input(
            "Floor Height (m)",
            2.5,
            6.0,
            safe_float(
                get_project().get(
                    "floor_height",
                    3
                ),
                3
            )
        )

        column_size = st.text_input(
            "Preliminary Column",
            "300x300 mm"
        )

        beam_size = st.text_input(
            "Preliminary Beam",
            "230x450 mm"
        )

    if st.button(
        "🏗️ Generate Structural Model"
    ):

        nodes = []
        columns = []
        beams = []
        slabs = []
        supports = []

        node_id = 1

        for level in range(storeys + 1):

            z = level * floor_h

            for j in range(ny):

                for i in range(nx):

                    nodes.append({
                        "id": node_id,
                        "x": i * sx,
                        "y": j * sy,
                        "z": z,
                        "level": level,
                        "grid_x": i + 1,
                        "grid_y": j + 1
                    })

                    node_id += 1

        def node_at(level, i, j):

            return (
                level * nx * ny +
                j * nx +
                i +
                1
            )

        member_id = 1

        for level in range(storeys):

            for j in range(ny):

                for i in range(nx):

                    ni = node_at(
                        level,
                        i,
                        j
                    )

                    nj = node_at(
                        level + 1,
                        i,
                        j
                    )

                    columns.append({
                        "id": f"C{member_id}",
                        "i": ni,
                        "j": nj,
                        "size": column_size,
                        "level": level + 1
                    })

                    member_id += 1

        beam_id = 1

        for level in range(
            1,
            storeys + 1
        ):

            for j in range(ny):

                for i in range(nx - 1):

                    ni = node_at(
                        level,
                        i,
                        j
                    )

                    nj = node_at(
                        level,
                        i + 1,
                        j
                    )

                    beams.append({
                        "id": f"BX{beam_id}",
                        "i": ni,
                        "j": nj,
                        "size": beam_size,
                        "direction": "X",
                        "level": level
                    })

                    beam_id += 1

            for i in range(nx):

                for j in range(ny - 1):

                    ni = node_at(
                        level,
                        i,
                        j
                    )

                    nj = node_at(
                        level,
                        i,
                        j + 1
                    )

                    beams.append({
                        "id": f"BY{beam_id}",
                        "i": ni,
                        "j": nj,
                        "size": beam_size,
                        "direction": "Y",
                        "level": level
                    })

                    beam_id += 1

        slab_id = 1

        for level in range(
            1,
            storeys + 1
        ):

            for j in range(ny - 1):

                for i in range(nx - 1):

                    slabs.append({
                        "id": f"S{slab_id}",
                        "level": level,
                        "grid_x": f"{i + 1}-{i + 2}",
                        "grid_y": f"{j + 1}-{j + 2}",
                        "lx": sx,
                        "ly": sy
                    })

                    slab_id += 1

        for j in range(ny):

            for i in range(nx):

                supports.append({
                    "node": node_at(
                        0,
                        i,
                        j
                    ),
                    "type": "FIXED"
                })

        st.session_state.structural_model = {
            "nodes": nodes,
            "columns": columns,
            "beams": beams,
            "slabs": slabs,
            "supports": supports,
            "grid": {
                "nx": nx,
                "ny": ny,
                "sx": sx,
                "sy": sy
            },
            "storeys": storeys,
            "floor_height": floor_h,
            "column_size": column_size,
            "beam_size": beam_size
        }

        st.success(
            "Structural model generated."
        )

    model = get_model()

    if model:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Nodes",
            len(model["nodes"])
        )

        c2.metric(
            "Columns",
            len(model["columns"])
        )

        c3.metric(
            "Beams",
            len(model["beams"])
        )

        c4.metric(
            "Slabs",
            len(model["slabs"])
        )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif module == "📊 Analysis Engine":

    st.subheader(
        "📊 Preliminary Structural Analysis"
    )

    model = get_model()
    load = st.session_state.get(
        "load_data",
        {}
    )

    if not model:

        st.warning(
            "First generate Structural Model."
        )

    else:

        dl = safe_float(
            load.get(
                "basic_dl",
                2.625
            ),
            2.625
        )

        ll = safe_float(
            load.get(
                "live_load",
                2.0
            ),
            2.0
        )

        sx = model["grid"]["sx"]
        sy = model["grid"]["sy"]

        beam_load_x = (
            dl + ll
        ) * sy

        beam_load_y = (
            dl + ll
        ) * sx

        mux = (
            beam_load_x *
            sx ** 2 / 8
        )

        muy = (
            beam_load_y *
            sy ** 2 / 8
        )

        vu_x = (
            beam_load_x *
            sx / 2
        )

        vu_y = (
            beam_load_y *
            sy / 2
        )

        total_area = (
            (model["grid"]["nx"] - 1)
            * sx
            *
            (model["grid"]["ny"] - 1)
            * sy
        )

        total_gravity = (
            dl + ll
        ) * total_area

        result = {
            "beam_line_load_x": beam_load_x,
            "beam_line_load_y": beam_load_y,
            "beam_moment_x": mux,
            "beam_moment_y": muy,
            "beam_shear_x": vu_x,
            "beam_shear_y": vu_y,
            "total_floor_area": total_area,
            "total_gravity_load": total_gravity
        }

        st.session_state.analysis_results = result

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Mx",
            f"{mux:.2f} kNm"
        )

        c2.metric(
            "Vx",
            f"{vu_x:.2f} kN"
        )

        c3.metric(
            "Gravity Load",
            f"{total_gravity:.2f} kN"
        )

        st.warning(
            "Preliminary gravity framework only."
        )


# ============================================================
# BEAM DESIGN
# ============================================================

elif module == "🧮 RCC Beam Design":

    st.subheader(
        "🧮 RCC Beam Design"
    )

    analysis = st.session_state.get(
        "analysis_results",
        {}
    )

    b = st.number_input(
        "Beam Width b (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Overall Depth D (mm)",
        200,
        1500,
        450
    )

    cover = st.number_input(
        "Cover (mm)",
        15,
        100,
        40
    )

    stirrup = st.number_input(
        "Stirrup Diameter (mm)",
        6,
        16,
        8
    )

    main_bar = st.number_input(
        "Main Bar Diameter (mm)",
        8,
        40,
        16
    )

    Mu = st.number_input(
        "Mu (kNm)",
        0.0,
        5000.0,
        safe_float(
            analysis.get(
                "beam_moment_x",
                50
            ),
            50
        )
    )

    Vu = st.number_input(
        "Vu (kN)",
        0.0,
        2000.0,
        safe_float(
            analysis.get(
                "beam_shear_x",
                50
            ),
            50
        )
    )

    fy = 500.0

    d = (
        D -
        cover -
        stirrup -
        main_bar / 2
    )

    Ast_req = (
        Mu * 1e6 /
        (
            0.87 *
            fy *
            max(
                0.9 * d,
                1
            )
        )
    )

    Ast_min = (
        0.85 *
        b *
        d /
        fy
    )

    Ast_design = max(
        Ast_req,
        Ast_min
    )

    n_bars = max(
        2,
        math.ceil(
            Ast_design /
            bar_area(main_bar)
        )
    )

    Ast_prov = (
        n_bars *
        bar_area(main_bar)
    )

    status = (
        "PASS"
        if Ast_prov >= Ast_design
        else "REVIEW"
    )

    st.metric(
        "Required Ast",
        f"{Ast_design:.0f} mm²"
    )

    st.metric(
        "Provided Ast",
        f"{Ast_prov:.0f} mm²"
    )

    status_badge(status)

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "stirrup": stirrup,
        "main_bar": main_bar,
        "Mu": Mu,
        "Vu": Vu,
        "Ast_required": Ast_design,
        "Ast_provided": Ast_prov,
        "main_bars": n_bars,
        "status": status
    }


# ============================================================
# SLAB DESIGN
# ============================================================

elif module == "🧱 RCC Slab Design":

    st.subheader(
        "🧱 RCC Slab Design"
    )

    lx = st.number_input(
        "Short Span Lx (m)",
        1.0,
        15.0,
        4.0
    )

    ly = st.number_input(
        "Long Span Ly (m)",
        1.0,
        20.0,
        4.0
    )

    thickness = st.number_input(
        "Slab Thickness (mm)",
        100,
        400,
        125
    )

    cover = st.number_input(
        "Cover (mm)",
        10,
        50,
        20
    )

    bar = st.number_input(
        "Trial Bar (mm)",
        8,
        20,
        10
    )

    load = st.session_state.get(
        "load_data",
        {}
    )

    dl = safe_float(
        load.get(
            "basic_dl",
            2.625
        ),
        2.625
    )

    ll = safe_float(
        load.get(
            "live_load",
            2.0
        ),
        2.0
    )

    wu = 1.5 * (
        dl + ll
    )

    if ly / lx >= 2:

        slab_type = "One-way"

        mux = (
            wu *
            lx ** 2 /
            8
        )

        muy = 0

    else:

        slab_type = "Two-way"

        mux = (
            wu *
            lx ** 2 /
            8
        )

        muy = (
            wu *
            ly ** 2 /
            8
        )

    d = (
        thickness -
        cover -
        bar / 2
    )

    fy = 500.0

    ast_x = (
        mux * 1e6 /
        (
            0.87 *
            fy *
            max(
                0.9 * d,
                1
            )
        )
    )

    ast_y = (
        muy * 1e6 /
        (
            0.87 *
            fy *
            max(
                0.9 * d,
                1
            )
        )
        if muy > 0
        else 0
    )

    st.info(
        "Slab type: " +
        slab_type
    )

    st.metric(
        "Factored Load",
        f"{wu:.2f} kN/m²"
    )

    st.metric(
        "Required X Steel",
        f"{ast_x:.0f} mm²/m"
    )

    st.session_state.slab_design = {
        "lx": lx,
        "ly": ly,
        "thickness": thickness,
        "cover": cover,
        "bar": bar,
        "type": slab_type,
        "factored_load": wu,
        "Mux": mux,
        "Muy": muy,
        "Ast_x": ast_x,
        "Ast_y": ast_y
    }


# ============================================================
# COLUMN DESIGN
# ============================================================

elif module == "🏛️ RCC Column Design":

    st.subheader(
        "🏛️ RCC Column Design"
    )

    b = st.number_input(
        "Column Width (mm)",
        200,
        1500,
        300
    )

    D = st.number_input(
        "Column Depth (mm)",
        200,
        1500,
        300
    )

    cover = st.number_input(
        "Cover (mm)",
        20,
        100,
        40
    )

    bar = st.number_input(
        "Longitudinal Bar (mm)",
        8,
        40,
        16
    )

    Pu = st.number_input(
        "Pu (kN)",
        0.0,
        10000.0,
        500.0
    )

    Mux = st.number_input(
        "Mux (kNm)",
        0.0,
        3000.0,
        50.0
    )

    Muy = st.number_input(
        "Muy (kNm)",
        0.0,
        3000.0,
        50.0
    )

    L = st.number_input(
        "Unsupported Length (m)",
        2.0,
        15.0,
        3.0
    )

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    fck = 25.0
    fy = 500.0

    required_steel = max(
        Ast_min,
        (
            Pu * 1000 -
            0.4 *
            fck *
            Ag
        ) /
        (
            0.67 *
            fy
        )
    )

    n_bars = max(
        4,
        math.ceil(
            required_steel /
            bar_area(bar)
        )
    )

    Ast_prov = (
        n_bars *
        bar_area(bar)
    )

    steel_percent = (
        Ast_prov /
        Ag *
        100
    )

    slenderness = (
        L * 1000 /
        min(b, D)
    )

    status = "PASS"

    if steel_percent > 6:
        status = "REVIEW"

    if slenderness > 12:
        status = "REVIEW"

    st.metric(
        "Required Steel",
        f"{required_steel:.0f} mm²"
    )

    st.metric(
        "Provided Steel",
        f"{Ast_prov:.0f} mm²"
    )

    st.metric(
        "Steel %",
        f"{steel_percent:.2f}%"
    )

    status_badge(status)

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "bar": bar,
        "Pu": Pu,
        "Mux": Mux,
        "Muy": Muy,
        "Ast_required": required_steel,
        "Ast_provided": Ast_prov,
        "longitudinal_bars": n_bars,
        "steel_percent": steel_percent,
        "slenderness": slenderness,
        "status": status
    }


# ============================================================
# FOUNDATION DESIGN
# ============================================================

elif module == "🟫 Foundation Design":

    st.subheader(
        "🟫 Foundation Design"
    )

    project = get_project()

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        1000.0,
        safe_float(
            project.get("sbc", 150),
            150
        )
    )

    Pu_service = st.number_input(
        "Service Column Load (kN)",
        0.0,
        20000.0,
        500.0
    )

    Pu_factored = st.number_input(
        "Factored Column Load (kN)",
        0.0,
        30000.0,
        750.0
    )

    footing_L = st.number_input(
        "Footing Length (m)",
        0.5,
        10.0,
        2.0
    )

    footing_B = st.number_input(
        "Footing Width (m)",
        0.5,
        10.0,
        2.0
    )

    footing_D = st.number_input(
        "Footing Depth (mm)",
        200,
        1500,
        450
    )

    required_area = (
        Pu_service /
        sbc
    )

    provided_area = (
        footing_L *
        footing_B
    )

    q_service = (
        Pu_service /
        provided_area
    )

    q_factored = (
        Pu_factored /
        provided_area
    )

    status = (
        "PASS"
        if provided_area >= required_area
        else "REVIEW"
    )

    st.metric(
        "Required Area",
        f"{required_area:.2f} m²"
    )

    st.metric(
        "Provided Area",
        f"{provided_area:.2f} m²"
    )

    st.metric(
        "Service Pressure",
        f"{q_service:.2f} kN/m²"
    )

    status_badge(status)

    st.session_state.foundation_design = {
        "sbc": sbc,
        "Pu_service": Pu_service,
        "Pu_factored": Pu_factored,
        "L": footing_L,
        "B": footing_B,
        "D": footing_D,
        "required_area": required_area,
        "provided_area": provided_area,
        "q_service": q_service,
        "q_factored": q_factored,
        "status": status
    }


# ============================================================
# SAFETY QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.subheader(
        "🛡️ Structural Safety & QC"
    )

    checks = []

    checks.append({
        "Category": "Project",
        "Check": "Project data",
        "Status": (
            "PASS"
            if get_project()
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Model",
        "Check": "Structural model",
        "Status": (
            "PASS"
            if get_model()
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Analysis",
        "Check": "Analysis result",
        "Status": (
            "PASS"
            if st.session_state.get(
                "analysis_results"
            )
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Design",
        "Check": "Beam design",
        "Status": (
            "PASS"
            if st.session_state.get(
                "beam_design"
            )
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Design",
        "Check": "Slab design",
        "Status": (
            "PASS"
            if st.session_state.get(
                "slab_design"
            )
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Design",
        "Check": "Column design",
        "Status": (
            "PASS"
            if st.session_state.get(
                "column_design"
            )
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Design",
        "Check": "Foundation design",
        "Status": (
            "PASS"
            if st.session_state.get(
                "foundation_design"
            )
            else "MISSING"
        )
    })

    checks.append({
        "Category": "Analysis",
        "Check": "FEM / modal / seismic",
        "Status": "REVIEW"
    })

    checks.append({
        "Category": "Analysis",
        "Check": "P-Delta",
        "Status": "REVIEW"
    })

    checks.append({
        "Category": "Construction",
        "Check": "Engineer approval",
        "Status": "REVIEW"
    })

    df = pd.DataFrame(checks)

    st.dataframe(
        df,
        use_container_width=True
    )

    if (
        "FAIL" in df["Status"].values
        or
        "MISSING" in df["Status"].values
    ):
        st.error(
            "🔴 Overall Status: RED"
        )

    elif "REVIEW" in df["Status"].values:

        st.warning(
            "🟠 Overall Status: AMBER"
        )

    else:

        st.success(
            "🟢 Overall Status: GREEN"
        )

    st.session_state.safety_qc = {
        "checks": checks,
        "overall": "AMBER"
    }


# ============================================================
# STRUCTURAL DRAWINGS
# ============================================================

elif module == "📐 Structural Drawings":

    st.subheader(
        "📐 Structural Drawing & Auto-Drawing"
    )

    model = get_model()
    project = get_project()

    if not model:

        st.warning(
            "Generate Structural Model first."
        )

    else:

        grid = model.get(
            "grid",
            {}
        )

        nx = safe_int(
            grid.get("nx", 4),
            4
        )

        ny = safe_int(
            grid.get("ny", 4),
            4
        )

        sx = safe_float(
            grid.get("sx", 4),
            4
        )

        sy = safe_float(
            grid.get("sy", 4),
            4
        )

        st.metric(
            "Overall X",
            f"{(nx - 1) * sx:.2f} m"
        )

        st.metric(
            "Overall Y",
            f"{(ny - 1) * sy:.2f} m"
        )

        st.info(
            "BUILD 12 drawing framework is preserved."
        )

        drawing_data = {
            "firm":
                "RAZA CONSULTANCY ASSOCIATES",
            "office":
                "SHIVPUR VARANASI",
            "project":
                project.get(
                    "project_name",
                    "RAZA PROJECT"
                ),
            "grid":
                grid
        }

        st.session_state.drawing_data = drawing_data

        st.download_button(
            "⬇️ Download Drawing Data",
            data=save_json(
                drawing_data
            ),
            file_name="drawing_data_BUILD13.json",
            mime="application/json"
        )


# ============================================================
# BUILD 13 - BBS & REINFORCEMENT
# ============================================================

elif module == "📋 BBS & Reinforcement":

    st.subheader(
        "📋 BUILD 13 — BBS & Reinforcement Detailing Engine"
    )

    project = get_project()

    st.info(
        "BBS generates preliminary bar marks, quantities, "
        "cutting lengths and steel weights. "
        "Final bar shapes/laps/hooks/development lengths "
        "must be verified from approved structural drawings."
    )

    # --------------------------------------------------------
    # PROJECT INFO
    # --------------------------------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:
        project_name = st.text_input(
            "Project",
            project.get(
                "project_name",
                "RAZA PROJECT"
            )
        )

    with c2:
        floor_name = st.text_input(
            "Floor / Level",
            "Typical Floor"
        )

    with c3:
        bbs_date = st.date_input(
            "BBS Date"
        )

    st.markdown("---")

    # --------------------------------------------------------
    # ELEMENT TYPE
    # --------------------------------------------------------

    st.markdown(
        "### 1. Reinforcement Element"
    )

    element_type = st.selectbox(
        "Element Type",
        [
            "Beam",
            "Slab",
            "Column",
            "Footing",
            "Staircase",
            "Other"
        ]
    )

    # --------------------------------------------------------
    # GENERAL BAR DATA
    # --------------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        bar_mark = st.text_input(
            "Bar Mark",
            "B1-01"
        )

    with c2:

        bar_dia = st.selectbox(
            "Bar Diameter (mm)",
            [
                8,
                10,
                12,
                16,
                20,
                25,
                28,
                32,
                36,
                40
            ],
            index=2
        )

    with c3:

        quantity = st.number_input(
            "Number of Bars",
            1,
            10000,
            4
        )

    with c4:

        shape_code = st.selectbox(
            "Shape",
            [
                "Straight",
                "L-Bar",
                "U-Bar",
                "Crank",
                "Stirrup",
                "Closed Tie"
            ]
        )

    # --------------------------------------------------------
    # CUTTING LENGTH
    # --------------------------------------------------------

    st.markdown(
        "### 2. Bar Dimensions"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        A = st.number_input(
            "A Dimension (mm)",
            0,
            30000,
            4000
        )

    with c2:

        B = st.number_input(
            "B Dimension (mm)",
            0,
            30000,
            0
        )

    with c3:

        C = st.number_input(
            "C Dimension (mm)",
            0,
            30000,
            0
        )

    c1, c2, c3 = st.columns(3)

    with c1:

        D = st.number_input(
            "D Dimension (mm)",
            0,
            30000,
            0
        )

    with c2:

        E = st.number_input(
            "E Dimension (mm)",
            0,
            30000,
            0
        )

    with c3:

        F = st.number_input(
            "F Dimension (mm)",
            0,
            30000,
            0
        )

    # --------------------------------------------------------
    # HOOK / BEND ALLOWANCE
    # --------------------------------------------------------

    st.markdown(
        "### 3. Bend / Hook Parameters"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        start_hook = st.number_input(
            "Start Hook / Extension (mm)",
            0,
            2000,
            0
        )

    with c2:

        end_hook = st.number_input(
            "End Hook / Extension (mm)",
            0,
            2000,
            0
        )

    with c3:

        bend_allowance = st.number_input(
            "Additional Bend Allowance (mm)",
            0,
            5000,
            0
        )

    # --------------------------------------------------------
    # CUTTING LENGTH FORMULA
    # --------------------------------------------------------

    straight_length = (
        A +
        B +
        C +
        D +
        E +
        F
    )

    cutting_length = (
        straight_length +
        start_hook +
        end_hook +
        bend_allowance
    )

    cutting_length_m = (
        cutting_length / 1000
    )

    total_length_m = (
        cutting_length_m *
        quantity
    )

    weight_per_m = unit_weight(
        bar_dia
    )

    total_weight = (
        total_length_m *
        weight_per_m
    )

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    st.markdown(
        "### 4. BBS Result"
    )

    r1, r2, r3, r4 = st.columns(4)

    r1.metric(
        "Cutting Length",
        f"{cutting_length:.0f} mm"
    )

    r2.metric(
        "Total Length",
        f"{total_length_m:.2f} m"
    )

    r3.metric(
        "Unit Weight",
        f"{weight_per_m:.3f} kg/m"
    )

    r4.metric(
        "Total Weight",
        f"{total_weight:.2f} kg"
    )

    # --------------------------------------------------------
    # ADD BAR
    # --------------------------------------------------------

    if st.button(
        "➕ Add Bar to BBS"
    ):

        row = {
            "Bar Mark": bar_mark,
            "Element": element_type,
            "Level": floor_name,
            "Shape": shape_code,
            "Dia (mm)": int(bar_dia),
            "Qty": int(quantity),
            "A (mm)": int(A),
            "B (mm)": int(B),
            "C (mm)": int(C),
            "D (mm)": int(D),
            "E (mm)": int(E),
            "F (mm)": int(F),
            "Hook/Ext. (mm)": int(
                start_hook +
                end_hook
            ),
            "Bend Allowance (mm)": int(
                bend_allowance
            ),
            "Cut Length (mm)": round(
                cutting_length,
                0
            ),
            "Total Length (m)": round(
                total_length_m,
                3
            ),
            "Unit Weight (kg/m)": round(
                weight_per_m,
                3
            ),
            "Total Weight (kg)": round(
                total_weight,
                3
            )
        }

        if not st.session_state.bbs_data:

            st.session_state.bbs_data = {
                "project":
                    project_name,
                "floor":
                    floor_name,
                "rows": []
            }

        st.session_state.bbs_data[
            "rows"
        ].append(row)

        st.success(
            f"{bar_mark} added to BBS."
        )

    # --------------------------------------------------------
    # BBS TABLE
    # --------------------------------------------------------

    bbs_data = st.session_state.get(
        "bbs_data",
        {}
    )

    rows = bbs_data.get(
        "rows",
        []
    )

    if rows:

        st.markdown(
            "## 5. Current BBS"
        )

        bbs_df = pd.DataFrame(
            rows
        )

        st.dataframe(
            bbs_df,
            use_container_width=True
        )

        # ----------------------------------------------------
        # SUMMARY BY DIAMETER
        # ----------------------------------------------------

        st.markdown(
            "### Steel Summary by Diameter"
        )

        summary = (
            bbs_df
            .groupby("Dia (mm)")
            .agg(
                Bars=(
                    "Qty",
                    "sum"
                ),
                Length_m=(
                    "Total Length (m)",
                    "sum"
                ),
                Weight_kg=(
                    "Total Weight (kg)",
                    "sum"
                )
            )
            .reset_index()
        )

        summary[
            "Length_m"
        ] = summary[
            "Length_m"
        ].round(2)

        summary[
            "Weight_kg"
        ] = summary[
            "Weight_kg"
        ].round(2)

        st.dataframe(
            summary,
            use_container_width=True
        )

        # ----------------------------------------------------
        # TOTAL STEEL
        # ----------------------------------------------------

        total_bars = bbs_df[
            "Qty"
        ].sum()

        total_length = bbs_df[
            "Total Length (m)"
        ].sum()

        total_weight = bbs_df[
            "Total Weight (kg)"
        ].sum()

        t1, t2, t3 = st.columns(3)

        t1.metric(
            "Total Bars",
            f"{total_bars:.0f}"
        )

        t2.metric(
            "Total Length",
            f"{total_length:.2f} m"
        )

        t3.metric(
            "Total Steel",
            f"{total_weight:.2f} kg"
        )

        st.metric(
            "Total Steel",
            f"{total_weight / 1000:.3f} tonnes"
        )

        # ----------------------------------------------------
        # DOWNLOAD CSV
        # ----------------------------------------------------

        csv_data = bbs_df.to_csv(
            index=False
        ).encode(
            "utf-8"
        )

        st.download_button(
            "⬇️ Download BBS CSV",
            data=csv_data,
            file_name=(
                "RAZA_BBS_BUILD13.csv"
            ),
            mime="text/csv"
        )

        # ----------------------------------------------------
        # DOWNLOAD EXCEL
        # ----------------------------------------------------

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            bbs_df.to_excel(
                writer,
                sheet_name="BBS",
                index=False
            )

            summary.to_excel(
                writer,
                sheet_name="Steel Summary",
                index=False
            )

        excel_buffer.seek(0)

        st.download_button(
            "⬇️ Download BBS Excel",
            data=excel_buffer.getvalue(),
            file_name=(
                "RAZA_BBS_BUILD13.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        )

        # ----------------------------------------------------
        # JSON
        # ----------------------------------------------------

        st.download_button(
            "⬇️ Download BBS JSON",
            data=save_json(
                bbs_data
            ),
            file_name=(
                "RAZA_BBS_BUILD13.json"
            ),
            mime="application/json"
        )

        # ----------------------------------------------------
        # CLEAR BBS
        # ----------------------------------------------------

        if st.button(
            "🗑️ Clear All BBS Data"
        ):

            st.session_state.bbs_data = {}

            st.rerun()

    else:

        st.info(
            "No bars added yet. "
            "Enter bar details and click "
            "'Add Bar to BBS'."
        )

    # --------------------------------------------------------
    # AUTOMATIC DESIGN LINK
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown(
        "## 6. Design Data Integration"
    )

    beam = st.session_state.get(
        "beam_design",
        {}
    )

    slab = st.session_state.get(
        "slab_design",
        {}
    )

    column = st.session_state.get(
        "column_design",
        {}
    )

    foundation = st.session_state.get(
        "foundation_design",
        {}
    )

    integration_df = pd.DataFrame({
        "Element": [
            "Beam",
            "Slab",
            "Column",
            "Foundation"
        ],
        "Design Data Available": [
            "YES" if beam else "NO",
            "YES" if slab else "NO",
            "YES" if column else "NO",
            "YES" if foundation else "NO"
        ]
    })

    st.dataframe(
        integration_df,
        use_container_width=True
    )

    st.info(
        "BUILD 14 will use these design outputs "
        "for automated BOQ and quantity generation."
    )

    # --------------------------------------------------------
    # ENGINEERING WARNING
    # --------------------------------------------------------

    st.warning(
        "⚠️ BBS is a preliminary automated schedule. "
        "Actual cutting length must account for approved bar "
        "shape, bends, hooks, anchorage, development length, "
        "lap locations, curtailment and detailing requirements. "
        "Final BBS must be checked against approved structural "
        "drawings and applicable IS requirements."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "RAZA STRUCTURAL AUTOMATION • BUILD 13 • "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.caption(
    "Automated engineering framework. "
    "Final structural design and construction documents "
    "require qualified structural engineer review and approval."
    )
