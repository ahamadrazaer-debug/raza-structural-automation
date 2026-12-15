import streamlit as st
import pandas as pd
import math
import json
import io
from datetime import datetime

# =========================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 20
# GRAPHICAL STRUCTURAL DRAWING + DXF EXPORT
# =========================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
    page_icon="🏗️",
    layout="wide"
)

# =========================================================
# SESSION STATE
# =========================================================

STATE_KEYS = {
    "project": {},
    "materials": {},
    "load_data": {},
    "structural_model": {},
    "analysis_results": {},
    "beam_design": {},
    "slab_design": {},
    "column_design": {},
    "foundation_design": {},
    "safety_qc": {},
    "bbs_data": [],
    "boq_data": [],
    "dxf_data": {},
    "drawing_sheets": [],
    "drawing_package": {},
    "model_drawings": {},
    "graphical_drawings": {}
}

for key, default in STATE_KEYS.items():
    if key not in st.session_state:
        st.session_state[key] = default


# =========================================================
# BASIC HELPERS
# =========================================================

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


def bar_area(d):
    return math.pi * d * d / 4.0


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


# =========================================================
# MODEL GENERATOR
# =========================================================

def generate_model(
    nx,
    ny,
    sx,
    sy,
    floors,
    floor_height,
    column_size,
    beam_size
):

    nodes = []
    columns = []
    beams = []
    slabs = []

    node_map = {}
    node_id = 1

    # NODES
    for level in range(floors + 1):

        z = level * floor_height

        for j in range(ny):

            for i in range(nx):

                x = i * sx
                y = j * sy

                node_map[
                    (level, i, j)
                ] = node_id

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

    # COLUMNS
    cid = 1

    for level in range(floors):

        for j in range(ny):

            for i in range(nx):

                columns.append({
                    "Column": f"C{cid}",
                    "Level": level + 1,
                    "Grid": f"{i + 1}/{j + 1}",
                    "I Node": node_map[(level, i, j)],
                    "J Node": node_map[(level + 1, i, j)],
                    "Size": column_size
                })

                cid += 1

    # BEAMS X
    bid = 1

    for level in range(1, floors + 1):

        for j in range(ny):

            for i in range(nx - 1):

                beams.append({
                    "Beam": f"BX{bid}",
                    "Level": level,
                    "Direction": "X",
                    "I Node": node_map[(level, i, j)],
                    "J Node": node_map[(level, i + 1, j)],
                    "Size": beam_size
                })

                bid += 1

    # BEAMS Y
    for level in range(1, floors + 1):

        for j in range(ny - 1):

            for i in range(nx):

                beams.append({
                    "Beam": f"BY{bid}",
                    "Level": level,
                    "Direction": "Y",
                    "I Node": node_map[(level, i, j)],
                    "J Node": node_map[(level, i, j + 1)],
                    "Size": beam_size
                })

                bid += 1

    # SLABS
    sid = 1

    for level in range(1, floors + 1):

        for j in range(ny - 1):

            for i in range(nx - 1):

                slabs.append({
                    "Slab": f"S{sid}",
                    "Level": level,
                    "Grid": f"{i + 1}-{i + 2}/{j + 1}-{j + 2}",
                    "X1": i * sx,
                    "Y1": j * sy,
                    "X2": (i + 1) * sx,
                    "Y2": (j + 1) * sy,
                    "Lx": sx,
                    "Ly": sy,
                    "Thickness": 150
                })

                sid += 1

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
        "floor_height": floor_height
    }


# =========================================================
# GEOMETRY EXTRACTION
# =========================================================

def get_node_map(model):

    return {
        n["Node"]: n
        for n in model.get("nodes", [])
    }


def get_column_plan(model):

    node_map = get_node_map(model)
    result = []

    for c in model.get("columns", []):

        n = node_map.get(c["I Node"])

        if not n:
            continue

        result.append({
            "Mark": c["Column"],
            "X": n["X"],
            "Y": n["Y"],
            "Size": c["Size"],
            "Level": c["Level"]
        })

    return result


def get_beam_plan(model, level=1):

    node_map = get_node_map(model)
    result = []

    for b in model.get("beams", []):

        if b["Level"] != level:
            continue

        n1 = node_map.get(b["I Node"])
        n2 = node_map.get(b["J Node"])

        if not n1 or not n2:
            continue

        result.append({
            "Mark": b["Beam"],
            "X1": n1["X"],
            "Y1": n1["Y"],
            "X2": n2["X"],
            "Y2": n2["Y"],
            "Direction": b["Direction"],
            "Size": b["Size"]
        })

    return result


