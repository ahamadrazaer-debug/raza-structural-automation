import streamlit as st
import pandas as pd
import numpy as np
import math
import json
import os
import io
from datetime import datetime

# ============================================================
# RAZA STRUCTURAL AUTOMATION
# BUILD 25 - ARCHITECTURE TO STRUCTURAL GRID & MEMBER PROPOSAL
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

DEFAULT_STATE = {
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
    "architecture_plan": {},
    "architecture_geometry": {},
    "structural_proposal": {}
}

for key, value in DEFAULT_STATE.items():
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
        "Project Name",
        "RAZA Structural Project"
    )


def client_name():
    return st.session_state.project.get(
        "Client",
        "RAZA CONSULTANCY ASSOCIATES"
    )


def location_name():
    return st.session_state.project.get(
        "Location",
        "Shivpur, Varanasi"
    )


def json_bytes(data):
    return json.dumps(
        data,
        indent=2,
        default=str
    ).encode("utf-8")


def unique_sorted(values, tolerance=0.01):
    result = []

    for value in sorted(values):

        if not result:
            result.append(value)

        elif abs(value - result[-1]) > tolerance:
            result.append(value)

    return result


def make_grid_positions(length, spacing, minimum_lines=2):
    length = safe_float(length)
    spacing = safe_float(spacing)

    if length <= 0:
        return [0.0, 4.0]

    if spacing <= 0:
        spacing = 4.0

    count = max(
        minimum_lines,
        int(math.ceil(length / spacing)) + 1
    )

    actual_spacing = length / (count - 1)

    return [
        round(i * actual_spacing, 3)
        for i in range(count)
    ]


def distance_point_to_grid(
    x,
    y,
    grid_x,
    grid_y
):
    dx = min(
        abs(x - gx)
        for gx in grid_x
    )

    dy = min(
        abs(y - gy)
        for gy in grid_y
    )

    return math.sqrt(
        dx * dx +
        dy * dy
    )


def generate_structural_grid(
    length,
    width,
    spacing_x,
    spacing_y
):

    x_positions = make_grid_positions(
        length,
        spacing_x
    )

    y_positions = make_grid_positions(
        width,
        spacing_y
    )

    grid_x = []

    for index, x in enumerate(
        x_positions
    ):

        label = chr(
            65 + index
        ) if index < 26 else f"X{index + 1}"

        grid_x.append({
            "label": label,
            "x": x
        })

    grid_y = []

    for index, y in enumerate(
        y_positions
    ):

        grid_y.append({
            "label": str(index + 1),
            "y": y
        })

    return grid_x, grid_y


def generate_columns(
    grid_x,
    grid_y
):

    columns = []

    for gx in grid_x:

        for gy in grid_y:

            columns.append({
                "id": f"C-{gx['label']}{gy['label']}",
                "grid_x": gx["label"],
                "grid_y": gy["label"],
                "x": gx["x"],
                "y": gy["y"],
                "status": "PROPOSED"
            })

    return columns


def generate_beams(
    grid_x,
    grid_y
):

    beams = []
    counter = 1

    # X direction beams
    for gy in grid_y:

        for i in range(
            len(grid_x) - 1
        ):

            g1 = grid_x[i]
            g2 = grid_x[i + 1]

            beams.append({
                "id": f"BX-{counter:03d}",
                "direction": "X",
                "grid_line": gy["label"],
                "start_grid": (
                    f"{g1['label']}{gy['label']}"
                ),
                "end_grid": (
                    f"{g2['label']}{gy['label']}"
                ),
                "x1": g1["x"],
                "y1": gy["y"],
                "x2": g2["x"],
                "y2": gy["y"],
                "span_m": round(
                    abs(g2["x"] - g1["x"]),
                    3
                ),
                "status": "PROPOSED"
            })

            counter += 1

    # Y direction beams
    for gx in grid_x:

        for i in range(
            len(grid_y) - 1
        ):

            g1 = grid_y[i]
            g2 = grid_y[i + 1]

            beams.append({
                "id": f"BY-{counter:03d}",
                "direction": "Y",
                "grid_line": gx["label"],
                "start_grid": (
                    f"{gx['label']}{g1['label']}"
                ),
                "end_grid": (
                    f"{gx['label']}{g2['label']}"
                ),
                "x1": gx["x"],
                "y1": g1["y"],
                "x2": gx["x"],
                "y2": g2["y"],
                "span_m": round(
                    abs(g2["y"] - g1["y"]),
                    3
                ),
                "status": "PROPOSED"
            })

            counter += 1

    return beams


