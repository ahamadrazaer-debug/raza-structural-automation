import streamlit as st
import pandas as pd
import numpy as np
import math
import json
import io
from datetime import datetime

# =========================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 19
# MODEL-BASED STRUCTURAL DRAWING GENERATOR
# =========================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
    page_icon="🏗️",
    layout="wide"
)

# =========================================================
# SESSION STATE
# =========================================================

DEFAULT_KEYS = [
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
    "dxf_data",
    "drawing_sheets",
    "drawing_package",
    "model_drawings"
]

for key in DEFAULT_KEYS:
    if key not in st.session_state:
        st.session_state[key] = {} if key not in [
            "bbs_data",
            "boq_data",
            "drawing_sheets"
        ] else []


# =========================================================
# HELPERS
# =========================================================

def safe_float(v, default=0.0):
    try:
        return float(v)
    except Exception:
        return default


def safe_int(v, default=0):
    try:
        return int(v)
    except Exception:
        return default


def bar_area(d):
    return math.pi * d ** 2 / 4.0


def project_name():
    return st.session_state.project.get(
        "Project Name",
        "RAZA STRUCTURAL PROJECT"
    )


def client_name():
    return st.session_state.project.get(
        "Client",
        "RAZA CONSULTANCY"
    )


def location_name():
    return st.session_state.project.get(
        "Location",
        "SHIVPUR VARANASI"
    )


def distance(x1, y1, x2, y2):
    return math.sqrt(
        (x2 - x1) ** 2 +
        (y2 - y1) ** 2
    )


# =========================================================
# MODEL GENERATOR
# =========================================================

def generate_structural_model(
    nx,
    ny,
    sx,
    sy,
    floors,
    floor_h,
    col_size,
    beam_size
):

    nodes = []
    columns = []
    beams = []
    slabs = []

    node_map = {}
    node_id = 1

    # -----------------------------
    # NODES
    # -----------------------------

    for level in range(floors + 1):

        z = level * floor_h

        for j in range(ny):

            for i in range(nx):

                x = i * sx
                y = j * sy

                node_map[(level, i, j)] = node_id

                nodes.append({
                    "Node": node_id,
                    "Level": level,
                    "Grid X": i + 1,
                    "Grid Y": j + 1,
                    "X": x,
                    "Y": y,
                    "Z": z
                })

                node_id += 1

    # -----------------------------
    # COLUMNS
    # -----------------------------

    col_id = 1

    for level in range(floors):

        for j in range(ny):

            for i in range(nx):

                n1 = node_map[(level, i, j)]
                n2 = node_map[(level + 1, i, j)]

                columns.append({
                    "Column": f"C{col_id}",
                    "Level": level + 1,
                    "Grid": f"{i + 1}/{j + 1}",
                    "I Node": n1,
                    "J Node": n2,
                    "Size": col_size
                })

                col_id += 1

    # -----------------------------
    # BEAMS X
    # -----------------------------

    beam_id = 1

    for level in range(1, floors + 1):

        for j in range(ny):

            for i in range(nx - 1):

                n1 = node_map[(level, i, j)]
                n2 = node_map[(level, i + 1, j)]

                beams.append({
                    "Beam": f"BX{beam_id}",
                    "Level": level,
                    "Direction": "X",
                    "I Node": n1,
                    "J Node": n2,
                    "Size": beam_size
                })

                beam_id += 1

    # -----------------------------
    # BEAMS Y
    # -----------------------------

    for level in range(1, floors + 1):

        for j in range(ny - 1):

            for i in range(nx):

                n1 = node_map[(level, i, j)]
                n2 = node_map[(level, i, j + 1)]

                beams.append({
                    "Beam": f"BY{beam_id}",
                    "Level": level,
                    "Direction": "Y",
                    "I Node": n1,
                    "J Node": n2,
                    "Size": beam_size
                })

                beam_id += 1

    # -----------------------------
    # SLAB PANELS
    # -----------------------------

    slab_id = 1

    for level in range(1, floors + 1):

        for j in range(ny - 1):

            for i in range(nx - 1):

                slabs.append({
                    "Slab": f"S{slab_id}",
                    "Level": level,
                    "Grid": f"{i + 1}-{i + 2}/{j + 1}-{j + 2}",
                    "Lx": sx,
                    "Ly": sy,
                    "Thickness": 150
                })

                slab_id += 1

    return {
        "nodes": nodes,
        "columns": columns,
        "beams": beams,
        "slabs": slabs,
        "grid_x": nx,
        "grid_y": ny,
        "spacing_x": sx,
        "spacing_y": sy,
        "floors": floors,
        "floor_height": floor_h
    }


# =========================================================
# DRAWING GEOMETRY
# =========================================================

def generate_grid_geometry(model):

    nx = model["grid_x"]
    ny = model["grid_y"]
    sx = model["spacing_x"]
    sy = model["spacing_y"]

    geometry = []

    for i in range(nx):

        x = i * sx

        geometry.append({
            "Type": "GRID",
            "Grid": str(i + 1),
            "Direction": "X",
            "X1": x,
            "Y1": 0,
            "X2": x,
            "Y2": (ny - 1) * sy
        })

    for j in range(ny):

        y = j * sy

        geometry.append({
            "Type": "GRID",
            "Grid": chr(65 + j),
            "Direction": "Y",
            "X1": 0,
            "Y1": y,
            "X2": (nx - 1) * sx,
            "Y2": y
        })

    return geometry