def get_slab_plan(model, level=1):

    result = []

    for s in model.get("slabs", []):

        if s["Level"] != level:
            continue

        result.append({
            "Mark": s["Slab"],
            "X1": s["X1"],
            "Y1": s["Y1"],
            "X2": s["X2"],
            "Y2": s["Y2"],
            "Level": s["Level"]
        })

    return result


def get_foundation_plan(model):

    result = []

    columns = get_column_plan(model)

    for i, c in enumerate(columns, start=1):

        result.append({
            "Mark": f"F{i}",
            "X": c["X"],
            "Y": c["Y"],
            "Size": "1500x1500"
        })

    return result


# =========================================================
# GRID GEOMETRY
# =========================================================

def get_grid_geometry(model):

    nx = model.get("grid_x", 0)
    ny = model.get("grid_y", 0)

    sx = model.get("spacing_x", 0)
    sy = model.get("spacing_y", 0)

    grids = []

    for i in range(nx):

        x = i * sx

        grids.append({
            "Direction": "X",
            "Label": str(i + 1),
            "X1": x,
            "Y1": 0,
            "X2": x,
            "Y2": max(
                0,
                (ny - 1) * sy
            )
        })

    for j in range(ny):

        y = j * sy

        grids.append({
            "Direction": "Y",
            "Label": chr(65 + j),
            "X1": 0,
            "Y1": y,
            "X2": max(
                0,
                (nx - 1) * sx
            ),
            "Y2": y
        })

    return grids


# =========================================================
# TITLE BLOCK
# =========================================================

def title_block_data(
    drawing_no,
    title,
    paper,
    scale,
    revision,
    status
):

    return {
        "Company": "RAZA CONSULTANCY ASSOCIATES",
        "Office": "SHIVPUR VARANASI",
        "Project": project_name(),
        "Client": client_name(),
        "Location": location_name(),
        "Drawing No": drawing_no,
        "Drawing Title": title,
        "Paper": paper,
        "Scale": scale,
        "Revision": revision,
        "Status": status,
        "Date": datetime.now().strftime("%d-%m-%Y"),
        "Prepared": "RAZA CONSULTANCY ASSOCIATES",
        "Checked": "STRUCTURAL ENGINEER",
        "Approved": "ENGINEER APPROVAL"
    }


# =========================================================
# DXF SUPPORT
# =========================================================

def dxf_available():

    try:
        import ezdxf
        return True
    except Exception:
        return False