def generate_slabs(
    grid_x,
    grid_y
):

    slabs = []
    counter = 1

    for ix in range(
        len(grid_x) - 1
    ):

        for iy in range(
            len(grid_y) - 1
        ):

            x1 = grid_x[ix]["x"]
            x2 = grid_x[ix + 1]["x"]

            y1 = grid_y[iy]["y"]
            y2 = grid_y[iy + 1]["y"]

            lx = abs(x2 - x1)
            ly = abs(y2 - y1)

            slab_type = (
                "ONE-WAY"
                if max(lx, ly) / min(lx, ly) >= 2
                else "TWO-WAY"
            )

            slabs.append({
                "id": f"S-{counter:03d}",
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "Lx_m": round(
                    min(lx, ly),
                    3
                ),
                "Ly_m": round(
                    max(lx, ly),
                    3
                ),
                "area_m2": round(
                    lx * ly,
                    3
                ),
                "type": slab_type,
                "status": "PROPOSED"
            })

            counter += 1

    return slabs


def create_architecture_based_proposal(
    length,
    width,
    spacing_x,
    spacing_y,
    floor_height,
    storeys,
    system
):

    grid_x, grid_y = generate_structural_grid(
        length,
        width,
        spacing_x,
        spacing_y
    )

    columns = generate_columns(
        grid_x,
        grid_y
    )

    beams = generate_beams(
        grid_x,
        grid_y
    )

    slabs = generate_slabs(
        grid_x,
        grid_y
    )

    return {
        "created_at": datetime.now().isoformat(),
        "design_basis": {
            "length_m": length,
            "width_m": width,
            "grid_spacing_x_m": spacing_x,
            "grid_spacing_y_m": spacing_y,
            "floor_height_m": floor_height,
            "storeys": storeys,
            "structural_system": system
        },
        "grid_x": grid_x,
        "grid_y": grid_y,
        "columns": columns,
        "beams": beams,
        "slabs": slabs,
        "status": "PRELIMINARY PROPOSAL",
        "engineer_approval": "PENDING"
    }


# ============================================================
# HEADER
# ============================================================

st.title(
    "🏗️ RAZA STRUCTURAL AUTOMATION"
)

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.markdown(
    """
    **Architecture → Structural Grid → Column/Beam Proposal
    → Structural Model → Analysis → RCC Design**
    """
)

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