def generate_column_geometry(model):

    nodes = {
        n["Node"]: n
        for n in model["nodes"]
    }

    geometry = []

    for c in model["columns"]:

        n = nodes[c["I Node"]]

        geometry.append({
            "Type": "COLUMN",
            "Mark": c["Column"],
            "Level": c["Level"],
            "X": n["X"],
            "Y": n["Y"],
            "Size": c["Size"]
        })

    return geometry


def generate_beam_geometry(model):

    nodes = {
        n["Node"]: n
        for n in model["nodes"]
    }

    geometry = []

    for b in model["beams"]:

        n1 = nodes[b["I Node"]]
        n2 = nodes[b["J Node"]]

        geometry.append({
            "Type": "BEAM",
            "Mark": b["Beam"],
            "Level": b["Level"],
            "Direction": b["Direction"],
            "X1": n1["X"],
            "Y1": n1["Y"],
            "X2": n2["X"],
            "Y2": n2["Y"],
            "Size": b["Size"]
        })

    return geometry


def generate_slab_geometry(model):

    nx = model["grid_x"]
    ny = model["grid_y"]
    sx = model["spacing_x"]
    sy = model["spacing_y"]

    geometry = []

    slab_id = 1

    for level in range(1, model["floors"] + 1):

        for j in range(ny - 1):

            for i in range(nx - 1):

                x1 = i * sx
                y1 = j * sy
                x2 = (i + 1) * sx
                y2 = (j + 1) * sy

                geometry.append({
                    "Type": "SLAB",
                    "Mark": f"S{slab_id}",
                    "Level": level,
                    "X1": x1,
                    "Y1": y1,
                    "X2": x2,
                    "Y2": y2,
                    "Thickness": 150
                })

                slab_id += 1

    return geometry


def generate_foundation_geometry(model):

    nodes = {
        n["Node"]: n
        for n in model["nodes"]
    }

    geometry = []

    for c in model["columns"]:

        if c["Level"] != 1:
            continue

        n = nodes[c["I Node"]]

        geometry.append({
            "Type": "FOOTING",
            "Mark": f"F{c['Column'][1:]}",
            "X": n["X"],
            "Y": n["Y"],
            "Size": "1500x1500"
        })

    return geometry


# =========================================================
# SCHEDULES
# =========================================================

def generate_column_schedule(model):

    rows = []

    unique = {}

    for c in model["columns"]:

        unique[c["Size"]] = c["Size"]

    count = 1

    for size in unique:

        rows.append({
            "Type": "C",
            "Mark": f"C{count}",
            "Size": size,
            "Main Bars": "8-16Ø",
            "Ties": "8Ø @ 150 c/c",
            "Concrete": st.session_state.project.get(
                "Concrete Grade",
                "M25"
            ),
            "Steel": st.session_state.project.get(
                "Reinforcement Grade",
                "Fe500"
            )
        })

        count += 1

    return rows


def generate_beam_schedule(model):

    rows = []

    unique = {}

    for b in model["beams"]:
        unique[b["Size"]] = b["Size"]

    count = 1

    for size in unique:

        rows.append({
            "Type": "B",
            "Mark": f"B{count}",
            "Size": size,
            "Top Reinforcement": "2-16Ø",
            "Bottom Reinforcement": "2-16Ø",
            "Stirrups": "8Ø @ 150 c/c"
        })

        count += 1

    return rows


def generate_footing_schedule(model):

    rows = []

    footing_count = len([
        c for c in model["columns"]
        if c["Level"] == 1
    ])

    for i in range(1, footing_count + 1):

        rows.append({
            "Mark": f"F{i}",
            "Size": "1500 x 1500",
            "Depth": "450",
            "Bottom X": "12Ø @ 150",
            "Bottom Y": "12Ø @ 150"
        })

    return rows


def generate_slab_schedule(model):

    rows = []

    for s in model["slabs"][:100]:

        rows.append({
            "Mark": s["Slab"],
            "Level": s["Level"],
            "Panel": s["Grid"],
            "Thickness": s["Thickness"],
            "Main X": "10Ø @ 150",
            "Main Y": "8Ø @ 150"
        })

    return rows


# =========================================================
# DRAWING PACKAGE
# =========================================================

def create_sheet(
    no,
    title,
    category,
    paper,
    scale,
    revision,
    status
):

    sizes = {
        "A1": (841, 594),
        "A2": (594, 420),
        "A3": (420, 297)
    }

    w, h = sizes.get(
        paper,
        (841, 594)
    )

    return {
        "Sheet No": no,
        "Title": title,
        "Category": category,
        "Paper": paper,
        "Width": w,
        "Height": h,
        "Scale": scale,
        "Revision": revision,
        "Status": status,
        "Project": project_name(),
        "Client": client_name(),
        "Location": location_name()
    }


