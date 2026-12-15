import streamlit as st
import pandas as pd
import json
import math

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 10
# RAZA CONSULTANCY ASSOCIATES - SHIVPUR VARANASI
# ============================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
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
    "foundation_design": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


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


def bar_area(d):
    return math.pi * d * d / 4.0


def json_download(data, filename):
    return st.download_button(
        "⬇️ Download JSON",
        json.dumps(data, indent=2),
        file_name=filename,
        mime="application/json"
    )


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.sidebar.caption("RAZA CONSULTANCY ASSOCIATES")
st.sidebar.caption("SHIVPUR VARANASI")

module = st.sidebar.radio(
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

st.sidebar.divider()
st.sidebar.success("BUILD 10 ACTIVE")


# ============================================================
# DASHBOARD
# ============================================================

if module == "Dashboard":

    st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

    st.subheader("Architecture → Structure → Design → Drawing Automation")

    st.markdown("""
    **Current workflow**

    Architecture Plan  
    ↓  
    Project Data  
    ↓  
    Material Database  
    ↓  
    Load Engine  
    ↓  
    Structural Model  
    ↓  
    Analysis  
    ↓  
    RCC Beam Design  
    ↓  
    RCC Slab Design  
    ↓  
    RCC Column Design  
    ↓  
    **Foundation Design — BUILD 10**  
    ↓  
    Drawings / DXF / DWG  
    ↓  
    BOQ / BBS  
    ↓  
    Final Structural Report
    """)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Current Build", "10")
    c2.metric("RCC Modules", "3")
    c3.metric("Foundation", "ACTIVE")
    c4.metric("Outputs", "JSON")

    st.warning(
        "AI/prototype output is not the final safety authority. "
        "Engineer review and independent verification are required."
    )


# ============================================================
# NEW PROJECT
# ============================================================

elif module == "New Project":

    st.title("📁 BUILD 02 — New Project")

    p = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:

        project_name = st.text_input(
            "Project Name",
            p.get("project_name", "")
        )

        client = st.text_input(
            "Client",
            p.get("client", "")
        )

        location = st.text_input(
            "Location",
            p.get("location", "Varanasi")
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

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=50,
            value=int(p.get("storeys", 2))
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=10.0,
            value=float(p.get("floor_height", 3.0)),
            step=0.1
        )

    with c2:

        concrete_grade = st.selectbox(
            "Concrete Grade",
            list(CONCRETE.keys()),
            index=list(CONCRETE.keys()).index(
                p.get("concrete_grade", "M25")
            )
        )

        steel_grade = st.selectbox(
            "Reinforcement Grade",
            list(STEEL.keys()),
            index=list(STEEL.keys()).index(
                p.get("steel_grade", "Fe500")
            )
        )

        exposure = st.selectbox(
            "Exposure Condition",
            ["Mild", "Moderate", "Severe", "Very Severe", "Extreme"]
        )

        soil_type = st.selectbox(
            "Soil Type",
            [
                "Sand",
                "Sandy Soil",
                "Clay",
                "Silty Soil",
                "Rock",
                "Unknown"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=20.0,
            max_value=1000.0,
            value=float(p.get("sbc", 150.0))
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=float(p.get("water_table", 5.0))
        )

    foundation = st.selectbox(
        "Foundation Type",
        [
            "Isolated Footing",
            "Combined Footing",
            "Raft",
            "Pile Foundation",
            "To Be Decided"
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
            "Other"
        ]
    )

    if st.button("💾 Save Project", type="primary"):

        st.session_state.project = {
            "project_name": project_name,
            "client": client,
            "location": location,
            "building_use": building_use,
            "storeys": storeys,
            "floor_height": floor_height,
            "height": storeys * floor_height,
            "concrete_grade": concrete_grade,
            "steel_grade": steel_grade,
            "exposure": exposure,
            "soil_type": soil_type,
            "sbc": sbc,
            "water_table": water_table,
            "foundation": foundation,
            "seismic_zone": seismic_zone,
            "structural_system": structural_system
        }

        st.success("Project saved successfully.")


# ============================================================
# PROJECT SUMMARY
# ============================================================

elif module == "Project Summary":

    st.title("📋 Project Summary")

    if not st.session_state.project:
        st.info("No project data available.")
    else:

        st.dataframe(
            pd.DataFrame(
                list(st.session_state.project.items()),
                columns=["Parameter", "Value"]
            ),
            use_container_width=True,
            hide_index=True
        )

        json_download(
            st.session_state.project,
            "project_BUILD02.json"
        )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "Material Database":

    st.title("🧱 BUILD 03 — Material Database")

    st.subheader("Concrete")

    st.dataframe(
        pd.DataFrame(
            [
                {"Grade": k, "fck (MPa)": v}
                for k, v in CONCRETE.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Reinforcement")

    st.dataframe(
        pd.DataFrame(
            [
                {"Grade": k, "fy (MPa)": v}
                for k, v in STEEL.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Bar Area")

    dia = st.selectbox(
        "Diameter (mm)",
        BAR_DIAMETERS
    )

    n = st.number_input(
        "Number of bars",
        min_value=1,
        max_value=50,
        value=4
    )

    st.metric(
        "Ast",
        f"{n * bar_area(dia):.2f} mm²"
    )

    st.caption(
        "Reference framework: IS 456 and IS 1786."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "Load Engine":

    st.title("⚖️ BUILD 04 — Load Engine")

    c1, c2 = st.columns(2)

    with c1:

        slab_t = st.number_input(
            "Slab Thickness (mm)",
            min_value=75.0,
            value=150.0
        )

        concrete_weight = st.number_input(
            "Concrete Unit Weight (kN/m³)",
            value=25.0
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            value=1.0
        )

        ceiling = st.number_input(
            "Ceiling / Plaster (kN/m²)",
            value=0.5
        )

    with c2:

        live_load = st.number_input(
            "Live Load (kN/m²)",
            value=2.0
        )

        wall_t = st.number_input(
            "Wall Thickness (m)",
            value=0.23
        )

        wall_h = st.number_input(
            "Wall Height (m)",
            value=3.0
        )

        wall_density = st.number_input(
            "Wall Density (kN/m³)",
            value=20.0
        )

    slab_self = slab_t / 1000 * concrete_weight

    wall_load = wall_t * wall_h * wall_density

    dead_area = (
        slab_self +
        floor_finish +
        ceiling
    )

    st.dataframe(
        pd.DataFrame({
            "Component": [
                "Slab",
                "Floor Finish",
                "Ceiling",
                "Wall",
                "Live Load"
            ],
            "Load": [
                slab_self,
                floor_finish,
                ceiling,
                wall_load,
                live_load
            ]
        }),
        use_container_width=True,
        hide_index=True
    )

    st.session_state.load_data = {
        "slab_self": slab_self,
        "floor_finish": floor_finish,
        "ceiling": ceiling,
        "wall_load": wall_load,
        "live_load": live_load,
        "dead_load_area": dead_area
    }

    json_download(
        st.session_state.load_data,
        "load_data_BUILD04.json"
    )


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "Structural Model":

    st.title("🏢 BUILD 05 — Structural Model")

    p = st.session_state.project

    storeys = int(p.get("storeys", 2))
    floor_height = float(p.get("floor_height", 3.0))

    c1, c2 = st.columns(2)

    with c1:

        nx = st.number_input(
            "X Grid Count",
            min_value=2,
            max_value=20,
            value=4
        )

        ny = st.number_input(
            "Y Grid Count",
            min_value=2,
            max_value=20,
            value=4
        )

        sx = st.number_input(
            "X Grid Spacing (m)",
            min_value=1.0,
            value=4.0
        )

    with c2:

        sy = st.number_input(
            "Y Grid Spacing (m)",
            min_value=1.0,
            value=4.0
        )

        col_b = st.number_input(
            "Column Width (mm)",
            value=300.0
        )

        col_d = st.number_input(
            "Column Depth (mm)",
            value=300.0
        )

    beam_b = st.number_input(
        "Beam Width (mm)",
        value=230.0
    )

    beam_d = st.number_input(
        "Beam Depth (mm)",
        value=450.0
    )

    slab_t = st.number_input(
        "Slab Thickness (mm)",
        value=150.0
    )

    if st.button("Generate Structural Model", type="primary"):

        nodes = []
        node_id = 1

        for level in range(storeys + 1):

            for iy in range(ny):

                for ix in range(nx):

                    nodes.append({
                        "id": node_id,
                        "x": ix * sx,
                        "y": iy * sy,
                        "z": level * floor_height,
                        "level": level
                    })

                    node_id += 1

        columns = []
        cid = 1

        for level in range(storeys):

            base = level * nx * ny
            upper = (level + 1) * nx * ny

            for i in range(nx * ny):

                columns.append({
                    "id": f"C{cid}",
                    "i": base + i + 1,
                    "j": upper + i + 1
                })

                cid += 1

        beams = []
        bid = 1

        for level in range(1, storeys + 1):

            base = level * nx * ny

            for iy in range(ny):

                for ix in range(nx - 1):

                    n1 = base + iy * nx + ix + 1
                    n2 = n1 + 1

                    beams.append({
                        "id": f"BX{bid}",
                        "i": n1,
                        "j": n2,
                        "level": level
                    })

                    bid += 1

            for ix in range(nx):

                for iy in range(ny - 1):

                    n1 = base + iy * nx + ix + 1
                    n2 = n1 + nx

                    beams.append({
                        "id": f"BY{bid}",
                        "i": n1,
                        "j": n2,
                        "level": level
                    })

                    bid += 1

        st.session_state.structural_model = {
            "nodes": nodes,
            "columns": columns,
            "beams": beams,
            "storeys": storeys,
            "column_b": col_b,
            "column_d": col_d,
            "beam_b": beam_b,
            "beam_d": beam_d,
            "slab_t": slab_t
        }

        st.success("Structural model generated.")

    if st.session_state.structural_model:

        m = st.session_state.structural_model

        a, b, c = st.columns(3)

        a.metric("Nodes", len(m["nodes"]))
        b.metric("Columns", len(m["columns"]))
        c.metric("Beams", len(m["beams"]))

        json_download(
            m,
            "structural_model_BUILD05.json"
        )


# ============================================================
# ANALYSIS ENGINE
# ============================================================

elif module == "Analysis Engine":

    st.title("📐 BUILD 06 — Analysis Engine")

    load = st.session_state.load_data
    p = st.session_state.project

    if not load:
        st.warning("Run Load Engine first.")
    else:

        span = st.number_input(
            "Design Beam Span (m)",
            min_value=1.0,
            value=4.0
        )

        tributary_width = st.number_input(
            "Tributary Width (m)",
            min_value=0.5,
            value=4.0
        )

        extra_beam_load = st.number_input(
            "Beam Load (kN/m)",
            min_value=0.0,
            value=5.0
        )

        floors = int(p.get("storeys", 2))

        dead = load.get("dead_load_area", 4.0)
        live = load.get("live_load", 2.0)

        w = (
            (dead + live) *
            tributary_width +
            extra_beam_load
        )

        reaction = w * span / 2
        vmax = reaction
        mmax = w * span ** 2 / 8

        pu = reaction * floors

        st.subheader("Analysis Results")

        a, b, c, d = st.columns(4)

        a.metric("w", f"{w:.2f} kN/m")
        b.metric("Vmax", f"{vmax:.2f} kN")
        c.metric("Mmax", f"{mmax:.2f} kN·m")
        d.metric("Column Pu", f"{pu:.2f} kN")

        st.session_state.analysis_results = {
            "beam_load": w,
            "vmax": vmax,
            "mmax": mmax,
            "beam_reaction": reaction,
            "column_axial": pu
        }

        json_download(
            st.session_state.analysis_results,
            "analysis_results_BUILD06.json"
        )

        st.warning(
            "BUILD 06 is a preliminary gravity-analysis framework, "
            "not a full FEM/seismic/P-Delta solver."
        )


# ============================================================
# RCC BEAM DESIGN
# ============================================================

elif module == "RCC Beam Design":

    st.title("🟫 BUILD 07 — RCC Beam Design")

    p = st.session_state.project
    analysis = st.session_state.analysis_results

    fck = CONCRETE.get(
        p.get("concrete_grade", "M25"),
        25
    )

    fy = STEEL.get(
        p.get("steel_grade", "Fe500"),
        500
    )

    b = st.number_input(
        "Beam Width (mm)",
        value=230.0
    )

    D = st.number_input(
        "Beam Depth (mm)",
        value=450.0
    )

    cover = st.number_input(
        "Cover (mm)",
        value=30.0
    )

    dia = st.selectbox(
        "Main Bar Diameter",
        [12, 16, 20, 25, 28, 32]
    )

    Mu = st.number_input(
        "Mu (kN·m)",
        value=float(
            analysis.get("mmax", 50)
        )
    )

    Vu = st.number_input(
        "Vu (kN)",
        value=float(
            analysis.get("vmax", 50)
        )
    )

    d = D - cover - 8 - dia / 2

    Ast_req = (
        Mu * 1e6 /
        (0.87 * fy * 0.9 * d)
    )

    Ast_min = 0.85 * b * d / fy

    Ast = max(Ast_req, Ast_min)

    n = max(
        2,
        math.ceil(
            Ast / bar_area(dia)
        )
    )

    Ast_prov = n * bar_area(dia)

    st.metric(
        "Required Ast",
        f"{Ast:.0f} mm²"
    )

    st.metric(
        "Provided",
        f"{n} - Ø{dia} = {Ast_prov:.0f} mm²"
    )

    status = "PASS" if Ast_prov >= Ast else "REVIEW"

    if status == "PASS":
        st.success("Preliminary beam flexure: PASS")
    else:
        st.warning("Preliminary beam flexure: REVIEW")

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "Mu": Mu,
        "Vu": Vu,
        "Ast_required": Ast,
        "Ast_provided": Ast_prov,
        "bars": f"{n}-Ø{dia}",
        "status": status
    }

    json_download(
        st.session_state.beam_design,
        "RCC_beam_design_BUILD07.json"
    )


# ============================================================
# RCC SLAB DESIGN
# ============================================================

elif module == "RCC Slab Design":

    st.title("🟦 BUILD 08 — RCC Slab Design")

    p = st.session_state.project

    fck = CONCRETE.get(
        p.get("concrete_grade", "M25"),
        25
    )

    fy = STEEL.get(
        p.get("steel_grade", "Fe500"),
        500
    )

    c1, c2 = st.columns(2)

    with c1:

        Lx = st.number_input(
            "Short Span Lx (m)",
            value=4.0
        )

        Ly = st.number_input(
            "Long Span Ly (m)",
            value=5.0
        )

        t = st.number_input(
            "Thickness (mm)",
            value=150.0
        )

    with c2:

        cover = st.number_input(
            "Cover (mm)",
            value=20.0
        )

        dia = st.selectbox(
            "Main Bar",
            [8, 10, 12, 16]
        )

        live = st.number_input(
            "Live Load (kN/m²)",
            value=2.0
        )

    slab_type = (
        "One-way"
        if Ly / Lx >= 2
        else "Two-way"
    )

    self_weight = t / 1000 * 25

    service = (
        self_weight +
        1.0 +
        0.5 +
        live
    )

    factored = 1.5 * service

    d = t - cover - dia / 2

    Mx = factored * Lx ** 2 / 8

    My = (
        0.25 * Mx
        if slab_type == "One-way"
        else factored * Ly ** 2 / 8
    )

    Astx = max(
        Mx * 1e6 / (0.87 * fy * 0.9 * d),
        0.0012 * 1000 * t
    )

    Asty = max(
        My * 1e6 / (0.87 * fy * 0.9 * d),
        0.0012 * 1000 * t
    )

    sx = min(
        300,
        max(
            75,
            1000 * bar_area(dia) / Astx
        )
    )

    sy = min(
        300,
        max(
            75,
            1000 * bar_area(dia) / Asty
        )
    )

    st.info(f"Slab Type: {slab_type}")

    st.dataframe(
        pd.DataFrame({
            "Direction": ["X", "Y"],
            "Moment": [Mx, My],
            "Ast": [Astx, Asty],
            "Bar": [f"Ø{dia}", f"Ø{dia}"],
            "Spacing": [sx, sy]
        }),
        use_container_width=True,
        hide_index=True
    )

    st.session_state.slab_design = {
        "Lx": Lx,
        "Ly": Ly,
        "thickness": t,
        "type": slab_type,
        "Mx": Mx,
        "My": My,
        "Astx": Astx,
        "Asty": Asty,
        "spacing_x": sx,
        "spacing_y": sy
    }

    json_download(
        st.session_state.slab_design,
        "RCC_slab_design_BUILD08.json"
    )


# ============================================================
# RCC COLUMN DESIGN
# ============================================================

elif module == "RCC Column Design":

    st.title("🟥 BUILD 09 — RCC Column Design")

    p = st.session_state.project
    analysis = st.session_state.analysis_results

    fck = CONCRETE.get(
        p.get("concrete_grade", "M25"),
        25
    )

    fy = STEEL.get(
        p.get("steel_grade", "Fe500"),
        500
    )

    c1, c2 = st.columns(2)

    with c1:

        b = st.number_input(
            "Column Width b (mm)",
            value=300.0
        )

    with c2:

        D = st.number_input(
            "Column Depth D (mm)",
            value=300.0
        )

    cover = st.number_input(
        "Clear Cover (mm)",
        value=40.0
    )

    tie_dia = st.selectbox(
        "Tie Diameter",
        [8, 10, 12]
    )

    main_dia = st.selectbox(
        "Trial Main Bar",
        [12, 16, 20, 25, 28, 32],
        index=2
    )

    Pu = st.number_input(
        "Pu (kN)",
        value=float(
            analysis.get(
                "column_axial",
                500
            )
        )
    )

    Mux = st.number_input(
        "Mux (kN·m)",
        value=20.0
    )

    Muy = st.number_input(
        "Muy (kN·m)",
        value=20.0
    )

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    denominator = 0.67 * fy - 0.4 * fck

    Ast_axial = max(
        0,
        (
            Pu * 1000 -
            0.4 * fck * Ag
        ) / denominator
    )

    Ast_req = max(
        Ast_min,
        Ast_axial
    )

    selected = None

    for n in range(4, 25):

        Ast = n * bar_area(main_dia)

        pct = Ast / Ag * 100

        if (
            Ast >= Ast_req
            and
            0.8 <= pct <= 6.0
        ):

            selected = {
                "bars": n,
                "dia": main_dia,
                "Ast": Ast,
                "steel_percent": pct
            }

            break

    Mux_cap = (
        0.15 *
        fck *
        b *
        D *
        D /
        1e6
    )

    Muy_cap = (
        0.15 *
        fck *
        D *
        b *
        b /
        1e6
    )

    rx = Mux / Mux_cap if Mux_cap else 999
    ry = Muy / Muy_cap if Muy_cap else 999

    interaction = rx ** 1.5 + ry ** 1.5

    tie_spacing = min(
        16 * main_dia,
        300,
        b,
        D
    )

    st.subheader("Column Result")

    a, c, d = st.columns(3)

    a.metric(
        "Ast Required",
        f"{Ast_req:.0f} mm²"
    )

    c.metric(
        "Ast Minimum",
        f"{Ast_min:.0f} mm²"
    )

    d.metric(
        "Interaction",
        f"{interaction:.3f}"
    )

    if selected:

        st.success(
            f"Preliminary reinforcement: "
            f"{selected['bars']} - Ø{selected['dia']}"
        )

        st.write(
            f"Provided Ast = {selected['Ast']:.0f} mm²"
        )

        st.write(
            f"Steel ratio = {selected['steel_percent']:.2f}%"
        )

    else:

        st.warning(
            "No suitable reinforcement found."
        )

    status = (
        "PASS"
        if selected and interaction <= 1
        else "REVIEW"
    )

    if status == "PASS":
        st.success("PRELIMINARY COLUMN DESIGN: PASS")
    else:
        st.warning("PRELIMINARY COLUMN DESIGN: REVIEW")

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "fck": fck,
        "fy": fy,
        "Pu": Pu,
        "Mux": Mux,
        "Muy": Muy,
        "Ag": Ag,
        "Ast_min": Ast_min,
        "Ast_required": Ast_req,
        "reinforcement": selected,
        "tie_diameter": tie_dia,
        "tie_spacing": tie_spacing,
        "interaction": interaction,
        "status": status
    }

    json_download(
        st.session_state.column_design,
        "RCC_column_design_BUILD09.json"
    )

    st.warning(
        "Biaxial interaction shown here is a preliminary "
        "screening framework, not a validated interaction diagram."
    )


# ============================================================
# BUILD 10 — FOUNDATION DESIGN
# ============================================================

elif module == "Foundation Design":

    st.title("🟩 BUILD 10 — Foundation Design Engine")

    st.subheader(
        "Isolated Footing — Preliminary Design"
    )

    p = st.session_state.project
    analysis = st.session_state.analysis_results

    # --------------------------------------------------------
    # MATERIAL
    # --------------------------------------------------------

    fck = CONCRETE.get(
        p.get("concrete_grade", "M25"),
        25
    )

    fy = STEEL.get(
        p.get("steel_grade", "Fe500"),
        500
    )

    default_sbc = float(
        p.get("sbc", 150.0)
    )

    # --------------------------------------------------------
    # COLUMN DATA
    # --------------------------------------------------------

    st.subheader("1. Column / Foundation Load")

    c1, c2, c3 = st.columns(3)

    with c1:

        Pu_service = st.number_input(
            "Service Column Load Pu (kN)",
            min_value=0.0,
            value=float(
                analysis.get(
                    "column_axial",
                    500.0
                )
            ),
            step=10.0
        )

    with c2:

        Pu_factored = st.number_input(
            "Factored Column Load Pu (kN)",
            min_value=0.0,
            value=float(
                analysis.get(
                    "column_axial",
                    500.0
                ) * 1.5
            ),
            step=10.0
        )

    with c3:

        column_size = st.number_input(
            "Column Size (mm)",
            min_value=200.0,
            max_value=1000.0,
            value=300.0,
            step=25.0
        )

    # --------------------------------------------------------
    # SOIL
    # --------------------------------------------------------

    st.subheader("2. Soil Parameters")

    c1, c2, c3 = st.columns(3)

    with c1:

        sbc = st.number_input(
            "Safe Bearing Capacity SBC (kN/m²)",
            min_value=20.0,
            max_value=1000.0,
            value=default_sbc,
            step=10.0
        )

    with c2:

        soil_factor = st.number_input(
            "Foundation Load Allowance (%)",
            min_value=0.0,
            max_value=30.0,
            value=10.0,
            step=1.0
        )

    with c3:

        water_depth = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            max_value=100.0,
            value=float(
                p.get("water_table", 5.0)
            ),
            step=0.5
        )

    # --------------------------------------------------------
    # MOMENTS
    # --------------------------------------------------------

    st.subheader("3. Foundation Actions")

    c1, c2, c3 = st.columns(3)

    with c1:

        Mx = st.number_input(
            "Mx at Foundation (kN·m)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

    with c2:

        My = st.number_input(
            "My at Foundation (kN·m)",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

    with c3:

        footing_type = st.selectbox(
            "Footing Type",
            [
                "Isolated Square",
                "Isolated Rectangular"
            ]
        )

    # --------------------------------------------------------
    # PRELIMINARY AREA
    # --------------------------------------------------------

    load_allowance = (
        1.0 +
        soil_factor / 100.0
    )

    design_service_load = (
        Pu_service *
        load_allowance
    )

    required_area = (
        design_service_load /
        sbc
        if sbc > 0
        else 9999
    )

    # Add practical margin to selected area
    practical_area = max(
        required_area,
        1.0
    )

    side_required = math.sqrt(
        practical_area
    )

    # User-selected footing dimensions
    st.subheader("4. Footing Dimensions")

    c1, c2, c3 = st.columns(3)

    with c1:

        footing_L = st.number_input(
            "Footing Length L (m)",
            min_value=0.6,
            max_value=10.0,
            value=max(
                1.5,
                math.ceil(
                    side_required * 2
                ) / 2
            ),
            step=0.1
        )

    with c2:

        footing_B = st.number_input(
            "Footing Width B (m)",
            min_value=0.6,
            max_value=10.0,
            value=max(
                1.5,
                math.ceil(
                    side_required * 2
                ) / 2
            ),
            step=0.1
        )

    with c3:

        footing_D = st.number_input(
            "Overall Footing Depth (mm)",
            min_value=200.0,
            max_value=1000.0,
            value=450.0,
            step=25.0
        )

    footing_area = (
        footing_L *
        footing_B
    )

    # --------------------------------------------------------
    # SOIL PRESSURE
    # --------------------------------------------------------

    q_service = (
        design_service_load /
        footing_area
    )

    # Approximate factored pressure
    q_factored = (
        Pu_factored /
        footing_area
    )

    # --------------------------------------------------------
    # ECCENTRICITY
    # --------------------------------------------------------

    ex = (
        My /
        Pu_service
        if Pu_service > 0
        else 0
    )

    ey = (
        Mx /
        Pu_service
        if Pu_service > 0
        else 0
    )

    # Approximate extreme pressure for rectangular footing:
    # q = P/A (1 ± 6e/L ± 6e/B)

    q_max = (
        q_service *
        (
            1 +
            6 * ex / footing_L +
            6 * ey / footing_B
        )
    )

    q_min = (
        q_service *
        (
            1 -
            6 * ex / footing_L -
            6 * ey / footing_B
        )
    )

    # --------------------------------------------------------
    # PROJECTION
    # --------------------------------------------------------

    projection_x = (
        footing_L -
        column_size / 1000.0
    ) / 2

    projection_y = (
        footing_B -
        column_size / 1000.0
    ) / 2

    # --------------------------------------------------------
    # EFFECTIVE DEPTH
    # --------------------------------------------------------

    cover = st.number_input(
        "Footing Clear Cover (mm)",
        min_value=40.0,
        max_value=100.0,
        value=50.0,
        step=5.0
    )

    main_bar = st.selectbox(
        "Footing Main Bar Diameter (mm)",
        [10, 12, 16, 20, 25],
        index=2
    )

    effective_d = (
        footing_D -
        cover -
        main_bar / 2
    )

    # --------------------------------------------------------
    # FLEXURAL MOMENT
    # --------------------------------------------------------

    # Preliminary cantilever strip approximation
    Mu_x = (
        q_factored *
        footing_B *
        projection_x ** 2 /
        2
    )

    Mu_y = (
        q_factored *
        footing_L *
        projection_y ** 2 /
        2
    )

    # --------------------------------------------------------
    # FLEXURAL STEEL
    # --------------------------------------------------------

    Ast_x_req = (
        Mu_x * 1e6 /
        (
            0.87 *
            fy *
            0.9 *
            effective_d
        )
        if effective_d > 0
        else 999999
    )

    Ast_y_req = (
        Mu_y * 1e6 /
        (
            0.87 *
            fy *
            0.9 *
            effective_d
        )
        if effective_d > 0
        else 999999
    )

    # Preliminary minimum steel
    Ast_min = (
        0.0012 *
        1000 *
        footing_D
    )

    Ast_x = max(
        Ast_x_req,
        Ast_min
    )

    Ast_y = max(
        Ast_y_req,
        Ast_min
    )

    # --------------------------------------------------------
    # BAR SPACING
    # --------------------------------------------------------

    spacing_x = (
        1000 *
        bar_area(main_bar) /
        Ast_x
    )

    spacing_y = (
        1000 *
        bar_area(main_bar) /
        Ast_y
    )

    spacing_x = min(
        300,
        max(
            75,
            spacing_x
        )
    )

    spacing_y = min(
        300,
        max(
            75,
            spacing_y
        )
    )

    # --------------------------------------------------------
    # ONE-WAY SHEAR SCREENING
    # --------------------------------------------------------

    d_m = effective_d / 1000.0

    critical_x = (
        projection_x -
        d_m
    )

    critical_y = (
        projection_y -
        d_m
    )

    Vu_x = max(
        0,
        q_factored *
        footing_B *
        critical_x
    )

    Vu_y = max(
        0,
        q_factored *
        footing_L *
        critical_y
    )

    shear_area_x = (
        footing_B * 1000 *
        effective_d
    )

    shear_stress_x = (
        Vu_x * 1000 /
        shear_area_x
        if shear_area_x > 0
        else 999
    )

    shear_area_y = (
        footing_L * 1000 *
        effective_d
    )

    shear_stress_y = (
        Vu_y * 1000 /
        shear_area_y
        if shear_area_y > 0
        else 999
    )

    # Conservative preliminary screening limit.
    # Final tau_c must come from validated IS 456 table/
    # reinforcement percentage calculation.

    tau_screen = 0.25

    shear_x_status = (
        "PASS"
        if shear_stress_x <= tau_screen
        else "REVIEW"
    )

    shear_y_status = (
        "PASS"
        if shear_stress_y <= tau_screen
        else "REVIEW"
    )

    # --------------------------------------------------------
    # PUNCHING SHEAR SCREENING
    # --------------------------------------------------------

    # Critical perimeter at d/2 from column face
    c = column_size / 1000.0

    u = 4 * (
        c + d_m
    )

    critical_area = (
        c + d_m
    ) ** 2

    punching_load = max(
        0,
        Pu_factored -
        q_factored *
        critical_area
    )

    punching_stress = (
        punching_load * 1000 /
        (
            u *
            1000 *
            effective_d
        )
        if u > 0 and effective_d > 0
        else 999
    )

    punching_screen_limit = 0.25

    punching_status = (
        "PASS"
        if punching_stress <= punching_screen_limit
        else "REVIEW"
    )

    # --------------------------------------------------------
    # BEARING / AREA CHECK
    # --------------------------------------------------------

    area_status = (
        "PASS"
        if footing_area >= required_area
        else "REVIEW"
    )

    pressure_status = (
        "PASS"
        if q_max <= sbc and q_min >= 0
        else "REVIEW"
    )

    # --------------------------------------------------------
    # OVERALL STATUS
    # --------------------------------------------------------

    statuses = [
        area_status,
        pressure_status,
        shear_x_status,
        shear_y_status,
        punching_status
    ]

    overall = (
        "PASS"
        if all(x == "PASS" for x in statuses)
        else "REVIEW"
    )

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    st.subheader("5. Foundation Area")

    a, b, c, d = st.columns(4)

    a.metric(
        "Required Area",
        f"{required_area:.2f} m²"
    )

    b.metric(
        "Provided Area",
        f"{footing_area:.2f} m²"
    )

    c.metric(
        "SBC",
        f"{sbc:.0f} kN/m²"
    )

    d.metric(
        "Service Pressure",
        f"{q_service:.1f} kN/m²"
    )

    st.subheader("6. Soil Pressure")

    pressure_df = pd.DataFrame({
        "Parameter": [
            "q service",
            "q factored",
            "q max",
            "q min",
            "Eccentricity X",
            "Eccentricity Y"
        ],
        "Value": [
            f"{q_service:.2f} kN/m²",
            f"{q_factored:.2f} kN/m²",
            f"{q_max:.2f} kN/m²",
            f"{q_min:.2f} kN/m²",
            f"{ex:.3f} m",
            f"{ey:.3f} m"
        ]
    })

    st.dataframe(
        pressure_df,
        use_container_width=True,
        hide_index=True
    )

    if pressure_status == "PASS":
        st.success("Bearing pressure screening: PASS")
    else:
        st.warning(
            "Bearing pressure / eccentricity: REVIEW"
        )

    st.subheader("7. Footing Flexure")

    flexure_df = pd.DataFrame({
        "Direction": ["X", "Y"],
        "Projection (m)": [
            projection_x,
            projection_y
        ],
        "Mu (kN·m)": [
            Mu_x,
            Mu_y
        ],
        "Required Ast (mm²/m)": [
            Ast_x,
            Ast_y
        ],
        "Bar": [
            f"Ø{main_bar}",
            f"Ø{main_bar}"
        ],
        "Spacing (mm)": [
            round(spacing_x),
            round(spacing_y)
        ]
    })

    st.dataframe(
        flexure_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("8. One-Way Shear")

    shear_df = pd.DataFrame({
        "Direction": ["X", "Y"],
        "Vu (kN)": [
            Vu_x,
            Vu_y
        ],
        "Shear Stress (N/mm²)": [
            shear_stress_x,
            shear_stress_y
        ],
        "Screen Limit": [
            tau_screen,
            tau_screen
        ],
        "Status": [
            shear_x_status,
            shear_y_status
        ]
    })

    st.dataframe(
        shear_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("9. Punching Shear")

    a, b, c = st.columns(3)

    a.metric(
        "Critical Perimeter",
        f"{u:.2f} m"
    )

    b.metric(
        "Punching Stress",
        f"{punching_stress:.3f} N/mm²"
    )

    c.metric(
        "Status",
        punching_status
    )

    st.subheader("10. Foundation Reinforcement")

    st.success(
        f"Bottom reinforcement X: "
        f"Ø{main_bar} @ {round(spacing_x)} mm c/c"
    )

    st.success(
        f"Bottom reinforcement Y: "
        f"Ø{main_bar} @ {round(spacing_y)} mm c/c"
    )

    st.subheader("11. Overall Foundation Status")

    if overall == "PASS":

        st.success(
            "🟢 PRELIMINARY ISOLATED FOOTING DESIGN: PASS"
        )

    else:

        st.warning(
            "🟠 PRELIMINARY ISOLATED FOOTING DESIGN: REVIEW REQUIRED"
        )

    # --------------------------------------------------------
    # FOUNDATION DESIGN DATA
    # --------------------------------------------------------

    foundation_data = {

        "build": "BUILD 10",

        "foundation_type": footing_type,

        "project": p,

        "materials": {
            "concrete": p.get(
                "concrete_grade",
                "M25"
            ),
            "fck_MPa": fck,
            "steel": p.get(
                "steel_grade",
                "Fe500"
            ),
            "fy_MPa": fy
        },

        "column": {
            "size_mm": column_size,
            "service_load_kN": Pu_service,
            "factored_load_kN": Pu_factored,
            "Mx_kNm": Mx,
            "My_kNm": My
        },

        "soil": {
            "SBC_kNm2": sbc,
            "soil_type": p.get(
                "soil_type",
                "Unknown"
            ),
            "water_table_depth_m": water_depth
        },

        "footing": {
            "length_m": footing_L,
            "width_m": footing_B,
            "depth_mm": footing_D,
            "area_m2": footing_area,
            "required_area_m2": required_area,
            "cover_mm": cover
        },

        "pressure": {
            "service_kNm2": q_service,
            "factored_kNm2": q_factored,
            "maximum_kNm2": q_max,
            "minimum_kNm2": q_min,
            "eccentricity_x_m": ex,
            "eccentricity_y_m": ey
        },

        "flexure": {
            "Mu_x_kNm": Mu_x,
            "Mu_y_kNm": Mu_y,
            "Ast_x_mm2_per_m": Ast_x,
            "Ast_y_mm2_per_m": Ast_y,
            "bar_diameter_mm": main_bar,
            "spacing_x_mm": spacing_x,
            "spacing_y_mm": spacing_y
        },

        "one_way_shear": {
            "Vu_x_kN": Vu_x,
            "Vu_y_kN": Vu_y,
            "stress_x": shear_stress_x,
            "stress_y": shear_stress_y,
            "status_x": shear_x_status,
            "status_y": shear_y_status
        },

        "punching": {
            "perimeter_m": u,
            "stress_Nmm2": punching_stress,
            "status": punching_status
        },

        "status": overall,

        "engineering_note": (
            "Preliminary isolated footing framework only. "
            "Final foundation design requires verified "
            "geotechnical parameters, settlement, "
            "eccentricity, groundwater, seismic/wind effects, "
            "and applicable IS code verification."
        )
    }

    st.session_state.foundation_design = foundation_data

    json_download(
        foundation_data,
        "foundation_design_BUILD10.json"
    )

    st.warning(
        "⚠️ This module is a preliminary design framework. "
        "Do not issue construction drawings from this result "
        "without independent structural/geotechnical verification."
    )


# ============================================================
# DRAWINGS
# ============================================================

elif module == "Drawings":

    st.title("📐 Structural Drawings")

    st.info(
        "Drawing automation will be connected after the "
        "core RCC + Foundation design engines."
    )

    st.markdown("""
    Planned outputs:

    - Structural Notes
    - Grid / Setting Out
    - Foundation Layout
    - Footing Schedule
    - Column Layout
    - Column Schedule
    - Beam Layout
    - Beam Schedule
    - Slab Reinforcement
    - Staircase
    - Sections
    - DXF
    - DWG
    """)


# ============================================================
# BOQ / BBS
# ============================================================

elif module == "BOQ / BBS":

    st.title("📊 BOQ / BBS")

    st.info(
        "BOQ/BBS automation will be connected after "
        "the design and drawing database is complete."
    )

    st.markdown("""
    Planned:

    Concrete quantity
    Reinforcement quantity
    Formwork
    Bar Mark
    Diameter
    Number
    Cutting Length
    Total Length
    Unit Weight
    Total Steel Weight
    Floor-wise BOQ
    """)


# ============================================================
# REPORTS
# ============================================================

elif module == "Reports":

    st.title("📄 Structural Report")

    st.info(
        "Professional PDF report generator will be connected "
        "after the design modules are validated."
    )

    st.markdown("""
    Final report structure:

    RAZA CONSULTANCY ASSOCIATES
    SHIVPUR VARANASI

    1. Project Information
    2. Design Basis
    3. Applicable Codes
    4. Materials
    5. Loads
    6. Structural Model
    7. Analysis
    8. Beam Design
    9. Slab Design
    10. Column Design
    11. Foundation Design
    12. Safety Checks
    13. Drawings Index
    14. BOQ / BBS
    15. Engineer Review / Approval
    """)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI | "
    "BUILD 10"
        )