MODULES = [
    "🏗️ BUILD 25 — Structural Proposal",
    "📐 BUILD 24 — Architecture Reader",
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

st.sidebar.caption(
    "BUILD 25"
)

st.sidebar.caption(
    "Architecture → Structural Proposal"
)


# ============================================================
# BUILD 25
# ============================================================

if module == "🏗️ BUILD 25 — Structural Proposal":

    st.header(
        "🏗️ BUILD 25 — Architecture → Structural Proposal"
    )

    st.info(
        "This module converts verified architectural dimensions "
        "into a preliminary structural grid and member proposal."
    )

    architecture = (
        st.session_state.architecture_plan
    )

    geometry = (
        st.session_state.architecture_geometry
    )

    # --------------------------------------------------------
    # INPUT STATUS
    # --------------------------------------------------------

    st.subheader(
        "1️⃣ Input Verification"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Architecture Plan",
        "AVAILABLE"
        if architecture
        else "MISSING"
    )

    c2.metric(
        "Geometry",
        "AVAILABLE"
        if geometry
        else "MISSING"
    )

    c3.metric(
        "Engineer Geometry Review",
        geometry.get(
            "review_status",
            "PENDING"
        )
        if geometry
        else "PENDING"
    )

    c4.metric(
        "Structural Proposal",
        "GENERATED"
        if st.session_state.structural_proposal
        else "NOT GENERATED"
    )

    if not architecture:

        st.error(
            "Architecture Plan is missing. "
            "Complete BUILD 23 first."
        )

    elif not geometry:

        st.warning(
            "Architecture geometry is not available. "
            "Complete BUILD 24 first."
        )

    else:

        st.divider()

        # ----------------------------------------------------
        # BUILDING DIMENSIONS
        # ----------------------------------------------------

        st.subheader(
            "2️⃣ Verified Building Geometry"
        )

        c1, c2 = st.columns(2)

        with c1:

            default_length = safe_float(
                architecture.get(
                    "overall_length_m",
                    geometry.get(
                        "manual_data",
                        {}
                    ).get(
                        "verified_length_m",
                        16.0
                    )
                ),
                16.0
            )

            building_length = st.number_input(
                "Building Length (m)",
                min_value=1.0,
                value=max(
                    1.0,
                    default_length
                ),
                step=0.1
            )

        with c2:

            default_width = safe_float(
                architecture.get(
                    "overall_width_m",
                    geometry.get(
                        "manual_data",
                        {}
                    ).get(
                        "verified_width_m",
                        12.0
                    )
                ),
                12.0
            )

            building_width = st.number_input(
                "Building Width (m)",
                min_value=1.0,
                value=max(
                    1.0,
                    default_width
                ),
                step=0.1
            )

        # ----------------------------------------------------
        # STOREYS
        # ----------------------------------------------------

        c1, c2, c3 = st.columns(3)

        with c1:

            default_floors = safe_int(
                st.session_state.project.get(
                    "Number of Storeys",
                    geometry.get(
                        "manual_data",
                        {}
                    ).get(
                        "floors",
                        1
                    )
                ),
                1
            )

            storeys = st.number_input(
                "Number of Storeys",
                min_value=1,
                value=max(
                    1,
                    default_floors
                )
            )

        with c2:

            floor_height = st.number_input(
                "Typical Floor Height (m)",
                min_value=2.0,
                value=safe_float(
                    architecture.get(
                        "floor_height_m",
                        3.0
                    ),
                    3.0
                ),
                step=0.1
            )

        with c3:

            structural_system = st.selectbox(
                "Structural System",
                [
                    "RCC Moment Resisting Frame",
                    "RCC Frame + Shear Wall",
                    "Engineer to Decide"
                ]
            )

        # ----------------------------------------------------
        # GRID SETTINGS
        # ----------------------------------------------------

        st.divider()

        st.subheader(
            "3️⃣ Preliminary Structural Grid"
        )

        st.caption(
            "Grid spacing should follow architecture as far as "
            "practical. Final grid requires engineer approval."
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            spacing_x = st.number_input(
                "Preferred X Grid Spacing (m)",
                min_value=1.0,
                max_value=12.0,
                value=4.0,
                step=0.25
            )

        with c2:

            spacing_y = st.number_input(
                "Preferred Y Grid Spacing (m)",
                min_value=1.0,
                max_value=12.0,
                value=4.0,
                step=0.25
            )

        with c3:

            grid_tolerance = st.number_input(
                "Grid Tolerance (m)",
                min_value=0.01,
                max_value=1.0,
                value=0.20,
                step=0.01
            )

        # ----------------------------------------------------
        # MEMBER SIZE OPTIONS
        # ----------------------------------------------------

        st.subheader(
            "4️⃣ Preliminary Member Sizes"
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:

            column_b = st.number_input(
                "Column Width (mm)",
                min_value=200,
                max_value=1000,
                value=300,
                step=25
            )

        with c2:

            column_d = st.number_input(
                "Column Depth (mm)",
                min_value=200,
                max_value=1000,
                value=450,
                step=25
            )

        with c3:

            beam_b = st.number_input(
                "Beam Width (mm)",
                min_value=150,
                max_value=600,
                value=230,
                step=10
            )

        with c4:

            beam_d = st.number_input(
                "Beam Depth (mm)",
                min_value=250,
                max_value=1000,
                value=450,
                step=25
            )

        slab_t = st.number_input(
            "Preliminary Slab Thickness (mm)",
            min_value=100,
            max_value=300,
            value=125,
            step=5
        )

        # ----------------------------------------------------
        # GENERATE
        # ----------------------------------------------------

        st.divider()

        if st.button(
            "🏗️ GENERATE STRUCTURAL PROPOSAL",
            type="primary",
            use_container_width=True
        ):

            proposal = create_architecture_based_proposal(
                building_length,
                building_width,
                spacing_x,
                spacing_y,
                floor_height,
                storeys,
                structural_system
            )

            proposal[
                "member_sizes"
            ] = {
                "column_b_mm": column_b,
                "column_d_mm": column_d,
                "beam_b_mm": beam_b,
                "beam_d_mm": beam_d,
                "slab_thickness_mm": slab_t
            }

            proposal[
                "grid_tolerance_m"
            ] = grid_tolerance

            st.session_state.structural_proposal = proposal

            st.success(
                "Preliminary structural grid and member proposal generated."
            )

        # ----------------------------------------------------
        # DISPLAY PROPOSAL
        # ----------------------------------------------------

        proposal = (
            st.session_state.structural_proposal
        )

        if proposal:

            st.divider()

            st.subheader(
                "📊 Proposal Summary"
            )

            grid_x = proposal.get(
                "grid_x",
                []
            )

            grid_y = proposal.get(
                "grid_y",
                []
            )

            columns = proposal.get(
                "columns",
                []
            )

            beams = proposal.get(
                "beams",
                []
            )

            slabs = proposal.get(
                "slabs",
                []
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "X Grid Lines",
                len(grid_x)
            )

            c2.metric(
                "Y Grid Lines",
                len(grid_y)
            )

            c3.metric(
                "Columns",
                len(columns)
            )

            c4.metric(
                "Beams",
                len(beams)
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Slab Panels",
                len(slabs)
            )

            c2.metric(
                "Storeys",
                proposal.get(
                    "design_basis",
                    {}
                ).get(
                    "storeys",
                    1
                )
            )

            # ------------------------------------------------
            # GRID TABLE
            # ------------------------------------------------

            st.subheader(
                "📐 Structural Grid"
            )

            grid_x_df = pd.DataFrame(
                grid_x
            )

            grid_y_df = pd.DataFrame(
                grid_y
            )

            c1, c2 = st.columns(2)

            with c1:

                st.write(
                    "X Grid"
                )

                st.dataframe(
                    grid_x_df,
                    use_container_width=True,
                    hide_index=True
                )

            with c2:

                st.write(
                    "Y Grid"
                )

                st.dataframe(
                    grid_y_df,
                    use_container_width=True,
                    hide_index=True
                )

            # ------------------------------------------------
            # COLUMN PROPOSAL
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "🏢 Column Proposal"
            )

            column_df = pd.DataFrame(
                columns
            )

            if not column_df.empty:

                column_df[
                    "Preliminary Size"
                ] = (
                    f"{column_b} × {column_d} mm"
                )

                st.dataframe(
                    column_df,
                    use_container_width=True,
                    hide_index=True
                )

            # ------------------------------------------------
            # BEAM PROPOSAL
            # ------------------------------------------------

            st.subheader(
                "🔩 Beam Proposal"
            )

            beam_df = pd.DataFrame(
                beams
            )

            if not beam_df.empty:

                beam_df[
                    "Preliminary Size"
                ] = (
                    f"{beam_b} × {beam_d} mm"
                )

                st.dataframe(
                    beam_df,
                    use_container_width=True,
                    hide_index=True
                )

            # ------------------------------------------------
            # SLAB PROPOSAL
            # ------------------------------------------------

            st.subheader(
                "🟫 Slab Panel Proposal"
            )

            slab_df = pd.DataFrame(
                slabs
            )

            if not slab_df.empty:

                slab_df[
                    "Preliminary Thickness"
                ] = (
                    f"{slab_t} mm"
                )

                st.dataframe(
                    slab_df,
                    use_container_width=True,
                    hide_index=True
                )

            # ------------------------------------------------
            # LONG SPAN WARNING
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "⚠️ Structural Geometry QC"
            )

            warnings = []

            for beam in beams:

                span = safe_float(
                    beam.get(
                        "span_m",
                        0
                    )
                )

                if span > 7.5:

                    warnings.append({
                        "Element": beam.get(
                            "id",
                            ""
                        ),
                        "Issue": (
                            f"Large preliminary span "
                            f"{span:.2f} m"
                        ),
                        "Status": "REVIEW"
                    })

            for slab in slabs:

                lx = safe_float(
                    slab.get(
                        "Lx_m",
                        0
                    )
                )

                ly = safe_float(
                    slab.get(
                        "Ly_m",
                        0
                    )
                )

                if max(lx, ly) > 6.0:

                    warnings.append({
                        "Element": slab.get(
                            "id",
                            ""
                        ),
                        "Issue": (
                            f"Large slab panel "
                            f"{max(lx, ly):.2f} m"
                        ),
                        "Status": "REVIEW"
                    })

            if warnings:

                st.dataframe(
                    pd.DataFrame(
                        warnings
                    ),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.success(
                    "No preliminary large-span warning detected."
                )

            # ------------------------------------------------
            # ENGINEER APPROVAL
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "👷 Engineer Approval"
            )

            approval = st.selectbox(
                "Structural Proposal Status",
                [
                    "PENDING REVIEW",
                    "APPROVED FOR STRUCTURAL MODEL",
                    "MODIFICATION REQUIRED",
                    "REJECTED"
                ]
            )

            approval_notes = st.text_area(
                "Engineer Proposal Notes",
                placeholder=(
                    "Enter required changes to grid, "
                    "column positions, beam lines, slab panels "
                    "or structural system."
                )
            )

            proposal[
                "engineer_approval"
            ] = approval

            proposal[
                "engineer_notes"
            ] = approval_notes

            proposal[
                "reviewed_at"
            ] = datetime.now().isoformat()

            # ------------------------------------------------
            # CREATE STRUCTURAL MODEL
            # ------------------------------------------------

            st.divider()

            if approval == (
                "APPROVED FOR STRUCTURAL MODEL"
            ):

                if st.button(
                    "➡️ CREATE STRUCTURAL MODEL FROM APPROVED PROPOSAL",
                    type="primary",
                    use_container_width=True
                ):

                    model_nodes = []

                    for z in range(
                        storeys + 1
                    ):

                        elevation = (
                            z * floor_height
                        )

                        for gx in grid_x:

                            for gy in grid_y:

                                model_nodes.append({
                                    "id": len(
                                        model_nodes
                                    ) + 1,
                                    "grid": (
                                        f"{gx['label']}"
                                        f"{gy['label']}"
                                    ),
                                    "x": gx["x"],
                                    "y": gy["y"],
                                    "z": elevation
                                })

                    structural_model = {
                        "source": "BUILD 25",
                        "source_architecture": (
                            architecture.get(
                                "file_name",
                                ""
                            )
                        ),
                        "nodes": model_nodes,
                        "columns": columns,
                        "beams": beams,
                        "slabs": slabs,
                        "grid_x": grid_x,
                        "grid_y": grid_y,
                        "storeys": storeys,
                        "floor_height": floor_height,
                        "member_sizes": proposal.get(
                            "member_sizes",
                            {}
                        ),
                        "status": (
                            "PRELIMINARY MODEL"
                        ),
                        "created_at": datetime.now().isoformat()
                    }

                    st.session_state.structural_model = (
                        structural_model
                    )

                    proposal[
                        "structural_model_created"
                    ] = True

                    st.success(
                        "Structural Model created from approved proposal."
                    )

            else:

                st.info(
                    "Engineer approval is required before "
                    "creating the structural model."
                )

            # ------------------------------------------------
            # SAVE PROPOSAL
            # ------------------------------------------------

            st.divider()

            if st.button(
                "💾 SAVE STRUCTURAL PROPOSAL",
                use_container_width=True
            ):

                st.session_state.structural_proposal = (
                    proposal
                )

                st.success(
                    "Structural proposal saved."
                )

            # ------------------------------------------------
            # DOWNLOAD
            # ------------------------------------------------

            st.download_button(
                "⬇️ Download Structural Proposal JSON",
                data=json_bytes(
                    proposal
                ),
                file_name=(
                    "RAZA_STRUCTURAL_PROPOSAL_BUILD25.json"
                ),
                mime="application/json",
                use_container_width=True
            )

            # ------------------------------------------------
            # CSV EXPORTS
            # ------------------------------------------------

            if not column_df.empty:

                st.download_button(
                    "⬇️ Download Column Proposal CSV",
                    data=column_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name=(
                        "RAZA_COLUMN_PROPOSAL_BUILD25.csv"
                    ),
                    mime="text/csv"
                )

            if not beam_df.empty:

                st.download_button(
                    "⬇️ Download Beam Proposal CSV",
                    data=beam_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name=(
                        "RAZA_BEAM_PROPOSAL_BUILD25.csv"
                    ),
                    mime="text/csv"
                )

            if not slab_df.empty:

                st.download_button(
                    "⬇️ Download Slab Proposal CSV",
                    data=slab_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name=(
                        "RAZA_SLAB_PROPOSAL_BUILD25.csv"
                    ),
                    mime="text/csv"
                )

            # ------------------------------------------------
            # WORKFLOW
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "🔄 Architecture-to-Structure Workflow"
            )

            workflow = pd.DataFrame({
                "Stage": [
                    "Architecture Upload",
                    "Architecture Geometry",
                    "Structural Grid",
                    "Column Proposal",
                    "Beam Proposal",
                    "Slab Proposal",
                    "Engineer Approval",
                    "Structural Model",
                    "Load Engine",
                    "Analysis",
                    "RCC Design",
                    "Foundation"
                ],
                "Build": [
                    "23",
                    "24",
                    "25",
                    "25",
                    "25",
                    "25",
                    "25",
                    "25",
                    "04",
                    "06",
                    "07-10",
                    "10"
                ],
                "Status": [
                    "DONE",
                    "DONE",
                    "CURRENT",
                    "CURRENT",
                    "CURRENT",
                    "CURRENT",
                    "CURRENT",
                    "AFTER APPROVAL",
                    "AVAILABLE",
                    "AVAILABLE",
                    "AVAILABLE",
                    "AVAILABLE"
                ]
            })

            st.dataframe(
                workflow,
                use_container_width=True,
                hide_index=True
            )

    st.warning(
        "Engineering disclaimer: BUILD 25 produces a preliminary "
        "structural proposal. Column locations, beam lines, slab "
        "systems and member sizes must be verified through structural "
        "analysis and approved by a qualified structural engineer."
    )


