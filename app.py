import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
import os
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 23 - ARCHITECTURE PLAN UPLOAD & MANAGEMENT
# RAZA CONSULTANCY ASSOCIATES - SHIVPUR VARANASI
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)

# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_KEYS = {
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
    "bbs_data": {},
    "boq_data": {},
    "dxf_data": {},
    "drawing_sheets": {},
    "drawing_package": {},
    "model_drawings": {},
    "graphical_drawings": {},
    "architecture_plan": {}
}

for key, value in DEFAULT_KEYS.items():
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


def bar_area(d):
    d = safe_float(d)
    return math.pi * d * d / 4.0


def project_name():
    return st.session_state.project.get(
        "Project Name", "RAZA Structural Project"
    )


def client_name():
    return st.session_state.project.get(
        "Client", "RAZA CONSULTANCY ASSOCIATES"
    )


def location_name():
    return st.session_state.project.get(
        "Location", "Shivpur, Varanasi"
    )


def download_json(data, filename):
    return json.dumps(
        data,
        indent=2,
        default=str
    ).encode("utf-8")


def file_size_kb(uploaded_file):
    try:
        return round(uploaded_file.size / 1024, 2)
    except Exception:
        return 0.0


# ============================================================
# HEADER
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.markdown(
    """
    **Architecture → Structural Model → Analysis → RCC Design
    → Foundation → Drawings → BBS → BOQ → Final Report**
    """
)

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

MODULES = [
    "🏠 BUILD 23 — Architecture Plan",
    "📊 Dashboard",
    "📁 Project",
    "🧱 Material Database",
    "⚖️ Load Engine",
    "🏗️ Structural Model",
    "📐 Analysis Engine",
    "🔩 RCC Beam Design",
    "🟫 RCC Slab Design",
    "🏢 RCC Column Design",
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
    "🏢 BUILD 21 — CAD Drawing",
    "📚 BUILD 22 — Drawing Package"
]

module = st.sidebar.radio(
    "Select Module",
    MODULES
)

st.sidebar.divider()
st.sidebar.caption("BUILD 23")
st.sidebar.caption("Architecture Plan Input Layer")


# ============================================================
# BUILD 23
# ARCHITECTURE PLAN UPLOAD & MANAGEMENT
# ============================================================

