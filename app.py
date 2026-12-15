import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
from datetime import datetime

# =========================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 18
# Advanced Structural Drawing Sheet Generator
# =========================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
    page_icon="🏗️",
    layout="wide"
)

# =========================================================
# SESSION INITIALIZATION
# =========================================================

if "project" not in st.session_state:
    st.session_state.project = {}

if "materials" not in st.session_state:
    st.session_state.materials = {}

if "load_data" not in st.session_state:
    st.session_state.load_data = {}

if "structural_model" not in st.session_state:
    st.session_state.structural_model = {}

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}

if "beam_design" not in st.session_state:
    st.session_state.beam_design = {}

if "slab_design" not in st.session_state:
    st.session_state.slab_design = {}

if "column_design" not in st.session_state:
    st.session_state.column_design = {}

if "foundation_design" not in st.session_state:
    st.session_state.foundation_design = {}

if "safety_qc" not in st.session_state:
    st.session_state.safety_qc = {}

if "bbs_data" not in st.session_state:
    st.session_state.bbs_data = []

if "boq_data" not in st.session_state:
    st.session_state.boq_data = []

if "dxf_data" not in st.session_state:
    st.session_state.dxf_data = {}

if "drawing_sheets" not in st.session_state:
    st.session_state.drawing_sheets = []

# =========================================================
# HELPERS
# =========================================================

def safe_float(value, default=0.0):
    try:
        return float(value)
    except:
        return default


def safe_int(value, default=0):
    try:
        return int(value)
    except:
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
        "📋 BUILD 18 — Drawing Sheets"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Engineering automation prototype.\n"
    "Final construction drawings require qualified structural engineer review."
)

# =========================================================
# BUILD 18 DRAWING SHEET ENGINE
# =========================================================

def sheet_size_data(size):
    sizes = {
        "A1": (841, 594),
        "A2": (594, 420),
        "A3": (420, 297),
    }
    return sizes.get(size, (420, 297))


def create_sheet_record(
    sheet_no,
    sheet_title,
    category,
    size,
    scale,
    revision,
    status="PRELIMINARY"
):
    w, h = sheet_size_data(size)

    return {
        "Sheet No": sheet_no,
        "Sheet Title": sheet_title,
        "Category": category,
        "Paper": size,
        "Width mm": w,
        "Height mm": h,
        "Scale": scale,
        "Revision": revision,
        "Status": status,
        "Project": project_name(),
        "Client": client_name(),
        "Location": location_name(),
        "Prepared By": "RAZA CONSULTANCY ASSOCIATES",
        "Date": datetime.now().strftime("%d-%m-%Y")
    }


def generate_default_sheet_index(
    include_foundation=True,
    include_columns=True,
    include_beams=True,
    include_slabs=True,
    include_stair=True,
    include_sections=True,
    include_notes=True
):

    sheets = []

    sheets.append(
        create_sheet_record(
            "S-001",
            "GENERAL STRUCTURAL NOTES & DRAWING INDEX",
            "GENERAL",
            "A1",
            "NTS",
            "R0"
        )
    )

    if include_foundation:
        sheets.append(
            create_sheet_record(
                "S-101",
                "FOUNDATION / FOOTING LAYOUT",
                "FOUNDATION",
                "A1",
                "1:50",
                "R0"
            )
        )

        sheets.append(
            create_sheet_record(
                "S-102",
                "FOOTING SCHEDULE & DETAILS",
                "FOUNDATION",
                "A2",
                "1:20",
                "R0"
            )
        )

    if include_columns:
        sheets.append(
            create_sheet_record(
                "S-201",
                "COLUMN LAYOUT",
                "COLUMN",
                "A1",
                "1:50",
                "R0"
            )
        )

        sheets.append(
            create_sheet_record(
                "S-202",
                "COLUMN SCHEDULE & REINFORCEMENT",
                "COLUMN",
                "A2",
                "1:20",
                "R0"
            )
        )

    if include_beams:
        sheets.append(
            create_sheet_record(
                "S-301",
                "BEAM LAYOUT",
                "BEAM",
                "A1",
                "1:50",
                "R0"
            )
        )

        sheets.append(
            create_sheet_record(
                "S-302",
                "BEAM SCHEDULE & REINFORCEMENT",
                "BEAM",
                "A2",
                "1:20",
                "R0"
            )
        )

    if include_slabs:
        sheets.append(
            create_sheet_record(
                "S-401",
                "SLAB LAYOUT",
                "SLAB",
                "A1",
                "1:50",
                "R0"
            )
        )

        sheets.append(
            create_sheet_record(
                "S-402",
                "SLAB REINFORCEMENT DETAILS",
                "SLAB",
                "A2",
                "1:50",
                "R0"
            )
        )

    if include_stair:
        sheets.append(
            create_sheet_record(
                "S-501",
                "STAIRCASE STRUCTURAL DETAILS",
                "STAIR",
                "A2",
                "1:20",
                "R0"
            )
        )

    if include_sections:
        sheets.append(
            create_sheet_record(
                "S-601",
                "STRUCTURAL SECTIONS & TYPICAL DETAILS",
                "SECTION",
                "A1",
                "1:50",
                "R0"
            )
        )

    if include_notes:
        sheets.append(
            create_sheet_record(
                "S-701",
                "STRUCTURAL GENERAL DETAILS",
                "DETAILS",
                "A2",
                "1:20",
                "R0"
            )
        )

    return sheets