def generate_model_based_sheets(
    model,
    paper,
    revision,
    status
):

    sheets = []

    sheets.append(
        create_sheet(
            "S-001",
            "GENERAL STRUCTURAL NOTES & INDEX",
            "GENERAL",
            paper,
            "NTS",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-101",
            "FOUNDATION LAYOUT",
            "FOUNDATION",
            paper,
            "1:50",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-102",
            "FOUNDATION / FOOTING SCHEDULE",
            "FOUNDATION",
            "A2",
            "1:20",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-201",
            "COLUMN LAYOUT",
            "COLUMN",
            paper,
            "1:50",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-202",
            "COLUMN SCHEDULE",
            "COLUMN",
            "A2",
            "1:20",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-301",
            "BEAM LAYOUT",
            "BEAM",
            paper,
            "1:50",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-302",
            "BEAM SCHEDULE",
            "BEAM",
            "A2",
            "1:20",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-401",
            "SLAB LAYOUT",
            "SLAB",
            paper,
            "1:50",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-402",
            "SLAB REINFORCEMENT",
            "SLAB",
            "A2",
            "1:50",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-501",
            "STAIRCASE STRUCTURAL DETAILS",
            "STAIR",
            "A2",
            "1:20",
            revision,
            status
        )
    )

    sheets.append(
        create_sheet(
            "S-601",
            "STRUCTURAL SECTIONS",
            "SECTION",
            paper,
            "1:50",
            revision,
            status
        )
    )

    return sheets


# =========================================================
# EXPORT PACKAGE
# =========================================================

def create_model_package():

    model = st.session_state.structural_model

    package = {
        "software": "RAZA STRUCTURAL AUTOMATION",
        "build": "BUILD 19",
        "generated": datetime.now().isoformat(),
        "project": st.session_state.project,
        "model": model,
        "grid_geometry": generate_grid_geometry(model),
        "column_geometry": generate_column_geometry(model),
        "beam_geometry": generate_beam_geometry(model),
        "slab_geometry": generate_slab_geometry(model),
        "foundation_geometry": generate_foundation_geometry(model),
        "column_schedule": generate_column_schedule(model),
        "beam_schedule": generate_beam_schedule(model),
        "footing_schedule": generate_footing_schedule(model),
        "slab_schedule": generate_slab_schedule(model),
        "drawing_sheets": st.session_state.drawing_sheets
    }

    return json.dumps(
        package,
        indent=2,
        default=str
    ).encode("utf-8")


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🏗️ RAZA STRUCTURAL")
st.sidebar.caption("RAZA CONSULTANCY ASSOCIATES")
st.sidebar.caption("SHIVPUR VARANASI")

module = st.sidebar.selectbox(
    "Select Module",
    [
        "🏠 Dashboard",
        "📁 Project",
        "🧱 Material Database",
        "⚖️ Load Engine",
        "🏗️ Structural Model",
        "📊 Analysis Engine",
        "🧮 RCC Beam Design",
        "⬛ RCC Slab Design",
        "🏢 RCC Column Design",
        "🔲 Foundation Design",
        "🛡️ Safety & QC",
        "📐 Structural Drawings",
        "🧲 BBS & Reinforcement",
        "📦 BOQ & Quantity",
        "📑 Final Structural Report",
        "🗂️ BUILD 16 — Auto DXF",
        "🧲 BUILD 17 — Detailing DXF",
        "📋 BUILD 18 — Drawing Sheets",
        "🏗️ BUILD 19 — Model Drawing"
    ]
)

# =========================================================
# DASHBOARD
# =========================================================

if module == "🏠 Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

    st.subheader("BUILD 19 — Model-Based Structural Drawing Generator")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Project",
        "READY"
        if st.session_state.project
        else "NOT SET"
    )

    c2.metric(
        "Structural Model",
        "READY"
        if st.session_state.structural_model
        else "NOT SET"
    )

    c3.metric(
        "Drawing Package",
        len(st.session_state.drawing_sheets)
    )

    c4.metric(
        "Build",
        "19"
    )

    st.divider()

    st.markdown(
        """
### BUILD 19 WORKFLOW

**Structural Model**
→ Grid Geometry  
→ Column Layout  
→ Beam Layout  
→ Slab Layout  
→ Foundation Layout  
→ Column Schedule  
→ Beam Schedule  
→ Footing Schedule  
→ Slab Schedule  
→ Drawing Sheet Package

### Important

This build creates **model-based drawing geometry and schedules**.
It is not a final construction drawing certification system.
        """
    )


# =========================================================
# PROJECT
# =========================================================

elif module == "📁 Project":

    st.title("📁 Project")

    c1, c2 = st.columns(2)

    with c1:

        project = st.text_input(
            "Project Name",
            st.session_state.project.get(
                "Project Name",
                "RAZA TEST RCC BUILDING"
            )
        )

        client = st.text_input(
            "Client",
            st.session_state.project.get(
                "Client",
                "RAZA CONSULTANCY"
            )
        )

        location = st.text_input(
            "Location",
            st.session_state.project.get(
                "Location",
                "Varanasi"
            )
        )

        use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Institutional",
                "Industrial",
                "Other"
            ]
        )

    with c2:

        floors = st.number_input(
            "Number of Storeys",
            1,
            100,
            safe_int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                ),
                2
            )
        )

        floor_height = st.number_input(
            "Floor Height (m)",
            2.0,
            10.0,
            3.0
        )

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
            ]
        )

        steel = st.selectbox(
            "Steel Grade",
            [
                "Fe415",
                "Fe415D",
                "Fe500",
                "Fe500D",
                "Fe550",
                "Fe550D",
                "Fe600"
            ]
        )

    if st.button(
        "💾 Save Project",
        type="primary"
    ):

        st.session_state.project = {
            "Project Name": project,
            "Client": client,
            "Location": location,
            "Building Use": use,
            "Number of Storeys": floors,
            "Typical Floor Height": floor_height,
            "Concrete Grade": concrete,
            "Reinforcement Grade": steel
        }

        st.success("Project saved.")