# ============================================================
# BUILD 24
# ============================================================

elif module == "📐 BUILD 24 — Architecture Reader":

    st.header(
        "📐 BUILD 24 — Architecture Reader"
    )

    if st.session_state.architecture_geometry:

        geometry = (
            st.session_state.architecture_geometry
        )

        st.success(
            "Architecture geometry is available."
        )

        if "counts" in geometry:

            counts = geometry[
                "counts"
            ]

            df = pd.DataFrame([
                {
                    "Element": "Walls",
                    "Count": counts.get(
                        "walls",
                        0
                    )
                },
                {
                    "Element": "Doors",
                    "Count": counts.get(
                        "doors",
                        0
                    )
                },
                {
                    "Element": "Windows",
                    "Count": counts.get(
                        "windows",
                        0
                    )
                },
                {
                    "Element": "Dimensions",
                    "Count": counts.get(
                        "dimensions",
                        0
                    )
                },
                {
                    "Element": "Grid",
                    "Count": counts.get(
                        "grids",
                        0
                    )
                },
                {
                    "Element": "Stairs",
                    "Count": counts.get(
                        "stairs",
                        0
                    )
                },
                {
                    "Element": "Column Candidates",
                    "Count": counts.get(
                        "column_candidates",
                        0
                    )
                }
            ])

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        st.json({
            "review_status": geometry.get(
                "review_status",
                "PENDING"
            ),
            "source": geometry.get(
                "source",
                "UNKNOWN"
            )
        })

    else:

        st.warning(
            "No architecture geometry found. "
            "Complete BUILD 24 first."
        )


