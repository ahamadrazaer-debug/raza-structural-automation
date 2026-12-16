import streamlit as st
import pandas as pd
import numpy as np
import json
import math
from io import BytesIO

try:
    import ezdxf
    EZDXF_AVAILABLE = True
except Exception:
    EZDXF_AVAILABLE = False

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


# =========================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 25 FINAL
# =========================================================

st.set_page_config(
    page_title="RAZA STRUCTURAL AUTOMATION",
    page_icon="🏗️",
    layout="wide"
)


# =========================================================
# SESSION STATE
# =========================================================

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
    "graphical_drawings",
]

for key in STATE_KEYS:
    if key not in st.session_state:
        st.session_state[key] = {}


# =========================================================
# HELPERS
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
    d = safe_float(d)
    return math.pi * d * d / 4.0


def json_bytes(data):
    return json.dumps(
        data,
        indent=2,
        default=str
    ).encode("utf-8")


def project_name():
    return st.session_state.project.get(
        "project_name",
        "RAZA STRUCTURAL PROJECT"
    )


def client_name():
    return st.session_state.project.get(
        "client",
        "RAZA CONSULTANCY ASSOCIATES"
    )


def location_name():
    return st.session_state.project.get(
        "location",
        "SHIVPUR VARANASI"
    )


def unique_sorted(values):
    return sorted(set(round(float(x), 3) for x in values))


def make_grid_positions(length, spacing):
    length = max(0.1, safe_float(length))
    spacing = max(0.1, safe_float(spacing))

    positions = [0.0]
    current = spacing

    while current < length:
        positions.append(round(current, 3))
        current += spacing

    if not positions or abs(positions[-1] - length) > 0.001:
        positions.append(round(length, 3))
    else:
        positions[-1] = round(length, 3)

    return unique_sorted(positions)


def make_y_positions(width, spacing, tolerance=0.001):
    width = max(0.1, safe_float(width))
    spacing = max(0.1, safe_float(spacing))

    y_positions = [0.0]
    current = spacing

    while current < width:
        y_positions.append(round(current, 3))
        current += spacing

    if (
        not y_positions
        or abs(
            y_positions[-1] - width
        ) > tolerance
    ):
        y_positions.append(
            round(width, 3)
        )
    else:
        y_positions[-1] = round(
            width,
            3
        )

    return unique_sorted(y_positions)


def title_block():
    return {
        "firm": "RAZA CONSULTANCY ASSOCIATES",
        "location": "SHIVPUR VARANASI",
        "project": project_name(),
        "client": client_name(),
        "drawing_status": "PRELIMINARY / FOR ENGINEER REVIEW",
        "revision": "R0"
    }


# =========================================================
# HEADER
# =========================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.warning(
    "Engineering software prototype: AI/proposal outputs are preliminary. "
    "Final structural design, code verification and construction drawings "
    "must be checked and approved by a qualified structural engineer."
)


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("RAZA STRUCTURAL AUTOMATION")

module = st.sidebar.radio(
    "Select Module",
    [
        "🏠 BUILD 23 — Architecture Plan",
        "📐 BUILD 24 — Architecture Reader",
        "🏗️ BUILD 25 — Structural Proposal",
        "📊 Dashboard",
        "📋 Project",
        "🧱 Material Database",
        "⚖️ Load Engine",
        "🧩 Structural Model",
        "📐 Analysis Engine",
        "🔩 RCC Beam Design",
        "⬛ RCC Slab Design",
        "🏢 RCC Column Design",
        "⬇️ Foundation Design",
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
    ]
)


# =========================================================
# DASHBOARD
# =========================================================

if module == "📊 Dashboard":

    st.header("📊 Project Dashboard")

    p = st.session_state.project

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Project",
        p.get("project_name", "Not Defined")
    )

    c2.metric(
        "Storeys",
        p.get("storeys", 0)
    )

    c3.metric(
        "Concrete",
        p.get("concrete_grade", "—")
    )

    c4.metric(
        "Steel",
        p.get("steel_grade", "—")
    )

    st.subheader("Workflow")

    workflow = pd.DataFrame({
        "Stage": [
            "Architecture Upload",
            "Architecture Reader",
            "Structural Proposal",
            "Engineer Approval",
            "Structural Model",
            "Load Engine",
            "Analysis",
            "RCC Design",
            "Foundation",
            "Safety QC",
            "Drawings",
            "BBS / BOQ",
            "Final Report"
        ],
        "Status": [
            "READY" if st.session_state.architecture_plan else "PENDING",
            "READY" if st.session_state.architecture_geometry else "PENDING",
            "READY" if st.session_state.structural_proposal else "PENDING",
            "st.session_state.structural_proposal.get(
                "approval_status", "PENDING"
            ),
            "READY" if st.session_state.structural_model else "PENDING",
            "READY" if st.session_state.load_data else "PENDING",
            "READY" if st.session_state.analysis_results else "PENDING",
            "READY" if (
                st.session_state.beam_design
                or st.session_state.slab_design
                or st.session_state.column_design
            ) else "PENDING",
            "READY" if st.session_state.foundation_design else "PENDING",
            "READY" if st.session_state.safety_qc else "PENDING",
            "READY" if (
                st.session_state.drawing_sheets
                or st.session_state.drawing_package
            ) else "PENDING",
            "READY" if (
                st.session_state.bbs_data
                or st.session_state.boq_data
            ) else "PENDING",
            "READY" if st.session_state.drawing_package else "PENDING",
        ]
    })

    st.dataframe(
        workflow,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PROJECT
# =========================================================

elif module == "📋 Project":

    st.header("📋 Project Information")

    with st.form("project_form"):

        project = st.text_input(
            "Project Name",
            value=st.session_state.project.get(
                "project_name",
                "RAZA RCC PROJECT"
            )
        )

        client = st.text_input(
            "Client",
            value=st.session_state.project.get(
                "client",
                "RAZA CONSULTANCY ASSOCIATES"
            )
        )

        location = st.text_input(
            "Location",
            value=st.session_state.project.get(
                "location",
                "Shivpur, Varanasi"
            )
        )

        use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Office",
                "Institutional",
                "Industrial",
                "Mixed Use"
            ]
        )

        storeys = st.number_input(
            "Number of Storeys",
            min_value=1,
            max_value=50,
            value=safe_int(
                st.session_state.project.get(
                    "storeys",
                    2
                ),
                2
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            min_value=2.0,
            max_value=6.0,
            value=safe_float(
                st.session_state.project.get(
                    "floor_height",
                    3.0
                ),
                3.0
            )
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
                "Silty Sand",
                "Clay",
                "Silty Clay",
                "Rock",
                "Filled Soil",
                "Unknown"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            min_value=25.0,
            value=safe_float(
                st.session_state.project.get(
                    "sbc",
                    150.0
                ),
                150.0
            )
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            value=safe_float(
                st.session_state.project.get(
                    "water_table",
                    5.0
                ),
                5.0
            )
        )

        foundation = st.selectbox(
            "Foundation Type",
            [
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile",
                "Strip Footing"
            ]
        )

        seismic = st.selectbox(
            "Seismic Zone",
            [
                "I",
                "II",
                "III",
                "IV",
                "V"
            ]
        )

        system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Frame + Shear Wall",
                "Dual System",
                "Load Bearing",
                "Steel Frame"
            ]
        )

        submitted = st.form_submit_button(
            "💾 Save Project"
        )

    if submitted:

        st.session_state.project = {
            "project_name": project,
            "client": client,
            "location": location,
            "building_use": use,
            "storeys": storeys,
            "floor_height": floor_height,
            "building_height": storeys * floor_height,
            "concrete_grade": concrete,
            "steel_grade": steel,
            "exposure": exposure,
            "soil_type": soil,
            "sbc": sbc,
            "water_table": water_table,
            "foundation_type": foundation,
            "seismic_zone": seismic,
            "structural_system": system
        }

        st.success("Project saved successfully.")

    if st.session_state.project:

        st.subheader("Project Summary")

        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Parameter": k,
                        "Value": v
                    }
                    for k, v
                    in st.session_state.project.items()
                ]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Project JSON",
            json_bytes(st.session_state.project),
            "project.json",
            "application/json"
        )