# =========================================================
# MATERIAL DATABASE
# =========================================================

elif module == "🧱 Material Database":

    st.title("🧱 Material Database")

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
        "fck MPa": [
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
        "fy MPa": [
            415,
            415,
            500,
            500,
            550,
            550,
            600
        ]
    })

    st.subheader("Concrete")
    st.dataframe(
        concrete_df,
        use_container_width=True
    )

    st.subheader("Steel")
    st.dataframe(
        steel_df,
        use_container_width=True
    )

    d = st.number_input(
        "Bar Diameter (mm)",
        6.0,
        50.0,
        16.0
    )

    st.metric(
        "Bar Area",
        f"{bar_area(d):.2f} mm²"
    )


# =========================================================
# LOAD ENGINE
# =========================================================

elif module == "⚖️ Load Engine":

    st.title("⚖️ Load Engine")

    slab_t = st.number_input(
        "Slab Thickness (mm)",
        100,
        500,
        150
    )

    finish = st.number_input(
        "Floor Finish (kN/m²)",
        0.0,
        10.0,
        1.0
    )

    live = st.number_input(
        "Live Load (kN/m²)",
        0.0,
        20.0,
        2.0
    )

    slab_weight = 25.0 * slab_t / 1000.0

    dead = slab_weight + finish

    factored = 1.5 * (dead + live)

    st.session_state.load_data = {
        "Slab Self Weight": slab_weight,
        "Floor Finish": finish,
        "Live Load": live,
        "Dead Load": dead,
        "Factored Gravity Load": factored
    }

    st.dataframe(
        pd.DataFrame(
            list(
                st.session_state.load_data.items()
            ),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )


# =========================================================
# STRUCTURAL MODEL
# =========================================================

elif module == "🏗️ Structural Model":

    st.title("🏗️ Structural Model")

    c1, c2, c3 = st.columns(3)

    with c1:

        nx = st.number_input(
            "X Grid Count",
            2,
            20,
            4
        )

        sx = st.number_input(
            "X Spacing (m)",
            1.0,
            20.0,
            4.0
        )

    with c2:

        ny = st.number_input(
            "Y Grid Count",
            2,
            20,
            4
        )

        sy = st.number_input(
            "Y Spacing (m)",
            1.0,
            20.0,
            4.0
        )

    with c3:

        floors = st.number_input(
            "Storeys",
            1,
            50,
            safe_int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                ),
                2
            )
        )

        floor_h = st.number_input(
            "Floor Height (m)",
            2.0,
            10.0,
            3.0
        )

    c1, c2 = st.columns(2)

    with c1:

        col_b = st.number_input(
            "Column Width (mm)",
            200,
            1000,
            300
        )

        col_d = st.number_input(
            "Column Depth (mm)",
            200,
            1000,
            300
        )

    with c2:

        beam_b = st.number_input(
            "Beam Width (mm)",
            150,
            800,
            230
        )

        beam_d = st.number_input(
            "Beam Depth (mm)",
            200,
            1000,
            450
        )

    if st.button(
        "🏗️ Generate / Update Structural Model",
        type="primary"
    ):

        model = generate_structural_model(
            nx,
            ny,
            sx,
            sy,
            floors,
            floor_h,
            f"{col_b}x{col_d}",
            f"{beam_b}x{beam_d}"
        )

        st.session_state.structural_model = model

        st.success(
            "Structural model generated successfully."
        )

    if st.session_state.structural_model:

        model = st.session_state.structural_model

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

        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "Nodes",
                "Columns",
                "Beams",
                "Slabs"
            ]
        )

        with tab1:
            st.dataframe(
                pd.DataFrame(model["nodes"]),
                use_container_width=True
            )

        with tab2:
            st.dataframe(
                pd.DataFrame(model["columns"]),
                use_container_width=True
            )

        with tab3:
            st.dataframe(
                pd.DataFrame(model["beams"]),
                use_container_width=True
            )

        with tab4:
            st.dataframe(
                pd.DataFrame(model["slabs"]),
                use_container_width=True
            )


# =========================================================
# ANALYSIS
# =========================================================

elif module == "📊 Analysis Engine":

    st.title("📊 Analysis Engine")

    if not st.session_state.structural_model:

        st.warning(
            "First create Structural Model."
        )

    else:

        model = st.session_state.structural_model

        st.session_state.analysis_results = {
            "Nodes": len(model["nodes"]),
            "Columns": len(model["columns"]),
            "Beams": len(model["beams"]),
            "Slabs": len(model["slabs"]),
            "Status": "PRELIMINARY"
        }

        st.dataframe(
            pd.DataFrame(
                list(
                    st.session_state.analysis_results.items()
                ),
                columns=[
                    "Parameter",
                    "Value"
                ]
            ),
            use_container_width=True
        )

        st.warning(
            "Preliminary analysis framework only. "
            "Not a validated FEM/seismic design engine."
        )