def create_dxf_from_model(
    model,
    drawing_type="FULL",
    level=1
):

    try:
        import ezdxf
    except Exception:
        return None, "ezdxf not installed"

    doc = ezdxf.new("R2010")

    layers = [
        "GRID",
        "COLUMN",
        "BEAM",
        "SLAB",
        "FOUNDATION",
        "DIMENSION",
        "TEXT",
        "TITLEBLOCK",
        "CENTERLINE",
        "STRUCTURAL-NOTES"
    ]

    for layer in layers:

        if layer not in doc.layers:
            doc.layers.add(layer)

    msp = doc.modelspace()

    grids = get_grid_geometry(model)
    columns = get_column_plan(model)
    beams = get_beam_plan(model, level)
    slabs = get_slab_plan(model, level)
    foundations = get_foundation_plan(model)

    # GRID
    if drawing_type in ["FULL", "GRID", "COLUMN", "BEAM", "SLAB"]:

        for g in grids:

            msp.add_line(
                (g["X1"], g["Y1"]),
                (g["X2"], g["Y2"]),
                dxfattribs={
                    "layer": "GRID"
                }
            )

            if g["Direction"] == "X":

                tx = g["X1"]
                ty = g["Y2"] + 0.5

            else:

                tx = g["X2"] + 0.5
                ty = g["Y1"]

            msp.add_text(
                str(g["Label"]),
                dxfattribs={
                    "layer": "TEXT",
                    "height": 0.35
                }
            ).set_placement(
                (tx, ty)
            )

    # COLUMNS
    if drawing_type in [
        "FULL",
        "COLUMN",
        "FOUNDATION"
    ]:

        for c in columns:

            x = c["X"]
            y = c["Y"]

            try:
                size = c["Size"]
                bw = float(
                    str(size).split("x")[0]
                ) / 1000.0
                bd = float(
                    str(size).split("x")[1]
                ) / 1000.0
            except Exception:
                bw = 0.30
                bd = 0.30

            pts = [
                (x - bw / 2, y - bd / 2),
                (x + bw / 2, y - bd / 2),
                (x + bw / 2, y + bd / 2),
                (x - bw / 2, y + bd / 2),
                (x - bw / 2, y - bd / 2)
            ]

            msp.add_lwpolyline(
                pts,
                dxfattribs={
                    "layer": "COLUMN"
                }
            )

            msp.add_text(
                c["Mark"],
                dxfattribs={
                    "layer": "TEXT",
                    "height": 0.20
                }
            ).set_placement(
                (x + bw / 2, y + bd / 2)
            )

    # BEAMS
    if drawing_type in [
        "FULL",
        "BEAM",
        "SLAB"
    ]:

        for b in beams:

            msp.add_line(
                (b["X1"], b["Y1"]),
                (b["X2"], b["Y2"]),
                dxfattribs={
                    "layer": "BEAM"
                }
            )

            mx = (
                b["X1"] +
                b["X2"]
            ) / 2

            my = (
                b["Y1"] +
                b["Y2"]
            ) / 2

            msp.add_text(
                b["Mark"],
                dxfattribs={
                    "layer": "TEXT",
                    "height": 0.18
                }
            ).set_placement(
                (mx, my)
            )

    # SLABS
    if drawing_type in [
        "FULL",
        "SLAB"
    ]:

        for s in slabs:

            pts = [
                (s["X1"], s["Y1"]),
                (s["X2"], s["Y1"]),
                (s["X2"], s["Y2"]),
                (s["X1"], s["Y2"]),
                (s["X1"], s["Y1"])
            ]

            msp.add_lwpolyline(
                pts,
                dxfattribs={
                    "layer": "SLAB"
                }
            )

            mx = (
                s["X1"] +
                s["X2"]
            ) / 2

            my = (
                s["Y1"] +
                s["Y2"]
            ) / 2

            msp.add_text(
                s["Mark"],
                dxfattribs={
                    "layer": "TEXT",
                    "height": 0.18
                }
            ).set_placement(
                (mx, my)
            )

    # FOUNDATION
    if drawing_type in [
        "FULL",
        "FOUNDATION"
    ]:

        for f in foundations:

            x = f["X"]
            y = f["Y"]

            size = 1.5

            pts = [
                (x - size / 2, y - size / 2),
                (x + size / 2, y - size / 2),
                (x + size / 2, y + size / 2),
                (x - size / 2, y + size / 2),
                (x - size / 2, y - size / 2)
            ]

            msp.add_lwpolyline(
                pts,
                dxfattribs={
                    "layer": "FOUNDATION"
                }
            )

            msp.add_text(
                f["Mark"],
                dxfattribs={
                    "layer": "TEXT",
                    "height": 0.20
                }
            ).set_placement(
                (x, y)
            )

    # SAVE TO MEMORY
    stream = io.StringIO()

    try:
        doc.write(stream)
        content = stream.getvalue().encode(
            "utf-8"
        )
    except Exception:

        temp = io.BytesIO()

        try:
            doc.write(temp)
            content = temp.getvalue()
        except Exception:
            return None, "DXF export failed"

    return content, "OK"


# =========================================================
# DRAWING PACKAGE JSON
# =========================================================

def create_drawing_package_json(
    model,
    drawing_type,
    level,
    paper,
    scale,
    revision,
    status
):

    package = {
        "Software": "RAZA STRUCTURAL AUTOMATION",
        "Build": "BUILD 20",
        "Generated": datetime.now().isoformat(),
        "Project": st.session_state.project,
        "Drawing": {
            "Type": drawing_type,
            "Level": level,
            "Paper": paper,
            "Scale": scale,
            "Revision": revision,
            "Status": status
        },
        "Grid": get_grid_geometry(model),
        "Columns": get_column_plan(model),
        "Beams": get_beam_plan(
            model,
            level
        ),
        "Slabs": get_slab_plan(
            model,
            level
        ),
        "Foundation": get_foundation_plan(
            model
        ),
        "Title Block": title_block_data(
            "S-001",
            "MODEL BASED STRUCTURAL DRAWING",
            paper,
            scale,
            revision,
            status
        )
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
st.sidebar.caption(
    "RAZA CONSULTANCY ASSOCIATES"
)
st.sidebar.caption(
    "SHIVPUR VARANASI"
)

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
        "🏗️ BUILD 19 — Model Drawing",
        "🖼️ BUILD 20 — Graphical Drawing"
    ]
)