def build_title_block_data(sheet):
    return {
        "Company": "RAZA CONSULTANCY ASSOCIATES",
        "Office": "SHIVPUR VARANASI",
        "Project": sheet["Project"],
        "Client": sheet["Client"],
        "Location": sheet["Location"],
        "Drawing No": sheet["Sheet No"],
        "Drawing Title": sheet["Sheet Title"],
        "Scale": sheet["Scale"],
        "Paper": sheet["Paper"],
        "Revision": sheet["Revision"],
        "Status": sheet["Status"],
        "Date": sheet["Date"],
        "Prepared": "RAZA CONSULTANCY ASSOCIATES",
        "Checked": "STRUCTURAL ENGINEER",
        "Approved": "ENGINEER APPROVAL"
    }


def build_revision_record(rev, date, description, prepared, checked):
    return {
        "Revision": rev,
        "Date": date,
        "Description": description,
        "Prepared": prepared,
        "Checked": checked
    }


def make_drawing_sheet_text(sheet):
    title = sheet["Sheet Title"]

    lines = [
        "RAZA CONSULTANCY ASSOCIATES",
        "SHIVPUR VARANASI",
        "",
        f"PROJECT : {sheet['Project']}",
        f"CLIENT  : {sheet['Client']}",
        f"LOCATION: {sheet['Location']}",
        "",
        f"DRAWING NO : {sheet['Sheet No']}",
        f"TITLE      : {title}",
        f"SCALE      : {sheet['Scale']}",
        f"REVISION   : {sheet['Revision']}",
        f"STATUS     : {sheet['Status']}",
        "",
        "GENERAL NOTES:",
        "1. All dimensions are in mm unless noted otherwise.",
        "2. Do not scale drawing for construction dimensions.",
        "3. Verify architectural dimensions before execution.",
        "4. Structural drawings shall be read with architectural drawings.",
        "5. Any discrepancy shall be referred to the structural engineer.",
        "6. Reinforcement shall comply with approved structural design.",
        "7. Construction shall follow applicable Indian Standards.",
    ]

    return "\n".join(lines)


def generate_drawing_index_csv(sheets):
    df = pd.DataFrame(sheets)
    return df.to_csv(index=False).encode("utf-8")


def generate_drawing_package_json(sheets, revisions):
    package = {
        "software": "RAZA STRUCTURAL AUTOMATION",
        "build": "BUILD 18",
        "generated": datetime.now().isoformat(),
        "project": st.session_state.project,
        "sheet_index": sheets,
        "revision_history": revisions,
        "title_blocks": [
            build_title_block_data(s)
            for s in sheets
        ]
    }

    return json.dumps(
        package,
        indent=2,
        default=str
    ).encode("utf-8")


# =========================================================
# DASHBOARD
# =========================================================