if module == "🏠 BUILD 23 — Architecture Plan":

    st.header("🏠 Architecture Plan Upload & Management")

    st.info(
        "Architecture plan is the starting input for the structural "
        "automation workflow. Upload the original architectural plan "
        "before generating the structural model."
    )

    # --------------------------------------------------------
    # PROJECT CONNECTION
    # --------------------------------------------------------

    st.subheader("1️⃣ Project Connection")

    p_name = st.text_input(
        "Project Name",
        value=project_name()
    )

    p_client = st.text_input(
        "Client",
        value=client_name()
    )

    p_location = st.text_input(
        "Location",
        value=location_name()
    )

    st.session_state.project["Project Name"] = p_name
    st.session_state.project["Client"] = p_client
    st.session_state.project["Location"] = p_location

    st.divider()

    # --------------------------------------------------------
    # FILE UPLOAD
    # --------------------------------------------------------

    st.subheader("2️⃣ Upload Architecture Plan")

    uploaded = st.file_uploader(
        "Upload Architecture Plan",
        type=[
            "pdf",
            "png",
            "jpg",
            "jpeg",
            "dxf",
            "dwg"
        ],
        help=(
            "Recommended: PDF, PNG/JPG or DXF. "
            "DXF is preferred for CAD geometry extraction."
        )
    )

    if uploaded is not None:

        file_name = uploaded.name
        extension = os.path.splitext(
            file_name
        )[1].lower().replace(".", "")

        plan_info = {
            "file_name": file_name,
            "file_type": extension.upper(),
            "file_size_kb": file_size_kb(uploaded),
            "uploaded_at": datetime.now().isoformat(),
            "project_name": p_name,
            "client": p_client,
            "location": p_location,
            "status": "UPLOADED",
            "engineer_approval": "PENDING",
            "geometry_extraction": "PENDING",
            "structural_conversion": "PENDING"
        }

        # Store metadata
        st.session_state.architecture_plan = plan_info

        st.success(
            f"Architecture plan uploaded successfully: {file_name}"
        )

        # ----------------------------------------------------
        # FILE INFORMATION
        # ----------------------------------------------------

        st.subheader("3️⃣ Plan Information")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "File Type",
            extension.upper()
        )

        c2.metric(
            "File Size",
            f"{file_size_kb(uploaded)} KB"
        )

        c3.metric(
            "Status",
            "UPLOADED"
        )

        c4.metric(
            "Approval",
            "PENDING"
        )

        # ----------------------------------------------------
        # IMAGE PREVIEW
        # ----------------------------------------------------

        if extension in ["png", "jpg", "jpeg"]:

            st.subheader("4️⃣ Architecture Plan Preview")

            st.image(
                uploaded,
                caption=file_name,
                use_container_width=True
            )

        elif extension == "pdf":

            st.subheader("4️⃣ PDF Architecture Plan")

            st.success(
                "PDF received successfully."
            )

            st.caption(
                "PDF preview/extraction engine will be connected "
                "to the geometry-reader layer in the next stage."
            )

            st.download_button(
                "⬇️ Download Uploaded PDF",
                data=uploaded.getvalue(),
                file_name=file_name,
                mime="application/pdf"
            )

        elif extension == "dxf":

            st.subheader("4️⃣ DXF Architecture Plan")

            st.success(
                "DXF CAD plan received successfully."
            )

            st.caption(
                "DXF geometry extraction layer is prepared for "
                "walls, openings, dimensions and architectural objects."
            )

            st.download_button(
                "⬇️ Download Uploaded DXF",
                data=uploaded.getvalue(),
                file_name=file_name,
                mime="application/dxf"
            )

        elif extension == "dwg":

            st.subheader("4️⃣ DWG Architecture Plan")

            st.warning(
                "DWG file received. Direct DWG parsing depends on "
                "available CAD libraries/runtime support. "
                "For reliable geometry extraction, DXF is recommended."
            )

            st.download_button(
                "⬇️ Download Uploaded DWG",
                data=uploaded.getvalue(),
                file_name=file_name,
                mime="application/octet-stream"
            )

        # ----------------------------------------------------
        # PLAN UNITS / SCALE
        # ----------------------------------------------------

        st.divider()

        st.subheader("5️⃣ Plan Units & Scale")

        unit = st.selectbox(
            "Drawing Unit",
            [
                "mm",
                "cm",
                "m",
                "inch",
                "feet"
            ]
        )

        scale = st.selectbox(
            "Drawing Scale",
            [
                "1:20",
                "1:25",
                "1:50",
                "1:100",
                "1:200",
                "Unknown / To be verified"
            ]
        )

        st.session_state.architecture_plan[
            "drawing_unit"
        ] = unit

        st.session_state.architecture_plan[
            "drawing_scale"
        ] = scale

        # ----------------------------------------------------
        # PLAN TYPE
        # ----------------------------------------------------

        st.subheader("6️⃣ Architecture Plan Type")

        plan_type = st.selectbox(
            "Select Plan Type",
            [
                "Ground Floor Plan",
                "First Floor Plan",
                "Typical Floor Plan",
                "Roof Plan",
                "Basement Plan",
                "Site Plan",
                "Elevation",
                "Section",
                "Multiple Floor Drawing"
            ]
        )

        st.session_state.architecture_plan[
            "plan_type"
        ] = plan_type

        # ----------------------------------------------------
        # BASIC PLAN PARAMETERS
        # ----------------------------------------------------

        st.subheader("7️⃣ Basic Plan Parameters")

        c1, c2, c3 = st.columns(3)

        with c1:
            overall_length = st.number_input(
                "Approx. Building Length (m)",
                min_value=0.0,
                value=0.0,
                step=0.1
            )

        with c2:
            overall_width = st.number_input(
                "Approx. Building Width (m)",
                min_value=0.0,
                value=0.0,
                step=0.1
            )

        with c3:
            floor_height = st.number_input(
                "Typical Floor Height (m)",
                min_value=0.0,
                value=3.0,
                step=0.1
            )

        st.session_state.architecture_plan[
            "overall_length_m"
        ] = overall_length

        st.session_state.architecture_plan[
            "overall_width_m"
        ] = overall_width

        st.session_state.architecture_plan[
            "floor_height_m"
        ] = floor_height

        # ----------------------------------------------------
        # ARCHITECTURAL ELEMENT COUNT
        # ----------------------------------------------------

        st.subheader("8️⃣ Architectural Elements")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            rooms = st.number_input(
                "Approx. Rooms",
                min_value=0,
                value=0,
                step=1
            )

        with c2:
            doors = st.number_input(
                "Approx. Doors",
                min_value=0,
                value=0,
                step=1
            )

        with c3:
            windows = st.number_input(
                "Approx. Windows",
                min_value=0,
                value=0,
                step=1
            )

        with c4:
            staircases = st.number_input(
                "Approx. Staircases",
                min_value=0,
                value=0,
                step=1
            )

        st.session_state.architecture_plan.update({
            "rooms": rooms,
            "doors": doors,
            "windows": windows,
            "staircases": staircases
        })

        # ----------------------------------------------------
        # STRUCTURAL PROPOSAL SETTINGS
        # ----------------------------------------------------

        st.divider()

        st.subheader("9️⃣ Structural Conversion Settings")

        structural_system = st.selectbox(
            "Proposed Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Frame + Shear Wall",
                "Load Bearing + RCC",
                "Steel Frame",
                "Composite Structure",
                "Engineer to Decide"
            ]
        )

        column_preference = st.selectbox(
            "Column Placement Preference",
            [
                "Architecture corners + wall intersections",
                "Grid based",
                "Room corner based",
                "Engineer to decide"
            ]
        )

        wall_preference = st.selectbox(
            "Structural Wall Treatment",
            [
                "Treat major walls as load path candidates",
                "Treat walls as infill only",
                "Engineer to decide"
            ]
        )

        st.session_state.architecture_plan.update({
            "structural_system": structural_system,
            "column_preference": column_preference,
            "wall_preference": wall_preference
        })

        # ----------------------------------------------------
        # AI / GEOMETRY READER STATUS
        # ----------------------------------------------------

        st.subheader("🔍 10️⃣ Architecture Geometry Reader")

        reader_data = {
            "Walls": "PENDING",
            "Rooms": "PENDING",
            "Doors": "PENDING",
            "Windows": "PENDING",
            "Staircase": "PENDING",
            "Dimensions": "PENDING",
            "Grid": "PENDING",
            "Openings": "PENDING"
        }

        st.table(
            pd.DataFrame(
                [
                    {
                        "Element": k,
                        "Status": v
                    }
                    for k, v in reader_data.items()
                ]
            )
        )

        st.warning(
            "The current Build 23 stores and manages the architectural "
            "input. Automatic geometry recognition is intentionally "
            "kept as a separate controlled layer so that the AI does "
            "not silently modify architectural geometry."
        )

        # ----------------------------------------------------
        # ENGINEER APPROVAL
        # ----------------------------------------------------

        st.divider()

        st.subheader("👷 11️⃣ Engineer Approval")

        approval_note = st.text_area(
            "Engineer Notes",
            placeholder=(
                "Enter any architectural constraints, "
                "column restrictions, staircase requirements, "
                "openings or other structural instructions."
            )
        )

        approval = st.selectbox(
            "Architecture Status",
            [
                "PENDING REVIEW",
                "APPROVED FOR STRUCTURAL PROPOSAL",
                "MODIFICATION REQUIRED",
                "REJECTED"
            ]
        )

        st.session_state.architecture_plan[
            "engineer_notes"
        ] = approval_note

        st.session_state.architecture_plan[
            "engineer_approval"
        ] = approval

        # ----------------------------------------------------
        # SAVE
        # ----------------------------------------------------

        st.divider()

        if st.button(
            "💾 SAVE ARCHITECTURE PLAN DATA",
            type="primary",
            use_container_width=True
        ):

            st.session_state.architecture_plan[
                "status"
            ] = "SAVED"

            st.session_state.architecture_plan[
                "saved_at"
            ] = datetime.now().isoformat()

            st.success(
                "Architecture plan data saved successfully."
            )

        # ----------------------------------------------------
        # DOWNLOAD METADATA
        # ----------------------------------------------------

        st.download_button(
            "⬇️ Download Architecture Plan Data (JSON)",
            data=download_json(
                st.session_state.architecture_plan,
                "RAZA_ARCHITECTURE_PLAN_BUILD23.json"
            ),
            file_name="RAZA_ARCHITECTURE_PLAN_BUILD23.json",
            mime="application/json",
            use_container_width=True
        )

        # ----------------------------------------------------
        # NEXT WORKFLOW
        # ----------------------------------------------------

        st.divider()

        st.subheader("➡️ Next Structural Workflow")

        workflow = pd.DataFrame({
            "Stage": [
                "Architecture Plan",
                "Geometry Reader",
                "Engineer Approval",
                "Structural Proposal",
                "Structural Model",
                "Load Analysis",
                "RCC Design",
                "Foundation",
                "Drawings",
                "BBS / BOQ",
                "Final Report"
            ],
            "Status": [
                "CURRENT",
                "NEXT",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING",
                "PENDING"
            ]
        })

        st.dataframe(
            workflow,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            "BUILD 23 Architecture Plan Input Layer is ready."
        )

        st.caption(
            "Engineering disclaimer: Architecture recognition and "
            "structural conversion must be verified and approved by "
            "a qualified structural engineer before design or construction."
        )


