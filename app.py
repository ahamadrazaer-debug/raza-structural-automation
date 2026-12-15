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
# BUILD 24 - ARCHITECTURE PLAN READER / GEOMETRY EXTRACTION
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
    "architecture_geometry": {}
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


def get_extension(filename):
    return os.path.splitext(filename)[1].lower().replace(".", "")


def point_distance(p1, p2):
    return math.sqrt(
        (p2[0] - p1[0]) ** 2 +
        (p2[1] - p1[1]) ** 2
    )


def dxf_entity_to_record(entity, layer):
    record = {
        "layer": layer,
        "type": entity.dxftype()
    }

    try:

        if entity.dxftype() == "LINE":

            record.update({
                "x1": float(entity.dxf.start.x),
                "y1": float(entity.dxf.start.y),
                "x2": float(entity.dxf.end.x),
                "y2": float(entity.dxf.end.y),
                "length": point_distance(
                    (
                        entity.dxf.start.x,
                        entity.dxf.start.y
                    ),
                    (
                        entity.dxf.end.x,
                        entity.dxf.end.y
                    )
                )
            })

        elif entity.dxftype() == "LWPOLYLINE":

            points = []

            for p in entity.get_points("xy"):
                points.append([
                    float(p[0]),
                    float(p[1])
                ])

            record["points"] = points
            record["closed"] = bool(
                entity.closed
            )

        elif entity.dxftype() == "POLYLINE":

            points = []

            for vertex in entity.vertices:
                points.append([
                    float(vertex.dxf.location.x),
                    float(vertex.dxf.location.y)
                ])

            record["points"] = points

        elif entity.dxftype() == "CIRCLE":

            record.update({
                "cx": float(entity.dxf.center.x),
                "cy": float(entity.dxf.center.y),
                "radius": float(entity.dxf.radius)
            })

        elif entity.dxftype() == "ARC":

            record.update({
                "cx": float(entity.dxf.center.x),
                "cy": float(entity.dxf.center.y),
                "radius": float(entity.dxf.radius),
                "start_angle": float(entity.dxf.start_angle),
                "end_angle": float(entity.dxf.end_angle)
            })

        elif entity.dxftype() in [
            "TEXT",
            "MTEXT"
        ]:

            try:
                text = entity.dxf.text
            except Exception:
                try:
                    text = entity.text
                except Exception:
                    text = ""

            record["text"] = str(text)

    except Exception as exc:

        record["read_error"] = str(exc)

    return record


def classify_dxf_layer(layer_name):

    name = str(layer_name).upper()

    if any(x in name for x in [
        "WALL",
        "WALLS",
        "ARCH",
        "PARTITION"
    ]):
        return "WALL"

    if any(x in name for x in [
        "DOOR",
        "D"
    ]) and "DIM" not in name:
        return "DOOR_CANDIDATE"

    if any(x in name for x in [
        "WINDOW",
        "WIN"
    ]):
        return "WINDOW_CANDIDATE"

    if any(x in name for x in [
        "DIM",
        "DIMENSION"
    ]):
        return "DIMENSION"

    if any(x in name for x in [
        "GRID",
        "AXIS"
    ]):
        return "GRID"

    if any(x in name for x in [
        "STAIR",
        "STAIRS"
    ]):
        return "STAIR"

    if any(x in name for x in [
        "COLUMN",
        "COL",
        "COLUMNS"
    ]):
        return "COLUMN_CANDIDATE"

    if any(x in name for x in [
        "TEXT",
        "NOTE",
        "ROOM"
    ]):
        return "TEXT"

    return "OTHER"