# =========================================================
# BUILD 23 — ARCHITECTURE PLAN
# =========================================================

elif module == "🏠 BUILD 23 — Architecture Plan":

    st.header("🏠 BUILD 23 — Architecture Plan Upload")

    st.info(
        "Architecture plan upload is the starting point for the "
        "architecture-to-structure workflow."
    )

    uploaded = st.file_uploader(
        "Upload Architecture Plan",
        type=[
            "pdf",
            "png",
            "jpg",
            "jpeg",
            "dxf",
            "dwg"
        ]
    )

    if uploaded:

        file_bytes = uploaded.getvalue()

        st.session_state.architecture_plan = {
            "file_name": uploaded.name,
            "file_type": uploaded.type,
            "size_bytes": len(file_bytes),
            "uploaded": True
        }

        st.success(
            f"Architecture plan uploaded: {uploaded.name}"
        )

        st.write(
            f"File size: {len(file_bytes) / 1024:.2f} KB"
        )

        if uploaded.type.startswith("image"):

            st.image(
                file_bytes,
                caption="Uploaded Architecture Plan",
                use_container_width=True
            )

        elif uploaded.name.lower().endswith(".pdf"):

            st.info(
                "PDF uploaded successfully. "
                "Use BUILD 24 Architecture Reader for geometry extraction."
            )

        elif uploaded.name.lower().endswith(".dxf"):

            st.info(
                "DXF uploaded. DXF geometry reading will be processed "
                "in the Architecture Reader."
            )

        elif uploaded.name.lower().endswith(".dwg"):

            st.warning(
                "DWG file accepted for project record. "
                "Direct DWG parsing depends on available CAD libraries/conversion."
            )

    if st.session_state.architecture_plan:

        st.subheader("Architecture File Status")

        st.json(
            st.session_state.architecture_plan
        )


# =========================================================
# BUILD 24 — ARCHITECTURE READER
# =========================================================

elif module == "📐 BUILD 24 — Architecture Reader":

    st.header("📐 BUILD 24 — Architecture Geometry Reader")

    if not st.session_state.architecture_plan:

        st.warning(
            "First upload architecture plan in BUILD 23."
        )

    else:

        st.success(
            "Architecture plan available."
        )

        st.subheader("Geometry Input / Verification")

        c1, c2 = st.columns(2)

        with c1:

            length = st.number_input(
                "Building Length (m)",
                min_value=1.0,
                value=safe_float(
                    st.session_state.architecture_geometry.get(
                        "length",
                        12.0
                    ),
                    12.0
                )
            )

            width = st.number_input(
                "Building Width (m)",
                min_value=1.0,
                value=safe_float(
                    st.session_state.architecture_geometry.get(
                        "width",
                        10.0
                    ),
                    10.0
                )
            )

        with c2:

            openings = st.number_input(
                "Major Openings / Voids",
                min_value=0,
                value=safe_int(
                    st.session_state.architecture_geometry.get(
                        "major_openings",
                        0
                    ),
                    0
                )
            )

            stairs = st.number_input(
                "Staircases",
                min_value=0,
                value=safe_int(
                    st.session_state.architecture_geometry.get(
                        "staircases",
                        1
                    ),
                    1
                )
            )

        wall_notes = st.text_area(
            "Architecture / Wall Notes",
            value=st.session_state.architecture_geometry.get(
                "notes",
                ""
            )
        )

        verified = st.checkbox(
            "I have checked the extracted/entered geometry against the architecture plan."
        )

        if st.button(
            "💾 Save Architecture Geometry"
        ):

            st.session_state.architecture_geometry = {
                "length": length,
                "width": width,
                "major_openings": openings,
                "staircases": stairs,
                "notes": wall_notes,
                "engineer_verified": verified
            }

            st.success(
                "Architecture geometry saved."
            )

        if st.session_state.architecture_geometry:

            st.subheader("Geometry Summary")

            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Parameter": k,
                            "Value": v
                        }
                        for k, v
                        in st.session_state.architecture_geometry.items()
                    ]
                ),
                use_container_width=True,
                hide_index=True
            )


# =========================================================
# BUILD 25 — STRUCTURAL PROPOSAL
# =========================================================

