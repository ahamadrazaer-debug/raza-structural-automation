import streamlit as st
import pandas as pd
import numpy as np
import json
import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether
)
from reportlab.lib.units import mm


# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 15
# PROFESSIONAL STRUCTURAL ENGINEERING REPORT + PDF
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
    "bbs_data": {},
    "boq_data": {},
    "report_data": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# CONSTANTS
# ============================================================

CONCRETE_GRADES = {
    "M20": 20,
    "M25": 25,
    "M30": 30,
    "M35": 35,
    "M40": 40,
    "M45": 45,
    "M50": 50
}

STEEL_GRADES = {
    "Fe415": 415,
    "Fe415D": 415,
    "Fe500": 500,
    "Fe500D": 500,
    "Fe550": 550,
    "Fe550D": 550,
    "Fe600": 600
}

BAR_AREAS = {
    8: 50.27,
    10: 78.54,
    12: 113.10,
    16: 201.06,
    20: 314.16,
    25: 490.87,
    28: 615.75,
    32: 804.25,
    36: 1017.88,
    40: 1256.64
}


# ============================================================
# HELPER FUNCTIONS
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


def df_download(df, filename):
    return df.to_csv(index=False).encode("utf-8")


def json_download(data):
    return json.dumps(data, indent=2, default=str).encode("utf-8")


def fmt(value, digits=2):
    try:
        return f"{float(value):,.{digits}f}"
    except Exception:
        return "-"


def section_title(title):
    st.markdown("---")
    st.subheader(title)


def status_box(status):
    if status == "PASS":
        st.success("PASS")
    elif status in ["REVIEW", "WARNING", "AMBER"]:
        st.warning(status)
    else:
        st.error(status)


def table_from_dict(data):
    rows = []
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, (dict, list)):
                v = json.dumps(v, default=str)
            rows.append([str(k), str(v)])
    return pd.DataFrame(rows, columns=["Parameter", "Value"])


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.sidebar.caption("RAZA CONSULTANCY ASSOCIATES")
st.sidebar.caption("SHIVPUR VARANASI")