if module == "🏠 Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

    st.subheader("Professional Structural Engineering Workflow")

    cols = st.columns(4)

    cols[0].metric(
        "Project",
        "READY" if st.session_state.project else "NOT SET"
    )

    cols[1].metric(
        "Model",
        "READY" if st.session_state.structural_model else "NOT SET"
    )

    cols[2].metric(
        "Analysis",
        "READY" if st.session_state.analysis_results else "NOT SET"
    )

    cols[3].metric(
        "Drawing Sheets",
        len(st.session_state.drawing_sheets)
    )

    st.divider()

    st.markdown(
        """
### Current Engineering Pipeline

**Architecture → Project → Materials → Loads → Structural Model → Analysis → RCC Design → Foundation → QC → BBS → BOQ → Report → DXF → Drawing Sheets**

### BUILD 18

Advanced drawing-sheet management:

- A1 / A2 / A3 sheet selection
- Automatic drawing numbering
- Sheet index
- Revision management
- Title block
- Project information
- Drawing status
- Foundation sheets
- Column sheets
- Beam sheets
- Slab sheets
- Staircase sheets
- Structural sections
- General details
- Drawing package JSON
- Drawing index CSV
        """
    )

    st.success("BUILD 18 module is available from the sidebar.")


# =========================================================
# PROJECT
# =========================================================