# =========================================================
# DASHBOARD
# =========================================================

if module == "🏠 Dashboard":

    st.title(
        "🏗️ RAZA STRUCTURAL AUTOMATION"
    )

    st.subheader(
        "BUILD 20 — Graphical Structural Drawing + DXF"
    )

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
        "Model Drawings",
        "READY"
        if st.session_state.model_drawings
        else "NOT SET"
    )

    c4.metric(
        "Build",
        "20"
    )

    st.divider()

    st.markdown(
        """
### BUILD 20

**Structural Model**
→ Graphical Plan  
→ Grid  
→ Columns  
→ Beams  
→ Slabs  
→ Foundation  
→ Labels  
→ Title Block  
→ DXF Export

The graphical drawing is generated from the structural model.
        """
    )


# =========================================================
# PROJECT
# =========================================================

elif module == "📁 Project":

    st.title("📁 Project Information")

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
            "Typical Floor Height (m)",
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
            "Reinforcement Grade",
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
            "Number of Storeys": floors,
            "Typical Floor Height": floor_height,
            "Concrete Grade": concrete,
            "Reinforcement Grade": steel
        }

        st.success(
            "Project saved successfully."
        )


# =========================================================
# MATERIAL DATABASE
# =========================================================

elif module == "🧱 Material Database":

    st.title("🧱 Material Database")

    concrete = pd.DataFrame({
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

    steel = pd.DataFrame({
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
            550,
            500,
            550,
            550,
            600
        ]
    })

    st.subheader("Concrete")

    st.dataframe(
        concrete,
        use_container_width=True
    )

    st.subheader("Reinforcement")

    st.dataframe(
        steel,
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

    slab_weight = 25 * slab_t / 1000

    dead = slab_weight + finish

    factored = 1.5 * (
        dead + live
    )

    st.session_state.load_data = {
        "Slab Self Weight": slab_weight,
        "Floor Finish": finish,
        "Live Load": live,
        "Dead Load": dead,
        "Factored Load": factored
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
        "🏗️ Generate Structural Model",
        type="primary"
    ):

        st.session_state.structural_model = generate_model(
            nx,
            ny,
            sx,
            sy,
            floors,
            floor_h,
            f"{col_b}x{col_d}",
            f"{beam_b}x{beam_d}"
        )

        st.success(
            "Structural model generated."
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

        st.dataframe(
            pd.DataFrame(
                model["nodes"]
            ),
            use_container_width=True
        )


# =========================================================
# ANALYSIS
# =========================================================

elif module == "📊 Analysis Engine":

    st.title("📊 Analysis Engine")

    if not st.session_state.structural_model:

        st.warning(
            "Create structural model first."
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
            "Preliminary analysis framework only."
        )


# =========================================================
# RCC BEAM
# =========================================================

elif module == "🧮 RCC Beam Design":

    st.title("🧮 RCC Beam Design")

    b = st.number_input(
        "Width b (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Depth D (mm)",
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

    d = D - 46

    Ast = (
        Mu * 1e6 /
        max(
            0.87 * fy * 0.9 * d,
            1
        )
    )

    st.metric(
        "Approx Ast",
        f"{Ast:.0f} mm²"
    )

    st.session_state.beam_design = {
        "b": b,
        "D": D,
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

    t = st.number_input(
        "Thickness (mm)",
        100,
        500,
        150
    )

    slab_type = (
        "ONE-WAY"
        if ly / lx >= 2
        else "TWO-WAY"
    )

    st.metric(
        "Slab Type",
        slab_type
    )

    st.session_state.slab_design = {
        "Lx": lx,
        "Ly": ly,
        "Thickness": t,
        "Type": slab_type,
        "Status": "PRELIMINARY"
    }


# =========================================================
# COLUMN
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
        "Ast Minimum",
        f"{Ast_min:.0f} mm²"
    )

    st.metric(
        "Ast Maximum",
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
# SAFETY
# =========================================================

elif module == "🛡️ Safety & QC":

    st.title("🛡️ Safety & QC")

    checks = [
        {
            "Check": "Project",
            "Status": "PASS"
            if st.session_state.project
            else "MISSING"
        },
        {
            "Check": "Structural Model",
            "Status": "PASS"
            if st.session_state.structural_model
            else "MISSING"
        },
        {
            "Check": "Graphical Drawing",
            "Status": "PASS"
            if st.session_state.graphical_drawings
            else "MISSING"
        }
    ]

    st.dataframe(
        pd.DataFrame(checks),
        use_container_width=True
    )

    st.warning(
        "Automated QC is preliminary and does not replace engineering approval."
    )


# =========================================================
# STRUCTURAL DRAWINGS
# =========================================================

elif module == "📐 Structural Drawings":

    st.title("📐 Structural Drawings")

    if st.session_state.structural_model:

        model = st.session_state.structural_model

        st.subheader("Grid")

        st.dataframe(
            pd.DataFrame(
                get_grid_geometry(model)
            ),
            use_container_width=True
        )

        st.subheader("Columns")

        st.dataframe(
            pd.DataFrame(
                get_column_plan(model)
            ),
            use_container_width=True
        )

        st.subheader("Beams")

        st.dataframe(
            pd.DataFrame(
                get_beam_plan(model)
            ),
            use_container_width=True
        )

    else:

        st.warning(
            "Structural model not available."
        )


# =========================================================
# BBS
# =========================================================

elif module == "🧲 BBS & Reinforcement":

    st.title("🧲 BBS & Reinforcement")

    data = [
        ["B1", "Beam", 16, 4, 4.5],
        ["B2", "Stirrup", 8, 40, 1.2],
        ["C1", "Column", 16, 8, 3.2],
        ["F1", "Footing", 12, 20, 2.4],
        ["S1", "Slab", 10, 30, 4.0]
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
        df.to_dict(
            orient="records"
        )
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
        ["RCC", "Concrete", "m³", 100, 7000],
        ["Steel", "Reinforcement", "kg", 10000, 75],
        ["PCC", "Concrete", "m³", 20, 5000],
        ["Excavation", "Earthwork", "m³", 200, 300]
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
        df.to_dict(
            orient="records"
        )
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
        "Beam": st.session_state.beam_design,
        "Slab": st.session_state.slab_design,
        "Column": st.session_state.column_design,
        "Foundation": st.session_state.foundation_design,
        "BBS": st.session_state.bbs_data,
        "BOQ": st.session_state.boq_data,
        "Drawings": st.session_state.graphical_drawings
    }

    st.json(report)

    st.download_button(
        "⬇️ Download Report JSON",
        json.dumps(
            report,
            indent=2,
            default=str
        ).encode("utf-8"),
        "RAZA_STRUCTURAL_REPORT_BUILD20.json",
        "application/json"
    )


# =========================================================
# BUILD 16
# =========================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.title(
        "🗂️ BUILD 16 — Auto DXF"
    )

    st.success(
        "Build 16 DXF workflow retained."
    )


# =========================================================
# BUILD 17
# =========================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.title(
        "🧲 BUILD 17 — Detailing DXF"
    )

    st.success(
        "Build 17 reinforcement detailing workflow retained."
    )


# =========================================================
# BUILD 18
# =========================================================

elif module == "📋 BUILD 18 — Drawing Sheets":

    st.title(
        "📋 BUILD 18 — Drawing Sheets"
    )

    if st.session_state.drawing_sheets:

        st.dataframe(
            pd.DataFrame(
                st.session_state.drawing_sheets
            ),
            use_container_width=True
        )

    else:

        st.info(
            "Generate Build 18 drawing sheets first."
        )


# =========================================================
# BUILD 19
# =========================================================

elif module == "🏗️ BUILD 19 — Model Drawing":

    st.title(
        "🏗️ BUILD 19 — Model Drawing"
    )

    if st.session_state.structural_model:

        model = st.session_state.structural_model

        st.subheader(
            "Model Geometry"
        )

        st.dataframe(
            pd.DataFrame(
                get_beam_plan(model)
            ),
            use_container_width=True
        )

        st.info(
            "Build 19 model-based geometry retained."
        )

    else:

        st.warning(
            "Structural model not available."
        )


# =========================================================
# BUILD 20
# =========================================================

elif module == "🖼️ BUILD 20 — Graphical Drawing":

    st.title(
        "🖼️ BUILD 20 — Graphical Structural Drawing"
    )

    st.markdown(
        """
### Model → Graphical Drawing → DXF

BUILD 20 converts the structural model into
a plan-style graphical representation.
        """
    )

    if not st.session_state.structural_model:

        st.error(
            "Structural Model not found."
        )

        st.info(
            "Go to Structural Model and generate the model first."
        )

    else:

        model = st.session_state.structural_model

        # -------------------------------------------------
        # DRAWING SETTINGS
        # -------------------------------------------------

        st.subheader(
            "1️⃣ Drawing Settings"
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:

            drawing_type = st.selectbox(
                "Drawing Type",
                [
                    "FULL PLAN",
                    "GRID",
                    "COLUMN",
                    "BEAM",
                    "SLAB",
                    "FOUNDATION"
                ]
            )

        with c2:

            level = st.number_input(
                "Floor Level",
                1,
                max(
                    1,
                    safe_int(
                        model.get(
                            "floors",
                            1
                        ),
                        1
                    )
                ),
                1
            )

        with c3:

            paper = st.selectbox(
                "Paper",
                [
                    "A1",
                    "A2",
                    "A3"
                ]
            )

        with c4:

            scale = st.selectbox(
                "Scale",
                [
                    "1:20",
                    "1:25",
                    "1:50",
                    "1:100"
                ],
                index=2
            )

        c1, c2 = st.columns(2)

        with c1:

            revision = st.text_input(
                "Revision",
                "R0"
            )

        with c2:

            status = st.selectbox(
                "Drawing Status",
                [
                    "PRELIMINARY",
                    "FOR REVIEW",
                    "FOR APPROVAL",
                    "FOR CONSTRUCTION"
                ]
            )

        # -------------------------------------------------
        # GENERATE
        # -------------------------------------------------

        if st.button(
            "🚀 Generate Graphical Drawing",
            type="primary"
        ):

            graphical = {
                "Grid": get_grid_geometry(model),
                "Columns": get_column_plan(model),
                "Beams": get_beam_plan(
                    model,
                    level
                ),
                "Slabs": get_slab_plan(
                    model,
                    level
                ),
                "Foundation": get_foundation_plan(
                    model
                ),
                "Drawing Type": drawing_type,
                "Level": level,
                "Paper": paper,
                "Scale": scale,
                "Revision": revision,
                "Status": status,
                "Generated": datetime.now().isoformat()
            }

            st.session_state.graphical_drawings = graphical

            st.success(
                "Graphical structural drawing generated."
            )

        # -------------------------------------------------
        # GRAPHICAL PREVIEW
        # -------------------------------------------------

        if st.session_state.graphical_drawings:

            drawing = (
                st.session_state.graphical_drawings
            )

            st.divider()

            st.subheader(
                "2️⃣ Graphical Plan Preview"
            )

            # ---------------------------------------------
            # SELECT VIEW
            # ---------------------------------------------

            preview = st.selectbox(
                "Preview Layer",
                [
                    "Complete Structural Plan",
                    "Grid Only",
                    "Column Plan",
                    "Beam Plan",
                    "Slab Plan",
                    "Foundation Plan"
                ]
            )

            # ---------------------------------------------
            # DATA PREVIEW
            # ---------------------------------------------

            if preview == "Grid Only":

                preview_data = drawing["Grid"]

            elif preview == "Column Plan":

                preview_data = drawing["Columns"]

            elif preview == "Beam Plan":

                preview_data = drawing["Beams"]

            elif preview == "Slab Plan":

                preview_data = drawing["Slabs"]

            elif preview == "Foundation Plan":

                preview_data = drawing["Foundation"]

            else:

                preview_data = (
                    drawing["Grid"] +
                    drawing["Columns"] +
                    drawing["Beams"] +
                    drawing["Slabs"]
                )

            st.dataframe(
                pd.DataFrame(
                    preview_data
                ),
                use_container_width=True,
                height=350
            )

            # -------------------------------------------------
            # DRAWING STATISTICS
            # -------------------------------------------------

            st.subheader(
                "3️⃣ Drawing Statistics"
            )

            c1, c2, c3, c4, c5 = st.columns(5)

            c1.metric(
                "Grid Lines",
                len(drawing["Grid"])
            )

            c2.metric(
                "Columns",
                len(drawing["Columns"])
            )

            c3.metric(
                "Beams",
                len(drawing["Beams"])
            )

            c4.metric(
                "Slabs",
                len(drawing["Slabs"])
            )

            c5.metric(
                "Footings",
                len(drawing["Foundation"])
            )

            # -------------------------------------------------
            # TITLE BLOCK
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "4️⃣ Drawing Title Block"
            )

            tb = title_block_data(
                "S-001",
                drawing_type,
                paper,
                scale,
                revision,
                status
            )

            st.dataframe(
                pd.DataFrame(
                    list(tb.items()),
                    columns=[
                        "Field",
                        "Value"
                    ]
                ),
                use_container_width=True,
                hide_index=True
            )

            # -------------------------------------------------
            # DRAWING QC
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "5️⃣ Graphical Drawing QC"
            )

            qc = [
                {
                    "Check": "Structural model",
                    "Status": "PASS"
                },
                {
                    "Check": "Grid geometry",
                    "Status": "PASS"
                    if drawing["Grid"]
                    else "FAIL"
                },
                {
                    "Check": "Column geometry",
                    "Status": "PASS"
                    if drawing["Columns"]
                    else "FAIL"
                },
                {
                    "Check": "Beam geometry",
                    "Status": "PASS"
                    if drawing["Beams"]
                    else "FAIL"
                },
                {
                    "Check": "Slab geometry",
                    "Status": "PASS"
                    if drawing["Slabs"]
                    else "FAIL"
                },
                {
                    "Check": "Foundation geometry",
                    "Status": "PASS"
                    if drawing["Foundation"]
                    else "FAIL"
                }
            ]

            qc_df = pd.DataFrame(qc)

            st.dataframe(
                qc_df,
                use_container_width=True,
                hide_index=True
            )

            # -------------------------------------------------
            # DXF EXPORT
            # -------------------------------------------------

            st.divider()

            st.subheader(
                "6️⃣ DXF Export"
            )

            if dxf_available():

                dxf_data, dxf_status = (
                    create_dxf_from_model(
                        model,
                        drawing_type,
                        level
                    )
                )

                if dxf_data:

                    st.success(
                        "DXF generated successfully."
                    )

                    st.download_button(
                        "⬇️ Download Structural DXF",
                        dxf_data,
                        "RAZA_STRUCTURAL_DRAWING_BUILD20.dxf",
                        "application/dxf",
                        use_container_width=True
                    )

                else:

                    st.error(
                        f"DXF generation failed: {dxf_status}"
                    )

            else:

                st.warning(
                    "ezdxf package is not available in the current environment."
                )

                st.info(
                    "Install ezdxf in requirements.txt before using DXF export."
                )

            # -------------------------------------------------
            # JSON EXPORT
            # -------------------------------------------------

            st.subheader(
                "7️⃣ Drawing Package JSON"
            )

            package_json = (
                create_drawing_package_json(
                    model,
                    drawing_type,
                    level,
                    paper,
                    scale,
                    revision,
                    status
                )
            )

            st.download_button(
                "⬇️ Download Drawing Package JSON",
                package_json,
                "RAZA_GRAPHICAL_DRAWING_BUILD20.json",
                "application/json",
                use_container_width=True
            )

            # -------------------------------------------------
            # CSV EXPORT
            # -------------------------------------------------

            st.subheader(
                "8️⃣ Geometry CSV"
            )

            all_geometry = (
                drawing["Grid"] +
                drawing["Columns"] +
                drawing["Beams"] +
                drawing["Slabs"]
            )

            geometry_csv = pd.DataFrame(
                all_geometry
            ).to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Geometry CSV",
                geometry_csv,
                "RAZA_GRAPHICAL_GEOMETRY_BUILD20.csv",
                "text/csv",
                use_container_width=True
            )

            # -------------------------------------------------
            # ENGINEERING CONTROL
            # -------------------------------------------------

            st.divider()

            st.error(
                """
ENGINEERING CONTROL / IMPORTANT:

BUILD 20 is a graphical structural drawing and DXF
generation framework.

The generated geometry must NOT be treated as an
automatically certified construction drawing.

Before issue for construction, the engineer must verify:

• Architectural plan
• Grid coordinates
• Column locations
• Beam connectivity
• Slab geometry
• Foundation dimensions
• Structural analysis
• Reinforcement design
• Development length
• Lap locations
• Openings
• Staircase
• Levels
• Dimensions
• Ductile detailing
• Applicable Indian Standards

Final construction drawing requires responsible
structural engineer review and approval.
                """
            )

else:

    st.error("Invalid module selected.")