# =========================================================
# RCC BEAM
# =========================================================

elif module == "🧮 RCC Beam Design":

    st.title("🧮 RCC Beam Design")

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

    Mu = st.number_input(
        "Mu (kNm)",
        0.0,
        10000.0,
        100.0
    )

    fy = st.number_input(
        "fy (MPa)",
        250.0,
        700.0,
        500.0
    )

    cover = st.number_input(
        "Cover (mm)",
        15.0,
        100.0,
        30.0
    )

    d = D - cover - 8.0 - 8.0

    Ast = (
        Mu * 1e6
        /
        max(
            0.87 * fy * 0.9 * d,
            1
        )
    )

    st.metric(
        "Approx Required Ast",
        f"{Ast:.0f} mm²"
    )

    st.session_state.beam_design = {
        "Width": b,
        "Depth": D,
        "Mu": Mu,
        "Ast": Ast,
        "Status": "PRELIMINARY"
    }


# =========================================================
# RCC SLAB
# =========================================================

elif module == "⬛ RCC Slab Design":

    st.title("⬛ RCC Slab Design")

    lx = st.number_input(
        "Lx (m)",
        1.0,
        20.0,
        4.0
    )

    ly = st.number_input(
        "Ly (m)",
        1.0,
        20.0,
        5.0
    )

    thickness = st.number_input(
        "Thickness (mm)",
        100,
        500,
        150
    )

    ratio = ly / max(lx, 0.001)

    slab_type = (
        "ONE-WAY"
        if ratio >= 2
        else "TWO-WAY"
    )

    st.metric(
        "Slab Type",
        slab_type
    )

    st.session_state.slab_design = {
        "Lx": lx,
        "Ly": ly,
        "Thickness": thickness,
        "Type": slab_type,
        "Status": "PRELIMINARY"
    }


# =========================================================
# RCC COLUMN
# =========================================================

elif module == "🏢 RCC Column Design":

    st.title("🏢 RCC Column Design")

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

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    st.metric(
        "Ag",
        f"{Ag:.0f} mm²"
    )

    st.metric(
        "Minimum Steel",
        f"{Ast_min:.0f} mm²"
    )

    st.metric(
        "Maximum Steel",
        f"{Ast_max:.0f} mm²"
    )

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "Ag": Ag,
        "Ast Min": Ast_min,
        "Ast Max": Ast_max,
        "Status": "PRELIMINARY"
    }


# =========================================================
# FOUNDATION
# =========================================================

elif module == "🔲 Foundation Design":

    st.title("🔲 Foundation Design")

    load = st.number_input(
        "Service Load (kN)",
        0.0,
        50000.0,
        800.0
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        1000.0,
        150.0
    )

    area = load / max(sbc, 1)

    side = math.sqrt(area)

    st.metric(
        "Required Area",
        f"{area:.2f} m²"
    )

    st.metric(
        "Equivalent Square",
        f"{side:.2f} m"
    )

    st.session_state.foundation_design = {
        "Service Load": load,
        "SBC": sbc,
        "Required Area": area,
        "Equivalent Size": side,
        "Status": "PRELIMINARY"
    }


# =========================================================
# SAFETY QC
# =========================================================

elif module == "🛡️ Safety & QC":

    st.title("🛡️ Safety & QC")

    checks = []

    checks.append({
        "Check": "Project",
        "Status": "PASS"
        if st.session_state.project
        else "MISSING"
    })

    checks.append({
        "Check": "Structural Model",
        "Status": "PASS"
        if st.session_state.structural_model
        else "MISSING"
    })

    checks.append({
        "Check": "Analysis",
        "Status": "REVIEW"
        if st.session_state.analysis_results
        else "MISSING"
    })

    checks.append({
        "Check": "Drawing Package",
        "Status": "PASS"
        if st.session_state.drawing_sheets
        else "MISSING"
    })

    st.dataframe(
        pd.DataFrame(checks),
        use_container_width=True
    )

    st.warning(
        "QC screening only. Final engineering approval required."
    )


# =========================================================
# STRUCTURAL DRAWINGS
# =========================================================

elif module == "📐 Structural Drawings":

    st.title("📐 Structural Drawings")

    if not st.session_state.structural_model:

        st.warning(
            "Create Structural Model first."
        )

    else:

        model = st.session_state.structural_model

        st.subheader("Model Geometry")

        tabs = st.tabs(
            [
                "Grid",
                "Columns",
                "Beams",
                "Slabs",
                "Foundation"
            ]
        )

        with tabs[0]:
            st.dataframe(
                pd.DataFrame(
                    generate_grid_geometry(model)
                ),
                use_container_width=True
            )

        with tabs[1]:
            st.dataframe(
                pd.DataFrame(
                    generate_column_geometry(model)
                ),
                use_container_width=True
            )

        with tabs[2]:
            st.dataframe(
                pd.DataFrame(
                    generate_beam_geometry(model)
                ),
                use_container_width=True
            )

        with tabs[3]:
            st.dataframe(
                pd.DataFrame(
                    generate_slab_geometry(model)
                ),
                use_container_width=True
            )

        with tabs[4]:
            st.dataframe(
                pd.DataFrame(
                    generate_foundation_geometry(model)
                ),
                use_container_width=True
            )