# ============================================================
# DASHBOARD
# ============================================================

elif module == "📊 Dashboard":

    st.header("📊 Project Dashboard")

    project = st.session_state.project
    arch = st.session_state.architecture_plan

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Project",
        project.get("Project Name", "Not Set")
    )

    c2.metric(
        "Architecture",
        arch.get("status", "NOT UPLOADED")
    )

    c3.metric(
        "Structural Model",
        "READY" if st.session_state.structural_model else "PENDING"
    )

    c4.metric(
        "Safety QC",
        "AVAILABLE" if st.session_state.safety_qc else "PENDING"
    )

    st.divider()

    st.subheader("Workflow")

    st.write(
        "Architecture Plan → Structural Model → Loads → Analysis "
        "→ RCC → Foundation → Safety → Drawings → BBS → BOQ → Report"
    )

    st.info(
        "BUILD 23 introduces the architecture input layer. "
        "Use the Architecture Plan module first."
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📁 Project":

    st.header("📁 Project Information")

    fields = [
        "Project Name",
        "Client",
        "Location",
        "Building Use",
        "Number of Storeys",
        "Typical Floor Height",
        "Approx. Building Height",
        "Concrete Grade",
        "Reinforcement Grade",
        "Exposure Condition",
        "Soil Type",
        "Assumed SBC",
        "Water Table Depth",
        "Foundation Type",
        "Seismic Zone",
        "Structural System"
    ]

    project = st.session_state.project.copy()

    for field in fields:

        if field in [
            "Number of Storeys"
        ]:
            value = st.number_input(
                field,
                min_value=1,
                value=safe_int(project.get(field, 1), 1)
            )

        elif field in [
            "Typical Floor Height",
            "Approx. Building Height",
            "Assumed SBC",
            "Water Table Depth"
        ]:
            value = st.number_input(
                field,
                min_value=0.0,
                value=safe_float(project.get(field, 0))
            )

        else:
            value = st.text_input(
                field,
                value=str(project.get(field, ""))
            )

        project[field] = value

    st.session_state.project = project

    st.success("Project data updated.")


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.header("🧱 Material Database")

    concrete = pd.DataFrame({
        "Grade": [
            "M20", "M25", "M30", "M35",
            "M40", "M45", "M50"
        ],
        "fck MPa": [
            20, 25, 30, 35, 40, 45, 50
        ]
    })

    steel = pd.DataFrame({
        "Grade": [
            "Fe415", "Fe415D",
            "Fe500", "Fe500D",
            "Fe550", "Fe550D",
            "Fe600"
        ],
        "fy MPa": [
            415, 415,
            500, 500,
            550, 550,
            600
        ]
    })

    st.subheader("Concrete")

    st.dataframe(
        concrete,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Reinforcement Steel")

    st.dataframe(
        steel,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Bar Area Calculator")

    d = st.number_input(
        "Bar Diameter (mm)",
        min_value=1.0,
        value=12.0
    )

    n = st.number_input(
        "Number of Bars",
        min_value=1,
        value=4
    )

    st.metric(
        "Total Steel Area",
        f"{n * bar_area(d):.2f} mm²"
    )

    st.caption(
        "Code framework: IS 456 and IS 1786."
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.header("⚖️ Load Engine")

    c1, c2, c3 = st.columns(3)

    with c1:
        slab_thickness = st.number_input(
            "Slab Thickness (mm)",
            min_value=50.0,
            value=125.0
        )

    with c2:
        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            min_value=0.0,
            value=1.0
        )

    with c3:
        live_load = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            value=2.0
        )

    slab_self = slab_thickness / 1000 * 25

    total_dl = slab_self + floor_finish

    st.metric(
        "Slab Self Weight",
        f"{slab_self:.2f} kN/m²"
    )

    st.metric(
        "Total Dead Load",
        f"{total_dl:.2f} kN/m²"
    )

    st.metric(
        "Factored Gravity Load",
        f"{1.5 * (total_dl + live_load):.2f} kN/m²"
    )

    st.session_state.load_data = {
        "slab_self_weight": slab_self,
        "floor_finish": floor_finish,
        "live_load": live_load,
        "dead_load": total_dl,
        "factored_gravity": 1.5 * (total_dl + live_load)
    }

    st.caption(
        "Preliminary gravity load framework. "
        "Final loading shall follow applicable IS 875 provisions."
    )


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏗️ Structural Model":

    st.header("🏗️ Structural Model")

    cols = st.number_input(
        "Grid Columns in X",
        min_value=2,
        value=4
    )

    rows = st.number_input(
        "Grid Lines in Y",
        min_value=2,
        value=4
    )

    sx = st.number_input(
        "X Grid Spacing (m)",
        min_value=1.0,
        value=4.0
    )

    sy = st.number_input(
        "Y Grid Spacing (m)",
        min_value=1.0,
        value=4.0
    )

    floors = st.number_input(
        "Number of Storeys",
        min_value=1,
        value=safe_int(
            st.session_state.project.get(
                "Number of Storeys", 1
            ),
            1
        )
    )

    if st.button(
        "🏗️ Generate Preliminary Structural Model",
        type="primary"
    ):

        nodes = []

        for z in range(floors + 1):

            for j in range(rows):

                for i in range(cols):

                    nodes.append({
                        "id": len(nodes) + 1,
                        "x": i * sx,
                        "y": j * sy,
                        "z": z * 3.0
                    })

        st.session_state.structural_model = {
            "nodes": nodes,
            "grid_x": cols,
            "grid_y": rows,
            "spacing_x": sx,
            "spacing_y": sy,
            "storeys": floors
        }

        st.success(
            f"Generated {len(nodes)} preliminary nodes."
        )

    if st.session_state.structural_model:

        st.dataframe(
            pd.DataFrame(
                st.session_state.structural_model["nodes"]
            ).head(100),
            use_container_width=True
        )


# ============================================================
# ANALYSIS
# ============================================================

elif module == "📐 Analysis Engine":

    st.header("📐 Analysis Engine")

    if not st.session_state.structural_model:
        st.warning(
            "Generate Structural Model first."
        )
    else:

        dl = safe_float(
            st.session_state.load_data.get(
                "dead_load", 0
            )
        )

        ll = safe_float(
            st.session_state.load_data.get(
                "live_load", 0
            )
        )

        factored = 1.5 * (dl + ll)

        st.metric(
            "Factored Gravity Load",
            f"{factored:.2f} kN/m²"
        )

        st.session_state.analysis_results = {
            "dead_load": dl,
            "live_load": ll,
            "factored_load": factored,
            "status": "PRELIMINARY"
        }

        st.warning(
            "This is a preliminary gravity-analysis framework, "
            "not a full FEM/ETABS/SAP-style solver."
        )


# ============================================================
# RCC BEAM
# ============================================================

elif module == "🔩 RCC Beam Design":

    st.header("🔩 RCC Beam Design")

    b = st.number_input(
        "Beam Width b (mm)",
        min_value=100.0,
        value=230.0
    )

    D = st.number_input(
        "Beam Overall Depth D (mm)",
        min_value=150.0,
        value=450.0
    )

    cover = st.number_input(
        "Cover (mm)",
        min_value=15.0,
        value=30.0
    )

    bar = st.number_input(
        "Main Bar Diameter (mm)",
        min_value=8.0,
        value=16.0
    )

    d_eff = D - cover - 8 - bar / 2

    Mu = st.number_input(
        "Mu (kNm)",
        min_value=0.0,
        value=100.0
    )

    fy = 500.0

    Ast = Mu * 1e6 / (
        0.87 * fy * 0.9 * d_eff
    )

    Ast_min = 0.85 * b * d_eff / fy

    Ast_req = max(Ast, Ast_min)

    nbar = max(
        2,
        math.ceil(
            Ast_req / bar_area(bar)
        )
    )

    Ast_provided = nbar * bar_area(bar)

    st.metric(
        "Required Ast",
        f"{Ast_req:.1f} mm²"
    )

    st.metric(
        "Provided Ast",
        f"{Ast_provided:.1f} mm²"
    )

    st.success(
        "PASS - Preliminary flexural screening"
        if Ast_provided >= Ast_req
        else
        "REVIEW - Increase reinforcement"
    )

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "cover": cover,
        "bar": bar,
        "d": d_eff,
        "Mu": Mu,
        "Ast_required": Ast_req,
        "Ast_provided": Ast_provided
    }


# ============================================================
# RCC SLAB
# ============================================================

elif module == "🟫 RCC Slab Design":

    st.header("🟫 RCC Slab Design")

    Lx = st.number_input(
        "Short Span Lx (m)",
        min_value=1.0,
        value=4.0
    )

    Ly = st.number_input(
        "Long Span Ly (m)",
        min_value=1.0,
        value=5.0
    )

    t = st.number_input(
        "Slab Thickness (mm)",
        min_value=75.0,
        value=125.0
    )

    slab_type = (
        "Two-way slab"
        if Ly / Lx < 2
        else
        "One-way slab"
    )

    st.metric(
        "Slab Type",
        slab_type
    )

    st.metric(
        "L/d Ratio",
        f"{Lx * 1000 / t:.2f}"
    )

    st.session_state.slab_design = {
        "Lx": Lx,
        "Ly": Ly,
        "thickness": t,
        "type": slab_type
    }


# ============================================================
# RCC COLUMN
# ============================================================

elif module == "🏢 RCC Column Design":

    st.header("🏢 RCC Column Design")

    b = st.number_input(
        "Column Width (mm)",
        min_value=150.0,
        value=300.0
    )

    D = st.number_input(
        "Column Depth (mm)",
        min_value=150.0,
        value=450.0
    )

    Ag = b * D

    Ast_min = 0.008 * Ag
    Ast_max = 0.06 * Ag

    bar = st.number_input(
        "Longitudinal Bar (mm)",
        min_value=8.0,
        value=16.0
    )

    n = st.number_input(
        "Number of Bars",
        min_value=4,
        value=8
    )

    Ast = n * bar_area(bar)

    st.metric(
        "Minimum Steel",
        f"{Ast_min:.1f} mm²"
    )

    st.metric(
        "Provided Steel",
        f"{Ast:.1f} mm²"
    )

    status = (
        "PASS"
        if Ast >= Ast_min and Ast <= Ast_max
        else "REVIEW"
    )

    st.success(status)

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "Ag": Ag,
        "Ast_min": Ast_min,
        "Ast_max": Ast_max,
        "Ast_provided": Ast,
        "status": status
    }