elif module == "🏗️ BUILD 25 — Structural Proposal":

    st.header(
        "🏗️ BUILD 25 — Architecture → Structural Proposal"
    )

    if not st.session_state.architecture_plan:

        st.error(
            "Architecture plan is not uploaded. "
            "Go to BUILD 23 first."
        )

    elif not st.session_state.architecture_geometry:

        st.error(
            "Architecture geometry is not available. "
            "Go to BUILD 24 first."
        )

    else:

        geometry = st.session_state.architecture_geometry

        st.subheader("1. Architecture Verification")

        st.success(
            f"Architecture file: "
            f"{st.session_state.architecture_plan.get('file_name', 'Uploaded')}"
        )

        engineer_verified = st.checkbox(
            "Architecture geometry checked by engineer",
            value=bool(
                geometry.get(
                    "engineer_verified",
                    False
                )
            )
        )

        st.subheader("2. Building Geometry")

        c1, c2 = st.columns(2)

        with c1:

            length = st.number_input(
                "Building Length (m)",
                min_value=1.0,
                value=safe_float(
                    geometry.get(
                        "length",
                        12.0
                    ),
                    12.0
                )
            )

        with c2:

            width = st.number_input(
                "Building Width (m)",
                min_value=1.0,
                value=safe_float(
                    geometry.get(
                        "width",
                        10.0
                    ),
                    10.0
                )
            )

        st.subheader("3. Structural Parameters")

        p = st.session_state.project

        c1, c2, c3 = st.columns(3)

        with c1:

            storeys = st.number_input(
                "Storeys",
                min_value=1,
                max_value=50,
                value=safe_int(
                    p.get(
                        "storeys",
                        2
                    ),
                    2
                )
            )

        with c2:

            floor_height = st.number_input(
                "Floor Height (m)",
                min_value=2.0,
                max_value=6.0,
                value=safe_float(
                    p.get(
                        "floor_height",
                        3.0
                    ),
                    3.0
                )
            )

        with c3:

            structural_system = st.selectbox(
                "Structural System",
                [
                    "RCC Moment Resisting Frame",
                    "RCC Frame + Shear Wall",
                    "Dual System"
                ],
                index=0
            )

        st.subheader("4. Preliminary Grid")

        c1, c2, c3 = st.columns(3)

        with c1:

            x_spacing = st.number_input(
                "Preferred X Grid Spacing (m)",
                min_value=1.0,
                max_value=10.0,
                value=4.0
            )

        with c2:

            y_spacing = st.number_input(
                "Preferred Y Grid Spacing (m)",
                min_value=1.0,
                max_value=10.0,
                value=4.0
            )

        with c3:

            tolerance = st.number_input(
                "Grid Tolerance (m)",
                min_value=0.001,
                max_value=1.0,
                value=0.05
            )

        st.subheader("5. Preliminary Member Sizes")

        c1, c2, c3 = st.columns(3)

        with c1:

            column_b = st.number_input(
                "Column b (mm)",
                min_value=200,
                max_value=1000,
                value=300,
                step=25
            )

            column_d = st.number_input(
                "Column D (mm)",
                min_value=200,
                max_value=1000,
                value=300,
                step=25
            )

        with c2:

            beam_b = st.number_input(
                "Beam b (mm)",
                min_value=150,
                max_value=600,
                value=230,
                step=10
            )

            beam_d = st.number_input(
                "Beam D (mm)",
                min_value=250,
                max_value=1000,
                value=450,
                step=25
            )

        with c3:

            slab_t = st.number_input(
                "Slab Thickness (mm)",
                min_value=100,
                max_value=400,
                value=150,
                step=10
            )

        if st.button(
            "🏗️ GENERATE STRUCTURAL PROPOSAL",
            type="primary"
        ):

            if not engineer_verified:

                st.error(
                    "Please verify architecture geometry first."
                )

            else:

                x_positions = make_grid_positions(
                    length,
                    x_spacing
                )

                y_positions = make_y_positions(
                    width,
                    y_spacing,
                    tolerance
                )

                grid_x = len(x_positions)
                grid_y = len(y_positions)

                columns = []

                for ix, x in enumerate(x_positions):

                    for iy, y in enumerate(y_positions):

                        columns.append(
                            {
                                "id": f"C{ix + 1}-{iy + 1}",
                                "x": x,
                                "y": y,
                                "b": column_b,
                                "D": column_d
                            }
                        )

                beams = []

                beam_id = 1

                for iy, y in enumerate(y_positions):

                    for ix in range(
                        len(x_positions) - 1
                    ):

                        beams.append(
                            {
                                "id": f"BX{beam_id}",
                                "direction": "X",
                                "x1": x_positions[ix],
                                "y1": y,
                                "x2": x_positions[ix + 1],
                                "y2": y,
                                "b": beam_b,
                                "D": beam_d
                            }
                        )

                        beam_id += 1

                for ix, x in enumerate(x_positions):

                    for iy in range(
                        len(y_positions) - 1
                    ):

                        beams.append(
                            {
                                "id": f"BY{beam_id}",
                                "direction": "Y",
                                "x1": x,
                                "y1": y_positions[iy],
                                "x2": x,
                                "y2": y_positions[iy + 1],
                                "b": beam_b,
                                "D": beam_d
                            }
                        )

                        beam_id += 1

                slabs = []

                slab_id = 1

                for ix in range(
                    len(x_positions) - 1
                ):

                    for iy in range(
                        len(y_positions) - 1
                    ):

                        lx = (
                            x_positions[ix + 1]
                            - x_positions[ix]
                        )

                        ly = (
                            y_positions[iy + 1]
                            - y_positions[iy]
                        )

                        slabs.append(
                            {
                                "id": f"S{slab_id}",
                                "x1": x_positions[ix],
                                "x2": x_positions[ix + 1],
                                "y1": y_positions[iy],
                                "y2": y_positions[iy + 1],
                                "Lx": lx,
                                "Ly": ly,
                                "thickness": slab_t
                            }
                        )

                        slab_id += 1

                proposal = {
                    "project": project_name(),
                    "length": length,
                    "width": width,
                    "storeys": storeys,
                    "floor_height": floor_height,
                    "structural_system": structural_system,
                    "x_positions": x_positions,
                    "y_positions": y_positions,
                    "grid_x": grid_x,
                    "grid_y": grid_y,
                    "column_size": [
                        column_b,
                        column_d
                    ],
                    "beam_size": [
                        beam_b,
                        beam_d
                    ],
                    "slab_thickness": slab_t,
                    "columns": columns,
                    "beams": beams,
                    "slabs": slabs,
                    "approval_status": "PENDING ENGINEER REVIEW",
                    "engineer_geometry_verified": True
                }

                st.session_state.structural_proposal = proposal

                st.success(
                    "Structural proposal generated."
                )

        if st.session_state.structural_proposal:

            proposal = st.session_state.structural_proposal

            st.subheader("6. Proposal Summary")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Grid X",
                proposal.get("grid_x", 0)
            )

            c2.metric(
                "Grid Y",
                proposal.get("grid_y", 0)
            )

            c3.metric(
                "Columns",
                len(proposal.get("columns", []))
            )

            c4.metric(
                "Beams",
                len(proposal.get("beams", []))
            )

            st.write(
                "Slabs:",
                len(
                    proposal.get(
                        "slabs",
                        []
                    )
                )
            )

            st.subheader("Grid")

            st.write(
                "X:",
                proposal.get(
                    "x_positions",
                    []
                )
            )

            st.write(
                "Y:",
                proposal.get(
                    "y_positions",
                    []
                )
            )

            st.subheader("Geometry QC")

            qc_rows = []

            max_span = 0.0

            for beam in proposal.get(
                "beams",
                []
            ):

                span = math.sqrt(
                    (
                        beam["x2"]
                        - beam["x1"]
                    ) ** 2
                    +
                    (
                        beam["y2"]
                        - beam["y1"]
                    ) ** 2
                )

                max_span = max(
                    max_span,
                    span
                )

            qc_rows.append(
                {
                    "Check": "Maximum Beam Span",
                    "Value": round(max_span, 3),
                    "Status": (
                        "REVIEW"
                        if max_span > 7.5
                        else "PASS"
                    )
                }
            )

            max_slab = 0.0

            for slab in proposal.get(
                "slabs",
                []
            ):

                max_slab = max(
                    max_slab,
                    max(
                        slab["Lx"],
                        slab["Ly"]
                    )
                )

            qc_rows.append(
                {
                    "Check": "Maximum Slab Span",
                    "Value": round(max_slab, 3),
                    "Status": (
                        "REVIEW"
                        if max_slab > 6.0
                        else "PASS"
                    )
                }
            )

            st.dataframe(
                pd.DataFrame(qc_rows),
                use_container_width=True,
                hide_index=True
            )

            st.subheader(
                "7. Engineer Approval"
            )

            current_status = proposal.get(
                "approval_status",
                "PENDING ENGINEER REVIEW"
            )

            st.info(
                f"Current status: {current_status}"
            )

            approval = st.selectbox(
                "Engineer Decision",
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
                ].index(current_status)
                if current_status in [
                    "PENDING ENGINEER REVIEW",
                    "APPROVED FOR STRUCTURAL MODEL",
                    "MODIFICATION REQUIRED",
                    "REJECTED"
                ]
                else 0
            )

            approval_notes = st.text_area(
                "Engineer Approval / Modification Notes",
                value=proposal.get(
                    "approval_notes",
                    ""
                )
            )

            if st.button(
                "💾 SAVE ENGINEER DECISION"
            ):

                proposal["approval_status"] = approval
                proposal["approval_notes"] = approval_notes

                st.session_state.structural_proposal = proposal

                st.success(
                    "Engineer decision saved."
                )

            if approval == "APPROVED FOR STRUCTURAL MODEL":

                st.subheader(
                    "8. Create Structural Model"
                )

                if st.button(
                    "🧩 CREATE STRUCTURAL MODEL"
                ):

                    nodes = []
                    node_id = 1

                    for level in range(
                        storeys + 1
                    ):

                        z = (
                            level
                            * floor_height
                        )

                        for x in proposal["x_positions"]:

                            for y in proposal["y_positions"]:

                                nodes.append(
                                    {
                                        "id": node_id,
                                        "x": x,
                                        "y": y,
                                        "z": z
                                    }
                                )

                                node_id += 1

                    structural_model = {
                        "project": project_name(),
                        "storeys": storeys,
                        "floor_height": floor_height,
                        "nodes": nodes,
                        "columns": proposal["columns"],
                        "beams": proposal["beams"],
                        "slabs": proposal["slabs"],
                        "column_size": proposal["column_size"],
                        "beam_size": proposal["beam_size"],
                        "slab_thickness": proposal["slab_thickness"],
                        "supports": "FIXED AT FOUNDATION",
                        "status": "PRELIMINARY MODEL"
                    }

                    st.session_state.structural_model = structural_model

                    st.success(
                        "Structural model created successfully."
                    )

            st.download_button(
                "⬇️ Download Structural Proposal JSON",
                json_bytes(proposal),
                "structural_proposal_BUILD25.json",
                "application/json"
            )

            col_df = pd.DataFrame(
                proposal.get(
                    "columns",
                    []
                )
            )

            beam_df = pd.DataFrame(
                proposal.get(
                    "beams",
                    []
                )
            )

            slab_df = pd.DataFrame(
                proposal.get(
                    "slabs",
                    []
                )
            )

            if not col_df.empty:

                st.download_button(
                    "⬇️ Download Column Proposal CSV",
                    col_df.to_csv(index=False),
                    "column_proposal_BUILD25.csv",
                    "text/csv"
                )

            if not beam_df.empty:

                st.download_button(
                    "⬇️ Download Beam Proposal CSV",
                    beam_df.to_csv(index=False),
                    "beam_proposal_BUILD25.csv",
                    "text/csv"
                )

            if not slab_df.empty:

                st.download_button(
                    "⬇️ Download Slab Proposal CSV",
                    slab_df.to_csv(index=False),
                    "slab_proposal_BUILD25.csv",
                    "text/csv"
                )