# =========================================================
# BBS
# =========================================================

elif module == "🧲 BBS & Reinforcement":

    st.title("🧲 BBS & Reinforcement")

    data = [
        [
            "B1",
            "Beam",
            "16",
            4,
            4.5
        ],
        [
            "B2",
            "Stirrup",
            "8",
            40,
            1.2
        ],
        [
            "C1",
            "Column",
            "16",
            8,
            3.2
        ],
        [
            "F1",
            "Footing",
            "12",
            20,
            2.4
        ],
        [
            "S1",
            "Slab",
            "10",
            30,
            4.0
        ]
    ]

    df = pd.DataFrame(
        data,
        columns=[
            "Bar Mark",
            "Element",
            "Dia mm",
            "Qty",
            "Cut Length m"
        ]
    )

    df["Total Length m"] = (
        df["Qty"] *
        df["Cut Length m"]
    )

    df["Unit Weight kg/m"] = (
        df["Dia mm"] ** 2 / 162
    )

    df["Total Weight kg"] = (
        df["Total Length m"] *
        df["Unit Weight kg/m"]
    )

    st.session_state.bbs_data = (
        df.to_dict(orient="records")
    )

    st.dataframe(
        df,
        use_container_width=True
    )


# =========================================================
# BOQ
# =========================================================

