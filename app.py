import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 14 - BOQ & QUANTITY ESTIMATION ENGINE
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
    "bbs_data": {},
    "boq_data": {}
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
    return dia ** 2 / 162


def get_project():
    return st.session_state.get("project", {})


def get_model():
    return st.session_state.get(
        "structural_model",
        {}
    )


def money(value):
    return f"₹{value:,.2f}"


# ============================================================
# HEADER
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)
st.caption(
    "BUILD 14 • BOQ & Quantity Estimation Engine"
)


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
        "📋 BBS & Reinforcement",
        "📦 BOQ & Quantity"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if module == "🏠 Dashboard":

    st.subheader(
        "RAZA STRUCTURAL AUTOMATION"
    )

    project = get_project()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Project",
        project.get(
            "project_name",
            "Not Defined"
        )
    )

    c2.metric(
        "Storeys",
        project.get(
            "storeys",
            "—"
        )
    )

    c3.metric(
        "Concrete",
        project.get(
            "concrete",
            "—"
        )
    )

    c4.metric(
        "Steel",
        project.get(
            "steel",
            "—"
        )
    )

    st.markdown("---")

    st.subheader(
        "Engineering Workflow"
    )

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
        "14. BOQ & Quantity",
        "15. Final Structural Report",
        "16. DXF/DWG"
    ]

    for item in steps:
        st.write("• " + item)

    st.info(
        "BUILD 14 adds automated preliminary "
        "BOQ, quantity and cost estimation."
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📁 Project":

    st.subheader(
        "📁 Project Input & Summary"
    )

    project = get_project()

    with st.form("project_form"):

        project_name = st.text_input(
            "Project Name",
            project.get(
                "project_name",
                ""
            )
        )

        client = st.text_input(
            "Client",
            project.get(
                "client",
                ""
            )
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
            1,
            50,
            safe_int(
                project.get(
                    "storeys",
                    2
                ),
                2
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0,
            8.0,
            safe_float(
                project.get(
                    "floor_height",
                    3.0
                ),
                3.0
            )
        )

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
                "Exposure",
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
                "SBC (kN/m²)",
                25.0,
                1000.0,
                safe_float(
                    project.get(
                        "sbc",
                        150
                    ),
                    150
                )
            )

            water_table = st.number_input(
                "Water Table Depth (m)",
                0.0,
                100.0,
                safe_float(
                    project.get(
                        "water_table",
                        5
                    ),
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
            [
                "II",
                "III",
                "IV",
                "V"
            ]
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
            "building_height":
                storeys * floor_height,
            "concrete": concrete,
            "steel": steel,
            "exposure": exposure,
            "soil": soil,
            "sbc": sbc,
            "water_table": water_table,
            "foundation": foundation,
            "seismic_zone": seismic_zone,
            "structural_system":
                structural_system
        }

        st.success(
            "Project saved successfully."
        )

    if project:

        st.json(project)

        st.download_button(
            "⬇️ Download Project JSON",
            data=save_json(project),
            file_name="project_BUILD14.json",
            mime="application/json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.subheader(
        "🧱 Material Database"
    )

    concrete_df = pd.DataFrame({
        "Grade":
            ["M20", "M25", "M30", "M35",
             "M40", "M45", "M50"],
        "fck (MPa)":
            [20, 25, 30, 35, 40, 45, 50]
    })

    steel_df = pd.DataFrame({
        "Grade":
            ["Fe415", "Fe415D", "Fe500",
             "Fe500D", "Fe550", "Fe550D",
             "Fe600"],
        "fy (MPa)":
            [415, 415, 500, 500, 550, 550, 600]
    })

    st.dataframe(
        concrete_df,
        use_container_width=True
    )

    st.dataframe(
        steel_df,
        use_container_width=True
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⬇️ Load Engine":

    st.subheader(
        "⬇️ Load Engine"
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

        ceiling = st.number_input(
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

    slab_sw = (
        25 *
        slab_thickness /
        1000
    )

    wall_load = (
        20 *
        wall_thickness /
        1000 *
        wall_height
    )

    dl = (
        slab_sw +
        floor_finish +
        ceiling
    )

    st.metric(
        "Slab Self Weight",
        f"{slab_sw:.2f} kN/m²"
    )

    st.metric(
        "Dead Load",
        f"{dl:.2f} kN/m²"
    )

    st.metric(
        "Wall Load",
        f"{wall_load:.2f} kN/m"
    )

    st.session_state.load_data = {
        "slab_self_weight": slab_sw,
        "floor_finish": floor_finish,
        "ceiling_plaster": ceiling,
        "live_load": live_load,
        "wall_load_per_m": wall_load,
        "basic_dl": dl
    }


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏗️ Structural Model":

    st.subheader(
        "🏗️ Structural Model Engine"
    )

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
                get_project().get(
                    "storeys",
                    2
                ),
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
            "Column Size",
            "300x300 mm"
        )

        beam_size = st.text_input(
            "Beam Size",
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

        for level in range(
            storeys + 1
        ):

            for j in range(ny):

                for i in range(nx):

                    nodes.append({
                        "id": node_id,
                        "x": i * sx,
                        "y": j * sy,
                        "z": level * floor_h,
                        "level": level,
                        "grid_x": i + 1,
                        "grid_y": j + 1
                    })

                    node_id += 1

        def node_at(
            level,
            i,
            j
        ):
            return (
                level * nx * ny
                + j * nx
                + i
                + 1
            )

        mid = 1

        for level in range(storeys):

            for j in range(ny):

                for i in range(nx):

                    columns.append({
                        "id": f"C{mid}",
                        "i":
                            node_at(
                                level,
                                i,
                                j
                            ),
                        "j":
                            node_at(
                                level + 1,
                                i,
                                j
                            ),
                        "size":
                            column_size,
                        "level":
                            level + 1
                    })

                    mid += 1

        bid = 1

        for level in range(
            1,
            storeys + 1
        ):

            for j in range(ny):

                for i in range(nx - 1):

                    beams.append({
                        "id": f"BX{bid}",
                        "i":
                            node_at(
                                level,
                                i,
                                j
                            ),
                        "j":
                            node_at(
                                level,
                                i + 1,
                                j
                            ),
                        "size":
                            beam_size,
                        "direction":
                            "X",
                        "level":
                            level
                    })

                    bid += 1

            for i in range(nx):

                for j in range(ny - 1):

                    beams.append({
                        "id": f"BY{bid}",
                        "i":
                            node_at(
                                level,
                                i,
                                j
                            ),
                        "j":
                            node_at(
                                level,
                                i,
                                j + 1
                            ),
                        "size":
                            beam_size,
                        "direction":
                            "Y",
                        "level":
                            level
                    })

                    bid += 1

        sid = 1

        for level in range(
            1,
            storeys + 1
        ):

            for j in range(ny - 1):

                for i in range(nx - 1):

                    slabs.append({
                        "id": f"S{sid}",
                        "level": level,
                        "lx": sx,
                        "ly": sy
                    })

                    sid += 1

        for j in range(ny):

            for i in range(nx):

                supports.append({
                    "node":
                        node_at(
                            0,
                            i,
                            j
                        ),
                    "type":
                        "FIXED"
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

        a, b, c, d = st.columns(4)

        a.metric(
            "Nodes",
            len(model["nodes"])
        )

        b.metric(
            "Columns",
            len(model["columns"])
        )

        c.metric(
            "Beams",
            len(model["beams"])
        )

        d.metric(
            "Slabs",
            len(model["slabs"])
        )


# ============================================================
# ANALYSIS
# ============================================================

elif module == "📊 Analysis Engine":

    st.subheader(
        "📊 Preliminary Analysis"
    )

    model = get_model()
    load = st.session_state.get(
        "load_data",
        {}
    )

    if not model:

        st.warning(
            "Generate structural model first."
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
                2
            ),
            2
        )

        sx = model["grid"]["sx"]
        sy = model["grid"]["sy"]

        wx = (
            dl + ll
        ) * sy

        wy = (
            dl + ll
        ) * sx

        mx = (
            wx *
            sx ** 2 /
            8
        )

        my = (
            wy *
            sy ** 2 /
            8
        )

        vx = (
            wx *
            sx /
            2
        )

        vy = (
            wy *
            sy /
            2
        )

        st.session_state.analysis_results = {
            "beam_line_load_x": wx,
            "beam_line_load_y": wy,
            "beam_moment_x": mx,
            "beam_moment_y": my,
            "beam_shear_x": vx,
            "beam_shear_y": vy
        }

        a, b, c = st.columns(3)

        a.metric(
            "Mx",
            f"{mx:.2f} kNm"
        )

        b.metric(
            "Vx",
            f"{vx:.2f} kN"
        )

        c.metric(
            "DL + LL",
            f"{dl + ll:.2f} kN/m²"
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
        "Beam Width (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Beam Depth (mm)",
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
        "Stirrup Dia (mm)",
        6,
        16,
        8
    )

    main_bar = st.number_input(
        "Main Bar Dia (mm)",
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

    fy = 500

    d_eff = (
        D -
        cover -
        stirrup -
        main_bar / 2
    )

    ast = (
        Mu * 1e6 /
        (
            0.87 *
            fy *
            max(
                0.9 * d_eff,
                1
            )
        )
    )

    ast_min = (
        0.85 *
        b *
        d_eff /
        fy
    )

    ast_req = max(
        ast,
        ast_min
    )

    n = max(
        2,
        math.ceil(
            ast_req /
            bar_area(main_bar)
        )
    )

    ast_prov = (
        n *
        bar_area(main_bar)
    )

    st.metric(
        "Required Ast",
        f"{ast_req:.0f} mm²"
    )

    st.metric(
        "Provided Ast",
        f"{ast_prov:.0f} mm²"
    )

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "stirrup": stirrup,
        "main_bar": main_bar,
        "main_bars": n,
        "Ast_required": ast_req,
        "Ast_provided": ast_prov
    }


# ============================================================
# SLAB DESIGN
# ============================================================

elif module == "🧱 RCC Slab Design":

    st.subheader(
        "🧱 RCC Slab Design"
    )

    lx = st.number_input(
        "Lx (m)",
        1.0,
        15.0,
        4.0
    )

    ly = st.number_input(
        "Ly (m)",
        1.0,
        20.0,
        4.0
    )

    thickness = st.number_input(
        "Thickness (mm)",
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
            2
        ),
        2
    )

    wu = 1.5 * (
        dl + ll
    )

    mx = (
        wu *
        lx ** 2 /
        8
    )

    d_eff = (
        thickness -
        cover -
        bar / 2
    )

    ast = (
        mx * 1e6 /
        (
            0.87 *
            500 *
            max(
                0.9 * d_eff,
                1
            )
        )
    )

    st.metric(
        "Factored Load",
        f"{wu:.2f} kN/m²"
    )

    st.metric(
        "Ast X",
        f"{ast:.0f} mm²/m"
    )

    st.session_state.slab_design = {
        "lx": lx,
        "ly": ly,
        "thickness": thickness,
        "cover": cover,
        "bar": bar,
        "Ast_x": ast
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

    Ag = b * D
    ast_min = 0.008 * Ag

    required = max(
        ast_min,
        (
            Pu * 1000 -
            0.4 *
            25 *
            Ag
        ) /
        (
            0.67 *
            500
        )
    )

    n = max(
        4,
        math.ceil(
            required /
            bar_area(bar)
        )
    )

    provided = (
        n *
        bar_area(bar)
    )

    st.metric(
        "Required Steel",
        f"{required:.0f} mm²"
    )

    st.metric(
        "Provided Steel",
        f"{provided:.0f} mm²"
    )

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "bar": bar,
        "longitudinal_bars": n,
        "Ast_required": required,
        "Ast_provided": provided
    }


# ============================================================
# FOUNDATION
# ============================================================

elif module == "🟫 Foundation Design":

    st.subheader(
        "🟫 Foundation Design"
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        1000.0,
        safe_float(
            get_project().get(
                "sbc",
                150
            ),
            150
        )
    )

    load = st.number_input(
        "Service Column Load (kN)",
        0.0,
        20000.0,
        500.0
    )

    L = st.number_input(
        "Footing L (m)",
        0.5,
        10.0,
        2.0
    )

    B = st.number_input(
        "Footing B (m)",
        0.5,
        10.0,
        2.0
    )

    D = st.number_input(
        "Depth (mm)",
        200,
        1500,
        450
    )

    required_area = (
        load /
        sbc
    )

    provided_area = (
        L *
        B
    )

    pressure = (
        load /
        provided_area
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
        "Pressure",
        f"{pressure:.2f} kN/m²"
    )

    st.session_state.foundation_design = {
        "sbc": sbc,
        "Pu_service": load,
        "L": L,
        "B": B,
        "D": D,
        "required_area": required_area,
        "provided_area": provided_area,
        "q_service": pressure
    }


# ============================================================
# SAFETY QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.subheader(
        "🛡️ Structural Safety & QC"
    )

    checks = [
        {
            "Check": "Project",
            "Status":
                "PASS"
                if get_project()
                else "MISSING"
        },
        {
            "Check": "Structural Model",
            "Status":
                "PASS"
                if get_model()
                else "MISSING"
        },
        {
            "Check": "Analysis",
            "Status":
                "PASS"
                if st.session_state.get(
                    "analysis_results"
                )
                else "MISSING"
        },
        {
            "Check": "BBS",
            "Status":
                "PASS"
                if st.session_state.get(
                    "bbs_data"
                )
                else "REVIEW"
        },
        {
            "Check": "BOQ",
            "Status": "REVIEW"
        },
        {
            "Check": "FEM / Seismic",
            "Status": "REVIEW"
        },
        {
            "Check": "Engineer Approval",
            "Status": "REVIEW"
        }
    ]

    df = pd.DataFrame(
        checks
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    st.warning(
        "Automated QC is preliminary only."
    )


# ============================================================
# STRUCTURAL DRAWINGS
# ============================================================

elif module == "📐 Structural Drawings":

    st.subheader(
        "📐 Structural Drawing Engine"
    )

    model = get_model()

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
            grid.get(
                "nx",
                4
            ),
            4
        )

        ny = safe_int(
            grid.get(
                "ny",
                4
            ),
            4
        )

        sx = safe_float(
            grid.get(
                "sx",
                4
            ),
            4
        )

        sy = safe_float(
            grid.get(
                "sy",
                4
            ),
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

        drawing_data = {
            "firm":
                "RAZA CONSULTANCY ASSOCIATES",
            "office":
                "SHIVPUR VARANASI",
            "project":
                get_project().get(
                    "project_name",
                    "RAZA PROJECT"
                ),
            "grid":
                grid
        }

        st.session_state.drawing_data = (
            drawing_data
        )

        st.download_button(
            "⬇️ Download Drawing JSON",
            data=save_json(
                drawing_data
            ),
            file_name=(
                "drawing_data_BUILD14.json"
            ),
            mime="application/json"
        )

        st.info(
            "DXF generation framework from BUILD 12 "
            "remains part of the project workflow."
        )


# ============================================================
# BBS
# ============================================================

elif module == "📋 BBS & Reinforcement":

    st.subheader(
        "📋 BBS & Reinforcement"
    )

    project = get_project()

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

        floor = st.text_input(
            "Floor",
            "Typical Floor"
        )

    with c3:

        element = st.selectbox(
            "Element",
            [
                "Beam",
                "Slab",
                "Column",
                "Footing",
                "Staircase",
                "Other"
            ]
        )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        mark = st.text_input(
            "Bar Mark",
            "B1-01"
        )

    with c2:

        dia = st.selectbox(
            "Dia (mm)",
            [
                8, 10, 12, 16,
                20, 25, 28, 32,
                36, 40
            ],
            index=2
        )

    with c3:

        qty = st.number_input(
            "Quantity",
            1,
            10000,
            4
        )

    with c4:

        length = st.number_input(
            "Cut Length (mm)",
            100,
            30000,
            4000
        )

    total_length = (
        qty *
        length /
        1000
    )

    total_weight = (
        total_length *
        unit_weight(dia)
    )

    st.metric(
        "Total Length",
        f"{total_length:.2f} m"
    )

    st.metric(
        "Total Weight",
        f"{total_weight:.2f} kg"
    )

    if st.button(
        "➕ Add Bar"
    ):

        row = {
            "Bar Mark": mark,
            "Element": element,
            "Level": floor,
            "Dia (mm)": int(dia),
            "Qty": int(qty),
            "Cut Length (mm)": int(length),
            "Total Length (m)":
                round(
                    total_length,
                    3
                ),
            "Unit Weight (kg/m)":
                round(
                    unit_weight(dia),
                    3
                ),
            "Total Weight (kg)":
                round(
                    total_weight,
                    3
                )
        }

        if not st.session_state.bbs_data:

            st.session_state.bbs_data = {
                "project":
                    project_name,
                "rows": []
            }

        st.session_state.bbs_data[
            "rows"
        ].append(row)

        st.success(
            "Bar added."
        )

    rows = st.session_state.bbs_data.get(
        "rows",
        []
    )

    if rows:

        df = pd.DataFrame(
            rows
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        total_steel = df[
            "Total Weight (kg)"
        ].sum()

        st.metric(
            "Total Reinforcement",
            f"{total_steel:.2f} kg"
        )

        st.download_button(
            "⬇️ Download BBS CSV",
            data=df.to_csv(
                index=False
            ).encode(
                "utf-8"
            ),
            file_name=(
                "RAZA_BBS_BUILD14.csv"
            ),
            mime="text/csv"
        )

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                sheet_name="BBS",
                index=False
            )

        excel_buffer.seek(0)

        st.download_button(
            "⬇️ Download BBS Excel",
            data=excel_buffer.getvalue(),
            file_name=(
                "RAZA_BBS_BUILD14.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        )


# ============================================================
# BUILD 14 - BOQ
# ============================================================

elif module == "📦 BOQ & Quantity":

    st.subheader(
        "📦 BUILD 14 — BOQ & Quantity Estimation"
    )

    project = get_project()
    model = get_model()

    st.info(
        "This BOQ is a preliminary automated estimate. "
        "Final quantities must be checked against approved "
        "structural and architectural drawings."
    )

    # --------------------------------------------------------
    # PROJECT SETTINGS
    # --------------------------------------------------------

    st.markdown(
        "### 1. Project Quantity Settings"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        boq_project = st.text_input(
            "Project Name",
            project.get(
                "project_name",
                "RAZA PROJECT"
            )
        )

        storeys = st.number_input(
            "Number of Storeys",
            1,
            50,
            safe_int(
                project.get(
                    "storeys",
                    2
                ),
                2
            )
        )

    with c2:

        floor_height = st.number_input(
            "Floor Height (m)",
            2.5,
            6.0,
            safe_float(
                project.get(
                    "floor_height",
                    3
                ),
                3
            )
        )

        slab_thickness = st.number_input(
            "Slab Thickness (mm)",
            100,
            400,
            125
        )

    with c3:

        beam_size = st.text_input(
            "Beam Size",
            model.get(
                "beam_size",
                "230x450 mm"
            )
        )

        column_size = st.text_input(
            "Column Size",
            model.get(
                "column_size",
                "300x300 mm"
            )
        )

    # --------------------------------------------------------
    # AREA
    # --------------------------------------------------------

    st.markdown(
        "### 2. Floor Area"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        floor_area = st.number_input(
            "Typical Floor Area (m²)",
            10.0,
            100000.0,
            100.0
        )

    with c2:

        plinth_area = st.number_input(
            "Plinth / Ground Area (m²)",
            10.0,
            100000.0,
            floor_area
        )

    with c3:

        wall_area = st.number_input(
            "Net Wall Area (m²)",
            0.0,
            100000.0,
            floor_area * 2.0
        )

    total_floor_area = (
        floor_area *
        storeys
    )

    # --------------------------------------------------------
    # RCC QUANTITY
    # --------------------------------------------------------

    st.markdown(
        "### 3. RCC Quantity"
    )

    # Slab concrete
    slab_concrete = (
        total_floor_area *
        slab_thickness /
        1000
    )

    # Beam quantity from model
    beam_concrete = 0.0

    column_concrete = 0.0

    footing_concrete = 0.0

    if model:

        beams = model.get(
            "beams",
            []
        )

        columns = model.get(
            "columns",
            []
        )

        slabs = model.get(
            "slabs",
            []
        )

        grid = model.get(
            "grid",
            {}
        )

        sx = safe_float(
            grid.get(
                "sx",
                4
            ),
            4
        )

        sy = safe_float(
            grid.get(
                "sy",
                4
            ),
            4
        )

        # Parse beam dimensions
        try:

            parts = (
                beam_size
                .lower()
                .replace(
                    "mm",
                    ""
                )
                .replace(
                    " ",
                    ""
                )
                .split("x")
            )

            beam_b = (
                float(parts[0]) /
                1000
            )

            beam_d = (
                float(parts[1]) /
                1000
            )

        except Exception:

            beam_b = 0.23
            beam_d = 0.45

        beam_length_total = 0.0

        for beam in beams:

            direction = beam.get(
                "direction",
                "X"
            )

            if direction == "X":
                beam_length_total += sx
            else:
                beam_length_total += sy

        beam_concrete = (
            beam_length_total *
            beam_b *
            beam_d
        )

        # Parse column dimensions
        try:

            parts = (
                column_size
                .lower()
                .replace(
                    "mm",
                    ""
                )
                .replace(
                    " ",
                    ""
                )
                .split("x")
            )

            col_b = (
                float(parts[0]) /
                1000
            )

            col_d = (
                float(parts[1]) /
                1000
            )

        except Exception:

            col_b = 0.30
            col_d = 0.30

        column_length_total = 0.0

        for col in columns:

            column_length_total += (
                safe_float(
                    project.get(
                        "floor_height",
                        3
                    ),
                    3
                )
            )

        column_concrete = (
            column_length_total *
            col_b *
            col_d
        )

    # Foundation
    foundation = st.session_state.get(
        "foundation_design",
        {}
    )

    footing_L = safe_float(
        foundation.get(
            "L",
            2
        ),
        2
    )

    footing_B = safe_float(
        foundation.get(
            "B",
            2
        ),
        2
    )

    footing_D = (
        safe_float(
            foundation.get(
                "D",
                450
            ),
            450
        ) / 1000
    )

    footing_count = (
        len(
            model.get(
                "supports",
                []
            )
        )
        if model
        else 0
    )

    footing_concrete = (
        footing_count *
        footing_L *
        footing_B *
        footing_D
    )

    total_rcc = (
        slab_concrete +
        beam_concrete +
        column_concrete +
        footing_concrete
    )

    r1, r2, r3, r4 = st.columns(4)

    r1.metric(
        "Slab RCC",
        f"{slab_concrete:.2f} m³"
    )

    r2.metric(
        "Beam RCC",
        f"{beam_concrete:.2f} m³"
    )

    r3.metric(
        "Column RCC",
        f"{column_concrete:.2f} m³"
    )

    r4.metric(
        "Total RCC",
        f"{total_rcc:.2f} m³"
    )

    # --------------------------------------------------------
    # STEEL FROM BBS
    # --------------------------------------------------------

    st.markdown(
        "### 4. Reinforcement Quantity"
    )

    bbs = st.session_state.get(
        "bbs_data",
        {}
    )

    bbs_rows = bbs.get(
        "rows",
        []
    )

    bbs_steel = 0.0

    if bbs_rows:

        bbs_df = pd.DataFrame(
            bbs_rows
        )

        if "Total Weight (kg)" in bbs_df:

            bbs_steel = safe_float(
                bbs_df[
                    "Total Weight (kg)"
                ].sum(),
                0
            )

    st.metric(
        "BBS Steel",
        f"{bbs_steel:.2f} kg"
    )

    # Preliminary steel percentage
    estimated_steel_from_rcc = (
        total_rcc *
        100
    )

    if bbs_steel <= 0:

        st.info(
            "No BBS steel found. "
            "Enter BBS data or use preliminary RCC "
            "steel allowance."
        )

    # --------------------------------------------------------
    # OTHER QUANTITIES
    # --------------------------------------------------------

    st.markdown(
        "### 5. Civil Quantity Items"
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        excavation_depth = st.number_input(
            "Excavation Depth (m)",
            0.3,
            5.0,
            1.5
        )

        excavation_extra = st.number_input(
            "Excavation Working Space (m)",
            0.0,
            2.0,
            0.3
        )

    with c2:

        pcc_thickness = st.number_input(
            "PCC Thickness (mm)",
            50,
            300,
            100
        )

        plaster_thickness = st.number_input(
            "Plaster Thickness (mm)",
            6,
            30,
            12
        )

    with c3:

        floor_finish_thickness = st.number_input(
            "Floor Finish Thickness (mm)",
            5,
            100,
            20
        )

        waterproofing_area = st.number_input(
            "Waterproofing Area (m²)",
            0.0,
            100000.0,
            floor_area
        )

    foundation_plan_area = (
        footing_count *
        (
            footing_L +
            2 * excavation_extra
        ) *
        (
            footing_B +
            2 * excavation_extra
        )
    )

    excavation_volume = (
        foundation_plan_area *
        excavation_depth
    )

    pcc_volume = (
        footing_count *
        footing_L *
        footing_B *
        pcc_thickness /
        1000
    )

    plaster_volume = (
        wall_area *
        plaster_thickness /
        1000
    )

    floor_finish_volume = (
        total_floor_area *
        floor_finish_thickness /
        1000
    )

    # --------------------------------------------------------
    # BOQ ITEMS
    # --------------------------------------------------------

    boq_rows = [
        {
            "Item No.": 1,
            "Description":
                "Excavation for foundation",
            "Unit": "m³",
            "Quantity":
                round(
                    excavation_volume,
                    3
                )
        },
        {
            "Item No.": 2,
            "Description":
                "PCC below foundation",
            "Unit": "m³",
            "Quantity":
                round(
                    pcc_volume,
                    3
                )
        },
        {
            "Item No.": 3,
            "Description":
                "RCC Slab",
            "Unit": "m³",
            "Quantity":
                round(
                    slab_concrete,
                    3
                )
        },
        {
            "Item No.": 4,
            "Description":
                "RCC Beam",
            "Unit": "m³",
            "Quantity":
                round(
                    beam_concrete,
                    3
                )
        },
        {
            "Item No.": 5,
            "Description":
                "RCC Column",
            "Unit": "m³",
            "Quantity":
                round(
                    column_concrete,
                    3
                )
        },
        {
            "Item No.": 6,
            "Description":
                "RCC Footing",
            "Unit": "m³",
            "Quantity":
                round(
                    footing_concrete,
                    3
                )
        },
        {
            "Item No.": 7,
            "Description":
                "Reinforcement Steel",
            "Unit": "kg",
            "Quantity":
                round(
                    bbs_steel,
                    2
                )
        },
        {
            "Item No.": 8,
            "Description":
                "Plaster",
            "Unit": "m²",
            "Quantity":
                round(
                    wall_area,
                    2
                )
        },
        {
            "Item No.": 9,
            "Description":
                "Floor Finish",
            "Unit": "m²",
            "Quantity":
                round(
                    total_floor_area,
                    2
                )
        },
        {
            "Item No.": 10,
            "Description":
                "Waterproofing",
            "Unit": "m²",
            "Quantity":
                round(
                    waterproofing_area,
                    2
                )
        }
    ]

    boq_df = pd.DataFrame(
        boq_rows
    )

    # --------------------------------------------------------
    # RATES
    # --------------------------------------------------------

    st.markdown(
        "### 6. Rate Analysis"
    )

    st.caption(
        "Enter local market / approved schedule rates."
    )

    default_rates = {
        "Excavation for foundation": 250,
        "PCC below foundation": 5500,
        "RCC Slab": 7500,
        "RCC Beam": 8000,
        "RCC Column": 8500,
        "RCC Footing": 7500,
        "Reinforcement Steel": 70000,
        "Plaster": 250,
        "Floor Finish": 1000,
        "Waterproofing": 350
    }

    rate_values = []

    for description in boq_df[
        "Description"
    ]:

        default = default_rates.get(
            description,
            0
        )

        rate = st.number_input(
            f"Rate — {description}",
            0.0,
            1000000.0,
            float(default),
            key="rate_" + description
        )

        rate_values.append(
            rate
        )

    boq_df[
        "Rate"
    ] = rate_values

    boq_df[
        "Amount"
    ] = (
        boq_df[
            "Quantity"
        ] *
        boq_df[
            "Rate"
        ]
    )

    boq_df[
        "Amount"
    ] = boq_df[
        "Amount"
    ].round(2)

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    st.markdown(
        "## 7. BOQ"
    )

    display_df = boq_df.copy()

    display_df[
        "Quantity"
    ] = display_df[
        "Quantity"
    ].round(3)

    display_df[
        "Rate"
    ] = display_df[
        "Rate"
    ].round(2)

    display_df[
        "Amount"
    ] = display_df[
        "Amount"
    ].round(2)

    st.dataframe(
        display_df,
        use_container_width=True
    )

    # --------------------------------------------------------
    # TOTAL
    # --------------------------------------------------------

    subtotal = boq_df[
        "Amount"
    ].sum()

    contingency_percent = st.number_input(
        "Contingency / Miscellaneous (%)",
        0.0,
        20.0,
        3.0
    )

    contingency = (
        subtotal *
        contingency_percent /
        100
    )

    grand_total = (
        subtotal +
        contingency
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "BOQ Subtotal",
        money(subtotal)
    )

    c2.metric(
        "Contingency",
        money(contingency)
    )

    c3.metric(
        "Estimated Total",
        money(grand_total)
    )

    # --------------------------------------------------------
    # QUANTITY SUMMARY
    # --------------------------------------------------------

    st.markdown(
        "### 8. Quantity Summary"
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric(
        "Total RCC",
        f"{total_rcc:.2f} m³"
    )

    q2.metric(
        "Steel",
        f"{bbs_steel / 1000:.3f} t"
    )

    q3.metric(
        "Plaster",
        f"{wall_area:.2f} m²"
    )

    q4.metric(
        "Floor Area",
        f"{total_floor_area:.2f} m²"
    )

    # --------------------------------------------------------
    # SAVE BOQ
    # --------------------------------------------------------

    st.session_state.boq_data = {
        "build":
            "BUILD 14",
        "generated":
            datetime.now().isoformat(),
        "project":
            boq_project,
        "storeys":
            storeys,
        "total_floor_area":
            total_floor_area,
        "quantities": {
            "excavation_m3":
                excavation_volume,
            "pcc_m3":
                pcc_volume,
            "slab_rcc_m3":
                slab_concrete,
            "beam_rcc_m3":
                beam_concrete,
            "column_rcc_m3":
                column_concrete,
            "footing_rcc_m3":
                footing_concrete,
            "total_rcc_m3":
                total_rcc,
            "steel_kg":
                bbs_steel,
            "plaster_m2":
                wall_area,
            "floor_finish_m2":
                total_floor_area,
            "waterproofing_m2":
                waterproofing_area
        },
        "boq":
            boq_df.to_dict(
                orient="records"
            ),
        "subtotal":
            subtotal,
        "contingency":
            contingency,
        "grand_total":
            grand_total
    }

    # --------------------------------------------------------
    # DOWNLOAD CSV
    # --------------------------------------------------------

    csv_data = boq_df.to_csv(
        index=False
    ).encode(
        "utf-8"
    )

    st.download_button(
        "⬇️ Download BOQ CSV",
        data=csv_data,
        file_name=(
            "RAZA_BOQ_BUILD14.csv"
        ),
        mime="text/csv"
    )

    # --------------------------------------------------------
    # DOWNLOAD EXCEL
    # --------------------------------------------------------

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        boq_df.to_excel(
            writer,
            sheet_name="BOQ",
            index=False
        )

        quantity_summary = pd.DataFrame({
            "Quantity Item": [
                "Excavation",
                "PCC",
                "Slab RCC",
                "Beam RCC",
                "Column RCC",
                "Footing RCC",
                "Total RCC",
                "Reinforcement Steel",
                "Plaster",
                "Floor Finish",
                "Waterproofing"
            ],
            "Quantity": [
                excavation_volume,
                pcc_volume,
                slab_concrete,
                beam_concrete,
                column_concrete,
                footing_concrete,
                total_rcc,
                bbs_steel,
                wall_area,
                total_floor_area,
                waterproofing_area
            ],
            "Unit": [
                "m³",
                "m³",
                "m³",
                "m³",
                "m³",
                "m³",
                "m³",
                "kg",
                "m²",
                "m²",
                "m²"
            ]
        })

        quantity_summary.to_excel(
            writer,
            sheet_name="Quantity Summary",
            index=False
        )

        project_summary = pd.DataFrame({
            "Parameter": [
                "Project",
                "Storeys",
                "Floor Area",
                "Total RCC",
                "Steel",
                "BOQ Subtotal",
                "Contingency",
                "Grand Total"
            ],
            "Value": [
                boq_project,
                storeys,
                total_floor_area,
                total_rcc,
                bbs_steel,
                subtotal,
                contingency,
                grand_total
            ]
        })

        project_summary.to_excel(
            writer,
            sheet_name="Project Summary",
            index=False
        )

    excel_buffer.seek(0)

    st.download_button(
        "⬇️ Download Complete BOQ Excel",
        data=excel_buffer.getvalue(),
        file_name=(
            "RAZA_COMPLETE_BOQ_BUILD14.xlsx"
        ),
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        )
    )

    # --------------------------------------------------------
    # JSON
    # --------------------------------------------------------

    st.download_button(
        "⬇️ Download BOQ JSON",
        data=save_json(
            st.session_state.boq_data
        ),
        file_name=(
            "RAZA_BOQ_BUILD14.json"
        ),
        mime="application/json"
    )

    # --------------------------------------------------------
    # ENGINEERING WARNING
    # --------------------------------------------------------

    st.markdown("---")

    st.warning(
        "⚠️ PRELIMINARY BOQ: Quantities are automatically "
        "estimated from the current structural model and "
        "user inputs. Final BOQ must be reconciled with "
        "approved architectural drawings, structural drawings, "
        "BBS, specifications, site measurements and actual "
        "construction conditions."
    )

    st.info(
        "BUILD 15 planned: Final Structural Report + "
        "Engineering Calculation Report + PDF generation."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "RAZA STRUCTURAL AUTOMATION • BUILD 14 • "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.caption(
    "Engineering automation framework. "
    "Final quantities, rates and construction documents "
    "require qualified engineer review."
    )