# ============================================================
# BUILD 23
# ============================================================

elif module == "🏠 BUILD 23 — Architecture Plan":

    st.header(
        "🏠 BUILD 23 — Architecture Plan"
    )

    if st.session_state.architecture_plan:

        st.success(
            "Architecture plan is registered."
        )

        st.json(
            st.session_state.architecture_plan
        )

    else:

        st.warning(
            "No architecture plan uploaded."
        )


# ============================================================
# DASHBOARD
# ============================================================

elif module == "📊 Dashboard":

    st.header(
        "📊 Project Dashboard"
    )

    proposal = (
        st.session_state.structural_proposal
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Architecture",
        "READY"
        if st.session_state.architecture_plan
        else "PENDING"
    )

    c2.metric(
        "Geometry",
        "READY"
        if st.session_state.architecture_geometry
        else "PENDING"
    )

    c3.metric(
        "Structural Proposal",
        "READY"
        if proposal
        else "PENDING"
    )

    c4.metric(
        "Structural Model",
        "READY"
        if st.session_state.structural_model
        else "PENDING"
    )

    st.divider()

    st.subheader(
        "Current Workflow"
    )

    st.write(
        "Architecture → Geometry → Structural Proposal → "
        "Engineer Approval → Structural Model → Loads → "
        "Analysis → RCC → Foundation → Drawings → BBS → BOQ"
    )


