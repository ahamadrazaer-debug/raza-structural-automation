import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 12 - STRUCTURAL DRAWING & AUTO-DRAWING ENGINE
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# ------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------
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
    "drawing_data": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------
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


def save_json(data, filename):
    return json.dumps(data, indent=2, default=str).encode("utf-8")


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


# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------
st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption("RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI")
st.caption("BUILD 12 • Structural Drawing & Auto-Drawing Engine")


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
        "📐 Structural Drawings"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================
if module == "🏠 Dashboard":

    st.subheader("RAZA STRUCTURAL AUTOMATION")

    project = get_project()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Project", project.get("project_name", "Not Defined"))
    c2.metric("Storeys", project.get("storeys", "—"))
    c3.metric("Concrete", project.get("concrete", "—"))
    c4.metric("Steel", project.get("steel", "—"))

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
        "13. BBS",
        "14. BOQ",
        "15. Final Structural Report",
        "16. DXF/DWG"
    ]

    for step in steps:
        st.write("• " + step)

    st.info(
        "Current BUILD 12 adds automated preliminary structural drawing "
        "generation and DXF export."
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
            project.get("location", "Varanasi, Uttar Pradesh")
        )

        building_use = st.selectbox(
            "Building Use",
            ["Residential", "Commercial", "Office", "Institutional", "Other"],
            index=0
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=50,
            value=safe_int(project.get("storeys", 2), 2)
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=8.0,
            value=safe_float(project.get("floor_height", 3.0), 3.0)
        )

        building_height = storeys * floor_height

        c1, c2 = st.columns(2)

        with c1:
            concrete = st.selectbox(
                "Concrete Grade",
                ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
                index=1
            )

            steel = st.selectbox(
                "Reinforcement Grade",
                ["Fe415", "Fe415D", "Fe500", "Fe500D", "Fe550", "Fe550D", "Fe600"],
                index=3
            )

            exposure = st.selectbox(
                "Exposure Condition",
                ["Mild", "Moderate", "Severe", "Very Severe", "Extreme"]
            )

        with c2:
            soil = st.selectbox(
                "Soil Type",
                ["Sand", "Silty Sand", "Clay", "Silty Clay", "Rock", "Filled Soil"]
            )

            sbc = st.number_input(
                "Assumed SBC (kN/m²)",
                min_value=25.0,
                max_value=1000.0,
                value=safe_float(project.get("sbc", 150), 150)
            )

            water_table = st.number_input(
                "Water Table Depth (m)",
                min_value=0.0,
                max_value=100.0,
                value=safe_float(project.get("water_table", 5), 5)
            )

        foundation = st.selectbox(
            "Foundation Type",
            ["Isolated Footing", "Combined Footing", "Raft", "Pile Foundation"]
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

        submitted = st.form_submit_button("💾 Save Project")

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

        st.success("Project saved successfully.")

    if project:
        st.subheader("Project Summary")
        st.json(project)

        st.download_button(
            "⬇️ Download Project JSON",
            data=save_json(project, "project.json"),
            file_name="project_BUILD12.json",
            mime="application/json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================
elif module == "🧱 Material Database":

    st.subheader("🧱 Material Database")

    concrete_df = pd.DataFrame({
        "Grade": ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
        "fck (MPa)": [20, 25, 30, 35, 40, 45, 50]
    })

    steel_df = pd.DataFrame({
        "Grade": [
            "Fe415", "Fe415D", "Fe500",
            "Fe500D", "Fe550", "Fe550D", "Fe600"
        ],
        "fy (MPa)": [415, 415, 500, 500, 550, 550, 600]
    })

    st.write("### Concrete")
    st.dataframe(concrete_df, use_container_width=True)

    st.write("### Reinforcement Steel")
    st.dataframe(steel_df, use_container_width=True)

    st.write("### Reinforcement Bar Areas")

    dia = st.number_input(
        "Bar Diameter (mm)",
        min_value=6.0,
        max_value=50.0,
        value=12.0
    )

    area = math.pi * dia ** 2 / 4

    st.metric("Bar Area", f"{area:.2f} mm²")

    st.info(
        "Reference framework: IS 456, IS 1786. "
        "Final design requires applicable code edition/amendments verification."
    )


# ============================================================
# LOAD ENGINE
# ============================================================
elif module == "⬇️ Load Engine":

    st.subheader("⬇️ Load Engine")

    st.info("Preliminary gravity load engine — IS 875 framework.")

    c1, c2, c3 = st.columns(3)

    with c1:
        slab_thickness = st.number_input(
            "Slab Thickness (mm)", 100, 400, 125
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)", 0.0, 10.0, 1.0
        )

    with c2:
        ceiling_plaster = st.number_input(
            "Ceiling/Plaster (kN/m²)", 0.0, 5.0, 0.5
        )

        live_load = st.number_input(
            "Live Load (kN/m²)", 0.0, 20.0, 2.0
        )

    with c3:
        wall_thickness = st.number_input(
            "Wall Thickness (mm)", 100, 500, 230
        )

        wall_height = st.number_input(
            "Wall Height (m)", 2.0, 6.0, 3.0
        )

    concrete_density = 25.0
    brick_density = 20.0

    slab_self_weight = concrete_density * slab_thickness / 1000

    wall_load_per_m = (
        brick_density *
        wall_thickness / 1000 *
        wall_height
    )

    dl = slab_self_weight + floor_finish + ceiling_plaster

    factored = 1.5 * (dl + live_load)

    st.metric("Slab Self Weight", f"{slab_self_weight:.2f} kN/m²")
    st.metric("Basic DL", f"{dl:.2f} kN/m²")
    st.metric("Wall Load", f"{wall_load_per_m:.2f} kN/m")
    st.metric("Factored Area Load", f"{factored:.2f} kN/m²")

    combinations = pd.DataFrame({
        "Combination": [
            "1.5(DL+LL)",
            "1.2(DL+LL)",
            "1.5DL",
            "0.9DL"
        ],
        "Factor": [1.5, 1.2, 1.5, 0.9]
    })

    st.dataframe(combinations, use_container_width=True)

    st.session_state.load_data = {
        "slab_self_weight": slab_self_weight,
        "floor_finish": floor_finish,
        "ceiling_plaster": ceiling_plaster,
        "live_load": live_load,
        "wall_load_per_m": wall_load_per_m,
        "basic_dl": dl,
        "factored_area_load": factored
    }

    st.download_button(
        "⬇️ Download Load Data",
        data=save_json(
            st.session_state.load_data,
            "load_data.json"
        ),
        file_name="load_data_BUILD12.json",
        mime="application/json"
    )


# ============================================================
# STRUCTURAL MODEL
# ============================================================
elif module == "🏗️ Structural Model":

    st.subheader("🏗️ Structural Model Engine")

    c1, c2 = st.columns(2)

    with c1:
        nx = st.number_input("Grid Lines X", 2, 20, 4)
        ny = st.number_input("Grid Lines Y", 2, 20, 4)

        sx = st.number_input(
            "Grid Spacing X (m)", 2.0, 15.0, 4.0
        )

        sy = st.number_input(
            "Grid Spacing Y (m)", 2.0, 15.0, 4.0
        )

    with c2:
        storeys = st.number_input(
            "Storeys", 1, 30,
            safe_int(get_project().get("storeys", 2), 2)
        )

        floor_h = st.number_input(
            "Floor Height (m)", 2.5, 6.0,
            safe_float(get_project().get("floor_height", 3), 3)
        )

        column_size = st.text_input(
            "Preliminary Column",
            "300x300 mm"
        )

        beam_size = st.text_input(
            "Preliminary Beam",
            "230x450 mm"
        )

    if st.button("🏗️ Generate Structural Model"):

        nodes = []
        columns = []
        beams = []
        slabs = []
        supports = []

        node_id = 1

        # Nodes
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

        # Columns
        for level in range(storeys):

            for j in range(ny):
                for i in range(nx):

                    ni = node_at(level, i, j)
                    nj = node_at(level + 1, i, j)

                    columns.append({
                        "id": f"C{member_id}",
                        "i": ni,
                        "j": nj,
                        "size": column_size,
                        "level": level + 1
                    })

                    member_id += 1

        # Beams
        beam_id = 1

        for level in range(1, storeys + 1):

            for j in range(ny):

                for i in range(nx - 1):

                    ni = node_at(level, i, j)
                    nj = node_at(level, i + 1, j)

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

                    ni = node_at(level, i, j)
                    nj = node_at(level, i, j + 1)

                    beams.append({
                        "id": f"BY{beam_id}",
                        "i": ni,
                        "j": nj,
                        "size": beam_size,
                        "direction": "Y",
                        "level": level
                    })

                    beam_id += 1

        # Slab panels
        slab_id = 1

        for level in range(1, storeys + 1):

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

        # Supports
        for j in range(ny):
            for i in range(nx):

                supports.append({
                    "node": node_at(0, i, j),
                    "type": "FIXED"
                })

        model = {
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

        st.session_state.structural_model = model

        st.success("Structural model generated.")

    model = get_model()

    if model:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Nodes", len(model.get("nodes", [])))
        c2.metric("Columns", len(model.get("columns", [])))
        c3.metric("Beams", len(model.get("beams", [])))
        c4.metric("Slabs", len(model.get("slabs", [])))

        st.write("### Nodes")
        st.dataframe(
            pd.DataFrame(model["nodes"]),
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download Structural Model",
            data=save_json(model, "structural_model.json"),
            file_name="structural_model_BUILD12.json",
            mime="application/json"
        )


# ============================================================
# ANALYSIS ENGINE
# ============================================================
elif module == "📊 Analysis Engine":

    st.subheader("📊 Preliminary Structural Analysis")

    model = get_model()
    load = st.session_state.get("load_data", {})

    if not model:
        st.warning("First generate Structural Model.")
    else:

        dl = safe_float(load.get("basic_dl", 2.625), 2.625)
        ll = safe_float(load.get("live_load", 2.0), 2.0)

        nx = model["grid"]["nx"]
        ny = model["grid"]["ny"]
        sx = model["grid"]["sx"]
        sy = model["grid"]["sy"]

        beam_load_x = (dl + ll) * sy
        beam_load_y = (dl + ll) * sx

        mux = beam_load_x * sx ** 2 / 8
        muy = beam_load_y * sy ** 2 / 8

        vu_x = beam_load_x * sx / 2
        vu_y = beam_load_y * sy / 2

        total_area = (
            (nx - 1) * sx *
            (ny - 1) * sy
        )

        total_gravity = (dl + ll) * total_area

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

        c1.metric("Mx", f"{mux:.2f} kNm")
        c2.metric("Vx", f"{vu_x:.2f} kN")
        c3.metric("Gravity Load", f"{total_gravity:.2f} kN")

        st.warning(
            "This is a preliminary gravity-analysis framework. "
            "It is not a replacement for validated FEM/modal/seismic analysis."
        )

        st.download_button(
            "⬇️ Download Analysis",
            data=save_json(result, "analysis.json"),
            file_name="analysis_results_BUILD12.json",
            mime="application/json"
        )


# ============================================================
# RCC BEAM DESIGN
# ============================================================
elif module == "🧮 RCC Beam Design":

    st.subheader("🧮 RCC Beam Design")

    analysis = st.session_state.get("analysis_results", {})
    project = get_project()

    c1, c2 = st.columns(2)

    with c1:
        b = st.number_input("Beam Width b (mm)", 150, 1000, 230)
        D = st.number_input("Overall Depth D (mm)", 200, 1500, 450)
        cover = st.number_input("Cover (mm)", 15, 100, 40)
        stirrup = st.number_input("Stirrup Diameter (mm)", 6, 16, 8)
        main_bar = st.number_input("Trial Main Bar (mm)", 8, 40, 16)

    with c2:
        fck = safe_float(
            project.get("concrete", "M25").replace("M", ""),
            25
        )

        fy = 500.0

        Mu = st.number_input(
            "Mu (kNm)",
            0.0,
            5000.0,
            safe_float(analysis.get("beam_moment_x", 50), 50)
        )

        Vu = st.number_input(
            "Vu (kN)",
            0.0,
            2000.0,
            safe_float(analysis.get("beam_shear_x", 50), 50)
        )

    d = D - cover - stirrup - main_bar / 2

    Ast_req = (
        Mu * 1e6 /
        (0.87 * fy * max(0.9 * d, 1))
    )

    Ast_min = 0.85 * b * d / fy

    Ast_design = max(Ast_req, Ast_min)

    n_bars = max(
        2,
        math.ceil(
            Ast_design /
            (math.pi * main_bar ** 2 / 4)
        )
    )

    Ast_prov = n_bars * math.pi * main_bar ** 2 / 4

    status = "PASS" if Ast_prov >= Ast_design else "REVIEW"

    st.metric("Effective Depth", f"{d:.1f} mm")
    st.metric("Required Ast", f"{Ast_design:.1f} mm²")
    st.metric("Provided Ast", f"{Ast_prov:.1f} mm²")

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
        "status": status
    }


# ============================================================
# RCC SLAB DESIGN
# ============================================================
elif module == "🧱 RCC Slab Design":

    st.subheader("🧱 RCC Slab Design")

    project = get_project()

    lx = st.number_input("Short Span Lx (m)", 1.0, 15.0, 4.0)
    ly = st.number_input("Long Span Ly (m)", 1.0, 20.0, 4.0)
    thickness = st.number_input("Slab Thickness (mm)", 100, 400, 125)

    cover = st.number_input("Cover (mm)", 10, 50, 20)
    bar = st.number_input("Trial Bar (mm)", 8, 20, 10)

    fck = safe_float(
        project.get("concrete", "M25").replace("M", ""),
        25
    )

    fy = 500.0

    load = st.session_state.get("load_data", {})

    dl = safe_float(load.get("basic_dl", 2.625), 2.625)
    ll = safe_float(load.get("live_load", 2.0), 2.0)

    wu = 1.5 * (dl + ll)

    if ly / lx >= 2:
        slab_type = "One-way"
        mux = wu * lx ** 2 / 8
        muy = 0
    else:
        slab_type = "Two-way"
        mux = wu * lx ** 2 / 8
        muy = wu * ly ** 2 / 8

    d = thickness - cover - bar / 2

    ast_x = mux * 1e6 / (0.87 * fy * max(0.9 * d, 1))
    ast_y = (
        muy * 1e6 / (0.87 * fy * max(0.9 * d, 1))
        if muy > 0 else 0
    )

    st.write("### Slab Classification")
    st.info(slab_type)

    st.metric("Factored Load", f"{wu:.2f} kN/m²")
    st.metric("Mx", f"{mux:.2f} kNm/m")
    st.metric("Required X Steel", f"{ast_x:.1f} mm²/m")

    if slab_type == "Two-way":
        st.metric("My", f"{muy:.2f} kNm/m")
        st.metric("Required Y Steel", f"{ast_y:.1f} mm²/m")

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

    st.subheader("🏛️ RCC Column Design")

    project = get_project()

    c1, c2 = st.columns(2)

    with c1:
        b = st.number_input("Column Width (mm)", 200, 1500, 300)
        D = st.number_input("Column Depth (mm)", 200, 1500, 300)
        cover = st.number_input("Column Cover (mm)", 20, 100, 40)
        bar = st.number_input("Trial Longitudinal Bar (mm)", 8, 40, 16)

    with c2:
        Pu = st.number_input("Pu (kN)", 0.0, 10000.0, 500.0)
        Mux = st.number_input("Mux (kNm)", 0.0, 3000.0, 50.0)
        Muy = st.number_input("Muy (kNm)", 0.0, 3000.0, 50.0)
        L = st.number_input("Unsupported Length (m)", 2.0, 15.0, 3.0)

    Ag = b * D
    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    fck = safe_float(
        project.get("concrete", "M25").replace("M", ""),
        25
    )

    fy = 500.0

    required_steel = max(
        Ast_min,
        (
            Pu * 1000 -
            0.4 * fck * Ag
        ) /
        (0.67 * fy)
    )

    required_steel = max(required_steel, Ast_min)

    n_bars = max(
        4,
        math.ceil(
            required_steel /
            (math.pi * bar ** 2 / 4)
        )
    )

    Ast_prov = n_bars * math.pi * bar ** 2 / 4
    steel_percent = Ast_prov / Ag * 100

    slenderness = L * 1000 / min(b, D)

    status = "PASS"

    if Ast_prov < Ast_min:
        status = "REVIEW"

    if steel_percent > 6:
        status = "REVIEW"

    if slenderness > 12:
        status = "REVIEW"

    st.metric("Ag", f"{Ag:.0f} mm²")
    st.metric("Required Steel", f"{required_steel:.0f} mm²")
    st.metric("Provided Steel", f"{Ast_prov:.0f} mm²")
    st.metric("Steel %", f"{steel_percent:.2f}%")
    st.metric("Slenderness", f"{slenderness:.1f}")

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
        "steel_percent": steel_percent,
        "slenderness": slenderness,
        "status": status
    }


