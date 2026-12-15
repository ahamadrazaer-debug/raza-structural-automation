import streamlit as st
import pandas as pd
import numpy as np
import json
import math
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 11 - STRUCTURAL SAFETY & QC ENGINE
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
    "safety_qc": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def num(value, default=0.0):
    try:
        return float(value)
    except:
        return default


def status_badge(status):
    if status == "PASS":
        return "🟢 PASS"
    if status == "REVIEW":
        return "🟠 REVIEW"
    if status == "MISSING":
        return "🔴 MISSING"
    if status == "WARNING":
        return "🟠 WARNING"
    if status == "FAIL":
        return "🔴 FAIL"
    return "⚪ INFO"


def save_json(filename, data):
    st.download_button(
        "⬇️ Download JSON",
        data=json.dumps(data, indent=2, default=str),
        file_name=filename,
        mime="application/json"
    )


def section_title(title):
    st.markdown("---")
    st.subheader(title)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏗️ RAZA STRUCTURAL")
st.sidebar.caption("RAZA CONSULTANCY ASSOCIATES")
st.sidebar.caption("SHIVPUR VARANASI")

menu = st.sidebar.radio(
    "MODULE",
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
        "🛡️ Safety & QC"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("BUILD 11")


# ============================================================
# DASHBOARD
# ============================================================

if menu == "Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

    st.markdown(
        "### Architecture → Structural Design → Analysis → RCC → Foundation → QC"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Build", "11")

    with c2:
        st.metric("RCC", "IS 456")

    with c3:
        st.metric("QC", "BUILD 11")

    with c4:
        st.metric("Platform", "Android")

    section_title("Project Status")

    project = st.session_state.project

    if project:
        st.success("Project data available")
        st.write(
            f"**Project:** {project.get('Project Name', 'Not defined')}"
        )
    else:
        st.warning("No project created yet.")

    section_title("Engineering Workflow")

    st.markdown("""
    **01** Project Input  
    ↓  
    **02** Material Database  
    ↓  
    **03** Load Engine  
    ↓  
    **04** Structural Model  
    ↓  
    **05** Analysis Engine  
    ↓  
    **06** Beam Design  
    ↓  
    **07** Slab Design  
    ↓  
    **08** Column Design  
    ↓  
    **09** Foundation Design  
    ↓  
    **10** 🛡️ Safety & QC  
    ↓  
    **11** Drawings / BBS / BOQ / Report
    """)


# ============================================================
# NEW PROJECT
# ============================================================

elif menu == "New Project":

    st.title("📁 New Project")

    with st.form("project_form"):

        project_name = st.text_input(
            "Project Name",
            "RAZA TEST RCC BUILDING"
        )

        client = st.text_input(
            "Client",
            "Raza Consultancy"
        )

        location = st.text_input(
            "Location",
            "Varanasi"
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
            ]
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            storeys = st.number_input(
                "Number of Storeys",
                min_value=1,
                max_value=100,
                value=2
            )

        with c2:
            floor_height = st.number_input(
                "Typical Floor Height (m)",
                min_value=2.0,
                max_value=10.0,
                value=3.0
            )

        with c3:
            building_height = st.number_input(
                "Approx. Building Height (m)",
                min_value=2.0,
                max_value=300.0,
                value=float(storeys * floor_height)
            )

        c1, c2 = st.columns(2)

        with c1:
            concrete = st.selectbox(
                "Concrete Grade",
                ["M20", "M25", "M30", "M35", "M40", "M45", "M50"]
            )

        with c2:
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
            ["Mild", "Moderate", "Severe", "Very Severe", "Extreme"]
        )

        soil = st.selectbox(
            "Soil Type",
            ["Sand", "Clay", "Silt", "Rock", "Mixed"]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=25.0,
            max_value=1000.0,
            value=150.0
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=5.0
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
                "RCC Shear Wall System",
                "Dual System",
                "Load Bearing",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "💾 Save Project"
        )

    if submitted:

        st.session_state.project = {
            "Project Name": project_name,
            "Client": client,
            "Location": location,
            "Building Use": building_use,
            "Number of Storeys": int(storeys),
            "Typical Floor Height (m)": floor_height,
            "Approx. Building Height (m)": building_height,
            "Concrete Grade": concrete,
            "Reinforcement Grade": steel,
            "Exposure Condition": exposure,
            "Soil Type": soil,
            "Assumed SBC (kN/m²)": sbc,
            "Water Table Depth (m)": water_table,
            "Foundation Type": foundation,
            "Seismic Zone": seismic_zone,
            "Structural System": structural_system
        }

        st.success("✅ Project saved successfully.")


# ============================================================
# PROJECT SUMMARY
# ============================================================

elif menu == "Project Summary":

    st.title("📋 Project Summary")

    project = st.session_state.project

    if not project:
        st.warning("Please create a project first.")
    else:

        df = pd.DataFrame(
            list(project.items()),
            columns=["Parameter", "Value"]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        save_json(
            "project_summary_BUILD11.json",
            project
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif menu == "Material Database":

    st.title("🧱 Material Database")

    concrete_data = pd.DataFrame({
        "Grade": ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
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

    st.subheader("Concrete")

    st.dataframe(
        concrete_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Reinforcement Steel")

    st.dataframe(
        steel_data,
        use_container_width=True,
        hide_index=True
    )

    section_title("Bar Area Calculator")

    dia = st.number_input(
        "Bar Diameter (mm)",
        min_value=6.0,
        max_value=50.0,
        value=16.0
    )

    quantity = st.number_input(
        "Number of Bars",
        min_value=1,
        max_value=100,
        value=4
    )

    area_one = math.pi * dia ** 2 / 4
    total_area = area_one * quantity

    c1, c2 = st.columns(2)

    c1.metric("Area / bar", f"{area_one:.2f} mm²")
    c2.metric("Total Ast", f"{total_area:.2f} mm²")

    st.info(
        "Reference framework: IS 456 and IS 1786. "
        "Final design shall use applicable code edition/amendments."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif menu == "Load Engine":

    st.title("⚙️ Load Engine")

    c1, c2, c3 = st.columns(3)

    with c1:
        slab_thickness = st.number_input(
            "Slab Thickness (mm)",
            80,
            500,
            125
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0,
            10.0,
            1.0
        )

    with c2:
        live_load = st.number_input(
            "Live Load (kN/m²)",
            0.0,
            20.0,
            2.0
        )

        plaster = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            0.0,
            5.0,
            0.5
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
            1.0,
            10.0,
            3.0
        )

    gamma_rc = 25.0
    gamma_masonry = 20.0

    slab_sw = gamma_rc * slab_thickness / 1000

    wall_load = (
        gamma_masonry
        * wall_thickness / 1000
        * wall_height
    )

    dead_load = slab_sw + floor_finish + plaster

    factored = 1.5 * (dead_load + live_load)

    st.subheader("Gravity Load Summary")

    df = pd.DataFrame({
        "Load": [
            "Slab Self Weight",
            "Floor Finish",
            "Ceiling/Plaster",
            "Live Load",
            "Wall Load"
        ],
        "Value": [
            slab_sw,
            floor_finish,
            plaster,
            live_load,
            wall_load
        ],
        "Unit": [
            "kN/m²",
            "kN/m²",
            "kN/m²",
            "kN/m²",
            "kN/m"
        ]
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Factored Floor Load",
        f"{factored:.2f} kN/m²"
    )

    combinations = {
        "1.5(DL+LL)": 1.5 * (dead_load + live_load),
        "1.2(DL+LL)": 1.2 * (dead_load + live_load),
        "1.5DL": 1.5 * dead_load,
        "0.9DL": 0.9 * dead_load
    }

    st.subheader("Load Combinations")

    st.dataframe(
        pd.DataFrame(
            list(combinations.items()),
            columns=["Combination", "Value"]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Load Path")

    st.success(
        "Slab → Beam → Column → Foundation → Soil"
    )

    st.session_state.load_data = {
        "slab_self_weight": slab_sw,
        "floor_finish": floor_finish,
        "plaster": plaster,
        "live_load": live_load,
        "wall_load": wall_load,
        "dead_load": dead_load,
        "factored_floor_load": factored,
        "combinations": combinations,
        "reference": "IS 875 Part 1 / Part 2"
    }

    save_json(
        "load_data_BUILD04.json",
        st.session_state.load_data
    )


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif menu == "Structural Model":

    st.title("🏗️ Structural Model Engine")

    c1, c2 = st.columns(2)

    with c1:
        nx = st.number_input(
            "X Grid Count",
            1,
            30,
            3
        )

        sx = st.number_input(
            "X Grid Spacing (m)",
            1.0,
            30.0,
            4.0
        )

        ny = st.number_input(
            "Y Grid Count",
            1,
            30,
            3
        )

        sy = st.number_input(
            "Y Grid Spacing (m)",
            1.0,
            30.0,
            4.0
        )

    with c2:
        storeys = st.number_input(
            "Storeys",
            1,
            100,
            int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                )
            )
        )

        floor_h = st.number_input(
            "Floor Height (m)",
            2.0,
            10.0,
            float(
                st.session_state.project.get(
                    "Typical Floor Height (m)",
                    3.0
                )
            )
        )

        column_size = st.number_input(
            "Preliminary Column Size (mm)",
            150,
            1000,
            300
        )

        beam_width = st.number_input(
            "Preliminary Beam Width (mm)",
            150,
            600,
            230
        )

        beam_depth = st.number_input(
            "Preliminary Beam Depth (mm)",
            200,
            1000,
            450
        )

    nodes = []
    columns = []
    beams = []
    slabs = []

    node_id = 1

    for k in range(storeys + 1):

        z = k * floor_h

        for j in range(ny):

            y = j * sy

            for i in range(nx):

                x = i * sx

                nodes.append({
                    "id": node_id,
                    "x": x,
                    "y": y,
                    "z": z
                })

                node_id += 1

    def node_at(level, j, i):
        return (
            level * nx * ny
            + j * nx
            + i
            + 1
        )

    member_id = 1

    for k in range(storeys):

        for j in range(ny):

            for i in range(nx):

                n1 = node_at(k, j, i)
                n2 = node_at(k + 1, j, i)

                columns.append({
                    "id": member_id,
                    "type": "COLUMN",
                    "i": n1,
                    "j": n2
                })

                member_id += 1

    for k in range(1, storeys + 1):

        for j in range(ny):

            for i in range(nx - 1):

                n1 = node_at(k, j, i)
                n2 = node_at(k, j, i + 1)

                beams.append({
                    "id": member_id,
                    "type": "BEAM-X",
                    "i": n1,
                    "j": n2
                })

                member_id += 1

    for k in range(1, storeys + 1):

        for i in range(nx):

            for j in range(ny - 1):

                n1 = node_at(k, j, i)
                n2 = node_at(k, j + 1, i)

                beams.append({
                    "id": member_id,
                    "type": "BEAM-Y",
                    "i": n1,
                    "j": n2
                })

                member_id += 1

    for k in range(1, storeys + 1):

        for j in range(ny - 1):

            for i in range(nx - 1):

                slabs.append({
                    "level": k,
                    "i": i,
                    "j": j,
                    "lx": sx,
                    "ly": sy
                })

    supports = [
        n["id"]
        for n in nodes
        if n["z"] == 0
    ]

    qc = []

    node_ids = set(n["id"] for n in nodes)

    for m in columns + beams:

        if m["i"] not in node_ids or m["j"] not in node_ids:
            qc.append("Member connected to missing node")

        if m["i"] == m["j"]:
            qc.append("Zero-length member")

    if sx > 8 or sy > 8:
        qc.append("Large grid spacing - review required")

    if storeys > 15:
        qc.append("High-rise screening required")

    st.subheader("Model Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Nodes", len(nodes))
    c2.metric("Columns", len(columns))
    c3.metric("Beams", len(beams))
    c4.metric("Slab Panels", len(slabs))

    if qc:
        for q in qc:
            st.warning(q)
    else:
        st.success("Basic model QC passed.")

    st.subheader("Foundation Supports")

    st.write(
        f"{len(supports)} fixed foundation support nodes generated."
    )

    st.session_state.structural_model = {
        "nodes": nodes,
        "columns": columns,
        "beams": beams,
        "slabs": slabs,
        "supports": supports,
        "nx": nx,
        "ny": ny,
        "sx": sx,
        "sy": sy,
        "storeys": storeys,
        "floor_height": floor_h,
        "column_size": column_size,
        "beam_width": beam_width,
        "beam_depth": beam_depth,
        "qc": qc
    }

    save_json(
        "structural_model_BUILD05.json",
        st.session_state.structural_model
    )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif menu == "Analysis Engine":

    st.title("📐 Structural Analysis Engine")

    model = st.session_state.structural_model
    load = st.session_state.load_data

    if not model:
        st.warning(
            "Structural model not available. Create Structural Model first."
        )
    else:

        DL = num(load.get("dead_load", 3.625))
        LL = num(load.get("live_load", 2.0))

        combo = 1.5 * (DL + LL)

        sx = num(model.get("sx", 4))
        sy = num(model.get("sy", 4))

        tributary_area = sx * sy

        beam_line_load = combo * sy

        beam_reaction = beam_line_load * sx / 2

        beam_M = beam_line_load * sx ** 2 / 8

        beam_V = beam_line_load * sx / 2

        storeys = int(model.get("storeys", 2))

        column_load = beam_reaction * 4 * storeys

        sbc = num(
            st.session_state.project.get(
                "Assumed SBC (kN/m²)",
                150
            )
        )

        footing_area = column_load / sbc

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Beam Line Load",
            f"{beam_line_load:.2f} kN/m"
        )

        c2.metric(
            "Approx. Mmax",
            f"{beam_M:.2f} kN-m"
        )

        c3.metric(
            "Approx. Vmax",
            f"{beam_V:.2f} kN"
        )

        st.subheader("Preliminary Column / Foundation")

        c1, c2 = st.columns(2)

        c1.metric(
            "Approx. Column Axial Load",
            f"{column_load:.2f} kN"
        )

        c2.metric(
            "Preliminary Footing Area",
            f"{footing_area:.2f} m²"
        )

        st.warning(
            "This is a preliminary gravity-analysis framework. "
            "It is NOT a full 3D FEM, modal, seismic, wind or P-Delta solver."
        )

        st.subheader("Analysis QC")

        st.info(
            "For final structural design, full structural analysis and "
            "engineer verification are required."
        )

        st.session_state.analysis_results = {
            "DL": DL,
            "LL": LL,
            "combination": combo,
            "beam_line_load": beam_line_load,
            "beam_reaction": beam_reaction,
            "beam_Mmax": beam_M,
            "beam_Vmax": beam_V,
            "column_axial": column_load,
            "footing_area": footing_area,
            "reference": "Preliminary analysis framework"
        }

        save_json(
            "analysis_results_BUILD06.json",
            st.session_state.analysis_results
        )


# ============================================================
# RCC BEAM DESIGN
# ============================================================

elif menu == "RCC Beam Design":

    st.title("🧱 RCC Beam Design")

    analysis = st.session_state.analysis_results

    Mu = st.number_input(
        "Factored Mu (kN-m)",
        0.0,
        10000.0,
        num(analysis.get("beam_Mmax", 50.0))
    )

    Vu = st.number_input(
        "Factored Vu (kN)",
        0.0,
        5000.0,
        num(analysis.get("beam_Vmax", 50.0))
    )

    b = st.number_input(
        "Beam Width b (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Beam Overall Depth D (mm)",
        250,
        1500,
        450
    )

    cover = st.number_input(
        "Clear Cover (mm)",
        20,
        100,
        40
    )

    stirrup = st.number_input(
        "Stirrup Dia (mm)",
        6,
        20,
        8
    )

    bar = st.number_input(
        "Main Bar Dia (mm)",
        8,
        40,
        16
    )

    fck = st.number_input(
        "fck (MPa)",
        15,
        80,
        25
    )

    fy = st.number_input(
        "fy (MPa)",
        250,
        700,
        500
    )

    d = D - cover - stirrup - bar / 2

    Mu_Nmm = Mu * 1e6

    Ast_req = Mu_Nmm / (0.87 * fy * 0.9 * d)

    Ast_min = 0.85 * b * d / fy

    Ast = max(Ast_req, Ast_min)

    area_bar = math.pi * bar ** 2 / 4

    nbar = max(2, math.ceil(Ast / area_bar))

    Ast_prov = nbar * area_bar

    Vu_N = Vu * 1000

    tau_v = Vu_N / (b * d)

    spacing = min(
        0.75 * d,
        300
    )

    st.subheader("Design Results")

    c1, c2, c3 = st.columns(3)

    c1.metric("Effective Depth", f"{d:.1f} mm")
    c2.metric("Required Ast", f"{Ast:.0f} mm²")
    c3.metric("Provided Ast", f"{Ast_prov:.0f} mm²")

    st.write(
        f"**Main Reinforcement:** {nbar} Nos. Ø{int(bar)} mm"
    )

    st.write(
        f"**Shear Stress:** {tau_v:.3f} N/mm²"
    )

    st.write(
        f"**Preliminary Stirrup Spacing:** ≤ {spacing:.0f} mm"
    )

    st.warning(
        "Preliminary beam design framework. "
        "Final IS 456 flexure/shear/torsion/development-length/detailing "
        "verification is required."
    )

    st.session_state.beam_design = {
        "Mu": Mu,
        "Vu": Vu,
        "b": b,
        "D": D,
        "cover": cover,
        "fck": fck,
        "fy": fy,
        "d": d,
        "Ast_required": Ast,
        "Ast_provided": Ast_prov,
        "main_bars": nbar,
        "bar_dia": bar,
        "tau_v": tau_v,
        "stirrup_spacing": spacing,
        "status": "PRELIMINARY REVIEW"
    }

    save_json(
        "RCC_beam_design_BUILD07.json",
        st.session_state.beam_design
    )


# ============================================================
# RCC SLAB DESIGN
# ============================================================

elif menu == "RCC Slab Design":

    st.title("🧱 RCC Slab Design")

    Lx = st.number_input(
        "Short Span Lx (m)",
        1.0,
        20.0,
        4.0
    )

    Ly = st.number_input(
        "Long Span Ly (m)",
        1.0,
        30.0,
        5.0
    )

    thickness = st.number_input(
        "Slab Thickness (mm)",
        80,
        500,
        125
    )

    cover = st.number_input(
        "Cover (mm)",
        15,
        75,
        20
    )

    bar = st.number_input(
        "Trial Bar Diameter (mm)",
        8,
        20,
        10
    )

    fck = st.number_input(
        "Concrete fck",
        15,
        80,
        25
    )

    fy = st.number_input(
        "Steel fy",
        250,
        700,
        500
    )

    dead = 25 * thickness / 1000
    finish = 1.0
    ceiling = 0.5
    live = 2.0

    wu = 1.5 * (
        dead + finish + ceiling + live
    )

    ratio = Ly / Lx

    slab_type = (
        "One-Way Slab"
        if ratio >= 2
        else "Two-Way Slab"
    )

    Mx = wu * Lx ** 2 / 8

    My = Mx * 0.7 if slab_type == "Two-Way Slab" else 0

    d = thickness - cover - bar / 2

    Ast_x = (
        Mx * 1e6 /
        (0.87 * fy * 0.9 * d)
    )

    Ast_min = (
        0.0012 * 1000 * thickness
    )

    Ast_x = max(Ast_x, Ast_min)

    area_bar = math.pi * bar ** 2 / 4

    spacing_x = max(
        75,
        min(
            300,
            1000 * area_bar / Ast_x
        )
    )

    Ast_y = max(
        Ast_min,
        0.25 * Ast_x
    )

    spacing_y = max(
        75,
        min(
            300,
            1000 * area_bar / Ast_y
        )
    )

    st.subheader("Slab Classification")

    st.info(slab_type)

    c1, c2, c3 = st.columns(3)

    c1.metric("Ly/Lx", f"{ratio:.2f}")
    c2.metric("Factored Load", f"{wu:.2f} kN/m²")
    c3.metric("Short Span Moment", f"{Mx:.2f} kN-m/m")

    st.subheader("Reinforcement")

    st.write(
        f"**X Direction Ast:** {Ast_x:.0f} mm²/m"
    )

    st.write(
        f"**Y Direction Ast:** {Ast_y:.0f} mm²/m"
    )

    st.write(
        f"**X Spacing:** {spacing_x:.0f} mm"
    )

    st.write(
        f"**Y Spacing:** {spacing_y:.0f} mm"
    )

    st.warning(
        "Two-way slab coefficients and final IS 456 detailing "
        "require validation before construction use."
    )

    st.session_state.slab_design = {
        "Lx": Lx,
        "Ly": Ly,
        "thickness": thickness,
        "type": slab_type,
        "wu": wu,
        "Mx": Mx,
        "My": My,
        "Ast_x": Ast_x,
        "Ast_y": Ast_y,
        "spacing_x": spacing_x,
        "spacing_y": spacing_y,
        "status": "PRELIMINARY REVIEW"
    }

    save_json(
        "RCC_slab_design_BUILD08.json",
        st.session_state.slab_design
    )


# ============================================================
# RCC COLUMN DESIGN
# ============================================================

elif menu == "RCC Column Design":

    st.title("🏢 RCC Column Design")

    analysis = st.session_state.analysis_results

    Pu = st.number_input(
        "Factored Pu (kN)",
        0.0,
        50000.0,
        num(analysis.get("column_axial", 500.0))
    )

    Mux = st.number_input(
        "Mux (kN-m)",
        0.0,
        10000.0,
        20.0
    )

    Muy = st.number_input(
        "Muy (kN-m)",
        0.0,
        10000.0,
        20.0
    )

    b = st.number_input(
        "Column b (mm)",
        150,
        1500,
        300
    )

    D = st.number_input(
        "Column D (mm)",
        150,
        1500,
        300
    )

    cover = st.number_input(
        "Clear Cover (mm)",
        25,
        100,
        40
    )

    tie = st.number_input(
        "Tie Diameter (mm)",
        6,
        20,
        8
    )

    bar = st.number_input(
        "Trial Longitudinal Bar (mm)",
        8,
        40,
        16
    )

    fck = st.number_input(
        "fck (MPa)",
        15,
        80,
        25
    )

    fy = st.number_input(
        "fy (MPa)",
        250,
        700,
        500
    )

    unsupported = st.number_input(
        "Unsupported Length (m)",
        1.0,
        20.0,
        3.0
    )

    k = st.number_input(
        "Effective Length Factor",
        0.5,
        2.0,
        1.0
    )

    Ag = b * D

    Ac = 0.8 * Ag

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    Pu_N = Pu * 1000

    Asc_req = (
        Pu_N - 0.4 * fck * Ac
    ) / (0.67 * fy)

    Asc_req = max(
        Ast_min,
        Asc_req,
        0
    )

    area_bar = math.pi * bar ** 2 / 4

    nbar = max(
        4,
        math.ceil(Asc_req / area_bar)
    )

    Ast_prov = nbar * area_bar

    psteel = 100 * Ast_prov / Ag

    tie_spacing = min(
        16 * bar,
        300,
        min(b, D)
    )

    slender_x = k * unsupported * 1000 / b
    slender_y = k * unsupported * 1000 / D

    Mcx = 0.87 * fy * Ast_prov * D / 1e6
    Mcy = 0.87 * fy * Ast_prov * b / 1e6

    interaction = (
        (Mux / max(Mcx, 1e-9)) ** 1.5
        +
        (Muy / max(Mcy, 1e-9)) ** 1.5
    )

    st.subheader("Column Design")

    c1, c2, c3 = st.columns(3)

    c1.metric("Ag", f"{Ag:.0f} mm²")
    c2.metric("Ast Required", f"{Asc_req:.0f} mm²")
    c3.metric("Ast Provided", f"{Ast_prov:.0f} mm²")

    st.write(
        f"**Longitudinal Reinforcement:** "
        f"{nbar} Nos. Ø{int(bar)} mm"
    )

    st.write(
        f"**Steel Percentage:** {psteel:.2f}%"
    )

    st.write(
        f"**Tie Spacing Limit:** ≤ {tie_spacing:.0f} mm"
    )

    st.write(
        f"**Slenderness X:** {slender_x:.2f}"
    )

    st.write(
        f"**Slenderness Y:** {slender_y:.2f}"
    )

    if interaction <= 1:
        st.success(
            "Preliminary biaxial interaction screening: PASS"
        )
    else:
        st.warning(
            "Preliminary biaxial interaction screening: REVIEW"
        )

    st.warning(
        "Interaction check is a screening method only. "
        "Final column design requires validated IS 456 interaction "
        "analysis and applicable IS 13920 detailing."
    )

    st.session_state.column_design = {
        "Pu": Pu,
        "Mux": Mux,
        "Muy": Muy,
        "b": b,
        "D": D,
        "Ag": Ag,
        "Ast_required": Asc_req,
        "Ast_provided": Ast_prov,
        "main_bars": nbar,
        "bar_dia": bar,
        "steel_percentage": psteel,
        "tie_spacing": tie_spacing,
        "slenderness_x": slender_x,
        "slenderness_y": slender_y,
        "interaction": interaction,
        "status": "PRELIMINARY REVIEW"
    }

    save_json(
        "RCC_column_design_BUILD09.json",
        st.session_state.column_design
    )


# ============================================================
# FOUNDATION DESIGN
# ============================================================

elif menu == "Foundation Design":

    st.title("🧱 Foundation Design")

    analysis = st.session_state.analysis_results

    service_P = st.number_input(
        "Service Pu (kN)",
        0.0,
        100000.0,
        num(
            analysis.get(
                "column_axial",
                500
            )
        ) / 1.5
    )

    factored_P = st.number_input(
        "Factored Pu (kN)",
        0.0,
        150000.0,
        num(
            analysis.get(
                "column_axial",
                500
            )
        )
    )

    col_b = st.number_input(
        "Column Width (mm)",
        150,
        1500,
        300
    )

    col_D = st.number_input(
        "Column Depth (mm)",
        150,
        1500,
        300
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        2000.0,
        num(
            st.session_state.project.get(
                "Assumed SBC (kN/m²)",
                150
            )
        )
    )

    allowance = st.number_input(
        "Load Allowance (%)",
        0.0,
        30.0,
        10.0
    )

    Mx = st.number_input(
        "Mx at Foundation (kN-m)",
        0.0,
        10000.0,
        0.0
    )

    My = st.number_input(
        "My at Foundation (kN-m)",
        0.0,
        10000.0,
        0.0
    )

    L = st.number_input(
        "Footing Length (m)",
        0.5,
        10.0,
        2.0
    )

    B = st.number_input(
        "Footing Width (m)",
        0.5,
        10.0,
        2.0
    )

    Df = st.number_input(
        "Footing Depth/Thickness (m)",
        0.15,
        2.0,
        0.45
    )

    cover = st.number_input(
        "Footing Cover (mm)",
        40,
        100,
        50
    )

    bar = st.number_input(
        "Main Bar Diameter (mm)",
        8,
        32,
        12
    )

    design_service = service_P * (
        1 + allowance / 100
    )

    required_area = design_service / sbc

    provided_area = L * B

    qservice = design_service / provided_area

    qfactored = factored_P / provided_area

    ex = My / max(service_P, 1e-9)
    ey = Mx / max(service_P, 1e-9)

    qmax = qservice * (
        1
        + 6 * ex / L
        + 6 * ey / B
    )

    qmin = qservice * (
        1
        - 6 * ex / L
        - 6 * ey / B
    )

    projection_x = (
        L - col_b / 1000
    ) / 2

    projection_y = (
        B - col_D / 1000
    ) / 2

    d = (
        Df * 1000
        - cover
        - bar / 2
    )

    Mu_x = (
        qfactored
        * projection_x ** 2
        / 2
    )

    Mu_y = (
        qfactored
        * projection_y ** 2
        / 2
    )

    fck = 25
    fy = 500

    Ast_x = (
        Mu_x * 1e6
        /
        (0.87 * fy * 0.9 * d)
    )

    Ast_y = (
        Mu_y * 1e6
        /
        (0.87 * fy * 0.9 * d)
    )

    Ast_min = (
        0.0012
        * 1000
        * Df
        * 1000
    )

    Ast_x = max(Ast_x, Ast_min)
    Ast_y = max(Ast_y, Ast_min)

    bar_area = math.pi * bar ** 2 / 4

    sx = max(
        75,
        min(
            300,
            1000 * bar_area / Ast_x
        )
    )

    sy = max(
        75,
        min(
            300,
            1000 * bar_area / Ast_y
        )
    )

    one_way_capacity = 0.5 * d

    punching_perimeter = (
        4 * (
            col_b / 1000 + d / 1000
        )
    )

    punching_area = (
        (
            col_b / 1000
            + d / 1000
        )
        *
        (
            col_D / 1000
            + d / 1000
        )
    )

    punching_load = max(
        factored_P
        - qfactored * punching_area,
        0
    )

    punching_stress = (
        punching_load
        /
        max(
            punching_perimeter * d / 1000,
            1e-9
        )
    )

    area_ok = provided_area >= required_area
    bearing_ok = qmax <= sbc
    qmin_ok = qmin >= 0

    st.subheader("Foundation Results")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Required Area",
        f"{required_area:.2f} m²"
    )

    c2.metric(
        "Provided Area",
        f"{provided_area:.2f} m²"
    )

    c3.metric(
        "qmax",
        f"{qmax:.2f} kN/m²"
    )

    c4.metric(
        "qmin",
        f"{qmin:.2f} kN/m²"
    )

    if area_ok:
        st.success("Footing area check: PASS")
    else:
        st.error("Footing area check: FAIL")

    if bearing_ok:
        st.success("Bearing pressure screening: PASS")
    else:
        st.error("Bearing pressure screening: FAIL")

    if qmin_ok:
        st.success("No tensile soil pressure in screening.")
    else:
        st.warning(
            "qmin < 0: eccentricity requires detailed review."
        )

    st.subheader("Reinforcement")

    st.write(
        f"**X Ast:** {Ast_x:.0f} mm²/m"
    )

    st.write(
        f"**Y Ast:** {Ast_y:.0f} mm²/m"
    )

    st.write(
        f"**X Spacing:** {sx:.0f} mm"
    )

    st.write(
        f"**Y Spacing:** {sy:.0f} mm"
    )

    st.subheader("Punching Shear Screening")

    st.write(
        f"Critical perimeter ≈ {punching_perimeter:.2f} m"
    )

    st.write(
        f"Punching shear demand screening = "
        f"{punching_stress:.3f} N/mm²"
    )

    st.warning(
        "Foundation design is preliminary. "
        "Final geotechnical report, settlement, one-way shear, "
        "punching shear, development length and detailed IS 456/IS 1904 "
        "verification are required."
    )

    st.session_state.foundation_design = {
        "service_P": service_P,
        "factored_P": factored_P,
        "sbc": sbc,
        "required_area": required_area,
        "provided_area": provided_area,
        "qservice": qservice,
        "qfactored": qfactored,
        "qmax": qmax,
        "qmin": qmin,
        "ex": ex,
        "ey": ey,
        "Mu_x": Mu_x,
        "Mu_y": Mu_y,
        "Ast_x": Ast_x,
        "Ast_y": Ast_y,
        "spacing_x": sx,
        "spacing_y": sy,
        "punching_stress": punching_stress,
        "status": "PRELIMINARY REVIEW"
    }

    save_json(
        "foundation_design_BUILD10.json",
        st.session_state.foundation_design
    )


# ============================================================
# BUILD 11 - SAFETY & QC ENGINE
# ============================================================

elif menu == "🛡️ Safety & QC":

    st.title("🛡️ Structural Safety & QC Engine")

    st.markdown(
        "### BUILD 11 — Automated Structural Quality Control"
    )

    st.warning(
        "IMPORTANT: यह module preliminary automated screening है। "
        "यह final structural safety certificate नहीं है। "
        "Final design को qualified structural engineer द्वारा verify/approve करना आवश्यक है."
    )

    project = st.session_state.project
    load = st.session_state.load_data
    model = st.session_state.structural_model
    analysis = st.session_state.analysis_results
    beam = st.session_state.beam_design
    slab = st.session_state.slab_design
    column = st.session_state.column_design
    foundation = st.session_state.foundation_design

    st.subheader("1. Input / Design Availability")

    checks = []

    # --------------------------------------------------------
    # PROJECT CHECK
    # --------------------------------------------------------

    if project:
        checks.append({
            "Category": "Project",
            "Check": "Project information",
            "Status": "PASS",
            "Value": project.get(
                "Project Name",
                "Available"
            ),
            "Limit / Requirement": "Project data required",
            "Recommendation": "OK"
        })
    else:
        checks.append({
            "Category": "Project",
            "Check": "Project information",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Project data required",
            "Recommendation": "Create project"
        })

    # --------------------------------------------------------
    # MATERIAL CHECK
    # --------------------------------------------------------

    concrete = project.get(
        "Concrete Grade"
    ) if project else None

    steel = project.get(
        "Reinforcement Grade"
    ) if project else None

    if concrete and steel:
        checks.append({
            "Category": "Materials",
            "Check": "Concrete & reinforcement grade",
            "Status": "PASS",
            "Value": f"{concrete} / {steel}",
            "Limit / Requirement": "Material data required",
            "Recommendation": "Verify project specification"
        })
    else:
        checks.append({
            "Category": "Materials",
            "Check": "Concrete & reinforcement grade",
            "Status": "MISSING",
            "Value": "Incomplete",
            "Limit / Requirement": "Concrete + steel required",
            "Recommendation": "Complete material data"
        })

    # --------------------------------------------------------
    # LOAD CHECK
    # --------------------------------------------------------

    if load:
        required_load_keys = [
            "dead_load",
            "live_load",
            "factored_floor_load"
        ]

        missing = [
            k for k in required_load_keys
            if k not in load
        ]

        if not missing:
            checks.append({
                "Category": "Loads",
                "Check": "Gravity load data",
                "Status": "PASS",
                "Value": "Available",
                "Limit / Requirement": "DL + LL + combinations",
                "Recommendation": "Verify against applicable occupancy"
            })
        else:
            checks.append({
                "Category": "Loads",
                "Check": "Gravity load data",
                "Status": "MISSING",
                "Value": str(missing),
                "Limit / Requirement": "DL + LL required",
                "Recommendation": "Complete Load Engine"
            })
    else:
        checks.append({
            "Category": "Loads",
            "Check": "Load Engine data",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Load data required",
            "Recommendation": "Run Load Engine"
        })

    # --------------------------------------------------------
    # MODEL CHECK
    # --------------------------------------------------------

    if model:

        nodes = model.get("nodes", [])
        columns = model.get("columns", [])
        beams = model.get("beams", [])
        supports = model.get("supports", [])

        node_ids = set(
            n.get("id")
            for n in nodes
        )

        missing_connections = 0
        zero_length = 0

        for m in columns + beams:

            if (
                m.get("i") not in node_ids
                or m.get("j") not in node_ids
            ):
                missing_connections += 1

            if m.get("i") == m.get("j"):
                zero_length += 1

        if missing_connections == 0:
            checks.append({
                "Category": "Model",
                "Check": "Member-node connectivity",
                "Status": "PASS",
                "Value": f"{len(columns)+len(beams)} members",
                "Limit / Requirement": "No missing nodes",
                "Recommendation": "OK"
            })
        else:
            checks.append({
                "Category": "Model",
                "Check": "Member-node connectivity",
                "Status": "FAIL",
                "Value": missing_connections,
                "Limit / Requirement": "0 missing connections",
                "Recommendation": "Repair structural model"
            })

        if zero_length == 0:
            checks.append({
                "Category": "Model",
                "Check": "Zero-length members",
                "Status": "PASS",
                "Value": "0",
                "Limit / Requirement": "0",
                "Recommendation": "OK"
            })
        else:
            checks.append({
                "Category": "Model",
                "Check": "Zero-length members",
                "Status": "FAIL",
                "Value": zero_length,
                "Limit / Requirement": "0",
                "Recommendation": "Remove invalid members"
            })

        if supports:
            checks.append({
                "Category": "Model",
                "Check": "Foundation supports",
                "Status": "PASS",
                "Value": len(supports),
                "Limit / Requirement": "Supports required",
                "Recommendation": "Verify support locations"
            })
        else:
            checks.append({
                "Category": "Model",
                "Check": "Foundation supports",
                "Status": "MISSING",
                "Value": "0",
                "Limit / Requirement": "Supports required",
                "Recommendation": "Add foundation supports"
            })

    else:

        checks.append({
            "Category": "Model",
            "Check": "Structural model",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Structural model required",
            "Recommendation": "Run Structural Model"
        })

    # --------------------------------------------------------
    # ANALYSIS CHECK
    # --------------------------------------------------------

    if analysis:

        if (
            "beam_Mmax" in analysis
            and "beam_Vmax" in analysis
            and "column_axial" in analysis
        ):

            checks.append({
                "Category": "Analysis",
                "Check": "Gravity analysis results",
                "Status": "PASS",
                "Value": "Available",
                "Limit / Requirement": "Analysis results required",
                "Recommendation": "Proceed to detailed verification"
            })

        else:

            checks.append({
                "Category": "Analysis",
                "Check": "Gravity analysis results",
                "Status": "MISSING",
                "Value": "Incomplete",
                "Limit / Requirement": "Analysis results required",
                "Recommendation": "Run Analysis Engine"
            })

        checks.append({
            "Category": "Analysis",
            "Check": "Full FEM / modal / seismic analysis",
            "Status": "REVIEW",
            "Value": "Not implemented in BUILD 11",
            "Limit / Requirement": "Required where applicable",
            "Recommendation": "Complete full analysis before final design"
        })

        checks.append({
            "Category": "Analysis",
            "Check": "P-Delta analysis",
            "Status": "REVIEW",
            "Value": "Screening only",
            "Limit / Requirement": "Detailed analysis where applicable",
            "Recommendation": "Perform detailed P-Delta verification"
        })

    else:

        checks.append({
            "Category": "Analysis",
            "Check": "Analysis results",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Analysis required",
            "Recommendation": "Run Analysis Engine"
        })

    # --------------------------------------------------------
    # BEAM DESIGN
    # --------------------------------------------------------

    if beam:

        checks.append({
            "Category": "RCC Beam",
            "Check": "Beam design",
            "Status": "REVIEW",
            "Value": beam.get(
                "status",
                "PRELIMINARY"
            ),
            "Limit / Requirement": "Validated IS 456 design",
            "Recommendation": "Verify flexure, shear, torsion and detailing"
        })

        Ast_req = num(
            beam.get(
                "Ast_required",
                0
            )
        )

        Ast_prov = num(
            beam.get(
                "Ast_provided",
                0
            )
        )

        if Ast_prov >= Ast_req and Ast_req > 0:
            beam_ast_status = "PASS"
        else:
            beam_ast_status = "REVIEW"

        checks.append({
            "Category": "RCC Beam",
            "Check": "Preliminary flexural steel",
            "Status": beam_ast_status,
            "Value": f"{Ast_prov:.0f} / {Ast_req:.0f} mm²",
            "Limit / Requirement": "Ast provided ≥ Ast required",
            "Recommendation": "Confirm final IS 456 design"
        })

    else:

        checks.append({
            "Category": "RCC Beam",
            "Check": "Beam design data",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Beam design required",
            "Recommendation": "Run RCC Beam Design"
        })

    # --------------------------------------------------------
    # SLAB DESIGN
    # --------------------------------------------------------

    if slab:

        checks.append({
            "Category": "RCC Slab",
            "Check": "Slab design",
            "Status": "REVIEW",
            "Value": slab.get(
                "status",
                "PRELIMINARY"
            ),
            "Limit / Requirement": "Validated IS 456 design",
            "Recommendation": "Verify moment coefficients, shear and deflection"
        })

    else:

        checks.append({
            "Category": "RCC Slab",
            "Check": "Slab design data",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Slab design required",
            "Recommendation": "Run RCC Slab Design"
        })

    # --------------------------------------------------------
    # COLUMN DESIGN
    # --------------------------------------------------------

    if column:

        slender_x = num(
            column.get(
                "slenderness_x",
                0
            )
        )

        slender_y = num(
            column.get(
                "slenderness_y",
                0
            )
        )

        if slender_x <= 12 and slender_y <= 12:
            slender_status = "PASS"
        else:
            slender_status = "REVIEW"

        checks.append({
            "Category": "RCC Column",
            "Check": "Slenderness screening",
            "Status": slender_status,
            "Value": f"X={slender_x:.2f}, Y={slender_y:.2f}",
            "Limit / Requirement": "Detailed classification required",
            "Recommendation": "Verify effective length and slenderness per code"
        })

        checks.append({
            "Category": "RCC Column",
            "Check": "Biaxial interaction",
            "Status": "REVIEW",
            "Value": f"{num(column.get('interaction', 0)):.3f}",
            "Limit / Requirement": "Validated interaction required",
            "Recommendation": "Use final interaction diagram/design method"
        })

    else:

        checks.append({
            "Category": "RCC Column",
            "Check": "Column design data",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Column design required",
            "Recommendation": "Run RCC Column Design"
        })

    # --------------------------------------------------------
    # FOUNDATION CHECK
    # --------------------------------------------------------

    if foundation:

        required_area = num(
            foundation.get(
                "required_area",
                0
            )
        )

        provided_area = num(
            foundation.get(
                "provided_area",
                0
            )
        )

        qmax = num(
            foundation.get(
                "qmax",
                0
            )
        )

        sbc_value = num(
            foundation.get(
                "sbc",
                0
            )
        )

        if provided_area >= required_area:
            area_status = "PASS"
        else:
            area_status = "FAIL"

        checks.append({
            "Category": "Foundation",
            "Check": "Required vs provided area",
            "Status": area_status,
            "Value": f"{provided_area:.2f} / {required_area:.2f} m²",
            "Limit / Requirement": "Provided ≥ Required",
            "Recommendation": "Revise footing if required area exceeds provided"
        })

        if qmax <= sbc_value:
            bearing_status = "PASS"
        else:
            bearing_status = "FAIL"

        checks.append({
            "Category": "Foundation",
            "Check": "Bearing pressure screening",
            "Status": bearing_status,
            "Value": f"{qmax:.2f} / {sbc_value:.2f} kN/m²",
            "Limit / Requirement": "qmax ≤ SBC",
            "Recommendation": "Check geotechnical report and settlement"
        })

        checks.append({
            "Category": "Foundation",
            "Check": "Foundation design",
            "Status": "REVIEW",
            "Value": foundation.get(
                "status",
                "PRELIMINARY"
            ),
            "Limit / Requirement": "Final geotechnical + IS 456 verification",
            "Recommendation": "Verify one-way shear, punching, settlement and detailing"
        })

    else:

        checks.append({
            "Category": "Foundation",
            "Check": "Foundation design data",
            "Status": "MISSING",
            "Value": "Not available",
            "Limit / Requirement": "Foundation design required",
            "Recommendation": "Run Foundation Design"
        })

    # --------------------------------------------------------
    # BUILDING HEIGHT CHECK
    # --------------------------------------------------------

    height = num(
        project.get(
            "Approx. Building Height (m)",
            0
        )
        if project else 0
    )

    if height > 50:

        checks.append({
            "Category": "Building",
            "Check": "High-rise screening",
            "Status": "WARNING",
            "Value": f"{height:.1f} m",
            "Limit / Requirement": "Detailed tall-building review",
            "Recommendation": "Perform advanced analysis and applicable IS 16700 review"
        })

    else:

        checks.append({
            "Category": "Building",
            "Check": "Height screening",
            "Status": "PASS",
            "Value": f"{height:.1f} m",
            "Limit / Requirement": "No automatic high-rise flag",
            "Recommendation": "Continue project-specific review"
        })

    # --------------------------------------------------------
    # GRID SPAN CHECK
    # --------------------------------------------------------

    if model:

        sx = num(model.get("sx", 0))
        sy = num(model.get("sy", 0))

        if sx > 8 or sy > 8:

            checks.append({
                "Category": "Geometry",
                "Check": "Large grid span",
                "Status": "WARNING",
                "Value": f"X={sx:.2f} m, Y={sy:.2f} m",
                "Limit / Requirement": "Project-specific",
                "Recommendation": "Review beam/slab system"
            })

        else:

            checks.append({
                "Category": "Geometry",
                "Check": "Grid span screening",
                "Status": "PASS",
                "Value": f"X={sx:.2f} m, Y={sy:.2f} m",
                "Limit / Requirement": "No automatic large-span flag",
                "Recommendation": "Verify final architectural geometry"
            })

    # --------------------------------------------------------
    # SEISMIC ZONE CHECK
    # --------------------------------------------------------

    zone = project.get(
        "Seismic Zone"
    ) if project else None

    if zone:

        checks.append({
            "Category": "Seismic",
            "Check": "Seismic zone defined",
            "Status": "PASS",
            "Value": f"Zone {zone}",
            "Limit / Requirement": "Zone required",
            "Recommendation": "Use applicable IS 1893 edition"
        })

        checks.append({
            "Category": "Seismic",
            "Check": "Seismic analysis",
            "Status": "REVIEW",
            "Value": "Not full dynamic analysis",
            "Limit / Requirement": "Required where applicable",
            "Recommendation": "Perform response spectrum / applicable analysis"
        })

    else:

        checks.append({
            "Category": "Seismic",
            "Check": "Seismic zone",
            "Status": "MISSING",
            "Value": "Not defined",
            "Limit / Requirement": "Required",
            "Recommendation": "Define seismic zone"
        })

    # --------------------------------------------------------
    # FOUNDATION SBC CHECK
    # --------------------------------------------------------

    sbc_project = num(
        project.get(
            "Assumed SBC (kN/m²)",
            0
        )
        if project else 0
    )

    if sbc_project > 0:

        checks.append({
            "Category": "Geotechnical",
            "Check": "SBC input",
            "Status": "REVIEW",
            "Value": f"{sbc_project:.1f} kN/m²",
            "Limit / Requirement": "Geotechnical investigation preferred",
            "Recommendation": "Replace assumed SBC with approved geotechnical value"
        })

    else:

        checks.append({
            "Category": "Geotechnical",
            "Check": "SBC input",
            "Status": "MISSING",
            "Value": "Not defined",
            "Limit / Requirement": "SBC required",
            "Recommendation": "Obtain geotechnical data"
        })

    # --------------------------------------------------------
    # PRELIMINARY DESIGN WARNING
    # --------------------------------------------------------

    checks.append({
        "Category": "Engineering",
        "Check": "Preliminary design framework",
        "Status": "REVIEW",
        "Value": "BUILD 07–10 preliminary engines",
        "Limit / Requirement": "Final validated design",
        "Recommendation": "Do not issue construction drawings without engineer verification"
    })

    # --------------------------------------------------------
    # CREATE DATAFRAME
    # --------------------------------------------------------

    qc_df = pd.DataFrame(checks)

    # --------------------------------------------------------
    # OVERALL STATUS
    # --------------------------------------------------------

    fail_count = int(
        (qc_df["Status"] == "FAIL").sum()
    )

    missing_count = int(
        (qc_df["Status"] == "MISSING").sum()
    )

    review_count = int(
        (qc_df["Status"].isin(
            ["REVIEW", "WARNING"]
        )).sum()
    )

    pass_count = int(
        (qc_df["Status"] == "PASS").sum()
    )

    # RED if actual failure or critical missing data
    if fail_count > 0:
        overall = "RED"
    elif missing_count > 0:
        overall = "RED"
    elif review_count > 0:
        overall = "AMBER"
    else:
        overall = "GREEN"

    st.subheader("🚦 Overall Structural QC Status")

    if overall == "GREEN":
        st.success(
            "🟢 GREEN — Preliminary QC checks passed."
        )
    elif overall == "AMBER":
        st.warning(
            "🟠 AMBER — Review required before proceeding."
        )
    else:
        st.error(
            "🔴 RED — Missing/failed critical checks. Do not proceed."
        )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("PASS", pass_count)
    c2.metric("REVIEW", review_count)
    c3.metric("MISSING", missing_count)
    c4.metric("FAIL", fail_count)

    # --------------------------------------------------------
    # CHECKLIST TABLE
    # --------------------------------------------------------

    st.subheader("Detailed QC Checklist")

    display_df = qc_df.copy()

    display_df["Status"] = display_df["Status"].apply(
        status_badge
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # CATEGORY SUMMARY
    # --------------------------------------------------------

    st.subheader("Category Summary")

    category_summary = (
        qc_df
        .groupby(
            ["Category", "Status"]
        )
        .size()
        .reset_index(
            name="Count"
        )
    )

    st.dataframe(
        category_summary,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # ENGINEER ACTION LIST
    # --------------------------------------------------------

    st.subheader("👷 Engineer Action Required")

    actions = []

    if missing_count > 0:
        actions.append(
            "Complete all missing project/design/analysis data."
        )

    if fail_count > 0:
        actions.append(
            "Resolve all FAIL conditions before proceeding."
        )

    if review_count > 0:
        actions.append(
            "Review all AMBER/REVIEW conditions manually."
        )

    actions.extend([
        "Verify applicable IS code edition and amendments.",
        "Verify structural geometry against approved architectural drawings.",
        "Verify load assumptions against actual occupancy and site conditions.",
        "Perform detailed seismic/wind analysis where applicable.",
        "Verify RCC flexure, shear, torsion, serviceability and detailing.",
        "Verify foundation bearing, punching, one-way shear and settlement.",
        "Engineer approval is required before construction issue."
    ])

    for i, action in enumerate(actions, 1):
        st.write(f"{i}. {action}")

    # --------------------------------------------------------
    # SAFETY DATA
    # --------------------------------------------------------

    safety_data = {
        "build": "BUILD 11",
        "module": "Structural Safety & QC Engine",
        "timestamp": datetime.now().isoformat(),
        "overall_status": overall,
        "summary": {
            "pass": pass_count,
            "review": review_count,
            "missing": missing_count,
            "fail": fail_count
        },
        "checks": checks,
        "engineering_note": (
            "Automated preliminary QC only. "
            "Not a final structural safety certificate. "
            "Final structural design and construction issue "
            "require qualified engineer verification and approval."
        ),
        "code_framework": [
            "IS 456",
            "IS 875 Part 1",
            "IS 875 Part 2",
            "IS 875 Part 3",
            "IS 1893",
            "IS 13920",
            "IS 1786",
            "IS 1904",
            "IS 6403",
            "IS 2911",
            "IS 16700 where applicable"
        ]
    }

    st.session_state.safety_qc = safety_data

    # --------------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------------

    st.subheader("📥 Safety QC Report")

    save_json(
        "safety_qc_BUILD11.json",
        safety_data
    )

    st.info(
        "BUILD 11 complete: Structural Safety & QC screening layer "
        "is now connected with Project → Load → Model → Analysis → "
        "Beam → Slab → Column → Foundation."
    )