def read_dxf_file(file_bytes):

    try:
        import ezdxf
    except Exception:
        return {
            "success": False,
            "error": (
                "ezdxf is not installed. "
                "Add ezdxf to requirements.txt."
            )
        }

    try:

        stream = io.BytesIO(file_bytes)

        doc = ezdxf.read(stream)

        modelspace = doc.modelspace()

        entities = []

        layer_summary = {}

        for entity in modelspace:

            layer = str(
                entity.dxf.layer
            )

            record = dxf_entity_to_record(
                entity,
                layer
            )

            record["classification"] = (
                classify_dxf_layer(layer)
            )

            entities.append(record)

            if layer not in layer_summary:
                layer_summary[layer] = {
                    "layer": layer,
                    "entity_count": 0,
                    "classification": classify_dxf_layer(layer)
                }

            layer_summary[layer]["entity_count"] += 1

        return {
            "success": True,
            "entity_count": len(entities),
            "entities": entities,
            "layers": list(
                layer_summary.values()
            ),
            "layer_count": len(layer_summary)
        }

    except Exception as exc:

        return {
            "success": False,
            "error": str(exc)
        }


def create_geometry_summary(
    dxf_result,
    manual_data
):

    if not dxf_result.get("success"):
        return manual_data

    entities = dxf_result.get(
        "entities",
        []
    )

    summary = {
        "source": "DXF",
        "walls": [],
        "doors": [],
        "windows": [],
        "dimensions": [],
        "grids": [],
        "stairs": [],
        "column_candidates": [],
        "text_objects": [],
        "other": []
    }

    mapping = {
        "WALL": "walls",
        "DOOR_CANDIDATE": "doors",
        "WINDOW_CANDIDATE": "windows",
        "DIMENSION": "dimensions",
        "GRID": "grids",
        "STAIR": "stairs",
        "COLUMN_CANDIDATE": "column_candidates",
        "TEXT": "text_objects",
        "OTHER": "other"
    }

    for entity in entities:

        classification = entity.get(
            "classification",
            "OTHER"
        )

        destination = mapping.get(
            classification,
            "other"
        )

        summary[destination].append(
            entity
        )

    summary["counts"] = {
        "walls": len(summary["walls"]),
        "doors": len(summary["doors"]),
        "windows": len(summary["windows"]),
        "dimensions": len(summary["dimensions"]),
        "grids": len(summary["grids"]),
        "stairs": len(summary["stairs"]),
        "column_candidates": len(
            summary["column_candidates"]
        ),
        "text_objects": len(
            summary["text_objects"]
        ),
        "other": len(summary["other"])
    }

    summary["manual_data"] = manual_data

    return summary


# ============================================================
# HEADER
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.markdown(
    """
    **Architecture → Geometry → Structural Proposal → Analysis
    → RCC Design → Foundation → Drawings → BBS → BOQ**
    """
)

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

MODULES = [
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
    "BUILD 24"
)

st.sidebar.caption(
    "Architecture Geometry Reader"
)


# ============================================================
# BUILD 24
# ============================================================

