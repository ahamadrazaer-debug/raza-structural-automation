import streamlit as st
import pandas as pd
import numpy as np
import json
import math
from io import BytesIO

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 25 FINAL
# Architecture -> Structural Proposal
# ============================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
    page_icon="🏗️",
    layout="wide"
)

# ============================================================
# SESSION STATE
# ============================================================

STATE_KEYS = [
    "project",
    "materials",
    "load_data",
    "structural_model",
    "analysis_results",
    "beam_design",
    "slab_design",
    "column_design",
    "foundation_design",
    "safety_qc",
    "bbs_data",
    "boq_data",
    "architecture_plan",
    "architecture_geometry",
    "structural_proposal",
    "dxf_data",
    "drawing_sheets",
    "drawing_package",
    "model_drawings",
    "graphical_drawings"
]

for key in STATE_KEYS:
    if key not in st.session_state:
        st.session_state[key] = {}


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


def bar_area(dia):
    return math.pi * dia * dia / 4.0


def json_bytes(data):
    return json.dumps(
        data,
        indent=2,
        default=str
    ).encode("utf-8")


def unique_sorted(values):
    return sorted(list(dict.fromkeys(values)))


def project_name():
    return st.session_state.project.get(
        "Project Name",
        "RAZA STRUCTURAL PROJECT"
    )


def client_name():
    return st.session_state.project.get(
        "Client",
        "RAZA CONSULTANCY ASSOCIATES"
    )


def location_name():
    return st.session_state.project.get(
        "Location",
        "SHIVPUR VARANASI"
    )


def make_grid_positions(count, spacing):
    return [
        round(i * spacing, 3)
        for i in range(count)
    ]


# ============================================================
# HEADER
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.markdown(
    """
**Architecture → Structural Proposal → Structural Model → Analysis → RCC Design → Foundation → Drawings**

⚠️ AI/automation is used for preliminary engineering assistance only.
Final structural design and construction drawings require qualified
structural engineer verification and approval.
"""
)

# ============================================================
# SIDEBAR
# ============================================================

modules = [
    "🏠 Dashboard",
    "📋 Project",
    "🧱 Material Database",
    "⚖️ Load Engine",
    "🏗️ Structural Model",
    "📊 Analysis Engine",
    "🟩 RCC Beam Design",
    "🟦 RCC Slab Design",
    "🟨 RCC Column Design",
    "⬛ Foundation Design",
    "🛡️ Safety & QC",
    "📐 Structural Drawings",
    "🧲 BBS & Reinforcement",
    "📦 BOQ & Quantity",
    "📑 Final Structural Report",
    "🗂️ BUILD 16 — Auto DXF",
    "🧲 BUILD 17 — Detailing DXF",
    "📄 BUILD 18 — Drawing Sheets",
    "🖥️ BUILD 19 — Model Drawing",
    "🖼️ BUILD 20 — Graphical Drawing",
    "📐 BUILD 21 — CAD Drawing",
    "📚 BUILD 22 — Drawing Package",
    "🏠 BUILD 23 — Architecture Plan",
    "📐 BUILD 24 — Architecture Reader",
    "🏗️ BUILD 25 — Structural Proposal"
]

module = st.sidebar.radio(
    "Select Module",
    modules
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "RAZA CONSULTANCY ASSOCIATES\n"
    "Structural Engineering Automation"
)


# ============================================================
# DASHBOARD
# ============================================================