# =========================================================
# MATERIAL DATABASE
# =========================================================

elif module == "🧱 Material Database":

    st.header("🧱 Material Database")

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
            500,
            500,
            550,
            550,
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

    d = st.selectbox(
        "Bar Diameter",
        [
            8,
            10,
            12,
            16,
            20,
            25,
            28,
            32,
            36,
            40
        ]
    )

    st.metric(
        "Bar Area (mm²)",
        round(bar_area(d), 2)
    )

    st.info(
        "References: IS 456 and IS 1786. "
        "Confirm applicable edition/amendments before final design."
    )


# =========================================================
# LOAD ENGINE
# =========================================================

elif module == "⚖️ Load Engine":

    st.header("⚖️ Load Engine")

    c1, c2, c3 = st.columns(3)

    with c1:

        slab_t = st.number_input(
            "Slab Thickness (mm)",
            min_value=100,
            value=150
        )

        floor_finish = st.number_input(
            "Floor Finish (kN/m²)",
            min_value=0.0,
            value=1.0
        )

    with c2:

        live = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            value=2.0
        )

        plaster = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            min_value=0.0,
            value=0.5
        )

    with c3:

        wall_thickness = st.number_input(
            "Wall Thickness (m)",
            min_value=0.05,
            value=0.23
        )

        wall_height = st.number_input(
            "Wall Height (m)",
            min_value=1.0,
            value=3.0
        )

    slab_self = (
        slab_t / 1000.0
    ) * 25.0

    wall_load = (
        wall_thickness
        * wall_height
        * 20.0
    )

    dl = (
        slab_self
        + floor_finish
        + plaster
    )

    total = dl + live

    load_data = {
        "slab_self_weight": slab_self,
        "floor_finish": floor_finish,
        "plaster": plaster,
        "wall_load": wall_load,
        "live_load": live,
        "dead_load_area": dl,
        "service_area_load": total,
        "combination_1": 1.5 * total,
        "combination_2": 1.2 * total
    }

    st.session_state.load_data = load_data

    st.subheader("Load Summary")

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Load": k,
                    "Value": round(v, 3)
                }
                for k, v
                in load_data.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Load framework references IS 875 Part 1 and Part 2. "
        "Wind/seismic loading requires project-specific parameters."
    )

    st.download_button(
        "⬇️ Download Load JSON",
        json_bytes(load_data),
        "load_data_BUILD25.json",
        "application/json"
    )


# =========================================================
# STRUCTURAL MODEL
# =========================================================

elif module == "🧩 Structural Model":

    st.header("🧩 Structural Model")

    model = st.session_state.structural_model

    if not model:

        st.warning(
            "No structural model available. "
            "Generate and approve proposal in BUILD 25."
        )

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Nodes",
            len(model.get("nodes", []))
        )

        c2.metric(
            "Columns",
            len(model.get("columns", []))
        )

        c3.metric(
            "Beams",
            len(model.get("beams", []))
        )

        st.subheader("Model QC")

        qc = []

        nodes = model.get(
            "nodes",
            []
        )

        qc.append(
            {
                "Check": "Node availability",
                "Status": (
                    "PASS"
                    if nodes
                    else "FAIL"
                )
            }
        )

        qc.append(
            {
                "Check": "Column availability",
                "Status": (
                    "PASS"
                    if model.get("columns")
                    else "FAIL"
                )
            }
        )

        qc.append(
            {
                "Check": "Beam availability",
                "Status": (
                    "PASS"
                    if model.get("beams")
                    else "FAIL"
                )
            }
        )

        st.dataframe(
            pd.DataFrame(qc),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Structural Model JSON",
            json_bytes(model),
            "structural_model_BUILD25.json",
            "application/json"
        )


# =========================================================
# ANALYSIS ENGINE
# =========================================================

elif module == "📐 Analysis Engine":

    st.header("📐 Analysis Engine")

    model = st.session_state.structural_model

    if not model:

        st.warning(
            "Create approved structural model first."
        )

    else:

        load = st.session_state.load_data

        span = st.number_input(
            "Representative Beam Span (m)",
            min_value=1.0,
            value=4.0
        )

        line_load = st.number_input(
            "Beam Line Load (kN/m)",
            min_value=0.0,
            value=15.0
        )

        w = line_load

        M = (
            w
            * span
            * span
            / 8.0
        )

        V = (
            w
            * span
            / 2.0
        )

        column_load = (
            w
            * span
            * span
        )

        sbc = safe_float(
            st.session_state.project.get(
                "sbc",
                150
            ),
            150
        )

        foundation_area = (
            column_load
            / sbc
            if sbc > 0
            else 0
        )

        analysis = {
            "representative_span_m": span,
            "beam_line_load_kN_m": w,
            "beam_Mmax_kNm": M,
            "beam_Vmax_kN": V,
            "approx_column_load_kN": column_load,
            "preliminary_foundation_area_m2": foundation_area,
            "analysis_status": "PRELIMINARY GRAVITY ANALYSIS"
        }

        st.session_state.analysis_results = analysis

        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Result": k,
                        "Value": round(v, 3)
                        if isinstance(v, (int, float))
                        else v
                    }
                    for k, v in analysis.items()
                ]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            "This is not a full FEM/ETABS/SAP/STAAD solver. "
            "Final gravity, wind, seismic, modal and P-Delta analysis "
            "requires validated structural analysis."
        )

        st.download_button(
            "⬇️ Download Analysis JSON",
            json_bytes(analysis),
            "analysis_results_BUILD25.json",
            "application/json"
        )


# =========================================================
# RCC BEAM DESIGN
# =========================================================