module = st.sidebar.radio(
    "Select Module",
    [
        "🏠 Dashboard",
        "📁 Project",
        "🧱 Material Database",
        "⚖️ Load Engine",
        "🏢 Structural Model",
        "📐 Analysis Engine",
        "🟦 RCC Beam Design",
        "🟩 RCC Slab Design",
        "🟨 RCC Column Design",
        "🟫 Foundation Design",
        "🛡️ Safety & QC",
        "📋 BBS",
        "📦 BOQ & Quantity",
        "📑 Final Structural Report"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if module == "🏠 Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
    st.subheader("Professional RCC Structural Engineering Workflow")

    st.info(
        "Architecture → Structural Model → Loads → Analysis → RCC Design "
        "→ Foundation → QC → BBS → BOQ → Final Engineering Report"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Project",
            st.session_state.project.get("Project Name", "Not Defined")
        )

    with col2:
        st.metric(
            "Storeys",
            st.session_state.project.get("Number of Storeys", "-")
        )

    with col3:
        st.metric(
            "Concrete",
            st.session_state.project.get("Concrete Grade", "-")
        )

    st.markdown("### Current Build Status")

    build_status = {
        "Build 01": "Dashboard",
        "Build 02": "Project Input",
        "Build 03": "Material Database",
        "Build 04": "Load Engine",
        "Build 05": "Structural Model",
        "Build 06": "Analysis",
        "Build 07": "RCC Beam",
        "Build 08": "RCC Slab",
        "Build 09": "RCC Column",
        "Build 10": "Foundation",
        "Build 11": "Safety & QC",
        "Build 12": "Structural Drawing",
        "Build 13": "BBS",
        "Build 14": "BOQ",
        "Build 15": "Final Structural Report"
    }

    st.dataframe(
        pd.DataFrame(
            [
                [k, v, "DONE"]
                for k, v in build_status.items()
            ],
            columns=["Build", "Module", "Status"]
        ),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📁 Project":

    st.title("📁 Project Input")

    p = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:
        project_name = st.text_input(
            "Project Name",
            p.get("Project Name", "")
        )

        client = st.text_input(
            "Client",
            p.get("Client", "")
        )

        location = st.text_input(
            "Location",
            p.get("Location", "Varanasi, Uttar Pradesh")
        )

        building_use = st.text_input(
            "Building Use",
            p.get("Building Use", "Residential")
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=100,
            value=safe_int(p.get("Number of Storeys", 2))
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=10.0,
            value=safe_float(p.get("Typical Floor Height", 3.0))
        )

    with c2:

        concrete = st.selectbox(
            "Concrete Grade",
            list(CONCRETE_GRADES.keys()),
            index=list(CONCRETE_GRADES.keys()).index(
                p.get("Concrete Grade", "M25")
            )
        )

        steel = st.selectbox(
            "Reinforcement Grade",
            list(STEEL_GRADES.keys()),
            index=list(STEEL_GRADES.keys()).index(
                p.get("Reinforcement Grade", "Fe500")
            )
        )

        exposure = st.selectbox(
            "Exposure Condition",
            ["Mild", "Moderate", "Severe", "Very Severe", "Extreme"],
            index=["Mild", "Moderate", "Severe", "Very Severe", "Extreme"].index(
                p.get("Exposure Condition", "Moderate")
            )
        )

        soil = st.text_input(
            "Soil Type",
            p.get("Soil Type", "Sand")
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=25.0,
            max_value=1000.0,
            value=safe_float(p.get("Assumed SBC", 150))
        )

        water = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=safe_float(p.get("Water Table Depth", 5))
        )

        foundation = st.selectbox(
            "Foundation Type",
            ["Isolated Footing", "Combined Footing", "Raft", "Pile Foundation"],
            index=[
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile Foundation"
            ].index(
                p.get("Foundation Type", "Isolated Footing")
            )
        )

        seismic = st.selectbox(
            "Seismic Zone",
            ["II", "III", "IV", "V"],
            index=["II", "III", "IV", "V"].index(
                p.get("Seismic Zone", "III")
            )
        )

        system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Shear Wall",
                "Dual System",
                "Load Bearing",
                "Other"
            ],
            index=[
                "RCC Moment Resisting Frame",
                "RCC Shear Wall",
                "Dual System",
                "Load Bearing",
                "Other"
            ].index(
                p.get("Structural System", "RCC Moment Resisting Frame")
            )
        )

    if st.button("💾 Save Project", type="primary"):

        st.session_state.project = {
            "Project Name": project_name,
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
            "Water Table Depth": water,
            "Foundation Type": foundation,
            "Seismic Zone": seismic,
            "Structural System": system
        }

        st.success("Project saved successfully.")

    if st.session_state.project:
        st.subheader("Project Summary")
        st.dataframe(
            table_from_dict(st.session_state.project),
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.title("🧱 Material Database")

    st.subheader("Concrete")

    concrete_df = pd.DataFrame(
        [
            [g, fck]
            for g, fck in CONCRETE_GRADES.items()
        ],
        columns=["Grade", "fck (MPa)"]
    )

    st.dataframe(
        concrete_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Reinforcement Steel")

    steel_df = pd.DataFrame(
        [
            [g, fy]
            for g, fy in STEEL_GRADES.items()
        ],
        columns=["Grade", "fy (MPa)"]
    )

    st.dataframe(
        steel_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Bar Area Database")

    bar_df = pd.DataFrame(
        [
            [d, a]
            for d, a in BAR_AREAS.items()
        ],
        columns=["Diameter (mm)", "Area (mm²)"]
    )

    st.dataframe(
        bar_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Primary code references: IS 456, IS 1786, IS 875, IS 1893 and IS 13920."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.title("⚖️ Load Engine")

    p = st.session_state.project

    c1, c2, c3 = st.columns(3)

    with c1:
        slab_thickness = st.number_input(
            "Slab Thickness (mm)",
            100,
            500,
            125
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
            0.3
        )

    with c2:

        live_load = st.number_input(
            "Live Load (kN/m²)",
            0.0,
            20.0,
            2.0
        )

        wall_thickness = st.number_input(
            "Wall Thickness (m)",
            0.05,
            0.50,
            0.23
        )

        wall_height = st.number_input(
            "Wall Height (m)",
            1.0,
            10.0,
            3.0
        )

    with c3:

        beam_size = st.text_input(
            "Beam Size",
            "230 x 450 mm"
        )

        column_size = st.text_input(
            "Column Size",
            "300 x 450 mm"
        )

        wall_density = st.number_input(
            "Wall Density (kN/m³)",
            10.0,
            25.0,
            20.0
        )

    slab_sw = 25.0 * slab_thickness / 1000.0

    wall_load = (
        wall_density *
        wall_thickness *
        wall_height
    )

    dead_load = slab_sw + floor_finish + ceiling

    factored_gravity = 1.5 * (dead_load + live_load)

    load_data = {
        "Slab self weight (kN/m²)": slab_sw,
        "Floor finish (kN/m²)": floor_finish,
        "Ceiling/plaster (kN/m²)": ceiling,
        "Live load (kN/m²)": live_load,
        "Wall line load (kN/m)": wall_load,
        "Dead load (kN/m²)": dead_load,
        "Factored gravity load (kN/m²)": factored_gravity,
        "Beam size": beam_size,
        "Column size": column_size
    }

    st.subheader("Gravity Load Summary")
    st.dataframe(
        table_from_dict(load_data),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Load references: IS 875 Part 1 and IS 875 Part 2. "
        "Wind/seismic loads require project-specific code inputs."
    )

    if st.button("💾 Save Load Data"):
        st.session_state.load_data = load_data
        st.success("Load data saved.")


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏢 Structural Model":

    st.title("🏢 Structural Model Engine")

    c1, c2 = st.columns(2)

    with c1:
        nx = st.number_input("X Grid Count", 2, 30, 4)
        ny = st.number_input("Y Grid Count", 2, 30, 4)
        sx = st.number_input("X Grid Spacing (m)", 1.0, 20.0, 4.0)
        sy = st.number_input("Y Grid Spacing (m)", 1.0, 20.0, 4.0)

    with c2:
        floors = st.number_input(
            "Storeys",
            1,
            100,
            safe_int(
                st.session_state.project.get(
                    "Number of Storeys", 2
                )
            )
        )

        floor_h = st.number_input(
            "Floor Height (m)",
            2.0,
            10.0,
            safe_float(
                st.session_state.project.get(
                    "Typical Floor Height", 3.0
                )
            )
        )

        column_b = st.number_input("Column b (mm)", 150, 1000, 300)
        column_d = st.number_input("Column D (mm)", 150, 1500, 450)
        beam_b = st.number_input("Beam b (mm)", 150, 800, 230)
        beam_d = st.number_input("Beam D (mm)", 200, 1200, 450)

    nodes = []
    columns = []
    beams = []
    slabs = []

    node_id = 1

    for k in range(floors + 1):
        z = k * floor_h

        for j in range(ny):
            for i in range(nx):
                nodes.append(
                    {
                        "Node": node_id,
                        "X": i * sx,
                        "Y": j * sy,
                        "Z": z,
                        "Level": k
                    }
                )
                node_id += 1

    node_df = pd.DataFrame(nodes)

    for k in range(floors):
        for j in range(ny):
            for i in range(nx):

                n1 = (
                    k * nx * ny +
                    j * nx +
                    i + 1
                )

                n2 = (
                    (k + 1) * nx * ny +
                    j * nx +
                    i + 1
                )

                columns.append(
                    {
                        "Member": f"C{k+1}-{j+1}-{i+1}",
                        "Type": "Column",
                        "i": n1,
                        "j": n2
                    }
                )

    for k in range(1, floors + 1):

        base = k * nx * ny

        for j in range(ny):

            for i in range(nx - 1):

                n1 = base + j * nx + i + 1
                n2 = n1 + 1

                beams.append(
                    {
                        "Member": f"BX{k}-{j+1}-{i+1}",
                        "Type": "Beam-X",
                        "i": n1,
                        "j": n2
                    }
                )

        for i in range(nx):

            for j in range(ny - 1):

                n1 = base + j * nx + i + 1
                n2 = n1 + nx

                beams.append(
                    {
                        "Member": f"BY{k}-{j+1}-{i+1}",
                        "Type": "Beam-Y",
                        "i": n1,
                        "j": n2
                    }
                )

        for j in range(ny - 1):
            for i in range(nx - 1):

                slabs.append(
                    {
                        "Slab": f"S{k}-{j+1}-{i+1}",
                        "Level": k,
                        "Panel": f"{i+1}-{j+1}"
                    }
                )

    model = {
        "grid_x": nx,
        "grid_y": ny,
        "spacing_x": sx,
        "spacing_y": sy,
        "floors": floors,
        "floor_height": floor_h,
        "column_size": f"{column_b}x{column_d}",
        "beam_size": f"{beam_b}x{beam_d}",
        "nodes": nodes,
        "columns": columns,
        "beams": beams,
        "slabs": slabs
    }

    st.session_state.structural_model = model

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Nodes", len(nodes))
    c2.metric("Columns", len(columns))
    c3.metric("Beams", len(beams))
    c4.metric("Slab Panels", len(slabs))

    st.subheader("Node Table")
    st.dataframe(
        node_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Structural Model JSON",
        json_download(model),
        "structural_model_BUILD15.json",
        "application/json"
    )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif module == "📐 Analysis Engine":

    st.title("📐 Structural Analysis Engine")

    load = st.session_state.load_data
    model = st.session_state.structural_model

    if not model:
        st.warning("Please create Structural Model first.")

    else:

        live = safe_float(
            load.get("Live load (kN/m²)", 2.0)
        )

        dead = safe_float(
            load.get("Dead load (kN/m²)", 3.0)
        )

        span = max(
            safe_float(model.get("spacing_x", 4.0)),
            safe_float(model.get("spacing_y", 4.0))
        )

        w = 1.5 * (dead + live)

        beam_reaction = w * span * span / 2.0

        beam_moment = w * span * span / 8.0

        beam_shear = w * span / 2.0

        columns_count = max(
            len(model.get("columns", [])),
            1
        )

        total_floor_load = (
            w *
            model.get("spacing_x", 4.0) *
            model.get("spacing_y", 4.0)
        )

        column_load = beam_reaction * 2.0

        foundation_reaction = column_load

        analysis = {
            "Factored area load (kN/m²)": w,
            "Representative span (m)": span,
            "Beam reaction (kN)": beam_reaction,
            "Beam Mu approximate (kN-m)": beam_moment,
            "Beam Vu approximate (kN)": beam_shear,
            "Representative column axial load (kN)": column_load,
            "Foundation reaction (kN)": foundation_reaction,
            "Storey count": model.get("floors", 0),
            "Columns": columns_count,
            "Analysis type": "Preliminary gravity analysis"
        }

        st.session_state.analysis_results = analysis

        st.subheader("Analysis Results")

        st.dataframe(
            table_from_dict(analysis),
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            "This module is a preliminary engineering framework. "
            "It is NOT a substitute for a validated FEM/modal/seismic/P-Delta solver."
        )

        st.download_button(
            "⬇️ Download Analysis JSON",
            json_download(analysis),
            "analysis_results_BUILD15.json",
            "application/json"
        )


# ============================================================
# RCC BEAM DESIGN
# ============================================================

elif module == "🟦 RCC Beam Design":

    st.title("🟦 RCC Beam Design")

    analysis = st.session_state.analysis_results

    Mu_default = safe_float(
        analysis.get("Beam Mu approximate (kN-m)", 100)
    )

    Vu_default = safe_float(
        analysis.get("Beam Vu approximate (kN)", 50)
    )

    c1, c2 = st.columns(2)

    with c1:
        b = st.number_input("Beam width b (mm)", 150, 800, 230)
        D = st.number_input("Overall depth D (mm)", 250, 1500, 450)
        cover = st.number_input("Nominal cover (mm)", 20, 75, 30)
        stirrup = st.selectbox("Stirrup diameter (mm)", [8, 10, 12])

    with c2:
        Mu = st.number_input(
            "Factored Mu (kN-m)",
            0.0,
            5000.0,
            Mu_default
        )

        Vu = st.number_input(
            "Factored Vu (kN)",
            0.0,
            5000.0,
            Vu_default
        )

        fck = CONCRETE_GRADES[
            st.selectbox("Concrete", list(CONCRETE_GRADES.keys()), index=1)
        ]

        fy = STEEL_GRADES[
            st.selectbox("Steel", list(STEEL_GRADES.keys()), index=3)
        ]

    d = D - cover - stirrup - 10

    Ast_req = (
        Mu * 1e6 /
        (0.87 * fy * max(0.9 * d, 1))
    )

    Ast_min = (
        0.85 / fy *
        b * d
    )

    Ast_prov = max(Ast_req, Ast_min)

    selected_bar = 12

    for dia in sorted(BAR_AREAS):
        n = int(np.ceil(Ast_prov / BAR_AREAS[dia]))
        if n >= 2:
            selected_bar = dia
            bars = n
            break

    Ast_provided = bars * BAR_AREAS[selected_bar]

    shear_stress = (
        Vu * 1000 /
        max(b * d, 1)
    )

    spacing = min(
        0.75 * d,
        300
    )

    beam_design = {
        "b (mm)": b,
        "D (mm)": D,
        "effective depth d (mm)": d,
        "cover (mm)": cover,
        "Mu (kN-m)": Mu,
        "Vu (kN)": Vu,
        "fck (MPa)": fck,
        "fy (MPa)": fy,
        "Ast required (mm²)": Ast_req,
        "Ast minimum (mm²)": Ast_min,
        "Ast provided (mm²)": Ast_provided,
        "Main reinforcement": f"{bars} Nos {selected_bar} mm",
        "Shear stress (N/mm²)": shear_stress,
        "Stirrup diameter (mm)": stirrup,
        "Preliminary stirrup spacing (mm)": spacing
    }

    st.session_state.beam_design = beam_design

    st.dataframe(
        table_from_dict(beam_design),
        use_container_width=True,
        hide_index=True
    )

    status_box(
        "PASS" if Ast_provided >= Ast_req else "REVIEW"
    )


# ============================================================
# RCC SLAB DESIGN
# ============================================================

elif module == "🟩 RCC Slab Design":

    st.title("🟩 RCC Slab Design")

    c1, c2 = st.columns(2)

    with c1:
        Lx = st.number_input("Short span Lx (m)", 1.0, 20.0, 4.0)
        Ly = st.number_input("Long span Ly (m)", 1.0, 30.0, 5.0)
        t = st.number_input("Slab thickness (mm)", 100, 500, 125)
        cover = st.number_input("Cover (mm)", 15, 60, 20)

    with c2:
        live = st.number_input("Live load (kN/m²)", 0.0, 20.0, 2.0)
        finish = st.number_input("Finish (kN/m²)", 0.0, 10.0, 1.0)
        fck = CONCRETE_GRADES[
            st.selectbox("Concrete", list(CONCRETE_GRADES.keys()), index=1)
        ]
        fy = STEEL_GRADES[
            st.selectbox("Steel", list(STEEL_GRADES.keys()), index=3)
        ]

    slab_self = 25 * t / 1000
    wu = 1.5 * (slab_self + finish + live)

    ratio = Ly / max(Lx, 0.01)

    slab_type = "Two-way slab" if ratio < 2 else "One-way slab"

    Mx = wu * Lx ** 2 / 8
    My = Mx if slab_type == "One-way slab" else Mx * 0.6

    d = t - cover - 5

    Ast_x = (
        Mx * 1e6 /
        max(0.87 * fy * 0.9 * d, 1)
    )

    Ast_y = (
        My * 1e6 /
        max(0.87 * fy * 0.9 * d, 1)
    )

    Ast_min = 0.0012 * 1000 * t

    Ast_x = max(Ast_x, Ast_min)
    Ast_y = max(Ast_y, Ast_min)

    slab_design = {
        "Lx (m)": Lx,
        "Ly (m)": Ly,
        "Ly/Lx": ratio,
        "Slab type": slab_type,
        "Thickness (mm)": t,
        "Factored load (kN/m²)": wu,
        "Mx preliminary (kN-m/m)": Mx,
        "My preliminary (kN-m/m)": My,
        "Ast X (mm²/m)": Ast_x,
        "Ast Y (mm²/m)": Ast_y,
        "Minimum steel (mm²/m)": Ast_min
    }

    st.session_state.slab_design = slab_design

    st.dataframe(
        table_from_dict(slab_design),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Slab coefficients are preliminary. Final two-way slab design "
        "must use validated IS 456 coefficients/table selection."
    )


# ============================================================
# RCC COLUMN DESIGN
# ============================================================

elif module == "🟨 RCC Column Design":

    st.title("🟨 RCC Column Design")

    analysis = st.session_state.analysis_results

    c1, c2 = st.columns(2)

    with c1:
        b = st.number_input("Column b (mm)", 150, 1500, 300)
        D = st.number_input("Column D (mm)", 150, 1500, 450)
        cover = st.number_input("Cover (mm)", 25, 100, 40)
        Pu = st.number_input(
            "Pu (kN)",
            0.0,
            10000.0,
            safe_float(
                analysis.get(
                    "Representative column axial load (kN)",
                    300
                )
            )
        )

    with c2:
        Mux = st.number_input("Mux (kN-m)", 0.0, 5000.0, 50.0)
        Muy = st.number_input("Muy (kN-m)", 0.0, 5000.0, 40.0)
        fck = CONCRETE_GRADES[
            st.selectbox("Concrete", list(CONCRETE_GRADES.keys()), index=1)
        ]
        fy = STEEL_GRADES[
            st.selectbox("Steel", list(STEEL_GRADES.keys()), index=3)
        ]

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    Ac = Ag - Ast_min

    Pu_capacity = (
        0.4 * fck * Ac +
        0.67 * fy * Ast_min
    ) / 1000

    required_Ast = max(
        0,
        (
            Pu * 1000 -
            0.4 * fck * Ag
        ) /
        max(0.67 * fy - 0.4 * fck, 1)
    )

    Ast_required = max(
        Ast_min,
        required_Ast
    )

    selected_bar = 16

    for dia in sorted(BAR_AREAS):
        n = int(np.ceil(Ast_required / BAR_AREAS[dia]))
        if n >= 4:
            selected_bar = dia
            bars = n
            break

    Ast_provided = bars * BAR_AREAS[selected_bar]

    steel_percent = Ast_provided / Ag * 100

    column_design = {
        "b (mm)": b,
        "D (mm)": D,
        "Ag (mm²)": Ag,
        "Pu (kN)": Pu,
        "Mux (kN-m)": Mux,
        "Muy (kN-m)": Muy,
        "fck (MPa)": fck,
        "fy (MPa)": fy,
        "Ast minimum (mm²)": Ast_min,
        "Ast maximum (mm²)": Ast_max,
        "Ast required (mm²)": Ast_required,
        "Ast provided (mm²)": Ast_provided,
        "Longitudinal reinforcement": f"{bars} Nos {selected_bar} mm",
        "Steel percentage": steel_percent,
        "Preliminary axial capacity (kN)": Pu_capacity
    }

    st.session_state.column_design = column_design

    st.dataframe(
        table_from_dict(column_design),
        use_container_width=True,
        hide_index=True
    )

    status_box(
        "PASS"
        if Pu_capacity >= Pu and Ast_provided <= Ast_max
        else "REVIEW"
    )

    st.warning(
        "Biaxial interaction is not a validated interaction diagram in this build."
    )


# ============================================================
# FOUNDATION DESIGN
# ============================================================

elif module == "🟫 Foundation Design":

    st.title("🟫 Foundation Design")

    analysis = st.session_state.analysis_results
    project = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:
        Pu_service = st.number_input(
            "Service Pu (kN)",
            0.0,
            10000.0,
            safe_float(
                analysis.get(
                    "Foundation reaction (kN)",
                    300
                )
            )
        )

        Pu_factored = st.number_input(
            "Factored Pu (kN)",
            0.0,
            15000.0,
            safe_float(Pu_service * 1.5)
        )

        sbc = st.number_input(
            "SBC (kN/m²)",
            25.0,
            1000.0,
            safe_float(
                project.get(
                    "Assumed SBC",
                    150
                )
            )
        )

    with c2:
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
            "Footing thickness (mm)",
            150,
            1000,
            450
        )

        cover = st.number_input(
            "Footing cover (mm)",
            40,
            100,
            50
        )

    required_area = Pu_service / max(sbc, 1)

    provided_area = L * B

    q_service = Pu_service / max(provided_area, 0.01)

    projection_x = (L - 0.3) / 2
    projection_y = (B - 0.3) / 2

    d = D - cover - 6

    Mu_x = q_service * B * projection_x ** 2 / 2
    Mu_y = q_service * L * projection_y ** 2 / 2

    fy = STEEL_GRADES.get(
        project.get("Reinforcement Grade", "Fe500"),
        500
    )

    Ast_x = (
        Mu_x * 1e6 /
        max(0.87 * fy * 0.9 * d, 1)
    )

    Ast_y = (
        Mu_y * 1e6 /
        max(0.87 * fy * 0.9 * d, 1)
    )

    Ast_min = 0.0012 * 1000 * D

    foundation = {
        "Service Pu (kN)": Pu_service,
        "Factored Pu (kN)": Pu_factored,
        "SBC (kN/m²)": sbc,
        "Required area (m²)": required_area,
        "Provided area (m²)": provided_area,
        "Service soil pressure (kN/m²)": q_service,
        "Footing L (m)": L,
        "Footing B (m)": B,
        "Thickness (mm)": D,
        "Effective depth (mm)": d,
        "Mu X preliminary (kN-m)": Mu_x,
        "Mu Y preliminary (kN-m)": Mu_y,
        "Ast X preliminary (mm²/m)": Ast_x,
        "Ast Y preliminary (mm²/m)": Ast_y,
        "Minimum steel (mm²/m)": Ast_min
    }

    st.session_state.foundation_design = foundation

    st.dataframe(
        table_from_dict(foundation),
        use_container_width=True,
        hide_index=True
    )

    status_box(
        "PASS"
        if provided_area >= required_area and q_service <= sbc
        else "REVIEW"
    )

    st.warning(
        "Final footing design requires verified geotechnical parameters, "
        "settlement, one-way shear and punching shear checks."
    )


# ============================================================
# SAFETY & QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.title("🛡️ Structural Safety & QC")

    project = st.session_state.project
    model = st.session_state.structural_model
    analysis = st.session_state.analysis_results
    beam = st.session_state.beam_design
    slab = st.session_state.slab_design
    column = st.session_state.column_design
    foundation = st.session_state.foundation_design

    checks = []

    checks.append([
        "Project information",
        "PASS" if project else "MISSING",
        "Project data availability"
    ])

    checks.append([
        "Structural model",
        "PASS" if model else "MISSING",
        "Nodes/members/model"
    ])

    checks.append([
        "Gravity analysis",
        "PASS" if analysis else "MISSING",
        "Preliminary analysis result"
    ])

    checks.append([
        "Beam design",
        "PASS" if beam else "REVIEW",
        "RCC beam design available"
    ])

    checks.append([
        "Slab design",
        "PASS" if slab else "REVIEW",
        "RCC slab design available"
    ])

    checks.append([
        "Column design",
        "PASS" if column else "REVIEW",
        "RCC column design available"
    ])

    checks.append([
        "Foundation",
        "PASS" if foundation else "REVIEW",
        "Foundation design available"
    ])

    checks.append([
        "Seismic analysis",
        "REVIEW",
        "Validated modal/seismic solver required"
    ])

    checks.append([
        "Wind analysis",
        "REVIEW",
        "Project-specific wind analysis required"
    ])

    checks.append([
        "P-Delta",
        "REVIEW",
        "Validated second-order analysis required"
    ])

    checks.append([
        "Biaxial column interaction",
        "REVIEW",
        "Validated interaction diagram required"
    ])

    checks.append([
        "Geotechnical settlement",
        "REVIEW",
        "Soil investigation required"
    ])

    qc_df = pd.DataFrame(
        checks,
        columns=["Check", "Status", "Remarks"]
    )

    st.dataframe(
        qc_df,
        use_container_width=True,
        hide_index=True
    )

    if any(x[1] == "MISSING" for x in checks):
        overall = "RED"
    elif any(x[1] == "REVIEW" for x in checks):
        overall = "AMBER"
    else:
        overall = "GREEN"

    st.subheader("Overall Engineering QC Status")

    if overall == "GREEN":
        st.success("GREEN — Preliminary QC passed.")
    elif overall == "AMBER":
        st.warning("AMBER — Engineer review required.")
    else:
        st.error("RED — Missing critical project/design information.")

    st.session_state.safety_qc = {
        "Overall Status": overall,
        "Checks": checks,
        "Generated": datetime.now().isoformat()
    }


# ============================================================
# BBS
# ============================================================

elif module == "📋 BBS":

    st.title("📋 Bar Bending Schedule")

    rows = []

    if st.session_state.beam_design:
        beam = st.session_state.beam_design

        rows.append([
            "B1-M1",
            "Beam",
            "Typical",
            beam.get("Main reinforcement", "-"),
            beam.get("Ast provided (mm²)", 0),
            1,
            "Calculated member length",
            0
        ])

    if st.session_state.column_design:
        col = st.session_state.column_design

        rows.append([
            "C1-M1",
            "Column",
            "Typical",
            col.get("Longitudinal reinforcement", "-"),
            col.get("Ast provided (mm²)", 0),
            1,
            "Storey height",
            0
        ])

    if st.session_state.foundation_design:
        fd = st.session_state.foundation_design

        rows.append([
            "F1-M1",
            "Footing",
            "Foundation",
            "Bottom reinforcement - preliminary",
            fd.get("Ast X preliminary (mm²/m)", 0),
            1,
            "Footing dimension",
            0
        ])

    bbs_df = pd.DataFrame(
        rows,
        columns=[
            "Bar Mark",
            "Element",
            "Level",
            "Description",
            "Steel Area",
            "Qty",
            "Cut Length Basis",
            "Total Length"
        ]
    )

    st.session_state.bbs_data = {
        "rows": rows
    }

    st.dataframe(
        bbs_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download BBS CSV",
        df_download(bbs_df, "BBS"),
        "BBS_BUILD15.csv",
        "text/csv"
    )


# ============================================================
# BOQ
# ============================================================

elif module == "📦 BOQ & Quantity":

    st.title("📦 BOQ & Quantity Estimation")

    c1, c2 = st.columns(2)

    with c1:
        rcc = st.number_input(
            "RCC Quantity (m³)",
            0.0,
            10000.0,
            100.0
        )

        steel = st.number_input(
            "Steel Quantity (kg)",
            0.0,
            1000000.0,
            10000.0
        )

        excavation = st.number_input(
            "Excavation (m³)",
            0.0,
            100000.0,
            150.0
        )

        pcc = st.number_input(
            "PCC (m³)",
            0.0,
            10000.0,
            20.0
        )

    with c2:
        rcc_rate = st.number_input(
            "RCC Rate (₹/m³)",
            0.0,
            100000.0,
            8000.0
        )

        steel_rate = st.number_input(
            "Steel Rate (₹/kg)",
            0.0,
            500.0,
            75.0
        )

        excavation_rate = st.number_input(
            "Excavation Rate (₹/m³)",
            0.0,
            5000.0,
            300.0
        )

        pcc_rate = st.number_input(
            "PCC Rate (₹/m³)",
            0.0,
            30000.0,
            6000.0
        )

    items = [
        ["RCC", rcc, "m³", rcc_rate, rcc * rcc_rate],
        ["Reinforcement Steel", steel, "kg", steel_rate, steel * steel_rate],
        ["Excavation", excavation, "m³", excavation_rate, excavation * excavation_rate],
        ["PCC", pcc, "m³", pcc_rate, pcc * pcc_rate]
    ]

    boq_df = pd.DataFrame(
        items,
        columns=[
            "Item",
            "Quantity",
            "Unit",
            "Rate",
            "Amount"
        ]
    )

    subtotal = boq_df["Amount"].sum()

    contingency = 0.03 * subtotal

    grand_total = subtotal + contingency

    st.dataframe(
        boq_df,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Grand Total",
        f"₹ {grand_total:,.0f}"
    )

    st.session_state.boq_data = {
        "items": items,
        "subtotal": subtotal,
        "contingency": contingency,
        "grand_total": grand_total
    }

    st.download_button(
        "⬇️ Download BOQ CSV",
        df_download(boq_df, "BOQ"),
        "BOQ_BUILD15.csv",
        "text/csv"
    )


# ============================================================
# REPORT PDF FUNCTIONS
# ============================================================

def footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 7)

    canvas.drawString(
        15 * mm,
        10 * mm,
        "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
    )

    canvas.drawRightString(
        195 * mm,
        10 * mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


def build_report_pdf(data):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=18,
            leading=22,
            spaceAfter=10
        )
    )

    styles.add(
        ParagraphStyle(
            name="SubTitle",
            parent=styles["Normal"],
            alignment=TA_CENTER,
            fontSize=10,
            leading=14
        )
    )

    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            spaceBefore=10,
            spaceAfter=7
        )
    )

    story = []

    # COVER
    story.append(
        Spacer(1, 25 * mm)
    )

    story.append(
        Paragraph(
            "RAZA CONSULTANCY ASSOCIATES",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "SHIVPUR VARANASI",
            styles["SubTitle"]
        )
    )

    story.append(
        Spacer(1, 15 * mm)
    )

    story.append(
        Paragraph(
            "STRUCTURAL ENGINEERING DESIGN REPORT",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "Automated Preliminary RCC Structural Design Report",
            styles["SubTitle"]
        )
    )

    story.append(
        Spacer(1, 15 * mm)
    )

    project = data["project"]

    cover_table = Table(
        [
            ["Project", project.get("Project Name", "-")],
            ["Client", project.get("Client", "-")],
            ["Location", project.get("Location", "-")],
            ["Building Use", project.get("Building Use", "-")],
            ["Storeys", project.get("Number of Storeys", "-")],
            ["Concrete", project.get("Concrete Grade", "-")],
            ["Reinforcement", project.get("Reinforcement Grade", "-")],
            ["Seismic Zone", project.get("Seismic Zone", "-")],
            ["Foundation", project.get("Foundation Type", "-")],
            ["Report Date", datetime.now().strftime("%d-%m-%Y")]
        ],
        colWidths=[55 * mm, 115 * mm]
    )

    cover_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(cover_table)

    story.append(PageBreak())

    # DESIGN BASIS
    story.append(
        Paragraph("1. DESIGN BASIS", styles["Section"])
    )

    design_basis = [
        ["Item", "Value"],
        ["Structural system", project.get("Structural System", "-")],
        ["Concrete", project.get("Concrete Grade", "-")],
        ["Reinforcement", project.get("Reinforcement Grade", "-")],
        ["Exposure", project.get("Exposure Condition", "-")],
        ["Soil", project.get("Soil Type", "-")],
        ["SBC", f"{project.get('Assumed SBC', '-')} kN/m²"],
        ["Water table", f"{project.get('Water Table Depth', '-')} m"],
        ["Seismic zone", project.get("Seismic Zone", "-")]
    ]

    t = Table(
        design_basis,
        colWidths=[70 * mm, 100 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 5)
        ])
    )

    story.append(t)

    # CODES
    story.append(
        Paragraph("2. CODES & STANDARDS", styles["Section"])
    )

    codes = [
        "IS 456 — Plain and Reinforced Concrete",
        "IS 875 Part 1 — Dead Loads",
        "IS 875 Part 2 — Imposed Loads",
        "IS 875 Part 3 — Wind Loads",
        "IS 1893 — Earthquake Resistant Design",
        "IS 13920 — Ductile Detailing",
        "IS 1786 — High Strength Deformed Steel Bars",
        "IS 1904 — Structural Safety of Foundations",
        "IS 6403 — Bearing Capacity of Shallow Foundations",
        "IS 2911 — Pile Foundations where applicable"
    ]

    for code in codes:
        story.append(
            Paragraph("• " + code, styles["Normal"])
        )

    # LOADS
    story.append(
        Paragraph("3. LOAD SUMMARY", styles["Section"])
    )

    load_data = data["load_data"]

    load_rows = [["Parameter", "Value"]]

    for k, v in load_data.items():
        load_rows.append([str(k), str(v)])

    t = Table(
        load_rows,
        colWidths=[90 * mm, 80 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    story.append(t)

    # MODEL
    story.append(
        Paragraph("4. STRUCTURAL MODEL", styles["Section"])
    )

    model = data["model"]

    model_rows = [
        ["Parameter", "Value"],
        ["X grid", model.get("grid_x", "-")],
        ["Y grid", model.get("grid_y", "-")],
        ["X spacing", model.get("spacing_x", "-")],
        ["Y spacing", model.get("spacing_y", "-")],
        ["Storeys", model.get("floors", "-")],
        ["Floor height", model.get("floor_height", "-")],
        ["Nodes", len(model.get("nodes", []))],
        ["Columns", len(model.get("columns", []))],
        ["Beams", len(model.get("beams", []))],
        ["Slabs", len(model.get("slabs", []))]
    ]

    t = Table(
        model_rows,
        colWidths=[80 * mm, 90 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    story.append(t)

    # ANALYSIS
    story.append(
        Paragraph("5. STRUCTURAL ANALYSIS SUMMARY", styles["Section"])
    )

    analysis = data["analysis"]

    rows = [["Parameter", "Result"]]

    for k, v in analysis.items():
        rows.append([str(k), str(v)])

    t = Table(
        rows,
        colWidths=[90 * mm, 80 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    story.append(t)

    # RCC
    story.append(
        Paragraph("6. RCC DESIGN SUMMARY", styles["Section"])
    )

    for title, design in [
        ("Beam Design", data["beam"]),
        ("Slab Design", data["slab"]),
        ("Column Design", data["column"]),
        ("Foundation Design", data["foundation"])
    ]:

        story.append(
            Paragraph(title, styles["Heading3"])
        )

        rows = [["Parameter", "Value"]]

        for k, v in design.items():
            rows.append([str(k), str(v)])

        t = Table(
            rows,
            colWidths=[90 * mm, 80 * mm]
        )

        t.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 4)
            ])
        )

        story.append(t)
        story.append(Spacer(1, 5 * mm))

    # QC
    story.append(
        Paragraph("7. STRUCTURAL SAFETY & QC", styles["Section"])
    )

    qc = data["qc"]

    qc_rows = [["Check", "Status", "Remarks"]]

    for row in qc.get("Checks", []):
        qc_rows.append(
            [
                str(row[0]),
                str(row[1]),
                str(row[2])
            ]
        )

    t = Table(
        qc_rows,
        colWidths=[55 * mm, 25 * mm, 90 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    story.append(t)

    story.append(
        Paragraph(
            f"<b>Overall Preliminary QC Status:</b> "
            f"{qc.get('Overall Status', 'REVIEW')}",
            styles["Normal"]
        )
    )

    # BBS
    story.append(
        Paragraph("8. BBS SUMMARY", styles["Section"])
    )

    bbs_rows = data["bbs"].get("rows", [])

    if bbs_rows:

        rows = [[
            "Bar Mark",
            "Element",
            "Level",
            "Description",
            "Steel Area",
            "Qty"
        ]]

        for row in bbs_rows:
            rows.append([
                row[0],
                row[1],
                row[2],
                row[3],
                str(row[4]),
                str(row[5])
            ])

        t = Table(
            rows,
            colWidths=[
                25 * mm,
                25 * mm,
                20 * mm,
                65 * mm,
                20 * mm,
                15 * mm
            ]
        )

        t.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("PADDING", (0, 0), (-1, -1), 3)
            ])
        )

        story.append(t)

    else:
        story.append(
            Paragraph(
                "BBS data not available.",
                styles["Normal"]
            )
        )

    # BOQ
    story.append(
        Paragraph("9. BOQ SUMMARY", styles["Section"])
    )

    boq = data["boq"]

    boq_rows = [
        ["Description", "Amount"],
        ["Subtotal", f"₹ {fmt(boq.get('subtotal', 0), 0)}"],
        ["Contingency", f"₹ {fmt(boq.get('contingency', 0), 0)}"],
        ["Grand Total", f"₹ {fmt(boq.get('grand_total', 0), 0)}"]
    ]

    t = Table(
        boq_rows,
        colWidths=[100 * mm, 70 * mm]
    )

    t.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 5)
        ])
    )

    story.append(t)

    # LIMITATIONS
    story.append(
        Paragraph("10. ENGINEERING LIMITATIONS & DISCLAIMER", styles["Section"])
    )

    disclaimer = [
        "This report is generated by an automated preliminary structural engineering framework.",
        "The software does not replace professional engineering judgement.",
        "Final structural design shall be verified by a qualified structural engineer.",
        "Detailed FEM, modal, seismic, wind, P-Delta and soil-structure interaction analysis shall be performed where required.",
        "Final reinforcement detailing shall comply with the applicable IS Code edition and amendments.",
        "Geotechnical design shall be based on an appropriate soil investigation report.",
        "Construction drawings shall be issued only after engineering review and approval."
    ]

    for item in disclaimer:
        story.append(
            Paragraph("• " + item, styles["Normal"])
        )
        story.append(Spacer(1, 2))

    story.append(Spacer(1, 12 * mm))

    story.append(
        Paragraph(
            "<b>Prepared by:</b> RAZA CONSULTANCY ASSOCIATES",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            "<b>Location:</b> SHIVPUR VARANASI",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    buffer.seek(0)

    return buffer.getvalue()


# ============================================================
# FINAL STRUCTURAL REPORT
# ============================================================

elif module == "📑 Final Structural Report":

    st.title("📑 Final Structural Engineering Report")

    st.caption(
        "BUILD 15 — Professional Report + Engineering Calculation Summary + PDF"
    )

    project = st.session_state.project
    load_data = st.session_state.load_data
    model = st.session_state.structural_model
    analysis = st.session_state.analysis_results
    beam = st.session_state.beam_design
    slab = st.session_state.slab_design
    column = st.session_state.column_design
    foundation = st.session_state.foundation_design
    qc = st.session_state.safety_qc
    bbs = st.session_state.bbs_data
    boq = st.session_state.boq_data

    st.subheader("📌 Report Contents")

    report_sections = [
        "1. Project Information",
        "2. Design Basis",
        "3. Applicable IS Codes",
        "4. Material Properties",
        "5. Load Summary",
        "6. Structural Model Summary",
        "7. Preliminary Analysis Results",
        "8. RCC Beam Design",
        "9. RCC Slab Design",
        "10. RCC Column Design",
        "11. Foundation Design",
        "12. Structural Safety & QC",
        "13. Bar Bending Schedule",
        "14. BOQ & Quantity Summary",
        "15. Engineering Limitations & Disclaimer"
    ]

    for item in report_sections:
        st.write("✅ " + item)

    st.markdown("---")

    if not project:
        st.warning(
            "Project information is not available. Please complete Project module first."
        )

    if not model:
        st.warning(
            "Structural Model is not available."
        )

    if not analysis:
        st.warning(
            "Analysis result is not available."
        )

    if st.button(
        "📄 GENERATE FINAL STRUCTURAL REPORT",
        type="primary"
    ):

        report_data = {
            "project": project,
            "load_data": load_data,
            "model": model,
            "analysis": analysis,
            "beam": beam,
            "slab": slab,
            "column": column,
            "foundation": foundation,
            "qc": qc,
            "bbs": bbs,
            "boq": boq,
            "generated": datetime.now().isoformat()
        }

        st.session_state.report_data = report_data

        pdf_bytes = build_report_pdf(
            report_data
        )

        st.success(
            "Professional Structural Engineering Report generated successfully."
        )

        st.download_button(
            "⬇️ DOWNLOAD FINAL STRUCTURAL REPORT PDF",
            pdf_bytes,
            "RAZA_STRUCTURAL_FINAL_REPORT_BUILD15.pdf",
            "application/pdf",
            type="primary"
        )

        st.download_button(
            "⬇️ DOWNLOAD COMPLETE REPORT DATA JSON",
            json_download(report_data),
            "RAZA_STRUCTURAL_REPORT_DATA_BUILD15.json",
            "application/json"
        )

    if st.session_state.report_data:

        st.subheader("📊 Report Data Preview")

        preview = {
            "Project": project.get("Project Name", "-"),
            "Client": project.get("Client", "-"),
            "Location": project.get("Location", "-"),
            "Storeys": project.get("Number of Storeys", "-"),
            "Concrete": project.get("Concrete Grade", "-"),
            "Steel": project.get("Reinforcement Grade", "-"),
            "SBC": project.get("Assumed SBC", "-"),
            "Seismic Zone": project.get("Seismic Zone", "-"),
            "QC Status": qc.get("Overall Status", "REVIEW"),
            "BOQ Grand Total": boq.get("grand_total", 0)
        }

        st.dataframe(
            table_from_dict(preview),
            use_container_width=True,
            hide_index=True
        )

        st.success(
            "BUILD 15 REPORT MODULE READY."
        )

        st.info(
            "Next major stage: construction drawing/DXF-DWG automation, "
            "advanced detailing and final drawing issue workflow."
        )