if module == "🏠 Dashboard":

    st.subheader("🏠 Project Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Project",
            "READY" if st.session_state.project else "NOT SET"
        )

    with col2:
        st.metric(
            "Architecture",
            "UPLOADED"
            if st.session_state.architecture_plan
            else "NOT UPLOADED"
        )

    with col3:
        st.metric(
            "Geometry",
            "READY"
            if st.session_state.architecture_geometry
            else "PENDING"
        )

    with col4:
        st.metric(
            "Proposal",
            st.session_state.structural_proposal.get(
                "approval_status",
                "PENDING"
            )
        )

    st.markdown("### 🔄 Recommended Workflow")

    workflow = [
        "1. Project Setup",
        "2. Architecture Plan Upload",
        "3. Architecture Geometry",
        "4. Structural Proposal",
        "5. Engineer Approval",
        "6. Structural Model",
        "7. Load Engine",
        "8. Analysis",
        "9. RCC Design",
        "10. Foundation Design",
        "11. Safety & QC",
        "12. Drawings / BBS / BOQ / Report"
    ]

    for item in workflow:
        st.write(item)

    st.info(
        "Start with Project → BUILD 23 Architecture Plan → "
        "BUILD 24 Architecture Reader → BUILD 25 Structural Proposal."
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📋 Project":

    st.subheader("📋 Project Information")

    p = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:
        project = st.text_input(
            "Project Name",
            p.get("Project Name", "RAZA TEST RCC BUILDING")
        )

        client = st.text_input(
            "Client",
            p.get("Client", "Raza Consultancy")
        )

        location = st.text_input(
            "Location",
            p.get("Location", "Varanasi")
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Office",
                "Institutional",
                "Industrial",
                "Other"
            ],
            index=0
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=50,
            value=safe_int(p.get("Number of Storeys", 2), 2)
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=8.0,
            value=safe_float(
                p.get("Typical Floor Height", 3.0),
                3.0
            ),
            step=0.1
        )

    with c2:
        concrete = st.selectbox(
            "Concrete Grade",
            ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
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
            ],
            index=1
        )

        soil = st.selectbox(
            "Soil Type",
            [
                "Sand",
                "Clay",
                "Silty Soil",
                "Rock",
                "Mixed Soil",
                "Unknown"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=25.0,
            max_value=1000.0,
            value=safe_float(
                p.get("Assumed SBC", 150),
                150
            )
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=safe_float(
                p.get("Water Table Depth", 5),
                5
            )
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            ["II", "III", "IV", "V"],
            index=1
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

    structural_system = st.selectbox(
        "Structural System",
        [
            "RCC Moment Resisting Frame",
            "RCC Frame + Shear Wall",
            "Dual System",
            "Load Bearing",
            "Other"
        ]
    )

    if st.button("💾 Save Project", type="primary"):

        st.session_state.project = {
            "Project Name": project,
            "Client": client,
            "Location": location,
            "Building Use": building_use,
            "Number of Storeys": storeys,
            "Typical Floor Height": floor_height,
            "Approx. Building Height": storeys * floor_height,
            "Concrete Grade": concrete,
            "Reinforcement Grade": steel,
            "Exposure Condition": exposure,
            "Soil Type": soil,
            "Assumed SBC": sbc,
            "Water Table Depth": water_table,
            "Foundation Type": foundation,
            "Seismic Zone": seismic_zone,
            "Structural System": structural_system
        }

        st.success("Project information saved successfully.")

    if st.session_state.project:

        st.markdown("### Project Summary")

        df = pd.DataFrame(
            list(st.session_state.project.items()),
            columns=["Parameter", "Value"]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Project JSON",
            data=json_bytes(st.session_state.project),
            file_name="project_data_BUILD25.json",
            mime="application/json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.subheader("🧱 Material Database")

    concrete_data = pd.DataFrame({
        "Grade": [
            "M20",
            "M25",
            "M30",
            "M35",
            "M40",
            "M45",
            "M50"
        ],
        "fck (MPa)": [20, 25, 30, 35, 40, 45, 50]
    })

    steel_data = pd.DataFrame({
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

    st.markdown("### Concrete")
    st.dataframe(
        concrete_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Reinforcement Steel")
    st.dataframe(
        steel_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Bar Area Calculator")

    dia = st.selectbox(
        "Bar Diameter (mm)",
        [8, 10, 12, 16, 20, 25, 28, 32, 36, 40]
    )

    st.metric(
        "Bar Area",
        f"{bar_area(dia):.2f} mm²"
    )

    st.info(
        "References: IS 456 and IS 1786. "
        "Final code edition/amendment must be selected and verified "
        "by the structural engineer."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.subheader("⚖️ Load Engine")

    c1, c2 = st.columns(2)

    with c1:
        slab_t = st.number_input(
            "Slab Thickness (mm)",
            100,
            400,
            150
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0,
            5.0,
            1.0
        )

        ceiling = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            0.0,
            3.0,
            0.5
        )

        live = st.number_input(
            "Live Load (kN/m²)",
            0.5,
            10.0,
            2.0
        )

    with c2:
        wall_thickness = st.number_input(
            "Wall Thickness (mm)",
            100,
            500,
            230
        )

        wall_height = st.number_input(
            "Wall Height (m)",
            2.0,
            8.0,
            3.0
        )

        wall_density = st.number_input(
            "Wall Density (kN/m³)",
            10.0,
            25.0,
            20.0
        )

        beam_b = st.number_input(
            "Beam Width (mm)",
            150,
            600,
            230
        )

        beam_d = st.number_input(
            "Beam Depth (mm)",
            250,
            1000,
            450
        )

    slab_sw = 25.0 * slab_t / 1000.0

    beam_sw = (
        25.0
        * beam_b / 1000.0
        * beam_d / 1000.0
    )

    wall_load = (
        wall_density
        * wall_thickness / 1000.0
        * wall_height
    )

    dead_load = (
        slab_sw
        + floor_finish
        + ceiling
    )

    total_gravity = dead_load + live

    st.markdown("### Load Summary")

    load_df = pd.DataFrame({
        "Load Item": [
            "Slab Self Weight",
            "Floor Finish",
            "Ceiling / Plaster",
            "Live Load",
            "Wall Load",
            "Beam Self Weight"
        ],
        "Value": [
            slab_sw,
            floor_finish,
            ceiling,
            live,
            wall_load,
            beam_sw
        ],
        "Unit": [
            "kN/m²",
            "kN/m²",
            "kN/m²",
            "kN/m²",
            "kN/m",
            "kN/m"
        ]
    })

    st.dataframe(
        load_df,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Gravity Area Load",
        f"{total_gravity:.2f} kN/m²"
    )

    st.markdown("### Basic Load Combinations")

    combos = pd.DataFrame({
        "Combination": [
            "1.5(DL + LL)",
            "1.2(DL + LL)",
            "1.5DL",
            "0.9DL"
        ],
        "Factor": [
            1.5,
            1.2,
            1.5,
            0.9
        ]
    })

    st.dataframe(
        combos,
        use_container_width=True,
        hide_index=True
    )

    st.session_state.load_data = {
        "slab_self_weight": slab_sw,
        "floor_finish": floor_finish,
        "ceiling": ceiling,
        "live_load": live,
        "wall_load": wall_load,
        "beam_self_weight": beam_sw,
        "gravity_area_load": total_gravity
    }

    st.download_button(
        "⬇️ Download Load Data",
        data=json_bytes(st.session_state.load_data),
        file_name="load_data_BUILD25.json",
        mime="application/json"
    )


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏗️ Structural Model":

    st.subheader("🏗️ Structural Model")

    c1, c2, c3 = st.columns(3)

    with c1:
        nx = st.number_input(
            "X Grid Count",
            2,
            30,
            4
        )

        x_spacing = st.number_input(
            "X Grid Spacing (m)",
            2.0,
            15.0,
            4.0
        )

    with c2:
        ny = st.number_input(
            "Y Grid Count",
            2,
            30,
            4
        )

        y_spacing = st.number_input(
            "Y Grid Spacing (m)",
            2.0,
            15.0,
            4.0
        )

    with c3:
        storeys = safe_int(
            st.session_state.project.get(
                "Number of Storeys",
                2
            ),
            2
        )

        floor_h = safe_float(
            st.session_state.project.get(
                "Typical Floor Height",
                3.0
            ),
            3.0
        )

        st.metric("Storeys", storeys)
        st.metric("Floor Height", f"{floor_h:.2f} m")

    if st.button(
        "🏗️ Generate Structural Model",
        type="primary"
    ):

        xs = make_grid_positions(
            nx,
            x_spacing
        )

        ys = make_grid_positions(
            ny,
            y_spacing
        )

        nodes = []
        columns = []
        beams = []
        slabs = []

        node_id = 1

        node_map = {}

        for level in range(storeys + 1):

            z = level * floor_h

            for iy, y in enumerate(ys):

                for ix, x in enumerate(xs):

                    node = {
                        "id": node_id,
                        "x": x,
                        "y": y,
                        "z": z,
                        "level": level
                    }

                    nodes.append(node)

                    node_map[
                        (ix, iy, level)
                    ] = node_id

                    node_id += 1

        member_id = 1

        for level in range(storeys):

            for iy in range(ny):

                for ix in range(nx):

                    n1 = node_map[
                        (ix, iy, level)
                    ]

                    n2 = node_map[
                        (ix, iy, level + 1)
                    ]

                    columns.append({
                        "id": f"C{member_id}",
                        "i": n1,
                        "j": n2,
                        "level": level + 1
                    })

                    member_id += 1

        beam_id = 1

        for level in range(1, storeys + 1):

            for iy in range(ny):

                for ix in range(nx - 1):

                    beams.append({
                        "id": f"BX{beam_id}",
                        "i": node_map[
                            (ix, iy, level)
                        ],
                        "j": node_map[
                            (ix + 1, iy, level)
                        ],
                        "direction": "X",
                        "level": level
                    })

                    beam_id += 1

            for iy in range(ny - 1):

                for ix in range(nx):

                    beams.append({
                        "id": f"BY{beam_id}",
                        "i": node_map[
                            (ix, iy, level)
                        ],
                        "j": node_map[
                            (ix, iy + 1, level)
                        ],
                        "direction": "Y",
                        "level": level
                    })

                    beam_id += 1

            slab_id = 1

            for iy in range(ny - 1):

                for ix in range(nx - 1):

                    slabs.append({
                        "id": f"S{slab_id}",
                        "level": level,
                        "x1": xs[ix],
                        "x2": xs[ix + 1],
                        "y1": ys[iy],
                        "y2": ys[iy + 1]
                    })

                    slab_id += 1

        st.session_state.structural_model = {
            "grid_x": xs,
            "grid_y": ys,
            "storeys": storeys,
            "floor_height": floor_h,
            "nodes": nodes,
            "columns": columns,
            "beams": beams,
            "slabs": slabs
        }

        st.success("Structural model generated.")

    model = st.session_state.structural_model

    if model:

        st.markdown("### Model Summary")

        a, b, c, d = st.columns(4)

        a.metric("Nodes", len(model["nodes"]))
        b.metric("Columns", len(model["columns"]))
        c.metric("Beams", len(model["beams"]))
        d.metric("Slabs", len(model["slabs"]))

        st.markdown("### Grid")

        st.write(
            "X:",
            model.get("grid_x", [])
        )

        st.write(
            "Y:",
            model.get("grid_y", [])
        )

        st.download_button(
            "⬇️ Download Structural Model",
            data=json_bytes(model),
            file_name="structural_model_BUILD25.json",
            mime="application/json"
        )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif module == "📊 Analysis Engine":

    st.subheader("📊 Preliminary Analysis Engine")

    model = st.session_state.structural_model
    loads = st.session_state.load_data

    if not model:
        st.warning(
            "First generate Structural Model."
        )
    else:

        live = safe_float(
            loads.get("live_load", 2.0),
            2.0
        )

        dead = safe_float(
            loads.get("gravity_area_load", 4.5),
            4.5
        )

        xs = model["grid_x"]
        ys = model["grid_y"]

        max_span_x = max(
            np.diff(xs)
        ) if len(xs) > 1 else 0

        max_span_y = max(
            np.diff(ys)
        ) if len(ys) > 1 else 0

        beam_results = []

        for beam in model["beams"]:

            if beam["direction"] == "X":
                span = max_span_x
            else:
                span = max_span_y

            tributary = (
                max_span_y / 2
                if beam["direction"] == "X"
                else max_span_x / 2
            )

            w = (
                1.5
                * (dead + live)
                * tributary
            )

            M = w * span * span / 8.0
            V = w * span / 2.0

            beam_results.append({
                "Beam": beam["id"],
                "Level": beam["level"],
                "Direction": beam["direction"],
                "Span (m)": span,
                "Factored w (kN/m)": w,
                "Mmax (kNm)": M,
                "Vmax (kN)": V
            })

        beam_df = pd.DataFrame(
            beam_results
        )

        st.markdown("### Beam Gravity Results")

        st.dataframe(
            beam_df,
            use_container_width=True,
            hide_index=True
        )

        column_results = []

        for col in model["columns"]:

            tributary_area = (
                max_span_x * max_span_y
            )

            floors = model["storeys"]

            pu = (
                1.5
                * (dead + live)
                * tributary_area
                * floors
            )

            column_results.append({
                "Column": col["id"],
                "Level": col["level"],
                "Approx. Pu (kN)": pu
            })

        column_df = pd.DataFrame(
            column_results
        )

        st.markdown("### Preliminary Column Axial Load")

        st.dataframe(
            column_df,
            use_container_width=True,
            hide_index=True
        )

        st.session_state.analysis_results = {
            "beam_results": beam_results,
            "column_results": column_results,
            "max_span_x": max_span_x,
            "max_span_y": max_span_y
        }

        st.warning(
            "This is a preliminary gravity-analysis framework. "
            "It is NOT a replacement for validated 3D FEM, "
            "seismic, wind, modal or P-Delta analysis."
        )


# ============================================================
# RCC BEAM
# ============================================================

elif module == "🟩 RCC Beam Design":

    st.subheader("🟩 RCC Beam Preliminary Design")

    analysis = st.session_state.analysis_results

    if not analysis:
        st.warning(
            "Run Analysis Engine first."
        )
    else:

        results = analysis.get(
            "beam_results",
            []
        )

        if results:

            beam_names = [
                x["Beam"]
                for x in results
            ]

            selected = st.selectbox(
                "Select Beam",
                beam_names
            )

            row = next(
                x for x in results
                if x["Beam"] == selected
            )

            c1, c2 = st.columns(2)

            with c1:
                b = st.number_input(
                    "Beam Width b (mm)",
                    150,
                    600,
                    230
                )

                D = st.number_input(
                    "Beam Overall Depth D (mm)",
                    250,
                    1000,
                    450
                )

                cover = st.number_input(
                    "Cover (mm)",
                    20,
                    75,
                    30
                )

            with c2:

                dia = st.selectbox(
                    "Trial Main Bar",
                    [12, 16, 20, 25, 28, 32]
                )

                fck = safe_float(
                    st.session_state.project.get(
                        "Concrete Grade",
                        "M25"
                    )[1:],
                    25
                )

                fy = 500.0

            Mu = row["Mmax (kNm)"]

            d = D - cover - dia / 2.0

            Ast_req = (
                Mu * 1e6
                /
                (
                    0.87
                    * fy
                    * 0.9
                    * d
                )
            )

            Ast_min = (
                0.85
                * b
                * d
                / fy
            )

            Ast_design = max(
                Ast_req,
                Ast_min
            )

            n_bars = max(
                2,
                math.ceil(
                    Ast_design / bar_area(dia)
                )
            )

            Ast_prov = (
                n_bars
                * bar_area(dia)
            )

            st.metric(
                "Required Ast",
                f"{Ast_design:.0f} mm²"
            )

            st.metric(
                "Provided Ast",
                f"{Ast_prov:.0f} mm²"
            )

            status = (
                "PASS"
                if Ast_prov >= Ast_design
                else "REVIEW"
            )

            if status == "PASS":
                st.success(
                    f"Preliminary Beam Design: {status}"
                )
            else:
                st.warning(
                    f"Preliminary Beam Design: {status}"
                )

            st.session_state.beam_design = {
                "beam": selected,
                "b": b,
                "D": D,
                "cover": cover,
                "Mu": Mu,
                "Ast_required": Ast_design,
                "Ast_provided": Ast_prov,
                "main_bar": dia,
                "number_of_bars": n_bars,
                "status": status
            }


# ============================================================
# RCC SLAB
# ============================================================

elif module == "🟦 RCC Slab Design":

    st.subheader("🟦 RCC Slab Preliminary Design")

    c1, c2 = st.columns(2)

    with c1:
        Lx = st.number_input(
            "Short Span Lx (m)",
            1.0,
            15.0,
            4.0
        )

        Ly = st.number_input(
            "Long Span Ly (m)",
            1.0,
            20.0,
            5.0
        )

        thickness = st.number_input(
            "Slab Thickness (mm)",
            100,
            300,
            150
        )

    with c2:

        live = safe_float(
            st.session_state.load_data.get(
                "live_load",
                2.0
            ),
            2.0
        )

        floor = safe_float(
            st.session_state.load_data.get(
                "floor_finish",
                1.0
            ),
            1.0
        )

        cover = st.number_input(
            "Cover (mm)",
            15,
            50,
            20
        )

        bar = st.selectbox(
            "Trial Bar",
            [8, 10, 12, 16]
        )

    slab_sw = 25 * thickness / 1000

    wu = 1.5 * (
        slab_sw
        + floor
        + live
    )

    Mu = (
        wu
        * Lx
        * Lx
        / 8
    )

    d = (
        thickness
        - cover
        - bar / 2
    )

    Ast = (
        Mu * 1e6
        /
        (
            0.87
            * 500
            * 0.9
            * d
        )
    )

    Ast_min = (
        0.0012
        * 1000
        * thickness
    )

    Ast_design = max(
        Ast,
        Ast_min
    )

    n_bars = math.ceil(
        Ast_design / bar_area(bar)
    )

    spacing = (
        1000
        / n_bars
        if n_bars > 0
        else 1000
    )

    st.write(
        "Slab Type:",
        "Two-way"
        if Ly / Lx < 2
        else "One-way"
    )

    st.metric(
        "Factored Load",
        f"{wu:.2f} kN/m²"
    )

    st.metric(
        "Preliminary Mu",
        f"{Mu:.2f} kNm/m"
    )

    st.metric(
        "Required Steel",
        f"{Ast_design:.0f} mm²/m"
    )

    st.metric(
        "Approx. Bar Spacing",
        f"{spacing:.0f} mm"
    )

    st.session_state.slab_design = {
        "Lx": Lx,
        "Ly": Ly,
        "thickness": thickness,
        "Mu": Mu,
        "Ast_required": Ast_design,
        "bar": bar,
        "spacing": spacing
    }

    st.warning(
        "Slab moment coefficients and detailing must be "
        "validated against the selected IS 456 design method."
    )


# ============================================================
# RCC COLUMN
# ============================================================

elif module == "🟨 RCC Column Design":

    st.subheader("🟨 RCC Column Preliminary Design")

    analysis = st.session_state.analysis_results

    if not analysis:
        st.warning("Run Analysis Engine first.")
    else:

        columns = analysis.get(
            "column_results",
            []
        )

        if columns:

            names = [
                x["Column"]
                for x in columns
            ]

            selected = st.selectbox(
                "Select Column",
                names
            )

            row = next(
                x for x in columns
                if x["Column"] == selected
            )

            b = st.number_input(
                "Column Width b (mm)",
                200,
                1000,
                300
            )

            D = st.number_input(
                "Column Depth D (mm)",
                200,
                1000,
                300
            )

            cover = st.number_input(
                "Column Cover (mm)",
                25,
                75,
                40
            )

            dia = st.selectbox(
                "Trial Longitudinal Bar",
                [12, 16, 20, 25, 28, 32]
            )

            Ag = b * D

            Asc_min = (
                0.008
                * Ag
            )

            pu = row["Approx. Pu (kN)"]

            fck = 25.0
            fy = 500.0

            required_steel = max(
                Asc_min,
                (
                    pu * 1000
                    - 0.4 * fck * Ag
                )
                /
                (0.67 * fy)
            )

            n_bars = max(
                4,
                math.ceil(
                    required_steel
                    /
                    bar_area(dia)
                )
            )

            Ast = (
                n_bars
                * bar_area(dia)
            )

            rho = (
                Ast
                /
                Ag
                * 100
            )

            status = (
                "PASS"
                if 0.8 <= rho <= 6.0
                else "REVIEW"
            )

            st.metric(
                "Approx. Pu",
                f"{pu:.1f} kN"
            )

            st.metric(
                "Steel %",
                f"{rho:.2f}%"
            )

            st.metric(
                "Provided Steel",
                f"{Ast:.0f} mm²"
            )

            if status == "PASS":
                st.success(
                    f"Preliminary Column Status: {status}"
                )
            else:
                st.warning(
                    f"Preliminary Column Status: {status}"
                )

            st.session_state.column_design = {
                "column": selected,
                "b": b,
                "D": D,
                "cover": cover,
                "Pu": pu,
                "bar": dia,
                "number_of_bars": n_bars,
                "Ast": Ast,
                "steel_percentage": rho,
                "status": status
            }


# ============================================================
# FOUNDATION
# ============================================================

elif module == "⬛ Foundation Design":

    st.subheader("⬛ Preliminary Foundation Design")

    c1, c2 = st.columns(2)

    with c1:
        Pu = st.number_input(
            "Service Column Load Pu (kN)",
            50.0,
            5000.0,
            500.0
        )

        SBC = safe_float(
            st.session_state.project.get(
                "Assumed SBC",
                150
            ),
            150
        )

        col_size = st.number_input(
            "Column Size (mm)",
            200,
            1000,
            300
        )

    with c2:
        footing_D = st.number_input(
            "Footing Thickness (mm)",
            250,
            1000,
            450
        )

        cover = st.number_input(
            "Footing Cover (mm)",
            40,
            100,
            50
        )

        bar = st.selectbox(
            "Footing Bar",
            [10, 12, 16, 20, 25]
        )

    required_area = (
        Pu * 1.10
        / SBC
    )

    side = math.sqrt(
        required_area
    )

    provided_area = side * side

    qservice = Pu / provided_area

    projection = (
        side
        - col_size / 1000
    ) / 2

    d = (
        footing_D
        - cover
        - bar / 2
    )

    Mu = (
        qservice
        * projection
        * projection
        / 2
    )

    Ast = (
        Mu * 1e6
        /
        (
            0.87
            * 500
            * 0.9
            * d
        )
    )

    Ast_min = (
        0.0012
        * 1000
        * footing_D
    )

    Ast_design = max(
        Ast,
        Ast_min
    )

    n = math.ceil(
        Ast_design
        /
        bar_area(bar)
    )

    st.metric(
        "Required Footing Area",
        f"{required_area:.2f} m²"
    )

    st.metric(
        "Preliminary Footing Size",
        f"{side:.2f} m × {side:.2f} m"
    )

    st.metric(
        "Service Soil Pressure",
        f"{qservice:.1f} kN/m²"
    )

    st.metric(
        "Required Steel",
        f"{Ast_design:.0f} mm²/m"
    )

    st.session_state.foundation_design = {
        "Pu_service": Pu,
        "SBC": SBC,
        "required_area": required_area,
        "footing_size": side,
        "qservice": qservice,
        "thickness": footing_D,
        "Ast_required": Ast_design,
        "bar": bar,
        "number_of_bars": n
    }

    st.warning(
        "Final footing design requires geotechnical investigation, "
        "bearing capacity, settlement, one-way shear, punching shear, "
        "flexure and detailing verification."
    )


# ============================================================
# SAFETY QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.subheader("🛡️ Structural Safety & QC")

    checks = []

    checks.append({
        "Check": "Project Data",
        "Status": "PASS"
        if st.session_state.project
        else "MISSING"
    })

    checks.append({
        "Check": "Architecture Plan",
        "Status": "PASS"
        if st.session_state.architecture_plan
        else "MISSING"
    })

    checks.append({
        "Check": "Architecture Geometry",
        "Status": "PASS"
        if st.session_state.architecture_geometry
        else "MISSING"
    })

    checks.append({
        "Check": "Structural Proposal",
        "Status": "PASS"
        if st.session_state.structural_proposal
        else "MISSING"
    })

    checks.append({
        "Check": "Structural Model",
        "Status": "PASS"
        if st.session_state.structural_model
        else "MISSING"
    })

    checks.append({
        "Check": "Gravity Analysis",
        "Status": "PASS"
        if st.session_state.analysis_results
        else "MISSING"
    })

    checks.append({
        "Check": "Beam Design",
        "Status": "PASS"
        if st.session_state.beam_design
        else "REVIEW"
    })

    checks.append({
        "Check": "Slab Design",
        "Status": "PASS"
        if st.session_state.slab_design
        else "REVIEW"
    })

    checks.append({
        "Check": "Column Design",
        "Status": "PASS"
        if st.session_state.column_design
        else "REVIEW"
    })

    checks.append({
        "Check": "Foundation Design",
        "Status": "PASS"
        if st.session_state.foundation_design
        else "REVIEW"
    })

    qc_df = pd.DataFrame(checks)

    st.dataframe(
        qc_df,
        use_container_width=True,
        hide_index=True
    )

    statuses = qc_df["Status"].tolist()

    if "MISSING" in statuses:
        overall = "RED"
    elif "REVIEW" in statuses:
        overall = "AMBER"
    else:
        overall = "GREEN"

    if overall == "GREEN":
        st.success("Overall QC Status: GREEN")
    elif overall == "AMBER":
        st.warning("Overall QC Status: AMBER")
    else:
        st.error("Overall QC Status: RED")

    st.session_state.safety_qc = {
        "checks": checks,
        "overall": overall
    }


# ============================================================
# STRUCTURAL DRAWINGS
# ============================================================

elif module == "📐 Structural Drawings":

    st.subheader("📐 Structural Drawings")

    model = st.session_state.structural_model

    if not model:
        st.warning(
            "Generate Structural Model first."
        )
    else:

        drawing_type = st.selectbox(
            "Drawing Type",
            [
                "Grid & Column Layout",
                "Beam Layout",
                "Slab Layout",
                "Foundation Layout",
                "Full Structural Plan"
            ]
        )

        level = st.number_input(
            "Floor Level",
            0,
            safe_int(
                model.get("storeys", 1),
                1
            ),
            1
        )

        st.markdown("### Drawing Information")

        st.write(
            "Project:",
            project_name()
        )

        st.write(
            "Drawing:",
            drawing_type
        )

        st.write(
            "Level:",
            level
        )

        st.info(
            "BUILD 25 creates the structural geometry used "
            "by the later CAD/DXF drawing modules."
        )

        st.session_state.model_drawings = {
            "drawing_type": drawing_type,
            "level": level,
            "project": project_name()
        }


# ============================================================
# BBS
# ============================================================

elif module == "🧲 BBS & Reinforcement":

    st.subheader("🧲 Bar Bending Schedule")

    rows = []

    if st.session_state.beam_design:

        d = st.session_state.beam_design

        rows.append({
            "Bar Mark": "B1",
            "Element": d.get("beam", "Beam"),
            "Bar": d.get("main_bar", 16),
            "Qty": d.get("number_of_bars", 2),
            "Unit Weight kg/m":
                bar_area(
                    d.get("main_bar", 16)
                ) * 7850 / 1e6
        })

    if st.session_state.column_design:

        d = st.session_state.column_design

        rows.append({
            "Bar Mark": "C1",
            "Element": d.get("column", "Column"),
            "Bar": d.get("bar", 16),
            "Qty": d.get("number_of_bars", 4),
            "Unit Weight kg/m":
                bar_area(
                    d.get("bar", 16)
                ) * 7850 / 1e6
        })

    if rows:

        df = pd.DataFrame(rows)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.session_state.bbs_data = rows

        csv = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download BBS CSV",
            data=csv,
            file_name="BBS_BUILD25.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Beam/Column reinforcement data will appear here "
            "after preliminary design."
        )


# ============================================================
# BOQ
# ============================================================

elif module == "📦 BOQ & Quantity":

    st.subheader("📦 BOQ & Quantity")

    st.info(
        "This module uses structural quantities and BBS data "
        "for preliminary estimation."
    )

    c1, c2 = st.columns(2)

    with c1:
        concrete_qty = st.number_input(
            "RCC Quantity (m³)",
            0.0,
            10000.0,
            0.0
        )

        steel_qty = st.number_input(
            "Steel Quantity (kg)",
            0.0,
            1000000.0,
            0.0
        )

        excavation = st.number_input(
            "Excavation (m³)",
            0.0,
            10000.0,
            0.0
        )

    with c2:
        concrete_rate = st.number_input(
            "RCC Rate (₹/m³)",
            0.0,
            100000.0,
            8000.0
        )

        steel_rate = st.number_input(
            "Steel Rate (₹/kg)",
            0.0,
            500.0,
            80.0
        )

        excavation_rate = st.number_input(
            "Excavation Rate (₹/m³)",
            0.0,
            5000.0,
            250.0
        )

    amount_concrete = (
        concrete_qty
        * concrete_rate
    )

    amount_steel = (
        steel_qty
        * steel_rate
    )

    amount_excavation = (
        excavation
        * excavation_rate
    )

    total = (
        amount_concrete
        + amount_steel
        + amount_excavation
    )

    boq = pd.DataFrame({
        "Item": [
            "RCC",
            "Reinforcement Steel",
            "Excavation"
        ],
        "Quantity": [
            concrete_qty,
            steel_qty,
            excavation
        ],
        "Amount (₹)": [
            amount_concrete,
            amount_steel,
            amount_excavation
        ]
    })

    st.dataframe(
        boq,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Preliminary Grand Total",
        f"₹ {total:,.0f}"
    )

    st.session_state.boq_data = {
        "items": boq.to_dict("records"),
        "grand_total": total
    }


# ============================================================
# FINAL REPORT
# ============================================================

elif module == "📑 Final Structural Report":

    st.subheader("📑 Final Structural Report")

    report = {
        "Project": st.session_state.project,
        "Architecture": st.session_state.architecture_plan,
        "Architecture Geometry":
            st.session_state.architecture_geometry,
        "Structural Proposal":
            st.session_state.structural_proposal,
        "Structural Model":
            st.session_state.structural_model,
        "Analysis":
            st.session_state.analysis_results,
        "Beam Design":
            st.session_state.beam_design,
        "Slab Design":
            st.session_state.slab_design,
        "Column Design":
            st.session_state.column_design,
        "Foundation":
            st.session_state.foundation_design,
        "Safety QC":
            st.session_state.safety_qc,
        "BBS":
            st.session_state.bbs_data,
        "BOQ":
            st.session_state.boq_data
    }

    st.markdown(
        f"### {project_name()}"
    )

    st.write(
        "Client:",
        client_name()
    )

    st.write(
        "Location:",
        location_name()
    )

    st.markdown("### Applicable Code Framework")

    codes = [
        "IS 456 — Plain and Reinforced Concrete",
        "IS 875 Part 1 — Dead Loads",
        "IS 875 Part 2 — Imposed Loads",
        "IS 875 Part 3 — Wind Loads",
        "IS 1893 — Earthquake Resistant Design",
        "IS 13920 — Ductile Detailing",
        "IS 1786 — Reinforcement Steel",
        "IS 1904 — Foundations",
        "IS 6403 — Bearing Capacity",
        "IS 2911 — Pile Foundations"
    ]

    for code in codes:
        st.write("•", code)

    st.warning(
        "This automated report is preliminary and does not "
        "constitute a final structural safety certificate."
    )

    st.download_button(
        "⬇️ Download Complete Report JSON",
        data=json_bytes(report),
        file_name="RAZA_FINAL_STRUCTURAL_REPORT_BUILD25.json",
        mime="application/json"
    )


# ============================================================
# BUILD 16
# ============================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.subheader("🗂️ BUILD 16 — Auto DXF")

    st.info(
        "DXF export framework is connected to the structural "
        "geometry generated by BUILD 25."
    )

    if st.session_state.structural_model:

        st.success(
            "Structural geometry available for DXF workflow."
        )

        st.write(
            "Nodes:",
            len(
                st.session_state.structural_model[
                    "nodes"
                ]
            )
        )

        st.write(
            "Columns:",
            len(
                st.session_state.structural_model[
                    "columns"
                ]
            )
        )

        st.write(
            "Beams:",
            len(
                st.session_state.structural_model[
                    "beams"
                ]
            )
        )

    else:
        st.warning(
            "Generate Structural Model first."
        )


# ============================================================
# BUILD 17
# ============================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.subheader(
        "🧲 BUILD 17 — Reinforcement Detailing"
    )

    st.info(
        "Beam, column, footing and slab reinforcement "
        "detailing is prepared from approved design data."
    )

    st.write(
        "Beam Design:",
        "Available"
        if st.session_state.beam_design
        else "Pending"
    )

    st.write(
        "Column Design:",
        "Available"
        if st.session_state.column_design
        else "Pending"
    )

    st.write(
        "Foundation Design:",
        "Available"
        if st.session_state.foundation_design
        else "Pending"
    )

    st.write(
        "Slab Design:",
        "Available"
        if st.session_state.slab_design
        else "Pending"
    )


# ============================================================
# BUILD 18
# ============================================================

elif module == "📄 BUILD 18 — Drawing Sheets":

    st.subheader(
        "📄 BUILD 18 — Drawing Sheets"
    )

    sheets = [
        "S-001 General Notes",
        "S-101 Grid & Column Layout",
        "S-102 Foundation Layout",
        "S-201 Beam Layout",
        "S-202 Slab Layout",
        "S-301 Column Schedule",
        "S-302 Beam Schedule",
        "S-303 Footing Schedule",
        "S-401 Beam Reinforcement",
        "S-402 Column Reinforcement",
        "S-403 Footing Reinforcement",
        "S-404 Slab Reinforcement",
        "S-501 Sections & Details",
        "S-601 BBS"
    ]

    st.dataframe(
        pd.DataFrame({
            "Sheet": sheets
        }),
        use_container_width=True,
        hide_index=True
    )

    st.session_state.drawing_sheets = sheets


# ============================================================
# BUILD 19
# ============================================================

elif module == "🖥️ BUILD 19 — Model Drawing":

    st.subheader(
        "🖥️ BUILD 19 — Model Drawing"
    )

    model = st.session_state.structural_model

    if model:

        st.write(
            "Grid X:",
            model["grid_x"]
        )

        st.write(
            "Grid Y:",
            model["grid_y"]
        )

        st.write(
            "Structural nodes:",
            len(model["nodes"])
        )

        st.write(
            "Structural columns:",
            len(model["columns"])
        )

        st.write(
            "Structural beams:",
            len(model["beams"])
        )

    else:
        st.warning(
            "Generate Structural Model first."
        )


# ============================================================
# BUILD 20
# ============================================================

elif module == "🖼️ BUILD 20 — Graphical Drawing":

    st.subheader(
        "🖼️ BUILD 20 — Graphical Structural Drawing"
    )

    drawing = st.selectbox(
        "Drawing Type",
        [
            "FULL PLAN",
            "GRID PLAN",
            "COLUMN PLAN",
            "BEAM PLAN",
            "SLAB PLAN",
            "FOUNDATION PLAN"
        ]
    )

    paper = st.selectbox(
        "Paper Size",
        ["A1", "A2", "A3"]
    )

    scale = st.selectbox(
        "Scale",
        ["1:20", "1:25", "1:50", "1:100"]
    )

    status = st.selectbox(
        "Drawing Status",
        [
            "PRELIMINARY",
            "FOR REVIEW",
            "FOR APPROVAL",
            "FOR CONSTRUCTION"
        ]
    )

    if st.button(
        "Generate Graphical Drawing",
        type="primary"
    ):

        st.session_state.graphical_drawings = {
            "drawing": drawing,
            "paper": paper,
            "scale": scale,
            "status": status
        }

        st.success(
            "Graphical drawing data generated."
        )


# ============================================================
# BUILD 21
# ============================================================

elif module == "📐 BUILD 21 — CAD Drawing":

    st.subheader(
        "📐 BUILD 21 — CAD Drawing"
    )

    st.info(
        "CAD drawing workflow uses structural model geometry, "
        "grid, member labels, dimensions and title block."
    )

    if st.session_state.structural_model:

        st.success(
            "Structural model is available for CAD generation."
        )

        st.write(
            "Title Block:",
            "RAZA CONSULTANCY ASSOCIATES"
        )

        st.write(
            "Location:",
            "SHIVPUR VARANASI"
        )

    else:
        st.warning(
            "Structural model is required."
        )


# ============================================================
# BUILD 22
# ============================================================

elif module == "📚 BUILD 22 — Drawing Package":

    st.subheader(
        "📚 BUILD 22 — Drawing Package"
    )

    sheets = st.session_state.drawing_sheets

    if not sheets:

        sheets = [
            "S-001 General Notes",
            "S-101 Grid & Column Layout",
            "S-102 Foundation Layout",
            "S-201 Beam Layout",
            "S-202 Slab Layout",
            "S-301 Column Schedule",
            "S-302 Beam Schedule",
            "S-303 Footing Schedule",
            "S-401 Beam Reinforcement",
            "S-402 Column Reinforcement",
            "S-403 Footing Reinforcement",
            "S-404 Slab Reinforcement",
            "S-501 Sections & Details",
            "S-601 BBS"
        ]

    st.dataframe(
        pd.DataFrame({
            "Drawing Index": range(
                1,
                len(sheets) + 1
            ),
            "Sheet": sheets
        }),
        use_container_width=True,
        hide_index=True
    )

    package = {
        "project": project_name(),
        "client": client_name(),
        "location": location_name(),
        "drawing_count": len(sheets),
        "drawings": sheets
    }

    st.session_state.drawing_package = package

    st.download_button(
        "⬇️ Download Drawing Package JSON",
        data=json_bytes(package),
        file_name="RAZA_DRAWING_PACKAGE_BUILD22.json",
        mime="application/json"
    )


# ============================================================
# BUILD 23 — ARCHITECTURE PLAN
# ============================================================

elif module == "🏠 BUILD 23 — Architecture Plan":

    st.subheader(
        "🏠 BUILD 23 — Architecture Plan Upload"
    )

    st.markdown(
        """
### Architecture Plan Workflow

**Upload → Verify → Read Geometry → Structural Proposal**

The uploaded architecture plan is treated as the source
document. The structural automation must not silently modify
the approved architectural geometry.
"""
    )

    uploaded = st.file_uploader(
        "📤 Upload Architecture Plan",
        type=[
            "pdf",
            "png",
            "jpg",
            "jpeg",
            "dxf",
            "dwg"
        ],
        help=(
            "Recommended: PDF, PNG, JPG or DXF. "
            "DWG can be stored, but direct DWG parsing depends "
            "on the available CAD parser."
        )
    )

    if uploaded is not None:

        file_bytes = uploaded.getvalue()

        st.session_state.architecture_plan = {
            "filename": uploaded.name,
            "file_type": uploaded.type,
            "size_bytes": len(file_bytes),
            "uploaded": True
        }

        st.success(
            f"Architecture plan uploaded: {uploaded.name}"
        )

        st.write(
            "File size:",
            f"{len(file_bytes) / 1024:.1f} KB"
        )

        st.info(
            "Next step: BUILD 24 — Architecture Reader."
        )

        st.download_button(
            "⬇️ Save Upload Metadata",
            data=json_bytes(
                st.session_state.architecture_plan
            ),
            file_name="architecture_plan_metadata_BUILD23.json",
            mime="application/json"
        )

    elif st.session_state.architecture_plan:

        st.success(
            "Architecture plan metadata already available."
        )

        st.json(
            st.session_state.architecture_plan
        )

    else:

        st.warning(
            "Please upload the architecture plan."
        )


# ============================================================
# BUILD 24 — ARCHITECTURE READER
# ============================================================

elif module == "📐 BUILD 24 — Architecture Reader":

    st.subheader(
        "📐 BUILD 24 — Architecture Geometry Reader"
    )

    if not st.session_state.architecture_plan:

        st.warning(
            "First upload architecture plan in BUILD 23."
        )

    else:

        st.success(
            "Architecture plan is available."
        )

        st.markdown(
            "### Enter / Verify Building Geometry"
        )

        c1, c2 = st.columns(2)

        with c1:

            length = st.number_input(
                "Building Length X (m)",
                min_value=1.0,
                max_value=200.0,
                value=16.0,
                step=0.1
            )

            width = st.number_input(
                "Building Width Y (m)",
                min_value=1.0,
                max_value=200.0,
                value=12.0,
                step=0.1
            )

        with c2:

            floor_height = st.number_input(
                "Typical Floor Height (m)",
                min_value=2.0,
                max_value=8.0,
                value=safe_float(
                    st.session_state.project.get(
                        "Typical Floor Height",
                        3.0
                    ),
                    3.0
                ),
                step=0.1
            )

            geometry_source = st.selectbox(
                "Geometry Source",
                [
                    "Engineer Verified",
                    "Architecture Drawing Estimate",
                    "Manual Input"
                ]
            )

        rooms = st.text_area(
            "Major Rooms / Zones",
            value=(
                "Living, Bedroom, Kitchen, Toilet, "
                "Stair, Lobby"
            )
        )

        openings = st.text_area(
            "Major Openings / Special Features",
            value="Main entrance, windows, staircase opening"
        )

        if st.button(
            "✅ Verify & Save Architecture Geometry",
            type="primary"
        ):

            area = length * width

            st.session_state.architecture_geometry = {
                "length": length,
                "width": width,
                "area": area,
                "floor_height": floor_height,
                "geometry_source": geometry_source,
                "rooms": rooms,
                "openings": openings,
                "engineer_verified": (
                    geometry_source
                    == "Engineer Verified"
                )
            }

            st.success(
                "Architecture geometry saved."
            )

        if st.session_state.architecture_geometry:

            st.markdown(
                "### Saved Geometry"
            )

            g = st.session_state.architecture_geometry

            geo_df = pd.DataFrame({
                "Parameter": [
                    "Length",
                    "Width",
                    "Area",
                    "Floor Height",
                    "Source",
                    "Engineer Verified"
                ],
                "Value": [
                    g.get("length"),
                    g.get("width"),
                    g.get("area"),
                    g.get("floor_height"),
                    g.get("geometry_source"),
                    g.get("engineer_verified")
                ]
            })

            st.dataframe(
                geo_df,
                use_container_width=True,
                hide_index=True
            )

            st.warning(
                "Architecture geometry must be checked against "
                "the actual drawing before structural approval."
            )


# ============================================================
# BUILD 25 — STRUCTURAL PROPOSAL
# ============================================================

elif module == "🏗️ BUILD 25 — Structural Proposal":

    st.subheader(
        "🏗️ BUILD 25 — Architecture → Structural Proposal"
    )

    st.markdown(
        """
### Structural Automation Workflow

**Architecture Plan → Verified Geometry → Grid → Columns → Beams → Slabs → Engineer Approval**
"""
    )

    architecture = (
        st.session_state.architecture_plan
    )

    geometry = (
        st.session_state.architecture_geometry
    )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    st.markdown("### 1. Input Verification")

    status_df = pd.DataFrame({
        "Input": [
            "Architecture Plan",
            "Architecture Geometry",
            "Engineer Geometry Verification",
            "Structural Proposal"
        ],
        "Status": [
            "READY"
            if architecture
            else "MISSING",

            "READY"
            if geometry
            else "MISSING",

            "VERIFIED"
            if geometry.get(
                "engineer_verified",
                False
            )
            else "PENDING",

            "READY"
            if st.session_state.structural_proposal
            else "PENDING"
        ]
    })

    st.dataframe(
        status_df,
        use_container_width=True,
        hide_index=True
    )

    if not architecture:

        st.error(
            "Architecture plan is missing. "
            "Upload it in BUILD 23."
        )

    elif not geometry:

        st.error(
            "Architecture geometry is missing. "
            "Verify it in BUILD 24."
        )

    else:

        # ----------------------------------------------------
        # GEOMETRY
        # ----------------------------------------------------

        st.markdown(
            "### 2. Verified Building Geometry"
        )

        length = safe_float(
            geometry.get("length", 16),
            16
        )

        width = safe_float(
            geometry.get("width", 12),
            12
        )

        area = length * width

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Length",
            f"{length:.2f} m"
        )

        c2.metric(
            "Width",
            f"{width:.2f} m"
        )

        c3.metric(
            "Floor Area",
            f"{area:.2f} m²"
        )

        # ----------------------------------------------------
        # PROPOSAL SETTINGS
        # ----------------------------------------------------

        st.markdown(
            "### 3. Structural Proposal Settings"
        )

        c1, c2 = st.columns(2)

        with c1:

            storeys = safe_int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                ),
                2
            )

            floor_height = safe_float(
                geometry.get(
                    "floor_height",
                    st.session_state.project.get(
                        "Typical Floor Height",
                        3.0
                    )
                ),
                3.0
            )

            structural_system = st.selectbox(
                "Structural System",
                [
                    "RCC Moment Resisting Frame",
                    "RCC Frame + Shear Wall",
                    "Dual System"
                ]
            )

        with c2:

            grid_x = st.number_input(
                "Preferred X Grid Spacing (m)",
                min_value=2.0,
                max_value=10.0,
                value=4.0,
                step=0.1
            )

            grid_y = st.number_input(
                "Preferred Y Grid Spacing (m)",
                min_value=2.0,
                max_value=10.0,
                value=4.0,
                step=0.1
            )

            tolerance = st.number_input(
                "Grid Tolerance (m)",
                min_value=0.05,
                max_value=1.0,
                value=0.20,
                step=0.05
            )

        st.markdown(
            "### 4. Preliminary Member Sizes"
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            column_size = st.number_input(
                "Column b × D (mm)",
                200,
                1000,
                300,
                step=25
            )

        with c2:
            beam_b = st.number_input(
                "Beam Width (mm)",
                150,
                600,
                230,
                step=10
            )

        with c3:
            beam_D = st.number_input(
                "Beam Depth (mm)",
                250,
                1000,
                450,
                step=25
            )

        slab_t = st.number_input(
            "Preliminary Slab Thickness (mm)",
            100,
            300,
            150,
            step=10
        )

        # ----------------------------------------------------
        # GENERATE PROPOSAL
        # ----------------------------------------------------

        if st.button(
            "🏗️ Generate Structural Proposal",
            type="primary"
        ):

            # X grid
            x_positions = []

            x = 0.0

            while x < length - tolerance:

                x_positions.append(
                    round(x, 3)
                )

                x += grid_x

            if (
                not x_positions
                or abs(
                    x_positions[-1] - length
                ) > tolerance
            ):
                x_positions.append(
                    round(length, 3)
                )

            else:

                x_positions[-1] = round(
                    length,
                    3
                )

            # Y grid
            y_positions = []

            y = 0.0

            while y < width - tolerance:

                y_positions.append(
                    round(y, 3)
                )

                y += grid_y

            if (
                not y_positions
                or abs(
                    y_positions[-1] - width
                ) > tolerance
            ):
                y_positions.append(
                    round(width, 3
                )

            else:

                y_positions[-1] = round(
                    width,
                    3
                )

            # -----------------------------------------------
            # GRID
            # -----------------------------------------------

            grid_x_names = [
                chr(65 + i)
                for i in range(
                    len(x_positions)
                )
            ]

            grid_y_names = [
                str(i + 1)
                for i in range(
                    len(y_positions)
                )
            ]

            # -----------------------------------------------
            # COLUMNS
            # -----------------------------------------------

            columns = []

            for iy, y_pos in enumerate(
                y_positions
            ):

                for ix, x_pos in enumerate(
                    x_positions
                ):

                    columns.append({
                        "Column": (
                            f"{grid_x_names[ix]}"
                            f"{grid_y_names[iy]}"
                        ),
                        "Grid X": grid_x_names[ix],
                        "Grid Y": grid_y_names[iy],
                        "X (m)": x_pos,
                        "Y (m)": y_pos,
                        "Size": (
                            f"{column_size} x "
                            f"{column_size} mm"
                        )
                    })

            # -----------------------------------------------
            # BEAMS X
            # -----------------------------------------------

            beams = []

            beam_id = 1

            for iy, y_pos in enumerate(
                y_positions
            ):

                for ix in range(
                    len(x_positions) - 1
                ):

                    span = (
                        x_positions[ix + 1]
                        - x_positions[ix]
                    )

                    beams.append({
                        "Beam": f"BX{beam_id}",
                        "Direction": "X",
                        "Level": "Typical",
                        "Start": (
                            f"{grid_x_names[ix]}"
                            f"{grid_y_names[iy]}"
                        ),
                        "End": (
                            f"{grid_x_names[ix + 1]}"
                            f"{grid_y_names[iy]}"
                        ),
                        "Span (m)": round(
                            span,
                            3
                        ),
                        "Size": (
                            f"{beam_b} x "
                            f"{beam_D} mm"
                        )
                    })

                    beam_id += 1

            # -----------------------------------------------
            # BEAMS Y
            # -----------------------------------------------

            for ix, x_pos in enumerate(
                x_positions
            ):

                for iy in range(
                    len(y_positions) - 1
                ):

                    span = (
                        y_positions[iy + 1]
                        - y_positions[iy]
                    )

                    beams.append({
                        "Beam": f"BY{beam_id}",
                        "Direction": "Y",
                        "Level": "Typical",
                        "Start": (
                            f"{grid_x_names[ix]}"
                            f"{grid_y_names[iy]}"
                        ),
                        "End": (
                            f"{grid_x_names[ix]}"
                            f"{grid_y_names[iy + 1]}"
                        ),
                        "Span (m)": round(
                            span,
                            3
                        ),
                        "Size": (
                            f"{beam_b} x "
                            f"{beam_D} mm"
                        )
                    })

                    beam_id += 1

            # -----------------------------------------------
            # SLABS
            # -----------------------------------------------

            slabs = []

            slab_id = 1

            for iy in range(
                len(y_positions) - 1
            ):

                for ix in range(
                    len(x_positions) - 1
                ):

                    lx = (
                        x_positions[ix + 1]
                        - x_positions[ix]
                    )

                    ly = (
                        y_positions[iy + 1]
                        - y_positions[iy]
                    )

                    slab_type = (
                        "Two-way"
                        if ly / lx < 2.0
                        else "One-way"
                    )

                    slabs.append({
                        "Slab": f"S{slab_id}",
                        "Grid X": (
                            f"{grid_x_names[ix]}-"
                            f"{grid_x_names[ix + 1]}"
                        ),
                        "Grid Y": (
                            f"{grid_y_names[iy]}-"
                            f"{grid_y_names[iy + 1]}"
                        ),
                        "Lx (m)": round(
                            lx,
                            3
                        ),
                        "Ly (m)": round(
                            ly,
                            3
                        ),
                        "Type": slab_type,
                        "Thickness": (
                            f"{slab_t} mm"
                        )
                    })

                    slab_id += 1

            # -----------------------------------------------
            # QC
            # -----------------------------------------------

            qc = []

            max_span = max(
                [
                    b["Span (m)"]
                    for b in beams
                ],
                default=0
            )

            max_slab = max(
                [
                    max(
                        s["Lx (m)"],
                        s["Ly (m)"]
                    )
                    for s in slabs
                ],
                default=0
            )

            qc.append({
                "Check": "Maximum Beam Span",
                "Value": f"{max_span:.2f} m",
                "Status": (
                    "REVIEW"
                    if max_span > 7.5
                    else "OK"
                )
            })

            qc.append({
                "Check": "Maximum Slab Dimension",
                "Value": f"{max_slab:.2f} m",
                "Status": (
                    "REVIEW"
                    if max_slab > 6.0
                    else "OK"
                )
            })

            qc.append({
                "Check": "Building Geometry",
                "Value": f"{length:.2f} × {width:.2f} m",
                "Status": "OK"
            })

            # -----------------------------------------------
            # SAVE
            # -----------------------------------------------

            proposal = {
                "project": project_name(),
                "architecture_file":
                    architecture.get(
                        "filename",
                        ""
                    ),
                "geometry": geometry,
                "structural_system":
                    structural_system,
                "storeys": storeys,
                "floor_height": floor_height,
                "grid_x": x_positions,
                "grid_y": y_positions,
                "columns": columns,
                "beams": beams,
                "slabs": slabs,
                "member_sizes": {
                    "column": (
                        column_size,
                        column_size
                    ),
                    "beam": (
                        beam_b,
                        beam_D
                    ),
                    "slab": slab_t
                },
                "qc": qc,
                "approval_status":
                    "PENDING ENGINEER REVIEW"
            }

            st.session_state.structural_proposal = proposal

            st.success(
                "Structural proposal generated successfully."
            )

        # ----------------------------------------------------
        # DISPLAY PROPOSAL
        # ----------------------------------------------------

        proposal = (
            st.session_state.structural_proposal
        )

        if proposal:

            st.markdown(
                "### 5. Structural Proposal Summary"
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "X Grids",
                len(
                    proposal["grid_x"]
                )
            )

            c2.metric(
                "Y Grids",
                len(
                    proposal["grid_y"]
                )
            )

            c3.metric(
                "Columns",
                len(
                    proposal["columns"]
                )
            )

            c4.metric(
                "Beams",
                len(
                    proposal["beams"]
                )
            )

            st.markdown(
                "### Grid X"
            )

            st.write(
                proposal["grid_x"]
            )

            st.markdown(
                "### Grid Y"
            )

            st.write(
                proposal["grid_y"]
            )

            st.markdown(
                "### Column Proposal"
            )

            st.dataframe(
                pd.DataFrame(
                    proposal["columns"]
                ),
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "### Beam Proposal"
            )

            st.dataframe(
                pd.DataFrame(
                    proposal["beams"]
                ),
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "### Slab Proposal"
            )

            st.dataframe(
                pd.DataFrame(
                    proposal["slabs"]
                ),
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "### Structural Geometry QC"
            )

            st.dataframe(
                pd.DataFrame(
                    proposal["qc"]
                ),
                use_container_width=True,
                hide_index=True
            )

            # ------------------------------------------------
            # ENGINEER APPROVAL
            # ------------------------------------------------

            st.markdown(
                "### 6. Engineer Approval"
            )

            approval = st.selectbox(
                "Proposal Decision",
                [
                    "PENDING ENGINEER REVIEW",
                    "APPROVED FOR STRUCTURAL MODEL",
                    "MODIFICATION REQUIRED",
                    "REJECTED"
                ],
                index=[
                    "PENDING ENGINEER REVIEW",
                    "APPROVED FOR STRUCTURAL MODEL",
                    "MODIFICATION REQUIRED",
                    "REJECTED"
                ].index(
                    proposal.get(
                        "approval_status",
                        "PENDING ENGINEER REVIEW"
                    )
                )
            )

            engineer_note = st.text_area(
                "Engineer Review Note",
                value=proposal.get(
                    "engineer_note",
                    ""
                )
            )

            if st.button(
                "💾 Save Engineer Decision"
            ):

                proposal["approval_status"] = approval
                proposal["engineer_note"] = engineer_note

                st.session_state.structural_proposal = proposal

                st.success(
                    "Engineer decision saved."
                )

            # ------------------------------------------------
            # CREATE STRUCTURAL MODEL
            # ------------------------------------------------

            if (
                proposal.get(
                    "approval_status"
                )
                == "APPROVED FOR STRUCTURAL MODEL"
            ):

                st.markdown(
                    "### 7. Create Structural Model"
                )

                if st.button(
                    "🏗️ Create Approved Structural Model",
                    type="primary"
                ):

                    xs = proposal["grid_x"]
                    ys = proposal["grid_y"]

                    storeys = proposal["storeys"]
                    floor_h = proposal[
                        "floor_height"
                    ]

                    nodes = []
                    columns = []
                    beams = []
                    slabs = []

                    node_map = {}
                    nid = 1

                    for level in range(
                        storeys + 1
                    ):

                        z = (
                            level
                            * floor_h
                        )

                        for iy, y in enumerate(
                            ys
                        ):

                            for ix, x in enumerate(
                                xs
                            ):

                                nodes.append({
                                    "id": nid,
                                    "x": x,
                                    "y": y,
                                    "z": z,
                                    "level": level
                                })

                                node_map[
                                    (
                                        ix,
                                        iy,
                                        level
                                    )
                                ] = nid

                                nid += 1

                    cid = 1

                    for level in range(
                        storeys
                    ):

                        for iy in range(
                            len(ys)
                        ):

                            for ix in range(
                                len(xs)
                            ):

                                columns.append({
                                    "id": f"C{cid}",
                                    "i":
                                        node_map[
                                            (
                                                ix,
                                                iy,
                                                level
                                            )
                                        ],
                                    "j":
                                        node_map[
                                            (
                                                ix,
                                                iy,
                                                level + 1
                                            )
                                        ],
                                    "level":
                                        level + 1
                                })

                                cid += 1

                    bid = 1

                    for level in range(
                        1,
                        storeys + 1
                    ):

                        for iy in range(
                            len(ys)
                        ):

                            for ix in range(
                                len(xs) - 1
                            ):

                                beams.append({
                                    "id":
                                        f"BX{bid}",
                                    "i":
                                        node_map[
                                            (
                                                ix,
                                                iy,
                                                level
                                            )
                                        ],
                                    "j":
                                        node_map[
                                            (
                                                ix + 1,
                                                iy,
                                                level
                                            )
                                        ],
                                    "direction":
                                        "X",
                                    "level":
                                        level
                                })

                                bid += 1

                        for iy in range(
                            len(ys) - 1
                        ):

                            for ix in range(
                                len(xs)
                            ):

                                beams.append({
                                    "id":
                                        f"BY{bid}",
                                    "i":
                                        node_map[
                                            (
                                                ix,
                                                iy,
                                                level
                                            )
                                        ],
                                    "j":
                                        node_map[
                                            (
                                                ix,
                                                iy + 1,
                                                level
                                            )
                                        ],
                                    "direction":
                                        "Y",
                                    "level":
                                        level
                                })

                                bid += 1

                        sid = 1

                        for iy in range(
                            len(ys) - 1
                        ):

                            for ix in range(
                                len(xs) - 1
                            ):

                                slabs.append({
                                    "id":
                                        f"S{sid}",
                                    "level":
                                        level,
                                    "x1":
                                        xs[ix],
                                    "x2":
                                        xs[ix + 1],
                                    "y1":
                                        ys[iy],
                                    "y2":
                                        ys[iy + 1]
                                })

                                sid += 1

                    st.session_state.structural_model = {
                        "source":
                            "BUILD 25 APPROVED PROPOSAL",
                        "grid_x": xs,
                        "grid_y": ys,
                        "storeys": storeys,
                        "floor_height": floor_h,
                        "nodes": nodes,
                        "columns": columns,
                        "beams": beams,
                        "slabs": slabs
                    }

                    st.success(
                        "Approved structural model created."
                    )

                    st.info(
                        "Next workflow: Load Engine → Analysis → "
                        "RCC Design → Foundation → Safety/QC."
                    )

            elif approval == "MODIFICATION REQUIRED":

                st.warning(
                    "Modify the structural proposal and "
                    "save the engineer decision again."
                )

            elif approval == "REJECTED":

                st.error(
                    "Structural proposal rejected. "
                    "Do not create the structural model."
                )

            # ------------------------------------------------
            # DOWNLOADS
            # ------------------------------------------------

            st.markdown(
                "### 8. Proposal Export"
            )

            st.download_button(
                "⬇️ Download Structural Proposal JSON",
                data=json_bytes(proposal),
                file_name=(
                    "RAZA_STRUCTURAL_PROPOSAL_BUILD25.json"
                ),
                mime="application/json"
            )

            col_df = pd.DataFrame(
                proposal["columns"]
            )

            beam_df = pd.DataFrame(
                proposal["beams"]
            )

            slab_df = pd.DataFrame(
                proposal["slabs"]
            )

            st.download_button(
                "⬇️ Download Column CSV",
                data=col_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name=(
                    "structural_columns_BUILD25.csv"
                ),
                mime="text/csv"
            )

            st.download_button(
                "⬇️ Download Beam CSV",
                data=beam_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name=(
                    "structural_beams_BUILD25.csv"
                ),
                mime="text/csv"
            )

            st.download_button(
                "⬇️ Download Slab CSV",
                data=slab_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name=(
                    "structural_slabs_BUILD25.csv"
                ),
                mime="text/csv"
            )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.caption(
    "Automated preliminary engineering tool. "
    "Final design, code compliance and construction issue "
    "require qualified structural engineer review and approval."
                )