elif module == "📦 BOQ & Quantity":

    st.title("📦 BOQ & Quantity")

    data = [
        [
            "RCC",
            "Concrete",
            "m³",
            100,
            7000
        ],
        [
            "Steel",
            "Reinforcement",
            "kg",
            10000,
            75
        ],
        [
            "PCC",
            "Plain Concrete",
            "m³",
            20,
            5000
        ],
        [
            "Excavation",
            "Earthwork",
            "m³",
            200,
            300
        ]
    ]

    df = pd.DataFrame(
        data,
        columns=[
            "Category",
            "Item",
            "Unit",
            "Quantity",
            "Rate"
        ]
    )

    df["Amount"] = (
        df["Quantity"] *
        df["Rate"]
    )

    st.session_state.boq_data = (
        df.to_dict(orient="records")
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    st.metric(
        "Grand Total",
        f"₹ {df['Amount'].sum():,.0f}"
    )


# =========================================================
# FINAL REPORT
# =========================================================

elif module == "📑 Final Structural Report":

    st.title("📑 Final Structural Report")

    report = {
        "Project": st.session_state.project,
        "Model": st.session_state.structural_model,
        "Analysis": st.session_state.analysis_results,
        "Beam Design": st.session_state.beam_design,
        "Slab Design": st.session_state.slab_design,
        "Column Design": st.session_state.column_design,
        "Foundation": st.session_state.foundation_design,
        "BBS": st.session_state.bbs_data,
        "BOQ": st.session_state.boq_data,
        "Drawing Sheets": st.session_state.drawing_sheets
    }

    st.json(report)

    st.download_button(
        "⬇️ Download Complete Report JSON",
        json.dumps(
            report,
            indent=2,
            default=str
        ).encode("utf-8"),
        "RAZA_STRUCTURAL_REPORT_BUILD19.json",
        "application/json"
    )


# =========================================================
# BUILD 16
# =========================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.title("🗂️ BUILD 16 — Auto DXF")

    st.info(
        "Build 16 Auto-DXF workflow retained."
    )

    st.markdown(
        """
**Layers**

GRID  
COLUMN  
BEAM  
SLAB  
FOUNDATION  
REINFORCEMENT  
DIMENSION  
TEXT  
SECTION  
STAIR  
WALL  
OPENING  
CENTERLINE  
STRUCTURAL-NOTES  
BBS  
SCHEDULE  
TITLEBLOCK
        """
    )


# =========================================================
# BUILD 17
# =========================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.title("🧲 BUILD 17 — Detailing DXF")

    st.success(
        "Build 17 reinforcement detailing workflow retained."
    )

    st.markdown(
        """
### Detailing

- Beam reinforcement
- Column reinforcement
- Footing reinforcement
- Slab reinforcement
- Stirrup / tie detailing
- BBS marks
- Structural notes
- Title block
        """
    )


# =========================================================
# BUILD 18
# =========================================================

elif module == "📋 BUILD 18 — Drawing Sheets":

    st.title("📋 BUILD 18 — Drawing Sheet Package")

    st.info(
        "Build 18 sheet-index workflow retained."
    )

    if st.session_state.drawing_sheets:

        st.dataframe(
            pd.DataFrame(
                st.session_state.drawing_sheets
            ),
            use_container_width=True
        )

    else:

        st.warning(
            "No Build 18 drawing package generated yet."
        )


# =========================================================
# BUILD 19
# =========================================================

elif module == "🏗️ BUILD 19 — Model Drawing":

    st.title(
        "🏗️ BUILD 19 — Model-Based Structural Drawing Generator"
    )

    st.markdown(
        """
### 🔹 BUILD 19

This module converts the **structural model** into a structured
drawing package.

**Model → Geometry → Layout → Schedule → Sheet**
        """
    )

    if not st.session_state.structural_model:

        st.error(
            "Structural Model not found."
        )

        st.info(
            "Go to 🏗️ Structural Model and generate the model first."
        )

    else:

        model = st.session_state.structural_model

        # -------------------------------------------------
        # MODEL SUMMARY
        # -------------------------------------------------

        st.subheader("1️⃣ Structural Model Summary")

        c1, c2, c3, c4, c5 = st.columns(5)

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

        c5.metric(
            "Storeys",
            model["floors"]
        )

        st.divider()

        # -------------------------------------------------
        # DRAWING SETTINGS
        # -------------------------------------------------

        st.subheader("2️⃣ Drawing Settings")

        c1, c2, c3, c4 = st.columns(4)

        with c1:

            paper = st.selectbox(
                "Main Sheet",
                ["A1", "A2", "A3"],
                index=0
            )

        with c2:

            scale = st.selectbox(
                "Plan Scale",
                [
                    "1:20",
                    "1:25",
                    "1:50",
                    "1:100"
                ],
                index=2
            )

        with c3:

            revision = st.text_input(
                "Revision",
                "R0"
            )

        with c4:

            status = st.selectbox(
                "Status",
                [
                    "PRELIMINARY",
                    "FOR REVIEW",
                    "FOR APPROVAL",
                    "FOR CONSTRUCTION"
                ]
            )

        # -------------------------------------------------
        # DRAWING TYPES
        # -------------------------------------------------

        st.subheader("3️⃣ Drawing Types")

        selected = st.multiselect(
            "Select Model-Based Drawings",
            [
                "Foundation Layout",
                "Column Layout",
                "Beam Layout",
                "Slab Layout",
                "Foundation Schedule",
                "Column Schedule",
                "Beam Schedule",
                "Slab Schedule",
                "Structural Sections"
            ],
            default=[
                "Foundation Layout",
                "Column Layout",
                "Beam Layout",
                "Slab Layout",
                "Foundation Schedule",
                "Column Schedule",
                "Beam Schedule",
                "Slab Schedule"
            ]
        )

        # -------------------------------------------------
        # GENERATE
        # -------------------------------------------------

        if st.button(
            "🚀 Generate Model-Based Drawing Package",
            type="primary"
        ):

            st.session_state.model_drawings = {
                "grid": generate_grid_geometry(model),
                "columns": generate_column_geometry(model),
                "beams": generate_beam_geometry(model),
                "slabs": generate_slab_geometry(model),
                "foundations": generate_foundation_geometry(model),
                "column_schedule": generate_column_schedule(model),
                "beam_schedule": generate_beam_schedule(model),
                "footing_schedule": generate_footing_schedule(model),
                "slab_schedule": generate_slab_schedule(model)
            }

            st.session_state.drawing_sheets = (
                generate_model_based_sheets(
                    model,
                    paper,
                    revision,
                    status
                )
            )

            st.session_state.drawing_package = {
                "build": "BUILD 19",
                "generated": datetime.now().isoformat(),
                "selected_drawings": selected,
                "sheets": st.session_state.drawing_sheets
            }

            st.success(
                "Model-based drawing package generated."
            )

        # -------------------------------------------------
        # DISPLAY GENERATED DATA
        # -------------------------------------------------

        if st.session_state.model_drawings:

            drawing_data = st.session_state.model_drawings

            st.divider()

            st.subheader("4️⃣ Generated Model Geometry")

            tabs = st.tabs(
                [
                    "GRID",
                    "COLUMN",
                    "BEAM",
                    "SLAB",
                    "FOUNDATION",
                    "SCHEDULES"
                ]
            )

            with tabs[0]:

                grid_df = pd.DataFrame(
                    drawing_data["grid"]
                )

                st.dataframe(
                    grid_df,
                    use_container_width=True
                )

                st.metric(
                    "Grid Lines",
                    len(grid_df)
                )

            with tabs[1]:

                col_df = pd.DataFrame(
                    drawing_data["columns"]
                )

                st.dataframe(
                    col_df,
                    use_container_width=True
                )

                st.metric(
                    "Column Drawing Marks",
                    len(col_df)
                )

            with tabs[2]:

                beam_df = pd.DataFrame(
                    drawing_data["beams"]
                )

                st.dataframe(
                    beam_df,
                    use_container_width=True
                )

                st.metric(
                    "Beam Drawing Marks",
                    len(beam_df)
                )

            with tabs[3]:

                slab_df = pd.DataFrame(
                    drawing_data["slabs"]
                )

                st.dataframe(
                    slab_df,
                    use_container_width=True
                )

                st.metric(
                    "Slab Panels",
                    len(slab_df)
                )

            with tabs[4]:

                foot_df = pd.DataFrame(
                    drawing_data["foundations"]
                )

                st.dataframe(
                    foot_df,
                    use_container_width=True
                )

                st.metric(
                    "Footings",
                    len(foot_df)
                )

            with tabs[5]:

                st.markdown("### Column Schedule")

                st.dataframe(
                    pd.DataFrame(
                        drawing_data[
                            "column_schedule"
                        ]
                    ),
                    use_container_width=True
                )

                st.markdown("### Beam Schedule")

                st.dataframe(
                    pd.DataFrame(
                        drawing_data[
                            "beam_schedule"
                        ]
                    ),
                    use_container_width=True
                )

                st.markdown("### Footing Schedule")

                st.dataframe(
                    pd.DataFrame(
                        drawing_data[
                            "footing_schedule"
                        ]
                    ),
                    use_container_width=True
                )

                st.markdown("### Slab Schedule")

                st.dataframe(
                    pd.DataFrame(
                        drawing_data[
                            "slab_schedule"
                        ]
                    ),
                    use_container_width=True
                )

            # -------------------------------------------------
            # SHEET INDEX
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "5️⃣ Model-Based Drawing Sheet Index"
            )

            sheet_df = pd.DataFrame(
                st.session_state.drawing_sheets
            )

            st.dataframe(
                sheet_df[
                    [
                        "Sheet No",
                        "Title",
                        "Category",
                        "Paper",
                        "Scale",
                        "Revision",
                        "Status"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            # -------------------------------------------------
            # SHEET COUNTS
            # -------------------------------------------------

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Total Sheets",
                len(sheet_df)
            )

            c2.metric(
                "A1",
                int(
                    (
                        sheet_df["Paper"] == "A1"
                    ).sum()
                )
            )

            c3.metric(
                "A2",
                int(
                    (
                        sheet_df["Paper"] == "A2"
                    ).sum()
                )
            )

            c4.metric(
                "A3",
                int(
                    (
                        sheet_df["Paper"] == "A3"
                    ).sum()
                )
            )

            # -------------------------------------------------
            # DRAWING PREVIEW
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "6️⃣ Plan Drawing Preview"
            )

            preview_type = st.selectbox(
                "Preview",
                [
                    "Foundation Plan",
                    "Column Plan",
                    "Beam Plan",
                    "Slab Plan"
                ]
            )

            if preview_type == "Foundation Plan":
                preview_df = pd.DataFrame(
                    drawing_data["foundations"]
                )

            elif preview_type == "Column Plan":
                preview_df = pd.DataFrame(
                    drawing_data["columns"]
                )

            elif preview_type == "Beam Plan":
                preview_df = pd.DataFrame(
                    drawing_data["beams"]
                )

            else:
                preview_df = pd.DataFrame(
                    drawing_data["slabs"]
                )

            st.dataframe(
                preview_df,
                use_container_width=True
            )

            # -------------------------------------------------
            # DOWNLOAD MODEL PACKAGE
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "7️⃣ Export Model-Based Drawing Package"
            )

            package = create_model_package()

            st.download_button(
                "⬇️ Download BUILD 19 Drawing Package JSON",
                package,
                "RAZA_MODEL_DRAWING_PACKAGE_BUILD19.json",
                "application/json",
                use_container_width=True
            )

            # -------------------------------------------------
            # CSV EXPORTS
            # -------------------------------------------------

            col1, col2 = st.columns(2)

            with col1:

                model_csv = pd.DataFrame(
                    model["nodes"]
                ).to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇️ Download Model Nodes CSV",
                    model_csv,
                    "RAZA_MODEL_NODES_BUILD19.csv",
                    "text/csv",
                    use_container_width=True
                )

            with col2:

                sheets_csv = sheet_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇️ Download Drawing Sheet Index CSV",
                    sheets_csv,
                    "RAZA_DRAWING_INDEX_BUILD19.csv",
                    "text/csv",
                    use_container_width=True
                )

            # -------------------------------------------------
            # QC
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "8️⃣ Drawing Geometry QC"
            )

            qc = []

            qc.append({
                "Check": "Structural model exists",
                "Status": "PASS"
            })

            qc.append({
                "Check": "Grid geometry generated",
                "Status": "PASS"
                if drawing_data["grid"]
                else "FAIL"
            })

            qc.append({
                "Check": "Column geometry generated",
                "Status": "PASS"
                if drawing_data["columns"]
                else "FAIL"
            })

            qc.append({
                "Check": "Beam geometry generated",
                "Status": "PASS"
                if drawing_data["beams"]
                else "FAIL"
            })

            qc.append({
                "Check": "Slab geometry generated",
                "Status": "PASS"
                if drawing_data["slabs"]
                else "FAIL"
            })

            qc.append({
                "Check": "Foundation geometry generated",
                "Status": "PASS"
                if drawing_data["foundations"]
                else "FAIL"
            })

            qc.append({
                "Check": "Drawing sheet index",
                "Status": "PASS"
                if st.session_state.drawing_sheets
                else "FAIL"
            })

            qc_df = pd.DataFrame(qc)

            st.dataframe(
                qc_df,
                use_container_width=True,
                hide_index=True
            )

            if all(
                row["Status"] == "PASS"
                for row in qc
            ):

                st.success(
                    "BUILD 19 drawing geometry QC: PASS"
                )

            else:

                st.warning(
                    "BUILD 19 drawing geometry QC requires review."
                )

            # -------------------------------------------------
            # ENGINEERING WARNING
            # -------------------------------------------------

            st.error(
                """
ENGINEERING CONTROL:

BUILD 19 generates model-based structural drawing geometry,
not a final certified construction drawing.

Before issuing any drawing for construction, verify:

• Architectural dimensions
• Grid coordinates
• Column positions
• Beam connectivity
• Slab panels
• Foundation sizes
• Structural analysis
• Reinforcement design
• Development length
• Lap locations
• Ductile detailing
• Openings
• Staircase geometry
• Levels and dimensions
• Applicable IS code requirements

Final construction issue requires responsible structural engineer
review and approval.
                """
            )

else:

    st.error("Invalid module selected.")