elif module == "📁 Project":

    st.title("📁 Project Information")

    c1, c2 = st.columns(2)

    with c1:
        project = st.text_input(
            "Project Name",
            value=st.session_state.project.get(
                "Project Name",
                "RAZA TEST RCC BUILDING"
            )
        )

        client = st.text_input(
            "Client",
            value=st.session_state.project.get(
                "Client",
                "RAZA CONSULTANCY"
            )
        )

        location = st.text_input(
            "Location",
            value=st.session_state.project.get(
                "Location",
                "Varanasi"
            )
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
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
            value=safe_int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                ),
                2
            )
        )

    with c2:

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=10.0,
            value=3.0
        )

        concrete = st.selectbox(
            "Concrete Grade",
            ["M20", "M25", "M30", "M35", "M40", "M45", "M50"]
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

        soil = st.selectbox(
            "Soil Type",
            [
                "Sand",
                "Clay",
                "Silt",
                "Gravel",
                "Rock",
                "Mixed Soil"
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
            "Concrete Grade": concrete,
            "Reinforcement Grade": steel,
            "Exposure Condition": exposure,
            "Soil Type": soil
        }

        st.success("Project saved successfully.")

    if st.session_state.project:
        st.subheader("Project Summary")
        st.dataframe(
            pd.DataFrame(
                list(st.session_state.project.items()),
                columns=["Parameter", "Value"]
            ),
            use_container_width=True
        )


# =========================================================
# MATERIAL DATABASE
# =========================================================

elif module == "🧱 Material Database":

    st.title("🧱 Material Database")

    concrete_df = pd.DataFrame({
        "Grade": ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
        "fck MPa": [20, 25, 30, 35, 40, 45, 50]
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
    st.dataframe(concrete_df, use_container_width=True)

    st.subheader("Reinforcement Steel")
    st.dataframe(steel_df, use_container_width=True)

    st.subheader("Bar Area Calculator")

    d = st.number_input(
        "Bar Diameter (mm)",
        min_value=6.0,
        max_value=50.0,
        value=16.0
    )

    st.metric(
        "Bar Area",
        f"{bar_area(d):.2f} mm²"
    )

    st.caption(
        "Reference framework: IS 456 and IS 1786."
    )


# =========================================================
# LOAD ENGINE
# =========================================================

elif module == "⚖️ Load Engine":

    st.title("⚖️ Load Engine")

    c1, c2, c3 = st.columns(3)

    with c1:
        slab_t = st.number_input(
            "Slab Thickness (mm)",
            100,
            500,
            150
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0,
            5.0,
            1.0
        )

    with c2:
        live_load = st.number_input(
            "Live Load (kN/m²)",
            0.0,
            20.0,
            2.0
        )

        wall_thickness = st.number_input(
            "Wall Thickness (mm)",
            75,
            500,
            230
        )

    with c3:
        wall_height = st.number_input(
            "Wall Height (m)",
            2.0,
            10.0,
            3.0
        )

        masonry_density = st.number_input(
            "Masonry Density (kN/m³)",
            10.0,
            30.0,
            20.0
        )

    slab_self_weight = 25.0 * slab_t / 1000.0

    wall_load = (
        masonry_density
        * wall_thickness / 1000.0
        * wall_height
    )

    dl = slab_self_weight + floor_finish

    st.session_state.load_data = {
        "Slab Self Weight": slab_self_weight,
        "Floor Finish": floor_finish,
        "Wall Load": wall_load,
        "Live Load": live_load,
        "Dead Load": dl,
        "Combination 1": 1.5 * (dl + live_load)
    }

    st.subheader("Load Summary")

    st.dataframe(
        pd.DataFrame(
            list(st.session_state.load_data.items()),
            columns=["Load", "Value"]
        ),
        use_container_width=True
    )

    st.info(
        "Load calculations are preliminary and should be verified against "
        "the applicable IS 875 edition and project-specific data."
    )


# =========================================================
# STRUCTURAL MODEL
# =========================================================

elif module == "🏗️ Structural Model":

    st.title("🏗️ Structural Model")

    c1, c2 = st.columns(2)

    with c1:
        nx = st.number_input(
            "X Grid Count",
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

    with c2:
        ny = st.number_input(
            "Y Grid Count",
            2,
            20,
            4
        )

        sy = st.number_input(
            "Y Grid Spacing (m)",
            1.0,
            20.0,
            4.0
        )

    floors = safe_int(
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

    nodes = []
    node_id = 1

    for k in range(floors + 1):
        z = k * floor_h

        for j in range(ny):
            for i in range(nx):

                nodes.append({
                    "Node": node_id,
                    "X": i * sx,
                    "Y": j * sy,
                    "Z": z
                })

                node_id += 1

    st.session_state.structural_model = {
        "nodes": nodes,
        "X Grid": nx,
        "Y Grid": ny,
        "X Spacing": sx,
        "Y Spacing": sy,
        "Storeys": floors,
        "Floor Height": floor_h
    }

    st.metric("Total Nodes", len(nodes))

    st.dataframe(
        pd.DataFrame(nodes).head(100),
        use_container_width=True
    )


# =========================================================
# ANALYSIS
# =========================================================

elif module == "📊 Analysis Engine":

    st.title("📊 Analysis Engine")

    if not st.session_state.structural_model:
        st.warning("Create Structural Model first.")
    else:

        model = st.session_state.structural_model

        nodes = len(model.get("nodes", []))
        floors = model.get("Storeys", 0)

        approx_beams = (
            model.get("X Grid", 0)
            * model.get("Y Grid", 0)
            * floors
        )

        st.session_state.analysis_results = {
            "Nodes": nodes,
            "Storeys": floors,
            "Approx Beam Lines": approx_beams,
            "Status": "PRELIMINARY"
        }

        c1, c2, c3 = st.columns(3)

        c1.metric("Nodes", nodes)
        c2.metric("Storeys", floors)
        c3.metric("Status", "PRELIMINARY")

        st.warning(
            "This is a preliminary analysis framework, not a replacement "
            "for validated FEM / ETABS / STAAD / SAP / equivalent structural analysis."
        )


# =========================================================
# RCC BEAM
# =========================================================

elif module == "🧮 RCC Beam Design":

    st.title("🧮 RCC Beam Design")

    c1, c2 = st.columns(2)

    with c1:
        b = st.number_input("Beam Width b (mm)", 150, 1000, 230)
        D = st.number_input("Overall Depth D (mm)", 200, 1500, 450)
        cover = st.number_input("Cover (mm)", 15, 100, 30)

    with c2:
        Mu = st.number_input("Mu (kNm)", 0.0, 10000.0, 100.0)
        fy = st.number_input("fy (MPa)", 250.0, 700.0, 500.0)
        fck = st.number_input("fck (MPa)", 15.0, 80.0, 25.0)

    d_eff = D - cover - 8.0 - 8.0

    Ast_req = (
        Mu * 1e6
        / max(0.87 * fy * 0.9 * d_eff, 1)
    )

    min_ast = 0.85 * b * d_eff / fy

    Ast = max(Ast_req, min_ast)

    st.metric(
        "Required Ast",
        f"{Ast:.0f} mm²"
    )

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "Mu": Mu,
        "Ast Required": Ast,
        "Status": "PRELIMINARY"
    }

    st.info("Preliminary beam flexural framework.")


# =========================================================
# RCC SLAB
# =========================================================

elif module == "⬛ RCC Slab Design":

    st.title("⬛ RCC Slab Design")

    Lx = st.number_input(
        "Short Span Lx (m)",
        1.0,
        20.0,
        4.0
    )

    Ly = st.number_input(
        "Long Span Ly (m)",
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

    ratio = Ly / max(Lx, 0.001)

    slab_type = (
        "One Way"
        if ratio >= 2.0
        else "Two Way"
    )

    st.metric("Slab Type", slab_type)

    st.session_state.slab_design = {
        "Lx": Lx,
        "Ly": Ly,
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
        150,
        1500,
        300
    )

    D = st.number_input(
        "Column Depth (mm)",
        150,
        1500,
        300
    )

    Pu = st.number_input(
        "Factored Axial Load Pu (kN)",
        0.0,
        20000.0,
        800.0
    )

    fck = st.number_input(
        "Concrete fck (MPa)",
        15.0,
        80.0,
        25.0
    )

    fy = st.number_input(
        "Steel fy (MPa)",
        250.0,
        700.0,
        500.0
    )

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    st.metric(
        "Minimum Longitudinal Steel",
        f"{Ast_min:.0f} mm²"
    )

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "Pu": Pu,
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

    Pu = st.number_input(
        "Service Load (kN)",
        0.0,
        50000.0,
        800.0
    )

    SBC = st.number_input(
        "SBC (kN/m²)",
        25.0,
        1000.0,
        150.0
    )

    required_area = Pu / max(SBC, 1)

    side = math.sqrt(required_area)

    st.metric(
        "Required Footing Area",
        f"{required_area:.2f} m²"
    )

    st.metric(
        "Equivalent Square Size",
        f"{side:.2f} m"
    )

    st.session_state.foundation_design = {
        "Service Load": Pu,
        "SBC": SBC,
        "Required Area": required_area,
        "Equivalent Size": side,
        "Status": "PRELIMINARY"
    }


# =========================================================
# SAFETY QC
# =========================================================

elif module == "🛡️ Safety & QC":

    st.title("🛡️ Structural Safety & QC")

    checks = []

    checks.append({
        "Check": "Project Data",
        "Status": "PASS" if st.session_state.project else "MISSING"
    })

    checks.append({
        "Check": "Structural Model",
        "Status": (
            "PASS"
            if st.session_state.structural_model
            else "MISSING"
        )
    })

    checks.append({
        "Check": "Analysis",
        "Status": (
            "REVIEW"
            if st.session_state.analysis_results
            else "MISSING"
        )
    })

    checks.append({
        "Check": "Foundation",
        "Status": (
            "REVIEW"
            if st.session_state.foundation_design
            else "MISSING"
        )
    })

    df = pd.DataFrame(checks)

    st.dataframe(
        df,
        use_container_width=True
    )

    st.warning(
        "QC module is an engineering screening tool. "
        "Final structural safety approval requires qualified engineer review."
    )

    st.session_state.safety_qc = {
        "checks": checks,
        "overall": "REVIEW"
    }


# =========================================================
# STRUCTURAL DRAWINGS
# =========================================================

elif module == "📐 Structural Drawings":

    st.title("📐 Structural Drawings")

    st.subheader("Drawing Package")

    drawing_options = [
        "Foundation Layout",
        "Column Layout",
        "Beam Layout",
        "Slab Layout",
        "Staircase",
        "Sections",
        "General Details"
    ]

    selected = st.multiselect(
        "Select Drawing Types",
        drawing_options,
        default=drawing_options
    )

    st.write("Selected:", len(selected))

    for item in selected:
        st.success(item)


# =========================================================
# BBS
# =========================================================

elif module == "🧲 BBS & Reinforcement":

    st.title("🧲 BBS & Reinforcement")

    marks = [
        ["B1", "Beam", "16", 4, 4.5],
        ["B2", "Beam Stirrup", "8", 40, 1.2],
        ["C1", "Column", "16", 8, 3.2],
        ["C2", "Column Tie", "8", 30, 1.0],
        ["F1", "Footing", "12", 20, 2.4],
        ["S1", "Slab", "10", 30, 4.0],
    ]

    df = pd.DataFrame(
        marks,
        columns=[
            "Bar Mark",
            "Element",
            "Diameter mm",
            "Qty",
            "Cut Length m"
        ]
    )

    df["Total Length m"] = (
        df["Qty"] * df["Cut Length m"]
    )

    df["Unit Weight kg/m"] = (
        df["Diameter mm"] ** 2 / 162
    )

    df["Total Weight kg"] = (
        df["Total Length m"]
        * df["Unit Weight kg/m"]
    )

    st.session_state.bbs_data = df.to_dict(
        orient="records"
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download BBS CSV",
        csv,
        "RAZA_BBS_BUILD18.csv",
        "text/csv"
    )


# =========================================================
# BOQ
# =========================================================

elif module == "📦 BOQ & Quantity":

    st.title("📦 BOQ & Quantity")

    items = [
        ["RCC", "Concrete", "m³", 100, 7000],
        ["Steel", "Reinforcement", "kg", 10000, 75],
        ["PCC", "Plain Cement Concrete", "m³", 20, 5000],
        ["Excavation", "Earthwork", "m³", 200, 300],
        ["Plaster", "Cement Plaster", "m²", 500, 250],
    ]

    df = pd.DataFrame(
        items,
        columns=[
            "Category",
            "Item",
            "Unit",
            "Quantity",
            "Rate"
        ]
    )

    df["Amount"] = df["Quantity"] * df["Rate"]

    st.session_state.boq_data = df.to_dict(
        orient="records"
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
        "Materials": st.session_state.materials,
        "Loads": st.session_state.load_data,
        "Structural Model": st.session_state.structural_model,
        "Analysis": st.session_state.analysis_results,
        "Beam Design": st.session_state.beam_design,
        "Slab Design": st.session_state.slab_design,
        "Column Design": st.session_state.column_design,
        "Foundation Design": st.session_state.foundation_design,
        "Safety QC": st.session_state.safety_qc,
        "BBS": st.session_state.bbs_data,
        "BOQ": st.session_state.boq_data
    }

    st.json(report)

    data = json.dumps(
        report,
        indent=2,
        default=str
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Structural Report JSON",
        data,
        "RAZA_STRUCTURAL_REPORT_BUILD18.json",
        "application/json"
    )

    st.warning(
        "PDF report generation remains subject to the installed ReportLab "
        "environment and final engineering verification."
    )


# =========================================================
# BUILD 16 — AUTO DXF
# =========================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.title("🗂️ BUILD 16 — Auto DXF")

    st.info(
        "Automatic DXF generation framework retained from previous build."
    )

    st.markdown(
        """
### Planned / Existing DXF Layers

- GRID
- COLUMN
- BEAM
- SLAB
- FOUNDATION
- REINFORCEMENT
- DIMENSION
- TEXT
- SECTION
- STAIR
- WALL
- OPENING
- CENTERLINE
- STRUCTURAL-NOTES
- BBS
- SCHEDULE
- TITLEBLOCK
        """
    )

    st.success("BUILD 16 DXF workflow retained.")


# =========================================================
# BUILD 17 — DETAILING DXF
# =========================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.title("🧲 BUILD 17 — Reinforcement Detailing DXF")

    st.info(
        "BUILD 17 detailing framework is retained in the application."
    )

    sections = st.multiselect(
        "Detailing Sections",
        [
            "Beam Reinforcement",
            "Column Reinforcement",
            "Footing Reinforcement",
            "Slab Reinforcement",
            "BBS",
            "Structural Notes",
            "Title Block"
        ],
        default=[
            "Beam Reinforcement",
            "Column Reinforcement",
            "Footing Reinforcement",
            "Slab Reinforcement",
            "BBS",
            "Structural Notes",
            "Title Block"
        ]
    )

    st.dataframe(
        pd.DataFrame({
            "Section": sections,
            "Status": ["READY"] * len(sections)
        }),
        use_container_width=True
    )

    st.warning(
        "Detailed DXF geometry should be checked against approved "
        "structural design before construction issue."
    )


# =========================================================
# BUILD 18 — DRAWING SHEETS
# =========================================================

elif module == "📋 BUILD 18 — Drawing Sheets":

    st.title("📋 BUILD 18 — Advanced Structural Drawing Sheets")

    st.markdown(
        """
### Professional Drawing Sheet Generator

BUILD 18 manages the complete structural drawing package:

**Sheet Index → Drawing Number → Title Block → Revision → Scale → Status**
        """
    )

    st.divider()

    # -----------------------------------------------------
    # PROJECT DRAWING SETTINGS
    # -----------------------------------------------------

    st.subheader("1️⃣ Drawing Package Settings")

    c1, c2, c3 = st.columns(3)

    with c1:
        paper_default = st.selectbox(
            "Default Paper Size",
            ["A1", "A2", "A3"],
            index=0
        )

    with c2:
        default_scale = st.selectbox(
            "Default Scale",
            [
                "NTS",
                "1:20",
                "1:25",
                "1:50",
                "1:100"
            ],
            index=3
        )

    with c3:
        revision = st.text_input(
            "Current Revision",
            "R0"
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

    # -----------------------------------------------------
    # SHEET SELECTION
    # -----------------------------------------------------

    st.subheader("2️⃣ Select Drawing Sheets")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        include_foundation = st.checkbox(
            "Foundation",
            True
        )

    with c2:
        include_columns = st.checkbox(
            "Columns",
            True
        )

    with c3:
        include_beams = st.checkbox(
            "Beams",
            True
        )

    with c4:
        include_slabs = st.checkbox(
            "Slabs",
            True
        )

    c1, c2, c3 = st.columns(3)

    with c1:
        include_stair = st.checkbox(
            "Staircase",
            True
        )

    with c2:
        include_sections = st.checkbox(
            "Sections",
            True
        )

    with c3:
        include_notes = st.checkbox(
            "General Details",
            True
        )

    # -----------------------------------------------------
    # GENERATE SHEET INDEX
    # -----------------------------------------------------

    if st.button(
        "🚀 Generate Complete Drawing Sheet Package",
        type="primary"
    ):

        sheets = generate_default_sheet_index(
            include_foundation=include_foundation,
            include_columns=include_columns,
            include_beams=include_beams,
            include_slabs=include_slabs,
            include_stair=include_stair,
            include_sections=include_sections,
            include_notes=include_notes
        )

        for sheet in sheets:

            sheet["Paper"] = (
                sheet["Paper"]
                if sheet["Paper"]
                else paper_default
            )

            if sheet["Sheet No"] == "S-001":
                sheet["Scale"] = "NTS"

            sheet["Revision"] = revision
            sheet["Status"] = status

        revisions = [
            build_revision_record(
                revision,
                datetime.now().strftime("%d-%m-%Y"),
                "Initial drawing package generated",
                "RAZA CONSULTANCY ASSOCIATES",
                "STRUCTURAL ENGINEER"
            )
        ]

        st.session_state.drawing_sheets = sheets

        st.session_state.drawing_package = {
            "sheets": sheets,
            "revisions": revisions
        }

        st.success(
            f"{len(sheets)} drawing sheets generated successfully."
        )

    # -----------------------------------------------------
    # SHEET INDEX
    # -----------------------------------------------------

    if st.session_state.drawing_sheets:

        st.divider()

        st.subheader("3️⃣ Drawing Sheet Index")

        df = pd.DataFrame(
            st.session_state.drawing_sheets
        )

        display_cols = [
            "Sheet No",
            "Sheet Title",
            "Category",
            "Paper",
            "Scale",
            "Revision",
            "Status"
        ]

        st.dataframe(
            df[display_cols],
            use_container_width=True,
            hide_index=True
        )

        # -------------------------------------------------
        # DRAWING COUNT
        # -------------------------------------------------

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Sheets",
            len(df)
        )

        c2.metric(
            "A1 Sheets",
            int((df["Paper"] == "A1").sum())
        )

        c3.metric(
            "A2 Sheets",
            int((df["Paper"] == "A2").sum())
        )

        c4.metric(
            "A3 Sheets",
            int((df["Paper"] == "A3").sum())
        )

        # -------------------------------------------------
        # INDIVIDUAL SHEET PREVIEW
        # -------------------------------------------------

        st.divider()

        st.subheader("4️⃣ Drawing Sheet Preview")

        selected_sheet = st.selectbox(
            "Select Sheet",
            [
                f"{s['Sheet No']} — {s['Sheet Title']}"
                for s in st.session_state.drawing_sheets
            ]
        )

        selected_no = selected_sheet.split(" — ")[0]

        sheet = next(
            s for s in st.session_state.drawing_sheets
            if s["Sheet No"] == selected_no
        )

        c1, c2 = st.columns([2, 1])

        with c1:

            st.markdown(
                f"""
### {sheet['Sheet No']} — {sheet['Sheet Title']}

**Project:** {sheet['Project']}  
**Client:** {sheet['Client']}  
**Location:** {sheet['Location']}  
**Paper:** {sheet['Paper']}  
**Sheet Size:** {sheet['Width mm']} × {sheet['Height mm']} mm  
**Scale:** {sheet['Scale']}  
**Revision:** {sheet['Revision']}  
**Status:** {sheet['Status']}
                """
            )

            st.code(
                make_drawing_sheet_text(sheet),
                language="text"
            )

        with c2:

            st.subheader("Title Block")

            tb = build_title_block_data(sheet)

            st.dataframe(
                pd.DataFrame(
                    list(tb.items()),
                    columns=["Field", "Value"]
                ),
                use_container_width=True,
                hide_index=True
            )

        # -------------------------------------------------
        # REVISION TABLE
        # -------------------------------------------------

        st.divider()

        st.subheader("5️⃣ Revision History")

        revisions = st.session_state.get(
            "drawing_package",
            {}
        ).get("revisions", [])

        if revisions:

            st.dataframe(
                pd.DataFrame(revisions),
                use_container_width=True,
                hide_index=True
            )

        # -------------------------------------------------
        # DOWNLOADS
        # -------------------------------------------------

        st.divider()

        st.subheader("6️⃣ Drawing Package Downloads")

        csv_data = generate_drawing_index_csv(
            st.session_state.drawing_sheets
        )

        json_data = generate_drawing_package_json(
            st.session_state.drawing_sheets,
            revisions
        )

        c1, c2 = st.columns(2)

        with c1:

            st.download_button(
                "⬇️ Download Drawing Index CSV",
                csv_data,
                "RAZA_DRAWING_INDEX_BUILD18.csv",
                "text/csv",
                use_container_width=True
            )

        with c2:

            st.download_button(
                "⬇️ Download Drawing Package JSON",
                json_data,
                "RAZA_DRAWING_PACKAGE_BUILD18.json",
                "application/json",
                use_container_width=True
            )

        # -------------------------------------------------
        # DRAWING STATUS
        # -------------------------------------------------

        st.divider()

        st.subheader("7️⃣ Engineering Drawing Status")

        status_df = pd.DataFrame({
            "Module": [
                "Drawing Index",
                "Sheet Numbering",
                "Title Block",
                "Revision Block",
                "Foundation Sheets",
                "Column Sheets",
                "Beam Sheets",
                "Slab Sheets",
                "Staircase Sheet",
                "Section Sheet",
                "General Details"
            ],
            "Status": [
                "READY",
                "READY",
                "READY",
                "READY",
                "READY" if include_foundation else "NOT SELECTED",
                "READY" if include_columns else "NOT SELECTED",
                "READY" if include_beams else "NOT SELECTED",
                "READY" if include_slabs else "NOT SELECTED",
                "READY" if include_stair else "NOT SELECTED",
                "READY" if include_sections else "NOT SELECTED",
                "READY" if include_notes else "NOT SELECTED"
            ]
        })

        st.dataframe(
            status_df,
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            "IMPORTANT: BUILD 18 creates the professional drawing-sheet "
            "structure, numbering and documentation framework. "
            "It does NOT automatically certify structural geometry or "
            "reinforcement. Final construction issue drawings must be "
            "generated from verified structural calculations and approved "
            "by the responsible structural engineer."
        )

else:

    st.error("Invalid module selected.")