elif module == "🔩 RCC Beam Design":

    st.header("🔩 RCC Beam Design")

    analysis = st.session_state.analysis_results

    Mu = st.number_input(
        "Factored Moment Mu (kNm)",
        min_value=0.0,
        value=safe_float(
            analysis.get(
                "beam_Mmax_kNm",
                100
            ),
            100
        )
    )

    Vu = st.number_input(
        "Factored Shear Vu (kN)",
        min_value=0.0,
        value=safe_float(
            analysis.get(
                "beam_Vmax_kN",
                50
            ),
            50
        )
    )

    b = st.number_input(
        "Beam Width b (mm)",
        min_value=150,
        value=230
    )

    D = st.number_input(
        "Beam Depth D (mm)",
        min_value=250,
        value=450
    )

    cover = st.number_input(
        "Effective Cover (mm)",
        min_value=20,
        value=40
    )

    fck = st.number_input(
        "fck (MPa)",
        min_value=15.0,
        value=25.0
    )

    fy = st.number_input(
        "fy (MPa)",
        min_value=250.0,
        value=500.0
    )

    d = D - cover

    Mu_Nmm = Mu * 1e6

    Ast_req = (
        Mu_Nmm
        /
        (
            0.87
            * fy
            * 0.9
            * d
        )
        if fy > 0 and d > 0
        else 0
    )

    Ast_min = (
        0.85
        * b
        * d
        / fy
        if fy > 0
        else 0
    )

    Ast_design = max(
        Ast_req,
        Ast_min
    )

    trial_bars = [12, 16, 20, 25, 28, 32]

    selected_bar = 12
    selected_n = 2

    for dia in trial_bars:

        n = math.ceil(
            Ast_design
            /
            bar_area(dia)
        )

        if n >= 2:

            selected_bar = dia
            selected_n = n
            break

    Ast_provided = (
        selected_n
        * bar_area(selected_bar)
    )

    result = {
        "Mu_kNm": Mu,
        "Vu_kN": Vu,
        "effective_depth_mm": d,
        "Ast_required_mm2": Ast_design,
        "Ast_provided_mm2": Ast_provided,
        "main_bar_dia_mm": selected_bar,
        "main_bar_count": selected_n,
        "status": (
            "PASS"
            if Ast_provided >= Ast_design
            else "REVIEW"
        )
    }

    st.session_state.beam_design = result

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Parameter": k,
                    "Value": round(v, 3)
                    if isinstance(v, (int, float))
                    else v
                }
                for k, v in result.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Preliminary beam design only. "
        "Final IS 456 flexure, shear, torsion, anchorage, "
        "development length and IS 13920 detailing must be verified."
    )


# =========================================================
# RCC SLAB DESIGN
# =========================================================

elif module == "⬛ RCC Slab Design":

    st.header("⬛ RCC Slab Design")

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

    thickness = st.number_input(
        "Slab Thickness (mm)",
        min_value=100,
        value=150
    )

    live = st.number_input(
        "Live Load (kN/m²)",
        min_value=0.0,
        value=2.0
    )

    finish = st.number_input(
        "Floor Finish (kN/m²)",
        min_value=0.0,
        value=1.0
    )

    self_weight = (
        thickness / 1000
    ) * 25

    wu = 1.5 * (
        self_weight
        + finish
        + live
    )

    ratio = (
        Ly / Lx
        if Lx > 0
        else 0
    )

    slab_type = (
        "ONE-WAY"
        if ratio >= 2
        else "TWO-WAY"
    )

    Mu = (
        wu
        * Lx
        * Lx
        / 8
    )

    d = thickness - 25

    Ast = (
        Mu
        * 1e6
        /
        (
            0.87
            * 500
            * 0.9
            * d
        )
        if d > 0
        else 0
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

    dia = 10

    n = max(
        2,
        math.ceil(
            Ast_design
            /
            bar_area(dia)
        )
    )

    spacing = (
        1000
        /
        n
        if n > 0
        else 300
    )

    spacing = min(
        300,
        max(
            75,
            spacing
        )
    )

    result = {
        "slab_type": slab_type,
        "Lx_m": Lx,
        "Ly_m": Ly,
        "thickness_mm": thickness,
        "factored_load_kN_m2": wu,
        "Mu_kNm_m": Mu,
        "Ast_required_mm2_m": Ast_design,
        "bar": f"{n} nos {dia} mm per m framework",
        "spacing_mm": spacing,
        "status": "PRELIMINARY"
    }

    st.session_state.slab_design = result

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Parameter": k,
                    "Value": round(v, 3)
                    if isinstance(v, (int, float))
                    else v
                }
                for k, v in result.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Two-way slab coefficients, support conditions, "
        "shear and deflection must be verified against IS 456."
    )


# =========================================================
# RCC COLUMN DESIGN
# =========================================================

elif module == "🏢 RCC Column Design":

    st.header("🏢 RCC Column Design")

    b = st.number_input(
        "Column Width b (mm)",
        min_value=200,
        value=300
    )

    D = st.number_input(
        "Column Depth D (mm)",
        min_value=200,
        value=300
    )

    Pu = st.number_input(
        "Factored Axial Load Pu (kN)",
        min_value=0.0,
        value=500.0
    )

    fck = st.number_input(
        "Concrete fck (MPa)",
        min_value=15.0,
        value=25.0
    )

    fy = st.number_input(
        "Steel fy (MPa)",
        min_value=250.0,
        value=500.0
    )

    Ag = b * D

    Ast_min = (
        0.008
        * Ag
    )

    Ast_max = (
        0.06
        * Ag
    )

    Ac = (
        Ag
        - Ast_min
    )

    Pu_capacity = (
        0.4
        * fck
        * Ac
        +
        0.67
        * fy
        * Ast_min
    ) / 1000

    dia = st.selectbox(
        "Trial Longitudinal Bar",
        [
            12,
            16,
            20,
            25,
            28,
            32
        ]
    )

    n = max(
        4,
        math.ceil(
            Ast_min
            /
            bar_area(dia)
        )
    )

    Ast_provided = (
        n
        * bar_area(dia)
    )

    result = {
        "Ag_mm2": Ag,
        "Ast_min_mm2": Ast_min,
        "Ast_max_mm2": Ast_max,
        "Ast_provided_mm2": Ast_provided,
        "bars": f"{n} nos {dia} mm",
        "preliminary_capacity_kN": Pu_capacity,
        "Pu_kN": Pu,
        "status": (
            "PASS"
            if (
                Ast_provided <= Ast_max
                and Pu_capacity >= Pu
            )
            else "REVIEW"
        )
    }

    st.session_state.column_design = result

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Parameter": k,
                    "Value": round(v, 3)
                    if isinstance(v, (int, float))
                    else v
                }
                for k, v in result.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Column design requires full axial-moment interaction, "
        "slenderness, minimum eccentricity and IS 13920 detailing verification."
    )


# =========================================================
# FOUNDATION
# =========================================================

elif module == "⬇️ Foundation Design":

    st.header("⬇️ Foundation Design")

    Pu_service = st.number_input(
        "Service Axial Load (kN)",
        min_value=0.0,
        value=500.0
    )

    Pu_factored = st.number_input(
        "Factored Axial Load (kN)",
        min_value=0.0,
        value=750.0
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        min_value=25.0,
        value=safe_float(
            st.session_state.project.get(
                "sbc",
                150
            ),
            150
        )
    )

    L = st.number_input(
        "Footing Length (m)",
        min_value=0.5,
        value=2.0
    )

    B = st.number_input(
        "Footing Width (m)",
        min_value=0.5,
        value=2.0
    )

    D = st.number_input(
        "Footing Depth (mm)",
        min_value=150,
        value=450
    )

    area_required = (
        Pu_service
        /
        sbc
        if sbc > 0
        else 0
    )

    area_provided = L * B

    q_service = (
        Pu_service
        /
        area_provided
        if area_provided > 0
        else 0
    )

    projection = (
        L - 0.3
    ) / 2

    d = D - 50

    Mu = (
        Pu_factored
        * projection
        * projection
        / 2
    )

    Ast = (
        Mu
        * 1e6
        /
        (
            0.87
            * 500
            * 0.9
            * d
        )
        if d > 0
        else 0
    )

    Ast_min = (
        0.0012
        * 1000
        * D
    )

    result = {
        "required_area_m2": area_required,
        "provided_area_m2": area_provided,
        "service_pressure_kN_m2": q_service,
        "projection_m": projection,
        "preliminary_Mu_kNm": Mu,
        "Ast_required_mm2_m": max(
            Ast,
            Ast_min
        ),
        "status": (
            "PASS"
            if area_provided >= area_required
            and q_service <= sbc
            else "REVIEW"
        )
    }

    st.session_state.foundation_design = result

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Parameter": k,
                    "Value": round(v, 3)
                    if isinstance(v, (int, float))
                    else v
                }
                for k, v in result.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Final footing design requires geotechnical report, "
        "one-way shear, punching shear, bending, development length, "
        "settlement and soil pressure verification."
    )