# ============================================================
# FOUNDATION
# ============================================================

elif module == "⬛ Foundation Design":

    st.header("⬛ Foundation Design")

    Pu = st.number_input(
        "Service Column Load Pu (kN)",
        min_value=0.0,
        value=500.0
    )

    SBC = st.number_input(
        "Safe Bearing Capacity (kN/m²)",
        min_value=1.0,
        value=150.0
    )

    required_area = Pu / SBC

    side = math.sqrt(
        required_area
    )

    st.metric(
        "Required Footing Area",
        f"{required_area:.2f} m²"
    )

    st.metric(
        "Equivalent Square Size",
        f"{side:.2f} m × {side:.2f} m"
    )

    st.session_state.foundation_design = {
        "service_load": Pu,
        "sbc": SBC,
        "required_area": required_area,
        "equivalent_side": side,
        "status": "PRELIMINARY"
    }

    st.warning(
        "Foundation design requires geotechnical and structural verification."
    )


# ============================================================
# SAFETY QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.header("🛡️ Structural Safety & QC")

    checks = []

    checks.append({
        "Check": "Architecture Plan",
        "Status": (
            "PASS"
            if st.session_state.architecture_plan
            else "MISSING"
        )
    })

    checks.append({
        "Check": "Project Data",
        "Status": (
            "PASS"
            if st.session_state.project
            else "MISSING"
        )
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
        "Check": "Load Data",
        "Status": (
            "PASS"
            if st.session_state.load_data
            else "MISSING"
        )
    })

    checks.append({
        "Check": "Analysis",
        "Status": (
            "PASS"
            if st.session_state.analysis_results
            else "REVIEW"
        )
    })

    qc_df = pd.DataFrame(checks)

    st.dataframe(
        qc_df,
        use_container_width=True,
        hide_index=True
    )

    if all(x["Status"] == "PASS" for x in checks):
        st.success(
            "GREEN - Basic input QC passed."
        )
    else:
        st.warning(
            "AMBER/RED - Additional engineering inputs required."
        )

    st.warning(
        "Automated QC is not a structural safety certificate."
    )

    st.session_state.safety_qc = {
        "checks": checks,
        "status": "PRELIMINARY"
    }


# ============================================================
# GENERIC PLACEHOLDER MODULES
# ============================================================

else:

    st.header(module)

    st.info(
        "This module is retained in the application workflow. "
        "Its previously generated project data remains available "
        "through session state."
    )

    if module == "🧲 BBS & Reinforcement":
        if st.session_state.bbs_data:
            st.json(st.session_state.bbs_data)
        else:
            st.info("BBS data not generated yet.")

    elif module == "📦 BOQ & Quantity":
        if st.session_state.boq_data:
            st.json(st.session_state.boq_data)
        else:
            st.info("BOQ data not generated yet.")

    elif module == "📑 Final Structural Report":
        st.info(
            "Final report uses project, analysis, RCC, foundation, "
            "QC, BBS and BOQ data."
        )

    else:
        st.info(
            "Use the relevant module to generate/update its data."
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI | "
    "RAZA STRUCTURAL AUTOMATION"
)

st.caption(
    "All automated results are preliminary and require review, "
    "verification and approval by a qualified structural engineer."
)