# ============================================================
# PROJECT
# ============================================================

elif module == "📁 Project":

    st.header(
        "📁 Project Information"
    )

    project = st.session_state.project.copy()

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

    for field in fields:

        if field == "Number of Storeys":

            value = st.number_input(
                field,
                min_value=1,
                value=safe_int(
                    project.get(
                        field,
                        1
                    ),
                    1
                )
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
                value=safe_float(
                    project.get(
                        field,
                        0
                    )
                )
            )

        else:

            value = st.text_input(
                field,
                value=str(
                    project.get(
                        field,
                        ""
                    )
                )
            )

        project[field] = value

    st.session_state.project = project

    st.success(
        "Project data updated."
    )


# ============================================================
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.header(
        "🧱 Material Database"
    )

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

    st.subheader(
        "Concrete"
    )

    st.dataframe(
        concrete,
        use_container_width=True,
        hide_index=True
    )

    st.subheader(
        "Reinforcement Steel"
    )

    st.dataframe(
        steel,
        use_container_width=True,
        hide_index=True
    )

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


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.header(
        "⚖️ Load Engine"
    )

    t = st.number_input(
        "Slab Thickness (mm)",
        min_value=50.0,
        value=125.0
    )

    finish = st.number_input(
        "Floor Finish (kN/m²)",
        min_value=0.0,
        value=1.0
    )

    live = st.number_input(
        "Live Load (kN/m²)",
        min_value=0.0,
        value=2.0
    )

    self_weight = (
        t / 1000
    ) * 25

    dead = (
        self_weight +
        finish
    )

    factored = (
        1.5 *
        (dead + live)
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Slab Self Weight",
        f"{self_weight:.2f}"
    )

    c2.metric(
        "Dead Load",
        f"{dead:.2f}"
    )

    c3.metric(
        "Factored Load",
        f"{factored:.2f}"
    )

    st.session_state.load_data = {
        "slab_self_weight": self_weight,
        "floor_finish": finish,
        "live_load": live,
        "dead_load": dead,
        "factored_load": factored
    }


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🏗️ Structural Model":

    st.header(
        "🏗️ Structural Model"
    )

    proposal = (
        st.session_state.structural_proposal
    )

    if proposal:

        st.success(
            "BUILD 25 structural proposal available."
        )

        if proposal.get(
            "engineer_approval"
        ) == "APPROVED FOR STRUCTURAL MODEL":

            if st.session_state.structural_model:

                model = (
                    st.session_state.structural_model
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Nodes",
                    len(
                        model.get(
                            "nodes",
                            []
                        )
                    )
                )

                c2.metric(
                    "Columns",
                    len(
                        model.get(
                            "columns",
                            []
                        )
                    )
                )

                c3.metric(
                    "Beams",
                    len(
                        model.get(
                            "beams",
                            []
                        )
                    )
                )

                c4.metric(
                    "Slabs",
                    len(
                        model.get(
                            "slabs",
                            []
                        )
                    )
                )

                st.dataframe(
                    pd.DataFrame(
                        model.get(
                            "nodes",
                            []
                        )
                    ).head(100),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "Approved proposal exists. "
                    "Create the structural model from BUILD 25."
                )

        else:

            st.warning(
                "Structural model is locked until engineer "
                "approval of BUILD 25 proposal."
            )

    else:

        st.warning(
            "Generate BUILD 25 proposal first."
        )