# =========================================================
# SAFETY QC
# =========================================================

elif module == "🛡️ Safety & QC":

    st.header("🛡️ Structural Safety & QC")

    rows = []

    rows.append(
        {
            "Check": "Project Data",
            "Status": (
                "PASS"
                if st.session_state.project
                else "MISSING"
            )
        }
    )

    rows.append(
        {
            "Check": "Architecture Plan",
            "Status": (
                "PASS"
                if st.session_state.architecture_plan
                else "MISSING"
            )
        }
    )

    rows.append(
        {
            "Check": "Architecture Geometry",
            "Status": (
                "PASS"
                if st.session_state.architecture_geometry
                else "MISSING"
            )
        }
    )

    proposal = st.session_state.structural_proposal

    rows.append(
        {
            "Check": "Engineer Structural Proposal Approval",
            "Status": (
                "PASS"
                if proposal.get(
                    "approval_status"
                )
                == "APPROVED FOR STRUCTURAL MODEL"
                else "REVIEW"
            )
        }
    )

    rows.append(
        {
            "Check": "Structural Model",
            "Status": (
                "PASS"
                if st.session_state.structural_model
                else "MISSING"
            )
        }
    )

    rows.append(
        {
            "Check": "Gravity Analysis",
            "Status": (
                "PASS"
                if st.session_state.analysis_results
                else "MISSING"
            )
        }
    )

    rows.append(
        {
            "Check": "RCC Beam",
            "Status": (
                "PASS"
                if st.session_state.beam_design
                else "REVIEW"
            )
        }
    )

    rows.append(
        {
            "Check": "RCC Slab",
            "Status": (
                "PASS"
                if st.session_state.slab_design
                else "REVIEW"
            )
        }
    )

    rows.append(
        {
            "Check": "RCC Column",
            "Status": (
                "PASS"
                if st.session_state.column_design
                else "REVIEW"
            )
        }
    )

    rows.append(
        {
            "Check": "Foundation",
            "Status": (
                "PASS"
                if st.session_state.foundation_design
                else "REVIEW"
            )
        }
    )

    rows.append(
        {
            "Check": "Full FEM / Seismic / P-Delta",
            "Status": "REVIEW"
        }
    )

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    statuses = df["Status"].tolist()

    if "MISSING" in statuses or "FAIL" in statuses:

        overall = "🔴 RED"

    elif "REVIEW" in statuses:

        overall = "🟠 AMBER"

    else:

        overall = "🟢 GREEN"

    st.subheader(
        f"Overall QC Status: {overall}"
    )

    st.session_state.safety_qc = {
        "rows": rows,
        "overall": overall
    }

    st.warning(
        "QC result is an automated preliminary screening, "
        "not a structural safety certificate."
    )


# =========================================================
# STRUCTURAL DRAWINGS
# =========================================================