if module == "📐 BUILD 24 — Architecture Reader":

    st.header(
        "📐 BUILD 24 — Architecture Plan Reader"
    )

    st.info(
        "This module reads the uploaded architecture plan and "
        "creates a structural-useful geometry dataset. "
        "It does NOT automatically approve structural columns "
        "or modify the architectural plan."
    )

    # --------------------------------------------------------
    # CHECK INPUT
    # --------------------------------------------------------

    architecture = (
        st.session_state.architecture_plan
    )

    if not architecture:

        st.warning(
            "Architecture plan is not registered yet."
        )

        st.markdown(
            """
            ### First step

            Open:

            **🏠 BUILD 23 — Architecture Plan**

            Upload the architectural PDF, image or DXF and save it.
            """
        )

    else:

        st.success(
            "Architecture plan input is available."
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "File",
            architecture.get(
                "file_name",
                "Unknown"
            )
        )

        c2.metric(
            "Type",
            architecture.get(
                "file_type",
                "Unknown"
            )
        )

        c3.metric(
            "Plan Type",
            architecture.get(
                "plan_type",
                "Not Defined"
            )
        )

        c4.metric(
            "Approval",
            architecture.get(
                "engineer_approval",
                "PENDING"
            )
        )

        st.divider()

        # ----------------------------------------------------
        # DXF READER
        # ----------------------------------------------------

        file_type = architecture.get(
            "file_type",
            ""
        ).lower()

        uploaded_file = st.file_uploader(
            "Re-upload Architecture File for Geometry Reading",
            type=[
                "dxf",
                "pdf",
                "png",
                "jpg",
                "jpeg",
                "dwg"
            ]
        )

        st.caption(
            "For actual geometry extraction, DXF is currently "
            "the preferred CAD input."
        )

        if uploaded_file is not None:

            current_type = get_extension(
                uploaded_file.name
            )

            file_bytes = uploaded_file.getvalue()

            # ------------------------------------------------
            # DXF
            # ------------------------------------------------

            if current_type == "dxf":

                st.subheader(
                    "🔍 DXF Geometry Extraction"
                )

                with st.spinner(
                    "Reading DXF geometry..."
                ):

                    result = read_dxf_file(
                        file_bytes
                    )

                if result.get("success"):

                    st.success(
                        "DXF geometry read successfully."
                    )

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Entities",
                        result.get(
                            "entity_count",
                            0
                        )
                    )

                    c2.metric(
                        "Layers",
                        result.get(
                            "layer_count",
                            0
                        )
                    )

                    c3.metric(
                        "Reader",
                        "DXF"
                    )

                    st.subheader(
                        "Layer Classification"
                    )

                    layer_df = pd.DataFrame(
                        result.get(
                            "layers",
                            []
                        )
                    )

                    if not layer_df.empty:

                        st.dataframe(
                            layer_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    # ----------------------------------------
                    # MANUAL ARCHITECTURE INPUT
                    # ----------------------------------------

                    st.divider()

                    st.subheader(
                        "🏠 Manual Architecture Verification"
                    )

                    st.caption(
                        "These values are verification inputs. "
                        "Detected geometry must be checked against "
                        "the original architectural drawing."
                    )

                    c1, c2 = st.columns(2)

                    with c1:

                        manual_length = st.number_input(
                            "Verified Building Length (m)",
                            min_value=0.0,
                            value=safe_float(
                                architecture.get(
                                    "overall_length_m",
                                    0
                                )
                            ),
                            step=0.1
                        )

                        manual_width = st.number_input(
                            "Verified Building Width (m)",
                            min_value=0.0,
                            value=safe_float(
                                architecture.get(
                                    "overall_width_m",
                                    0
                                )
                            ),
                            step=0.1
                        )

                    with c2:

                        manual_floors = st.number_input(
                            "Number of Floors",
                            min_value=1,
                            value=safe_int(
                                st.session_state.project.get(
                                    "Number of Storeys",
                                    1
                                ),
                                1
                            )
                        )

                        manual_floor_height = st.number_input(
                            "Typical Floor Height (m)",
                            min_value=0.0,
                            value=safe_float(
                                architecture.get(
                                    "floor_height_m",
                                    3.0
                                ),
                                3.0
                            ),
                            step=0.1
                        )

                    manual_data = {
                        "verified_length_m": manual_length,
                        "verified_width_m": manual_width,
                        "floors": manual_floors,
                        "floor_height_m": manual_floor_height
                    }

                    geometry = create_geometry_summary(
                        result,
                        manual_data
                    )

                    # ----------------------------------------
                    # COUNTS
                    # ----------------------------------------

                    counts = geometry.get(
                        "counts",
                        {}
                    )

                    st.subheader(
                        "📊 Detected Geometry Summary"
                    )

                    c1, c2, c3, c4 = st.columns(4)

                    c1.metric(
                        "Wall Candidates",
                        counts.get(
                            "walls",
                            0
                        )
                    )

                    c2.metric(
                        "Door Candidates",
                        counts.get(
                            "doors",
                            0
                        )
                    )

                    c3.metric(
                        "Window Candidates",
                        counts.get(
                            "windows",
                            0
                        )
                    )

                    c4.metric(
                        "Dimension Objects",
                        counts.get(
                            "dimensions",
                            0
                        )
                    )

                    c1, c2, c3, c4 = st.columns(4)

                    c1.metric(
                        "Grid Candidates",
                        counts.get(
                            "grids",
                            0
                        )
                    )

                    c2.metric(
                        "Stair Candidates",
                        counts.get(
                            "stairs",
                            0
                        )
                    )

                    c3.metric(
                        "Column Candidates",
                        counts.get(
                            "column_candidates",
                            0
                        )
                    )

                    c4.metric(
                        "Text Objects",
                        counts.get(
                            "text_objects",
                            0
                        )
                    )

                    # ----------------------------------------
                    # WALL DATA
                    # ----------------------------------------

                    st.divider()

                    st.subheader(
                        "🧱 Wall Geometry"
                    )

                    walls = geometry.get(
                        "walls",
                        []
                    )

                    if walls:

                        wall_rows = []

                        for index, wall in enumerate(
                            walls[:500],
                            start=1
                        ):

                            wall_rows.append({
                                "ID": f"W-{index:03d}",
                                "Layer": wall.get(
                                    "layer",
                                    ""
                                ),
                                "Type": wall.get(
                                    "type",
                                    ""
                                ),
                                "Length": round(
                                    safe_float(
                                        wall.get(
                                            "length",
                                            0
                                        )
                                    ),
                                    3
                                )
                            })

                        wall_df = pd.DataFrame(
                            wall_rows
                        )

                        st.dataframe(
                            wall_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.warning(
                            "No wall objects were confidently "
                            "identified from layer names."
                        )

                    # ----------------------------------------
                    # OPENING CANDIDATES
                    # ----------------------------------------

                    st.subheader(
                        "🚪 Opening Candidates"
                    )

                    opening_rows = []

                    for index, item in enumerate(
                        geometry.get(
                            "doors",
                            []
                        ),
                        start=1
                    ):

                        opening_rows.append({
                            "ID": f"D-{index:03d}",
                            "Type": "DOOR CANDIDATE",
                            "Layer": item.get(
                                "layer",
                                ""
                            ),
                            "Entity": item.get(
                                "type",
                                ""
                            )
                        })

                    window_start = len(
                        opening_rows
                    ) + 1

                    for index, item in enumerate(
                        geometry.get(
                            "windows",
                            []
                        ),
                        start=window_start
                    ):

                        opening_rows.append({
                            "ID": f"W-{index:03d}",
                            "Type": "WINDOW CANDIDATE",
                            "Layer": item.get(
                                "layer",
                                ""
                            ),
                            "Entity": item.get(
                                "type",
                                ""
                            )
                        })

                    if opening_rows:

                        st.dataframe(
                            pd.DataFrame(
                                opening_rows
                            ),
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.info(
                            "No opening candidates detected."
                        )

                    # ----------------------------------------
                    # TEXT / ROOM INFORMATION
                    # ----------------------------------------

                    st.subheader(
                        "📝 Architectural Text"
                    )

                    text_objects = geometry.get(
                        "text_objects",
                        []
                    )

                    text_rows = []

                    for index, item in enumerate(
                        text_objects[:500],
                        start=1
                    ):

                        text_rows.append({
                            "ID": f"T-{index:03d}",
                            "Layer": item.get(
                                "layer",
                                ""
                            ),
                            "Text": item.get(
                                "text",
                                ""
                            )
                        })

                    if text_rows:

                        st.dataframe(
                            pd.DataFrame(
                                text_rows
                            ),
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.info(
                            "No readable text objects detected."
                        )

                    # ----------------------------------------
                    # STRUCTURAL CANDIDATES
                    # ----------------------------------------

                    st.divider()

                    st.subheader(
                        "🏢 Structural Candidates"
                    )

                    st.warning(
                        "Column candidates are only architectural "
                        "geometry candidates. They are NOT approved "
                        "structural columns."
                    )

                    column_candidates = geometry.get(
                        "column_candidates",
                        []
                    )

                    if column_candidates:

                        candidate_rows = []

                        for index, item in enumerate(
                            column_candidates[:500],
                            start=1
                        ):

                            candidate_rows.append({
                                "ID": f"CC-{index:03d}",
                                "Layer": item.get(
                                    "layer",
                                    ""
                                ),
                                "Entity": item.get(
                                    "type",
                                    ""
                                ),
                                "Status": "REVIEW REQUIRED"
                            })

                        st.dataframe(
                            pd.DataFrame(
                                candidate_rows
                            ),
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.info(
                            "No column candidates detected."
                        )

                    # ----------------------------------------
                    # ENGINEER REVIEW
                    # ----------------------------------------

                    st.divider()

                    st.subheader(
                        "👷 Engineer Geometry Review"
                    )

                    geometry_status = st.selectbox(
                        "Geometry Review Status",
                        [
                            "PENDING REVIEW",
                            "GEOMETRY ACCEPTED",
                            "MODIFICATION REQUIRED",
                            "REJECTED"
                        ]
                    )

                    review_notes = st.text_area(
                        "Geometry Review Notes",
                        placeholder=(
                            "Check walls, dimensions, staircase, "
                            "openings, room arrangement and CAD layers."
                        )
                    )

                    geometry[
                        "review_status"
                    ] = geometry_status

                    geometry[
                        "review_notes"
                    ] = review_notes

                    geometry[
                        "reviewed_at"
                    ] = datetime.now().isoformat()

                    # ----------------------------------------
                    # SAVE
                    # ----------------------------------------

                    if st.button(
                        "💾 SAVE EXTRACTED GEOMETRY",
                        type="primary",
                        use_container_width=True
                    ):

                        st.session_state.architecture_geometry = geometry

                        st.session_state.architecture_plan[
                            "geometry_extraction"
                        ] = "COMPLETED"

                        st.session_state.architecture_plan[
                            "geometry_review"
                        ] = geometry_status

                        st.success(
                            "Architecture geometry saved successfully."
                        )

                    # ----------------------------------------
                    # DOWNLOAD
                    # ----------------------------------------

                    st.download_button(
                        "⬇️ Download Geometry JSON",
                        data=json_bytes(
                            geometry
                        ),
                        file_name=(
                            "RAZA_ARCHITECTURE_GEOMETRY_BUILD24.json"
                        ),
                        mime="application/json",
                        use_container_width=True
                    )

                    # ----------------------------------------
                    # CSV EXPORT
                    # ----------------------------------------

                    all_entities = result.get(
                        "entities",
                        []
                    )

                    if all_entities:

                        entity_df = pd.DataFrame(
                            all_entities
                        )

                        csv_data = entity_df.to_csv(
                            index=False
                        ).encode(
                            "utf-8"
                        )

                        st.download_button(
                            "⬇️ Download Extracted CAD Entities CSV",
                            data=csv_data,
                            file_name=(
                                "RAZA_CAD_ENTITIES_BUILD24.csv"
                            ),
                            mime="text/csv",
                            use_container_width=True
                        )

                else:

                    st.error(
                        "DXF could not be read."
                    )

                    st.code(
                        result.get(
                            "error",
                            "Unknown DXF error"
                        )
                    )

            # ------------------------------------------------
            # IMAGE
            # ------------------------------------------------

            elif current_type in [
                "png",
                "jpg",
                "jpeg"
            ]:

                st.subheader(
                    "🖼️ Architecture Image Reader"
                )

                st.image(
                    uploaded_file,
                    caption=uploaded_file.name,
                    use_container_width=True
                )

                st.warning(
                    "Image geometry extraction is not automatically "
                    "treated as dimensionally reliable. Use the image "
                    "for visual review and enter verified dimensions "
                    "before structural modelling."
                )

                c1, c2, c3 = st.columns(3)

                with c1:

                    image_length = st.number_input(
                        "Verified Length (m)",
                        min_value=0.0,
                        value=0.0,
                        step=0.1
                    )

                with c2:

                    image_width = st.number_input(
                        "Verified Width (m)",
                        min_value=0.0,
                        value=0.0,
                        step=0.1
                    )

                with c3:

                    image_scale = st.selectbox(
                        "Known Drawing Scale",
                        [
                            "Unknown",
                            "1:20",
                            "1:50",
                            "1:100",
                            "1:200"
                        ]
                    )

                image_geometry = {
                    "source": "IMAGE",
                    "file_name": uploaded_file.name,
                    "verified_length_m": image_length,
                    "verified_width_m": image_width,
                    "drawing_scale": image_scale,
                    "review_status": "PENDING REVIEW",
                    "created_at": datetime.now().isoformat()
                }

                if st.button(
                    "💾 SAVE IMAGE GEOMETRY DATA",
                    type="primary"
                ):

                    st.session_state.architecture_geometry = (
                        image_geometry
                    )

                    st.session_state.architecture_plan[
                        "geometry_extraction"
                    ] = "IMAGE REVIEW"

                    st.success(
                        "Image geometry data saved."
                    )

                st.download_button(
                    "⬇️ Download Image Geometry JSON",
                    data=json_bytes(
                        image_geometry
                    ),
                    file_name=(
                        "RAZA_IMAGE_GEOMETRY_BUILD24.json"
                    ),
                    mime="application/json"
                )

            # ------------------------------------------------
            # PDF
            # ------------------------------------------------

            elif current_type == "pdf":

                st.subheader(
                    "📄 Architecture PDF Reader"
                )

                st.success(
                    "PDF architecture file received."
                )

                st.download_button(
                    "⬇️ Download PDF",
                    data=file_bytes,
                    file_name=uploaded_file.name,
                    mime="application/pdf"
                )

                st.warning(
                    "PDF geometry extraction requires PDF-specific "
                    "vector/text parsing. For the most reliable CAD "
                    "geometry extraction in this Android workflow, "
                    "export the architectural drawing to DXF and "
                    "use the DXF reader."
                )

                pdf_geometry = {
                    "source": "PDF",
                    "file_name": uploaded_file.name,
                    "status": "RECEIVED",
                    "geometry_status": "PENDING VECTOR EXTRACTION",
                    "created_at": datetime.now().isoformat()
                }

                st.session_state.architecture_geometry = (
                    pdf_geometry
                )

            # ------------------------------------------------
            # DWG
            # ------------------------------------------------

            elif current_type == "dwg":

                st.subheader(
                    "📐 DWG Architecture Plan"
                )

                st.warning(
                    "DWG file received, but direct DWG parsing is "
                    "runtime-dependent. For reliable automatic "
                    "geometry extraction, convert/save the CAD plan "
                    "as DXF and upload the DXF."
                )

                dwg_geometry = {
                    "source": "DWG",
                    "file_name": uploaded_file.name,
                    "status": "RECEIVED",
                    "recommended_conversion": "DXF",
                    "created_at": datetime.now().isoformat()
                }

                st.session_state.architecture_geometry = (
                    dwg_geometry
                )

        # ----------------------------------------------------
        # EXISTING GEOMETRY
        # ----------------------------------------------------

        if st.session_state.architecture_geometry:

            st.divider()

            st.subheader(
                "📦 Saved Architecture Geometry"
            )

            saved_geometry = (
                st.session_state.architecture_geometry
            )

            if "counts" in saved_geometry:

                counts = saved_geometry[
                    "counts"
                ]

                summary_df = pd.DataFrame([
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
                        "Element": "Stair",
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
                    summary_df,
                    use_container_width=True,
                    hide_index=True
                )

            st.json(
                {
                    "source": saved_geometry.get(
                        "source",
                        "UNKNOWN"
                    ),
                    "review_status": saved_geometry.get(
                        "review_status",
                        "NOT SET"
                    )
                }
            )

            st.download_button(
                "⬇️ Download Saved Architecture Geometry",
                data=json_bytes(
                    saved_geometry
                ),
                file_name=(
                    "RAZA_SAVED_ARCHITECTURE_GEOMETRY_BUILD24.json"
                ),
                mime="application/json",
                use_container_width=True
            )

        # ----------------------------------------------------
        # WORKFLOW
        # ----------------------------------------------------

        st.divider()

        st.subheader(
            "🔄 Architecture-to-Structure Workflow"
        )

        workflow = pd.DataFrame({
            "Stage": [
                "Architecture Upload",
                "Geometry Extraction",
                "Engineer Geometry Review",
                "Structural Grid Proposal",
                "Column Proposal",
                "Beam Proposal",
                "Load Path",
                "Structural Model",
                "Analysis",
                "RCC Design"
            ],
            "Build": [
                "23",
                "24",
                "24",
                "25",
                "25",
                "25",
                "26+",
                "Existing",
                "Existing",
                "Existing"
            ],
            "Status": [
                "DONE",
                "CURRENT",
                "CURRENT",
                "NEXT",
                "NEXT",
                "NEXT",
                "PENDING",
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

        st.success(
            "BUILD 24 Architecture Geometry Reader completed."
        )

        st.warning(
            "Engineering disclaimer: detected architectural "
            "geometry is not a structural design. All geometry, "
            "grid, column positions, loads and structural members "
            "must be reviewed and approved by a qualified structural engineer."
        )


# ============================================================
# BUILD 23
# ============================================================

elif module == "🏠 BUILD 23 — Architecture Plan":

    st.header(
        "🏠 BUILD 23 — Architecture Plan"
    )

    st.info(
        "Architecture input management."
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

        extension = get_extension(
            uploaded.name
        )

        st.session_state.architecture_plan = {
            "file_name": uploaded.name,
            "file_type": extension.upper(),
            "file_size_kb": round(
                uploaded.size / 1024,
                2
            ),
            "uploaded_at": datetime.now().isoformat(),
            "status": "UPLOADED",
            "engineer_approval": "PENDING",
            "geometry_extraction": "PENDING"
        }

        st.success(
            "Architecture plan uploaded."
        )

        if extension in [
            "png",
            "jpg",
            "jpeg"
        ]:

            st.image(
                uploaded,
                use_container_width=True
            )

        elif extension == "pdf":

            st.download_button(
                "Download PDF",
                data=uploaded.getvalue(),
                file_name=uploaded.name,
                mime="application/pdf"
            )

        elif extension == "dxf":

            st.success(
                "DXF uploaded. Open BUILD 24 for geometry extraction."
            )

        elif extension == "dwg":

            st.warning(
                "DWG uploaded. DXF is recommended for automatic geometry extraction."
            )

        st.json(
            st.session_state.architecture_plan
        )


# ============================================================
# DASHBOARD
# ============================================================

elif module == "📊 Dashboard":

    st.header(
        "📊 Project Dashboard"
    )

    architecture = (
        st.session_state.architecture_plan
    )

    geometry = (
        st.session_state.architecture_geometry
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Architecture",
        architecture.get(
            "status",
            "NOT UPLOADED"
        )
    )

    c2.metric(
        "Geometry",
        (
            "READY"
            if geometry
            else
            "PENDING"
        )
    )

    c3.metric(
        "Structural Model",
        (
            "READY"
            if st.session_state.structural_model
            else
            "PENDING"
        )
    )

    c4.metric(
        "Analysis",
        (
            "READY"
            if st.session_state.analysis_results
            else
            "PENDING"
        )
    )

    st.divider()

    st.subheader(
        "Current Workflow"
    )

    st.write(
        "Architecture → Geometry → Structural Proposal → "
        "Structural Model → Loads → Analysis → RCC → Foundation "
        "→ Drawings → BBS → BOQ → Report"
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
                    project.get(field, 1),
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
                    project.get(field, 0)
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
        "Project information saved in session."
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

    self_weight = t / 1000 * 25

    dead = self_weight + finish

    factored = 1.5 * (
        dead + live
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

    nx = st.number_input(
        "X Grid Lines",
        min_value=2,
        value=4
    )

    ny = st.number_input(
        "Y Grid Lines",
        min_value=2,
        value=4
    )

    sx = st.number_input(
        "X Spacing (m)",
        min_value=1.0,
        value=4.0
    )

    sy = st.number_input(
        "Y Spacing (m)",
        min_value=1.0,
        value=4.0
    )

    floors = st.number_input(
        "Storeys",
        min_value=1,
        value=safe_int(
            st.session_state.project.get(
                "Number of Storeys",
                1
            ),
            1
        )
    )

    if st.button(
        "Generate Structural Model",
        type="primary"
    ):

        nodes = []

        for z in range(
            floors + 1
        ):

            for j in range(ny):

                for i in range(nx):

                    nodes.append({
                        "id": len(nodes) + 1,
                        "x": i * sx,
                        "y": j * sy,
                        "z": z * 3.0
                    })

        st.session_state.structural_model = {
            "nodes": nodes,
            "grid_x": nx,
            "grid_y": ny,
            "spacing_x": sx,
            "spacing_y": sy,
            "storeys": floors
        }

        st.success(
            f"{len(nodes)} nodes generated."
        )

    if st.session_state.structural_model:

        st.dataframe(
            pd.DataFrame(
                st.session_state.structural_model[
                    "nodes"
                ]
            ).head(100),
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# ANALYSIS
# ============================================================

elif module == "📐 Analysis Engine":

    st.header(
        "📐 Analysis Engine"
    )

    if not st.session_state.structural_model:

        st.warning(
            "Generate structural model first."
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

        factored = 1.5 * (
            dl + ll
        )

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
            "Preliminary analysis framework only."
        )


# ============================================================
# BEAM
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

    d = D - cover - 8 - bar / 2

    Ast = (
        Mu * 1e6 /
        (0.87 * 500 * 0.9 * d)
    )

    Ast_min = (
        0.85 * b * d / 500
    )

    Ast_req = max(
        Ast,
        Ast_min
    )

    n = max(
        2,
        math.ceil(
            Ast_req / bar_area(bar)
        )
    )

    Ast_provided = (
        n * bar_area(bar)
    )

    st.metric(
        "Required Ast",
        f"{Ast_req:.1f} mm²"
    )

    st.metric(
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
# SLAB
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
# COLUMN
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

    Ag = b * D

    Ast = bars * bar_area(dia)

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

    area = P / sbc

    side = math.sqrt(
        area
    )

    st.metric(
        "Required Area",
        f"{area:.2f} m²"
    )

    st.metric(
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
# SAFETY
# ============================================================

elif module == "🛡️ Safety & QC":

    st.header(
        "🛡️ Safety & QC"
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
            "Check": "Structural Model",
            "Status": (
                "PASS"
                if st.session_state.structural_model
                else "MISSING"
            )
        },
        {
            "Check": "Load Data",
            "Status": (
                "PASS"
                if st.session_state.load_data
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
        pd.DataFrame(checks),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Automated QC is not a structural safety certificate."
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
        "Automation workflow. Its project data is retained "
        "through session state."
    )

    if module == "🧲 BBS & Reinforcement":

        if st.session_state.bbs_data:

            st.json(
                st.session_state.bbs_data
            )

        else:

            st.info(
                "BBS data is not generated yet."
            )

    elif module == "📦 BOQ & Quantity":

        if st.session_state.boq_data:

            st.json(
                st.session_state.boq_data
            )

        else:

            st.info(
                "BOQ data is not generated yet."
            )

    elif module == "📑 Final Structural Report":

        st.info(
            "Final report will use project, architecture, "
            "geometry, analysis, RCC, foundation, QC, BBS "
            "and BOQ data."
        )

    else:

        st.info(
            "Open the relevant module to work with its data."
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)

st.caption(
    "RAZA STRUCTURAL AUTOMATION | BUILD 24"
)

st.caption(
    "Automated architectural geometry is preliminary. "
    "All structural decisions require qualified engineer review and approval."
                )