# ============================================================
# ANALYSIS
# ============================================================

elif module == "📐 Analysis Engine":

    st.header(
        "📐 Analysis Engine"
    )

    model = (
        st.session_state.structural_model
    )

    if not model:

        st.warning(
            "Structural model is not available."
        )

    else:

        dl = safe_float(
            st.session_state.load_data.get(
                "dead_load",
                0
            )
        )

        ll = safe_float(
            st.session_state.load_data.get(
                "live_load",
                0
            )
        )

        factored = (
            1.5 *
            (dl + ll)
        )

        st.metric(
            "Factored Gravity Load",
            f"{factored:.2f} kN/m²"
        )

        st.session_state.analysis_results = {
            "dead_load": dl,
            "live_load": ll,
            "factored_load": factored,
            "model_source": "BUILD 25",
            "status": "PRELIMINARY"
        }

        st.warning(
            "This remains a preliminary analysis framework, "
            "not a full FEM solver."
        )


# ============================================================
# RCC BEAM
# ============================================================

elif module == "🔩 RCC Beam Design":

    st.header(
        "🔩 RCC Beam Design"
    )

    b = st.number_input(
        "Beam Width (mm)",
        min_value=100.0,
        value=230.0
    )

    D = st.number_input(
        "Beam Depth (mm)",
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

    Mu = st.number_input(
        "Mu (kNm)",
        min_value=0.0,
        value=100.0
    )

    d = (
        D -
        cover -
        8 -
        bar / 2
    )

    Ast = (
        Mu * 1e6 /
        (
            0.87 *
            500 *
            0.9 *
            d
        )
    )

    Ast_min = (
        0.85 *
        b *
        d /
        500
    )

    Ast_req = max(
        Ast,
        Ast_min
    )

    n = max(
        2,
        math.ceil(
            Ast_req /
            bar_area(bar)
        )
    )

    Ast_provided = (
        n *
        bar_area(bar)
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Required Ast",
        f"{Ast_req:.1f} mm²"
    )

    c2.metric(
        "Provided Ast",
        f"{Ast_provided:.1f} mm²"
    )

    st.session_state.beam_design = {
        "b": b,
        "D": D,
        "d": d,
        "Mu": Mu,
        "Ast_required": Ast_req,
        "Ast_provided": Ast_provided
    }


# ============================================================
# RCC SLAB
# ============================================================

elif module == "🟫 RCC Slab Design":

    st.header(
        "🟫 RCC Slab Design"
    )

    lx = st.number_input(
        "Lx (m)",
        min_value=1.0,
        value=4.0
    )

    ly = st.number_input(
        "Ly (m)",
        min_value=1.0,
        value=5.0
    )

    thickness = st.number_input(
        "Thickness (mm)",
        min_value=75.0,
        value=125.0
    )

    slab_type = (
        "Two-way"
        if ly / lx < 2
        else "One-way"
    )

    st.metric(
        "Slab Type",
        slab_type
    )

    st.session_state.slab_design = {
        "Lx": lx,
        "Ly": ly,
        "thickness": thickness,
        "type": slab_type
    }


# ============================================================
# RCC COLUMN
# ============================================================

elif module == "🏢 RCC Column Design":

    st.header(
        "🏢 RCC Column Design"
    )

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

    bars = st.number_input(
        "Number of Bars",
        min_value=4,
        value=8
    )

    dia = st.number_input(
        "Bar Diameter (mm)",
        min_value=8.0,
        value=16.0
    )

    Ag = (
        b * D
    )

    Ast = (
        bars *
        bar_area(dia)
    )

    st.metric(
        "Gross Area",
        f"{Ag:.0f} mm²"
    )

    st.metric(
        "Provided Steel",
        f"{Ast:.0f} mm²"
    )

    st.session_state.column_design = {
        "b": b,
        "D": D,
        "Ag": Ag,
        "Ast": Ast
    }


# ============================================================
# FOUNDATION
# ============================================================

elif module == "⬛ Foundation Design":

    st.header(
        "⬛ Foundation Design"
    )

    P = st.number_input(
        "Service Load (kN)",
        min_value=0.0,
        value=500.0
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        min_value=1.0,
        value=150.0
    )

    area = (
        P /
        sbc
    )

    side = math.sqrt(
        area
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Required Area",
        f"{area:.2f} m²"
    )

    c2.metric(
        "Equivalent Square",
        f"{side:.2f} m"
    )

    st.session_state.foundation_design = {
        "service_load": P,
        "sbc": sbc,
        "required_area": area,
        "side": side
    }


# ============================================================
# SAFETY & QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.header(
        "🛡️ Safety & QC"
    )

    proposal = (
        st.session_state.structural_proposal
    )

    checks = [
        {
            "Check": "Architecture Plan",
            "Status": (
                "PASS"
                if st.session_state.architecture_plan
                else "MISSING"
            )
        },
        {
            "Check": "Architecture Geometry",
            "Status": (
                "PASS"
                if st.session_state.architecture_geometry
                else "MISSING"
            )
        },
        {
            "Check": "Structural Proposal",
            "Status": (
                "PASS"
                if proposal
                else "MISSING"
            )
        },
        {
            "Check": "Engineer Approval",
            "Status": (
                "PASS"
                if proposal.get(
                    "engineer_approval"
                ) ==
                "APPROVED FOR STRUCTURAL MODEL"
                else "REVIEW"
            )
        },
        {
            "Check": "Structural Model",
            "Status": (
                "PASS"
                if st.session_state.structural_model
                else "MISSING"
            )
        },
        {
            "Check": "Analysis",
            "Status": (
                "PASS"
                if st.session_state.analysis_results
                else "REVIEW"
            )
        }
    ]

    st.dataframe(
        pd.DataFrame(
            checks
        ),
        use_container_width=True,
        hide_index=True
    )

    if all(
        x["Status"] == "PASS"
        for x in checks
    ):

        st.success(
            "GREEN - Basic workflow QC passed."
        )

    else:

        st.warning(
            "AMBER/RED - Further engineering review required."
        )

    st.session_state.safety_qc = {
        "checks": checks,
        "status": "PRELIMINARY"
    }


# ============================================================
# OTHER EXISTING MODULES
# ============================================================

else:

    st.header(
        module
    )

    st.info(
        "This module remains part of the RAZA Structural "
        "Automation workflow. Existing project data is retained "
        "through session state."
    )

    if module == "🧲 BBS & Reinforcement":

        if st.session_state.bbs_data:

            st.json(
                st.session_state.bbs_data
            )

        else:

            st.info(
                "BBS data not generated yet."
            )

    elif module == "📦 BOQ & Quantity":

        if st.session_state.boq_data:

            st.json(
                st.session_state.boq_data
            )

        else:

            st.info(
                "BOQ data not generated yet."
            )

    elif module == "📑 Final Structural Report":

        st.info(
            "Final report will use project, architecture, "
            "geometry, proposal, analysis, RCC, foundation, "
            "QC, BBS and BO