elif module == "📐 Structural Drawings":

    st.header("📐 Structural Drawings")

    model = st.session_state.structural_model

    if not model:

        st.warning(
            "Generate structural model first."
        )

    else:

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

        scale = st.selectbox(
            "Scale",
            [
                "1:20",
                "1:25",
                "1:50",
                "1:100"
            ]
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

        sheet = {
            "drawing_type": drawing_type,
            "scale": scale,
            "status": status,
            "title_block": title_block(),
            "nodes": len(
                model.get(
                    "nodes",
                    []
                )
            ),
            "columns": len(
                model.get(
                    "columns",
                    []
                )
            ),
            "beams": len(
                model.get(
                    "beams",
                    []
                )
            ),
            "slabs": len(
                model.get(
                    "slabs",
                    []
                )
            )
        }

        st.session_state.drawing_sheets = sheet

        st.json(sheet)

        st.download_button(
            "⬇️ Download Drawing Sheet JSON",
            json_bytes(sheet),
            "drawing_sheet.json",
            "application/json"
        )


# =========================================================
# BBS
# =========================================================

elif module == "🧲 BBS & Reinforcement":

    st.header("🧲 Bar Bending Schedule")

    rows = []

    beam = st.session_state.beam_design

    if beam:

        rows.append(
            {
                "Bar Mark": "B1",
                "Element": "Beam",
                "Dia mm": beam.get(
                    "main_bar_dia_mm",
                    16
                ),
                "Qty": beam.get(
                    "main_bar_count",
                    2
                ),
                "Cut Length m": 4.0,
            }
        )

    column = st.session_state.column_design

    if column:

        rows.append(
            {
                "Bar Mark": "C1",
                "Element": "Column",
                "Dia mm": 16,
                "Qty": 4,
                "Cut Length m": 3.0,
            }
        )

    footing = st.session_state.foundation_design

    if footing:

        rows.append(
            {
                "Bar Mark": "F1",
                "Element": "Footing",
                "Dia mm": 12,
                "Qty": 20,
                "Cut Length m": 1.8,
            }
        )

    if rows:

        df = pd.DataFrame(rows)

        df["Total Length m"] = (
            df["Qty"]
            * df["Cut Length m"]
        )

        df["Unit Weight kg/m"] = (
            df["Dia mm"]
            * df["Dia mm"]
            / 162
        )

        df["Total Weight kg"] = (
            df["Total Length m"]
            * df["Unit Weight kg/m"]
        )

        st.session_state.bbs_data = (
            df.to_dict(
                orient="records"
            )
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download BBS CSV",
            df.to_csv(index=False),
            "BBS_BUILD25.csv",
            "text/csv"
        )

    else:

        st.info(
            "Complete RCC design modules first."
        )


# =========================================================
# BOQ
# =========================================================

elif module == "📦 BOQ & Quantity":

    st.header("📦 BOQ & Quantity Estimation")

    length = st.number_input(
        "Building Length (m)",
        min_value=1.0,
        value=safe_float(
            st.session_state.architecture_geometry.get(
                "length",
                12
            ),
            12
        )
    )

    width = st.number_input(
        "Building Width (m)",
        min_value=1.0,
        value=safe_float(
            st.session_state.architecture_geometry.get(
                "width",
                10
            ),
            10
        )
    )

    storeys = st.number_input(
        "Storeys",
        min_value=1,
        value=safe_int(
            st.session_state.project.get(
                "storeys",
                2
            ),
            2
        )
    )

    slab_t = st.number_input(
        "Slab Thickness (m)",
        min_value=0.08,
        value=0.15
    )

    floor_area = length * width

    slab_volume = (
        floor_area
        * slab_t
        * storeys
    )

    approx_beam = (
        floor_area
        * 0.10
        * storeys
    )

    approx_column = (
        floor_area
        * 0.05
        * storeys
    )

    items = [
        {
            "Item": "RCC Slab",
            "Quantity": slab_volume,
            "Unit": "m³"
        },
        {
            "Item": "RCC Beam",
            "Quantity": approx_beam,
            "Unit": "m³"
        },
        {
            "Item": "RCC Column",
            "Quantity": approx_column,
            "Unit": "m³"
        }
    ]

    bbs = st.session_state.bbs_data

    if bbs:

        steel_weight = sum(
            safe_float(
                r.get(
                    "Total Weight kg",
                    0
                )
            )
            for r in bbs
        )

    else:

        steel_weight = 0

    items.append(
        {
            "Item": "Reinforcement Steel",
            "Quantity": steel_weight / 1000,
            "Unit": "tonne"
        }
    )

    df = pd.DataFrame(items)

    st.session_state.boq_data = (
        df.to_dict(
            orient="records"
        )
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download BOQ CSV",
        df.to_csv(index=False),
        "BOQ_BUILD25.csv",
        "text/csv"
    )


# =========================================================
# FINAL REPORT
# =========================================================

elif module == "📑 Final Structural Report":

    st.header("📑 Final Structural Report")

    p = st.session_state.project

    report_data = [
        [
            "Project",
            p.get(
                "project_name",
                "Not Defined"
            )
        ],
        [
            "Client",
            p.get(
                "client",
                "Not Defined"
            )
        ],
        [
            "Location",
            p.get(
                "location",
                "Not Defined"
            )
        ],
        [
            "Concrete",
            p.get(
                "concrete_grade",
                "—"
            )
        ],
        [
            "Steel",
            p.get(
                "steel_grade",
                "—"
            )
        ],
        [
            "Storeys",
            p.get(
                "storeys",
                "—"
            )
        ],
        [
            "Structural System",
            p.get(
                "structural_system",
                "—"
            )
        ],
        [
            "Seismic Zone",
            p.get(
                "seismic_zone",
                "—"
            )
        ]
    ]

    st.subheader("Project Report Summary")

    st.dataframe(
        pd.DataFrame(
            report_data,
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Design Basis")

    st.write(
        """
        Applicable code framework includes IS 456,
        IS 875 Parts 1–5, IS 1893, IS 13920,
        IS 1786, IS 1904, IS 6403 and IS 2911
        where applicable.
        """
    )

    st.subheader("Current Design Status")

    status_data = {
        "Architecture": bool(
            st.session_state.architecture_plan
        ),
        "Architecture Geometry": bool(
            st.session_state.architecture_geometry
        ),
        "Structural Proposal": bool(
            st.session_state.structural_proposal
        ),
        "Structural Model": bool(
            st.session_state.structural_model
        ),
        "Analysis": bool(
            st.session_state.analysis_results
        ),
        "Beam Design": bool(
            st.session_state.beam_design
        ),
        "Slab Design": bool(
            st.session_state.slab_design
        ),
        "Column Design": bool(
            st.session_state.column_design
        ),
        "Foundation": bool(
            st.session_state.foundation_design
        ),
        "Safety QC": bool(
            st.session_state.safety_qc
        )
    }

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Module": k,
                    "Available": "YES" if v else "NO"
                }
                for k, v
                in status_data.items()
            ]
        ),
        use_container_width=True,
        hide_index=True
    )

    def build_pdf():

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()

        story = []

        story.append(
            Paragraph(
                "RAZA CONSULTANCY ASSOCIATES",
                styles["Title"]
            )
        )

        story.append(
            Paragraph(
                "SHIVPUR VARANASI",
                styles["Heading2"]
            )
        )

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "FINAL STRUCTURAL ENGINEERING REPORT",
                styles["Heading1"]
            )
        )

        story.append(
            Spacer(
                1,
                10
            )
        )

        table = Table(
            report_data,
            colWidths=[
                160,
                330
            ]
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.black
                    ),
                    (
                        "BACKGROUND",
                        (0, 0),
                        (0, -1),
                        colors.lightgrey
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP"
                    )
                ]
            )
        )

        story.append(table)

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "Engineering Disclaimer",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                "This report contains automated preliminary "
                "engineering calculations and screening. "
                "Final structural analysis, design, detailing, "
                "code verification and construction issue drawings "
                "must be reviewed and approved by a qualified "
                "structural engineer.",
                styles["BodyText"]
            )
        )

        doc.build(story)

        return buffer.getvalue()

    if st.button(
        "📄 GENERATE FINAL PDF"
    ):

        pdf_data = build_pdf()

        st.download_button(
            "⬇️ Download Structural Report PDF",
            pdf_data,
            "RAZA_FINAL_STRUCTURAL_REPORT_BUILD25.pdf",
            "application/pdf"
        )


# =========================================================
# BUILD 16 — AUTO DXF
# =========================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.header("🗂️ BUILD 16 — Auto DXF")

    if not EZDXF_AVAILABLE:

        st.error(
            "ezdxf library is not available."
        )

    elif not st.session_state.structural_model:

        st.warning(
            "Create structural model first."
        )

    else:

        if st.button(
            "⚙️ Generate Auto DXF"
        ):

            doc = ezdxf.new(
                "R2010"
            )

            msp = doc.modelspace()

            for layer in [
                "GRID",
                "COLUMN",
                "BEAM",
                "SLAB",
                "FOUNDATION",
                "TEXT"
            ]:

                if layer not in doc.layers:

                    doc.layers.new(
                        layer
                    )

            model = st.session_state.structural_model

            for node in model.get(
                "nodes",
                []
            ):

                x = node["x"] * 1000
                y = node["y"] * 1000

                msp.add_circle(
                    (x, y),
                    50,
                    dxfattribs={
                        "layer": "GRID"
                    }
                )

            buffer = BytesIO()

            doc.write(
                buffer
            )

            buffer.seek(0)

            st.download_button(
                "⬇️ Download Auto DXF",
                buffer.getvalue(),
                "RAZA_AUTO_DXF_BUILD16.dxf",
                "application/dxf"
            )


# =========================================================
# BUILD 17 — DETAILING DXF
# =========================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.header("🧲 BUILD 17 — Reinforcement Detailing DXF")

    if not EZDXF_AVAILABLE:

        st.error(
            "ezdxf is not installed."
        )

    else:

        if st.button(
            "Generate Reinforcement Detail DXF"
        ):

            doc = ezdxf.new(
                "R2010"
            )

            msp = doc.modelspace()

            layers = [
                "GRID",
                "COLUMN",
                "BEAM",
                "SLAB",
                "FOUNDATION",
                "REINFORCEMENT",
                "STIRRUP",
                "DIMENSION",
                "TEXT",
                "SECTION",
                "TITLEBLOCK"
            ]

            for layer in layers:

                if layer not in doc.layers:

                    doc.layers.new(
                        layer
                    )

            x0 = 0
            y0 = 0

            msp.add_lwpolyline(
                [
                    (x0, y0),
                    (5000, y0),
                    (5000, 500),
                    (x0, 500),
                    (x0, y0)
                ],
                dxfattribs={
                    "layer": "BEAM"
                }
            )

            for x in [
                300,
                4700
            ]:

                msp.add_circle(
                    (x, 250),
                    25,
                    dxfattribs={
                        "layer": "REINFORCEMENT"
                    }
                )

            msp.add_text(
                "RAZA CONSULTANCY ASSOCIATES",
                dxfattribs={
                    "height": 150,
                    "layer": "TITLEBLOCK"
                }
            ).set_placement(
                (0, -500)
            )

            buffer = BytesIO()

            doc.write(
                buffer
            )

            buffer.seek(0)

            st.download_button(
                "⬇️ Download Detailing DXF",
                buffer.getvalue(),
                "RAZA_REINFORCEMENT_DETAILING_BUILD17.dxf",
                "application/dxf"
            )