# ============================================================
# FOUNDATION DESIGN
# ============================================================
elif module == "🟫 Foundation Design":

    st.subheader("🟫 Foundation Design")

    project = get_project()

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        1000.0,
        safe_float(project.get("sbc", 150), 150)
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

    column_size = st.number_input(
        "Column Size (mm)",
        200,
        1000,
        300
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

    required_area = Pu_service / sbc
    provided_area = footing_L * footing_B
    q_service = Pu_service / provided_area
    q_factored = Pu_factored / provided_area

    status = "PASS" if provided_area >= required_area else "REVIEW"

    st.metric("Required Area", f"{required_area:.2f} m²")
    st.metric("Provided Area", f"{provided_area:.2f} m²")
    st.metric("Service Pressure", f"{q_service:.2f} kN/m²")
    st.metric("Factored Pressure", f"{q_factored:.2f} kN/m²")

    status_badge(status)

    st.session_state.foundation_design = {
        "sbc": sbc,
        "Pu_service": Pu_service,
        "Pu_factored": Pu_factored,
        "column_size": column_size,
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

    st.subheader("🛡️ Structural Safety & QC")

    checks = []

    project = get_project()
    model = get_model()

    checks.append({
        "Category": "Project",
        "Check": "Project data available",
        "Status": "PASS" if project else "MISSING"
    })

    checks.append({
        "Category": "Model",
        "Check": "Structural model generated",
        "Status": "PASS" if model else "MISSING"
    })

    if model:
        checks.append({
            "Category": "Model",
            "Check": "Nodes available",
            "Status": "PASS" if model.get("nodes") else "FAIL"
        })

        checks.append({
            "Category": "Model",
            "Check": "Columns available",
            "Status": "PASS" if model.get("columns") else "FAIL"
        })

        checks.append({
            "Category": "Model",
            "Check": "Beams available",
            "Status": "PASS" if model.get("beams") else "FAIL"
        })

    checks.append({
        "Category": "Analysis",
        "Check": "Analysis result",
        "Status": "PASS"
        if st.session_state.get("analysis_results")
        else "MISSING"
    })

    checks.append({
        "Category": "Beam",
        "Check": "Beam design",
        "Status": "PASS"
        if st.session_state.get("beam_design")
        else "MISSING"
    })

    checks.append({
        "Category": "Slab",
        "Check": "Slab design",
        "Status": "PASS"
        if st.session_state.get("slab_design")
        else "MISSING"
    })

    checks.append({
        "Category": "Column",
        "Check": "Column design",
        "Status": "PASS"
        if st.session_state.get("column_design")
        else "MISSING"
    })

    checks.append({
        "Category": "Foundation",
        "Check": "Foundation design",
        "Status": "PASS"
        if st.session_state.get("foundation_design")
        else "MISSING"
    })

    checks.append({
        "Category": "Analysis",
        "Check": "Full FEM / modal / seismic verification",
        "Status": "REVIEW"
    })

    checks.append({
        "Category": "Analysis",
        "Check": "P-Delta analysis",
        "Status": "REVIEW"
    })

    checks.append({
        "Category": "Drawing",
        "Check": "Engineer approval before construction issue",
        "Status": "REVIEW"
    })

    qc_df = pd.DataFrame(checks)

    st.dataframe(qc_df, use_container_width=True)

    if "FAIL" in qc_df["Status"].values or "MISSING" in qc_df["Status"].values:
        st.error("🔴 Overall Status: RED")
    elif "REVIEW" in qc_df["Status"].values:
        st.warning("🟠 Overall Status: AMBER")
    else:
        st.success("🟢 Overall Status: GREEN")

    st.session_state.safety_qc = {
        "checks": checks,
        "overall": "AMBER"
    }

    st.warning(
        "Automated QC is preliminary only. "
        "Final structural design and construction drawings require "
        "qualified structural engineer verification and approval."
    )


# ============================================================
# STRUCTURAL DRAWINGS — BUILD 12
# ============================================================
elif module == "📐 Structural Drawings":

    st.subheader("📐 BUILD 12 — Structural Drawing & Auto-Drawing Engine")

    project = get_project()
    model = get_model()

    if not model:

        st.warning(
            "⚠️ Structural Model not found. "
            "Go to Structural Model and generate the model first."
        )

    else:

        st.markdown("### 1. Drawing Project Information")

        project_name = project.get(
            "project_name",
            "RAZA STRUCTURAL PROJECT"
        )

        client = project.get(
            "client",
            "RAZA CONSULTANCY ASSOCIATES"
        )

        location = project.get(
            "location",
            "SHIVPUR VARANASI"
        )

        st.write("**Project:**", project_name)
        st.write("**Client:**", client)
        st.write("**Location:**", location)

        st.markdown("---")

        st.markdown("### 2. Drawing Sheet Settings")

        c1, c2, c3 = st.columns(3)

        with c1:
            sheet_size = st.selectbox(
                "Sheet Size",
                ["A3", "A2", "A1", "A0"],
                index=0
            )

        with c2:
            drawing_scale = st.selectbox(
                "Drawing Scale",
                ["1:50", "1:75", "1:100", "1:150", "1:200"],
                index=2
            )

        with c3:
            units = st.selectbox(
                "Drawing Units",
                ["mm", "m"],
                index=0
            )

        st.markdown("### 3. Drawing Selection")

        drawing_types = st.multiselect(
            "Select Drawings",
            [
                "Grid & Setting Out",
                "Column Layout",
                "Beam Layout",
                "Slab Layout",
                "Foundation Layout",
                "Column Schedule",
                "Beam Schedule",
                "Footing Schedule",
                "Structural Notes"
            ],
            default=[
                "Grid & Setting Out",
                "Column Layout",
                "Beam Layout",
                "Foundation Layout",
                "Column Schedule",
                "Beam Schedule",
                "Footing Schedule",
                "Structural Notes"
            ]
        )

        st.markdown("---")

        # ----------------------------------------------------
        # GRID DATA
        # ----------------------------------------------------
        grid = model.get("grid", {})

        nx = safe_int(grid.get("nx", 4), 4)
        ny = safe_int(grid.get("ny", 4), 4)
        sx = safe_float(grid.get("sx", 4), 4)
        sy = safe_float(grid.get("sy", 4), 4)

        total_x = (nx - 1) * sx
        total_y = (ny - 1) * sy

        st.markdown("### 4. Structural Grid")

        g1, g2, g3, g4 = st.columns(4)

        g1.metric("X Grid", nx)
        g2.metric("Y Grid", ny)
        g3.metric("Overall X", f"{total_x:.2f} m")
        g4.metric("Overall Y", f"{total_y:.2f} m")

        # ----------------------------------------------------
        # COLUMN DATA
        # ----------------------------------------------------
        columns = model.get("columns", [])
        beams = model.get("beams", [])
        slabs = model.get("slabs", [])
        supports = model.get("supports", [])

        st.markdown("### 5. Drawing Model Summary")

        summary_df = pd.DataFrame({
            "Drawing Object": [
                "Grid",
                "Columns",
                "Beams",
                "Slabs",
                "Foundation Supports"
            ],
            "Quantity": [
                nx * ny,
                len(columns),
                len(beams),
                len(slabs),
                len(supports)
            ]
        })

        st.dataframe(summary_df, use_container_width=True)

        # ----------------------------------------------------
        # COLUMN SCHEDULE
        # ----------------------------------------------------
        column_size = model.get(
            "column_size",
            "300x300 mm"
        )

        column_schedule = pd.DataFrame({
            "Mark": ["C1"],
            "Size": [column_size],
            "Concrete": [
                project.get("concrete", "M25")
            ],
            "Steel": [
                project.get("steel", "Fe500D")
            ],
            "Remarks": [
                "Preliminary - verify by design"
            ]
        })

        # ----------------------------------------------------
        # BEAM SCHEDULE
        # ----------------------------------------------------
        beam_size = model.get(
            "beam_size",
            "230x450 mm"
        )

        beam_schedule = pd.DataFrame({
            "Mark": ["B1"],
            "Size": [beam_size],
            "Concrete": [
                project.get("concrete", "M25")
            ],
            "Steel": [
                project.get("steel", "Fe500D")
            ],
            "Remarks": [
                "Preliminary - verify by design"
            ]
        })

        # ----------------------------------------------------
        # FOOTING SCHEDULE
        # ----------------------------------------------------
        footing = st.session_state.get(
            "foundation_design",
            {}
        )

        footing_L = footing.get("L", 2.0)
        footing_B = footing.get("B", 2.0)
        footing_D = footing.get("D", 450)

        footing_schedule = pd.DataFrame({
            "Mark": ["F1"],
            "Size": [
                f"{footing_L:.2f} x {footing_B:.2f} m"
            ],
            "Depth": [
                f"{footing_D:.0f} mm"
            ],
            "SBC": [
                f"{footing.get('sbc', project.get('sbc', 150)):.0f} kN/m²"
            ],
            "Remarks": [
                "Preliminary - verify soil report"
            ]
        })

        # ----------------------------------------------------
        # PREVIEW TABLES
        # ----------------------------------------------------
        if "Column Schedule" in drawing_types:

            st.markdown("### Column Schedule")
            st.dataframe(
                column_schedule,
                use_container_width=True
            )

        if "Beam Schedule" in drawing_types:

            st.markdown("### Beam Schedule")
            st.dataframe(
                beam_schedule,
                use_container_width=True
            )

        if "Footing Schedule" in drawing_types:

            st.markdown("### Footing Schedule")
            st.dataframe(
                footing_schedule,
                use_container_width=True
            )

        # ----------------------------------------------------
        # STRUCTURAL NOTES
        # ----------------------------------------------------
        drawing_notes = [
            "1. All dimensions are in mm unless noted otherwise.",
            "2. Do not scale drawing for construction dimensions.",
            "3. Structural drawings shall be read with architectural drawings.",
            "4. All structural dimensions shall be verified at site.",
            "5. Concrete grade shall be as specified in approved structural design.",
            "6. Reinforcement steel shall comply with applicable IS requirements.",
            "7. Development length, lap length and anchorage shall be as per approved design.",
            "8. Construction joints shall be provided only at approved locations.",
            "9. Foundation dimensions shall be verified against geotechnical investigation.",
            "10. This automated drawing is PRELIMINARY until engineer approval.",
            "11. Final construction issue shall be released only after structural verification.",
            "12. RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI."
        ]

        if "Structural Notes" in drawing_types:

            st.markdown("### Structural Notes")

            for note in drawing_notes:
                st.write(note)

        # ----------------------------------------------------
        # DRAWING DATA
        # ----------------------------------------------------
        drawing_data = {
            "build": "BUILD 12",
            "generated": datetime.now().isoformat(),
            "firm": "RAZA CONSULTANCY ASSOCIATES",
            "office": "SHIVPUR VARANASI",
            "project": project_name,
            "client": client,
            "location": location,
            "sheet_size": sheet_size,
            "scale": drawing_scale,
            "units": units,
            "drawing_types": drawing_types,
            "grid": {
                "nx": nx,
                "ny": ny,
                "sx": sx,
                "sy": sy,
                "overall_x": total_x,
                "overall_y": total_y
            },
            "column_size": column_size,
            "beam_size": beam_size,
            "column_schedule": column_schedule.to_dict(
                orient="records"
            ),
            "beam_schedule": beam_schedule.to_dict(
                orient="records"
            ),
            "footing_schedule": footing_schedule.to_dict(
                orient="records"
            ),
            "notes": drawing_notes
        }

        st.session_state.drawing_data = drawing_data

        # ----------------------------------------------------
        # DXF GENERATOR
        # ----------------------------------------------------
        st.markdown("---")
        st.markdown("## 6. DXF Auto-Generation")

        if st.button("📐 Generate DXF Drawing"):

            try:

                import ezdxf

                doc = ezdxf.new("R2010")
                msp = doc.modelspace()

                # ------------------------------------------------
                # LAYERS
                # ------------------------------------------------
                layer_names = [
                    "GRID",
                    "COLUMN",
                    "BEAM",
                    "SLAB",
                    "FOUNDATION",
                    "REINFORCEMENT",
                    "DIMENSION",
                    "TEXT",
                    "SECTION",
                    "STAIR",
                    "WALL",
                    "OPENING",
                    "CENTERLINE",
                    "STRUCTURAL-NOTES",
                    "TITLE-BLOCK"
                ]

                for layer in layer_names:

                    if layer not in doc.layers:

                        doc.layers.add(layer)

                # ------------------------------------------------
                # GRID
                # ------------------------------------------------
                grid_length_x = total_x * 1000
                grid_length_y = total_y * 1000

                for i in range(nx):

                    x = i * sx * 1000

                    msp.add_line(
                        (x, 0),
                        (x, grid_length_y),
                        dxfattribs={
                            "layer": "GRID"
                        }
                    )

                    msp.add_text(
                        str(i + 1),
                        dxfattribs={
                            "layer": "TEXT",
                            "height": 250
                        }
                    ).set_placement(
                        (x, -500)
                    )

                for j in range(ny):

                    y = j * sy * 1000

                    msp.add_line(
                        (0, y),
                        (grid_length_x, y),
                        dxfattribs={
                            "layer": "GRID"
                        }
                    )

                    label = chr(65 + j)

                    msp.add_text(
                        label,
                        dxfattribs={
                            "layer": "TEXT",
                            "height": 250
                        }
                    ).set_placement(
                        (-500, y)
                    )

                # ------------------------------------------------
                # COLUMNS
                # ------------------------------------------------
                col_size_text = str(column_size).lower()

                try:

                    col_parts = (
                        col_size_text
                        .replace("mm", "")
                        .replace(" ", "")
                        .split("x")
                    )

                    cb = float(col_parts[0])
                    cd = float(col_parts[1])

                except Exception:

                    cb = 300
                    cd = 300

                for j in range(ny):

                    for i in range(nx):

                        x = i * sx * 1000
                        y = j * sy * 1000

                        x1 = x - cb / 2
                        x2 = x + cb / 2
                        y1 = y - cd / 2
                        y2 = y + cd / 2

                        msp.add_lwpolyline(
                            [
                                (x1, y1),
                                (x2, y1),
                                (x2, y2),
                                (x1, y2),
                                (x1, y1)
                            ],
                            dxfattribs={
                                "layer": "COLUMN"
                            }
                        )

                        mark = f"C{j * nx + i + 1}"

                        msp.add_text(
                            mark,
                            dxfattribs={
                                "layer": "TEXT",
                                "height": 150
                            }
                        ).set_placement(
                            (x + cb / 2, y + cd / 2)
                        )

                # ------------------------------------------------
                # BEAMS - X
                # ------------------------------------------------
                beam_width = 230

                for j in range(ny):

                    y = j * sy * 1000

                    for i in range(nx - 1):

                        x1 = i * sx * 1000
                        x2 = (i + 1) * sx * 1000

                        msp.add_line(
                            (x1, y),
                            (x2, y),
                            dxfattribs={
                                "layer": "BEAM"
                            }
                        )

                # ------------------------------------------------
                # BEAMS - Y
                # ------------------------------------------------
                for i in range(nx):

                    x = i * sx * 1000

                    for j in range(ny - 1):

                        y1 = j * sy * 1000
                        y2 = (j + 1) * sy * 1000

                        msp.add_line(
                            (x, y1),
                            (x, y2),
                            dxfattribs={
                                "layer": "BEAM"
                            }
                        )

                # ------------------------------------------------
                # SLAB PANEL DIAGONAL / CENTER MARK
                # ------------------------------------------------
                for j in range(ny - 1):

                    for i in range(nx - 1):

                        x1 = i * sx * 1000
                        x2 = (i + 1) * sx * 1000
                        y1 = j * sy * 1000
                        y2 = (j + 1) * sy * 1000

                        cx = (x1 + x2) / 2
                        cy = (y1 + y2) / 2

                        msp.add_text(
                            f"S{j * (nx - 1) + i + 1}",
                            dxfattribs={
                                "layer": "TEXT",
                                "height": 150
                            }
                        ).set_placement(
                            (cx, cy)
                        )

                # ------------------------------------------------
                # FOUNDATION
                # ------------------------------------------------
                foundation_L_mm = footing_L * 1000
                foundation_B_mm = footing_B * 1000

                for j in range(ny):

                    for i in range(nx):

                        x = i * sx * 1000
                        y = j * sy * 1000

                        x1 = x - foundation_L_mm / 2
                        x2 = x + foundation_L_mm / 2
                        y1 = y - foundation_B_mm / 2
                        y2 = y + foundation_B_mm / 2

                        msp.add_lwpolyline(
                            [
                                (x1, y1),
                                (x2, y1),
                                (x2, y2),
                                (x1, y2),
                                (x1, y1)
                            ],
                            dxfattribs={
                                "layer": "FOUNDATION"
                            }
                        )

                        msp.add_text(
                            f"F{j * nx + i + 1}",
                            dxfattribs={
                                "layer": "TEXT",
                                "height": 150
                            }
                        ).set_placement(
                            (
                                x + foundation_L_mm / 2,
                                y + foundation_B_mm / 2
                            )
                        )

                # ------------------------------------------------
                # TITLE BLOCK
                # ------------------------------------------------
                title_x = grid_length_x + 1500
                title_y = grid_length_y

                msp.add_text(
                    "RAZA CONSULTANCY ASSOCIATES",
                    dxfattribs={
                        "layer": "TITLE-BLOCK",
                        "height": 350
                    }
                ).set_placement(
                    (title_x, title_y)
                )

                msp.add_text(
                    "SHIVPUR VARANASI",
                    dxfattribs={
                        "layer": "TITLE-BLOCK",
                        "height": 250
                    }
                ).set_placement(
                    (title_x, title_y - 500)
                )

                msp.add_text(
                    str(project_name),
                    dxfattribs={
                        "layer": "TITLE-BLOCK",
                        "height": 250
                    }
                ).set_placement(
                    (title_x, title_y - 900)
                )

                msp.add_text(
                    "STRUCTURAL PLAN - PRELIMINARY",
                    dxfattribs={
                        "layer": "TITLE-BLOCK",
                        "height": 220
                    }
                ).set_placement(
                    (title_x, title_y - 1300)
                )

                msp.add_text(
                    f"SCALE: {drawing_scale}",
                    dxfattribs={
                        "layer": "TITLE-BLOCK",
                        "height": 180
                    }
                ).set_placement(
                    (title_x, title_y - 1650)
                )

                # ------------------------------------------------
                # GENERAL NOTES
                # ------------------------------------------------
                note_y = title_y - 2200

                for index, note in enumerate(drawing_notes):

                    msp.add_text(
                        note,
                        dxfattribs={
                            "layer": "STRUCTURAL-NOTES",
                            "height": 120
                        }
                    ).set_placement(
                        (title_x, note_y - index * 250)
                    )

                # ------------------------------------------------
                # WRITE DXF
                # ------------------------------------------------
                stream = io.StringIO()
                doc.write(stream)

                dxf_bytes = stream.getvalue().encode(
                    "utf-8"
                )

                st.session_state.drawing_data[
                    "dxf_generated"
                ] = True

                st.success(
                    "✅ DXF generated successfully."
                )

                st.download_button(
                    "⬇️ DOWNLOAD STRUCTURAL DXF",
                    data=dxf_bytes,
                    file_name=(
                        "RAZA_STRUCTURAL_DRAWING_BUILD12.dxf"
                    ),
                    mime="application/dxf"
                )

            except ImportError:

                st.error(
                    "ezdxf library not found. "
                    "Add ezdxf to requirements.txt."
                )

            except Exception as e:

                st.error(
                    "DXF generation error: "
                    + str(e)
                )

        # ----------------------------------------------------
        # DRAWING JSON
        # ----------------------------------------------------
        st.markdown("---")

        st.download_button(
            "⬇️ Download Drawing Data JSON",
            data=save_json(
                drawing_data,
                "drawing_data.json"
            ),
            file_name="drawing_data_BUILD12.json",
            mime="application/json"
        )

        # ----------------------------------------------------
        # ENGINEERING WARNING
        # ----------------------------------------------------
        st.markdown("---")

        st.warning(
            "⚠️ PRELIMINARY DRAWING: This automated drawing is "
            "generated from the current structural model. "
            "It must be checked against the approved architectural plan, "
            "structural analysis, RCC design, soil investigation and "
            "applicable Indian Standards before construction issue."
        )

        st.info(
            "BUILD 12 foundation is ready for the next stages: "
            "BBS → BOQ → Structural PDF Report → advanced DXF/DWG."
        )


# ============================================================
# FOOTER
# ============================================================
st.markdown("---")

st.caption(
    "RAZA STRUCTURAL AUTOMATION • BUILD 12 • "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.caption(
    "Engineering automation framework — final design/construction "
    "documents require qualified structural engineer review and approval."
        )