# =========================================================
# BUILD 18 — DRAWING SHEETS
# =========================================================

elif module == "📄 BUILD 18 — Drawing Sheets":

    st.header("📄 BUILD 18 — Drawing Sheets")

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
        "S-501 Sections / Details",
        "S-601 BBS"
    ]

    selected = st.multiselect(
        "Select Sheets",
        sheets,
        default=sheets
    )

    package = {
        "project": project_name(),
        "firm": "RAZA CONSULTANCY ASSOCIATES",
        "location": "SHIVPUR VARANASI",
        "sheets": selected,
        "revision": "R0"
    }

    st.session_state.drawing_sheets = package

    st.dataframe(
        pd.DataFrame(
            {
                "Sheet": selected
            }
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Sheet Index",
        json_bytes(package),
        "drawing_sheets_BUILD18.json",
        "application/json"
    )


# =========================================================
# BUILD 19 — MODEL DRAWING
# =========================================================

elif module == "🖥️ BUILD 19 — Model Drawing":

    st.header("🖥️ BUILD 19 — Model Drawing")

    model = st.session_state.structural_model

    if not model:

        st.warning(
            "Structural model not available."
        )

    else:

        st.metric(
            "Model Nodes",
            len(
                model.get(
                    "nodes",
                    []
                )
            )
        )

        st.metric(
            "Model Beams",
            len(
                model.get(
                    "beams",
                    []
                )
            )
        )

        st.subheader("Model Geometry")

        nodes = pd.DataFrame(
            model.get(
                "nodes",
                []
            )
        )

        if not nodes.empty:

            st.dataframe(
                nodes,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Model Geometry CSV",
                nodes.to_csv(
                    index=False
                ),
                "model_geometry_BUILD19.csv",
                "text/csv"
            )


# =========================================================
# BUILD 20 — GRAPHICAL DRAWING
# =========================================================

elif module == "🖼️ BUILD 20 — Graphical Drawing":

    st.header(
        "🖼️ BUILD 20 — Graphical Structural Drawing"
    )

    model = st.session_state.structural_model

    if not model:

        st.warning(
            "Generate structural model first."
        )

    else:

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

        floor = st.number_input(
            "Floor Level",
            min_value=0,
            value=1
        )

        paper = st.selectbox(
            "Paper",
            [
                "A1",
                "A2",
                "A3"
            ]
        )

        scale = st.selectbox(
            "Scale",
            [
                "1:20",
                "1:25",
                "1:50",
                "1:100"
            ]
        )

        revision = st.text_input(
            "Revision",
            "R0"
        )

        drawing_status = st.selectbox(
            "Status",
            [
                "PRELIMINARY",
                "FOR REVIEW",
                "FOR APPROVAL",
                "FOR CONSTRUCTION"
            ]
        )

        if st.button(
            "🖼️ GENERATE GRAPHICAL DRAWING"
        ):

            graphical = {
                "drawing_type": drawing_type,
                "floor": floor,
                "paper": paper,
                "scale": scale,
                "revision": revision,
                "status": drawing_status,
                "nodes": len(
                    model.get(
                        "nodes",
                        []
                    )
                ),
                "columns": len(
                    model.get(
                        "columns",
                        []
                    )
                ),
                "beams": len(
                    model.get(
                        "beams",
                        []
                    )
                ),
                "slabs": len(
                    model.get(
                        "slabs",
                        []
                    )
                )
            }

            st.session_state.graphical_drawings = graphical

            st.success(
                "Graphical drawing data generated."
            )

            st.json(graphical)

            st.download_button(
                "⬇️ Download Drawing Data",
                json_bytes(graphical),
                "graphical_drawing_BUILD20.json",
                "application/json"
            )


# =========================================================
# BUILD 21 — CAD DRAWING
# =========================================================

elif module == "📐 BUILD 21 — CAD Drawing":

    st.header("📐 BUILD 21 — CAD Drawing")

    if not EZDXF_AVAILABLE:

        st.error(
            "ezdxf is not available."
        )

    elif not st.session_state.structural_model:

        st.warning(
            "Generate structural model first."
        )

    else:

        if st.button(
            "⚙️ GENERATE CAD DRAWING"
        ):

            doc = ezdxf.new(
                "R2010"
            )

            msp = doc.modelspace()

            for layer in [
                "GRID",
                "COLUMN",
                "BEAM",
                "SLAB",
                "DIMENSION",
                "TEXT",
                "TITLEBLOCK"
            ]:

                if layer not in doc.layers:

                    doc.layers.new(
                        layer
                    )

            model = st.session_state.structural_model

            for beam in model.get(
                "beams",
                []
            ):

                msp.add_line(
                    (
                        beam["x1"] * 1000,
                        beam["y1"] * 1000
                    ),
                    (
                        beam["x2"] * 1000,
                        beam["y2"] * 1000
                    ),
                    dxfattribs={
                        "layer": "BEAM"
                    }
                )

            for column in model.get(
                "columns",
                []
            ):

                x = column["x"] * 1000
                y = column["y"] * 1000

                size = 300

                msp.add_lwpolyline(
                    [
                        (
                            x - size / 2,
                            y - size / 2
                        ),
                        (
                            x + size / 2,
                            y - size / 2
                        ),
                        (
                            x + size / 2,
                            y + size / 2
                        ),
                        (
                            x - size / 2,
                            y + size / 2
                        ),
                        (
                            x - size / 2,
                            y - size / 2
                        )
                    ],
                    dxfattribs={
                        "layer": "COLUMN"
                    }
                )

            msp.add_text(
                "RAZA CONSULTANCY ASSOCIATES",
                dxfattribs={
                    "height": 200,
                    "layer": "TITLEBLOCK"
                }
            ).set_placement(
                (0, -1000)
            )

            buffer = BytesIO()

            doc.write(
                buffer
            )

            buffer.seek(0)

            st.download_button(
                "⬇️ Download CAD DXF",
                buffer.getvalue(),
                "RAZA_CAD_DRAWING_BUILD21.dxf",
                "application/dxf"
            )


# =========================================================
# BUILD 22 — DRAWING PACKAGE
# =========================================================

elif module == "📚 BUILD 22 — Drawing Package":

    st.header(
        "📚 BUILD 22 — Complete Drawing Package"
    )

    package = {
        "firm": "RAZA CONSULTANCY ASSOCIATES",
        "location": "SHIVPUR VARANASI",
        "project": project_name(),
        "drawing_index": [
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
            "S-501 Sections / Details",
            "S-601 BBS"
        ],
        "project_status": (
            "PRELIMINARY / ENGINEER REVIEW"
        )
    }

    st.session_state.drawing_package = package

    st.dataframe(
        pd.DataFrame(
            {
                "Sheet No.": [
                    x.split(" ")[0]
                    for x in package["drawing_index"]
                ],
                "Drawing": [
                    " ".join(
                        x.split(" ")[1:]
                    )
                    for x in package["drawing_index"]
                ]
            }
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Complete Drawing Package JSON",
        json_bytes(package),
        "RAZA_DRAWING_PACKAGE_BUILD22.json",
        "application/json"
    )


# =========================================================
# FOOTER
# =========================================================

st.sidebar.markdown("---")

st.sidebar.caption(
    "RAZA STRUCTURAL AUTOMATION"
)

st.sidebar.caption(
    "RAZA CONSULTANCY ASSOCIATES"
)

st.sidebar.caption(
    "SHIVPUR VARANASI"
)

st.sidebar.caption(
    "Build 25 Final"
)
