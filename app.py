
import streamlit as st
import pandas as pd
import numpy as np
import math
import json
from io import BytesIO
from datetime import datetime

try:
    import ezdxf
    EZDXF_AVAILABLE = True
except Exception:
    EZDXF_AVAILABLE = False

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide",
)

STATE_KEYS = [
    "project", "materials", "load_data", "structural_model",
    "analysis_results", "beam_design", "slab_design", "column_design",
    "foundation_design", "safety_qc", "bbs_data", "boq_data",
    "architecture_plan", "architecture_geometry", "structural_proposal",
    "dxf_data", "drawing_sheets", "drawing_package", "model_drawings",
    "graphical_drawings", "cad_drawings", "architecture_extraction",
]

for key in STATE_KEYS:
    if key not in st.session_state:
        st.session_state[key] = {}

def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return float(default)

def safe_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return int(default)

def bar_area(diameter):
    d = safe_float(diameter)
    return math.pi * d * d / 4.0

def json_bytes(data):
    return json.dumps(data, indent=2, default=str).encode("utf-8")

def project_name():
    return st.session_state.project.get("Project Name", "RAZA Structural Project")

def project_client():
    return st.session_state.project.get("Client", "")

def project_location():
    return st.session_state.project.get("Location", "")

def grid_positions(length, spacing):
    length = max(safe_float(length), 0.1)
    spacing = max(safe_float(spacing), 0.1)
    n = max(1, math.ceil(length / spacing))
    actual = length / n
    return [round(i * actual, 3) for i in range(n + 1)]

def title_block():
    return {
        "firm": "RAZA CONSULTANCY ASSOCIATES",
        "office": "SHIVPUR VARANASI",
        "project": project_name(),
        "client": project_client(),
        "location": project_location(),
        "date": datetime.now().strftime("%d-%m-%Y"),
        "revision": "R0",
    }

def download_json(label, filename, data):
    st.download_button(
        label=label,
        data=json_bytes(data),
        file_name=filename,
        mime="application/json",
    )

def code_list():
    return [
        "IS 456 — Plain and Reinforced Concrete",
        "IS 875 Part 1 — Dead Loads",
        "IS 875 Part 2 — Imposed Loads",
        "IS 875 Part 3 — Wind Loads",
        "IS 875 Part 4 — Snow Loads",
        "IS 875 Part 5 — Special Loads and Load Combinations",
        "IS 1893 — Earthquake Resistant Design",
        "IS 13920 — Ductile Detailing",
        "IS 1786 — Reinforcement Steel",
        "IS 10262 — Concrete Mix Design",
        "IS 1904 — Foundations",
        "IS 6403 — Bearing Capacity",
        "IS 2911 — Pile Foundations",
    ]

def material_defaults():
    return {
        "Concrete": ["M20", "M25", "M30", "M35", "M40", "M45", "M50"],
        "Steel": ["Fe415", "Fe415D", "Fe500", "Fe500D", "Fe550", "Fe550D", "Fe600"],
        "Bar Areas": {
            str(d): round(bar_area(d), 2)
            for d in [8, 10, 12, 16, 20, 25, 28, 32, 36, 40]
        },
    }


def dxf_extract_geometry(file_bytes):
    """Read common DXF entities and create editable geometry metadata."""
    result = {
        "status": "FAILED",
        "entity_counts": {},
        "layers": [],
        "lines": [],
        "polylines": [],
        "texts": [],
        "inferred_boundary": None,
        "inferred_dimensions_m": None,
        "warnings": [],
    }
    if not EZDXF_AVAILABLE:
        result["warnings"].append("ezdxf is not available in the deployment environment.")
        return result
    try:
        doc = ezdxf.read(BytesIO(file_bytes))
        msp = doc.modelspace()
        counts = {}
        layers = set()
        xs = []
        ys = []
        for entity in msp:
            typ = entity.dxftype()
            counts[typ] = counts.get(typ, 0) + 1
            layer = getattr(entity.dxf, "layer", "0")
            layers.add(layer)
            if typ == "LINE":
                start = entity.dxf.start
                end = entity.dxf.end
                x1, y1 = float(start.x), float(start.y)
                x2, y2 = float(end.x), float(end.y)
                result["lines"].append({"layer": layer, "x1": x1, "y1": y1, "x2": x2, "y2": y2})
                xs.extend([x1, x2])
                ys.extend([y1, y2])
            elif typ in ("LWPOLYLINE", "POLYLINE"):
                pts = []
                try:
                    if typ == "LWPOLYLINE":
                        pts = [(float(p[0]), float(p[1])) for p in entity.get_points("xy")]
                    else:
                        pts = [(float(v.dxf.location.x), float(v.dxf.location.y)) for v in entity.vertices]
                except Exception:
                    pts = []
                if pts:
                    result["polylines"].append({"layer": layer, "points": pts, "closed": bool(getattr(entity, "closed", False))})
                    xs.extend([p[0] for p in pts])
                    ys.extend([p[1] for p in pts])
            elif typ in ("TEXT", "MTEXT"):
                try:
                    text_value = entity.dxf.text if typ == "TEXT" else entity.text
                except Exception:
                    text_value = ""
                try:
                    ins = entity.dxf.insert
                    tx, ty = float(ins.x), float(ins.y)
                except Exception:
                    tx, ty = 0.0, 0.0
                result["texts"].append({"layer": layer, "text": str(text_value), "x": tx, "y": ty})
        result["entity_counts"] = counts
        result["layers"] = sorted(layers)
        if xs and ys:
            xmin, xmax = min(xs), max(xs)
            ymin, ymax = min(ys), max(ys)
            dx = xmax - xmin
            dy = ymax - ymin
            result["inferred_boundary"] = {
                "xmin": round(xmin, 3), "ymin": round(ymin, 3),
                "xmax": round(xmax, 3), "ymax": round(ymax, 3),
            }
            result["inferred_dimensions_m"] = {"length_x": round(dx, 3), "width_y": round(dy, 3)}
            if dx <= 0 or dy <= 0:
                result["warnings"].append("DXF extents are not a valid 2D building rectangle.")
        else:
            result["warnings"].append("No LINE/POLYLINE geometry was found in modelspace.")
        if not result["lines"] and not result["polylines"]:
            result["warnings"].append("No usable wall/grid geometry was extracted.")
        result["status"] = "EXTRACTED"
        return result
    except Exception as exc:
        result["warnings"].append(f"DXF read error: {exc}")
        return result


def architecture_geometry_preview(extraction):
    lines = extraction.get("lines", [])
    polys = extraction.get("polylines", [])
    rows = []
    for i, item in enumerate(lines[:200], 1):
        rows.append({
            "type": "LINE", "id": i, "layer": item.get("layer", ""),
            "x1": round(item.get("x1", 0), 3), "y1": round(item.get("y1", 0), 3),
            "x2": round(item.get("x2", 0), 3), "y2": round(item.get("y2", 0), 3),
        })
    offset = len(rows)
    for j, item in enumerate(polys[:100], 1):
        pts = item.get("points", [])
        if len(pts) >= 2:
            rows.append({
                "type": "POLYLINE", "id": offset + j, "layer": item.get("layer", ""),
                "x1": round(pts[0][0], 3), "y1": round(pts[0][1], 3),
                "x2": round(pts[-1][0], 3), "y2": round(pts[-1][1], 3),
            })
    return pd.DataFrame(rows)

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")
st.caption("RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI")
st.info(
    "Engineering workflow: Architecture → Structural Proposal → Model → Loads → "
    "Analysis → RCC → Foundation → QC → Drawings → BBS/BOQ → Report."
)

modules = [
    "🏠 BUILD 23 — Architecture Plan",
    "📐 BUILD 24 — Architecture Reader",
    "🏗️ BUILD 25 — Structural Proposal",
    "🧠 BUILD 26 — Architecture Intelligence",
    "🏠 Dashboard",
    "📋 Project Input",
    "🧱 Material Database",
    "⚖️ Load Engine",
    "🧩 Structural Model",
    "📊 Analysis Engine",
    "🔩 RCC Beam Design",
    "▱ RCC Slab Design",
    "🏢 RCC Column Design",
    "⬛ Foundation Design",
    "🛡️ Safety & QC",
    "📐 Structural Drawings",
    "🧲 BBS & Reinforcement",
    "🧾 BOQ & Quantity",
    "📄 Final Structural Report",
    "🗂️ BUILD 16 — Auto DXF",
    "🧲 BUILD 17 — Detailing DXF",
    "📑 BUILD 18 — Drawing Sheets",
    "🖥️ BUILD 19 — Model Drawing",
    "🎨 BUILD 20 — Graphical Drawing",
    "📐 BUILD 21 — CAD Drawing",
    "📦 BUILD 22 — Drawing Package",
]
module = st.sidebar.radio("Select Module", modules)

if module == "🏠 BUILD 23 — Architecture Plan":
    st.header("🏠 BUILD 23 — Architecture Plan Upload")
    st.write("Upload the architectural reference. The file is stored as project metadata.")
    uploaded = st.file_uploader(
        "Architecture Plan",
        type=["pdf", "png", "jpg", "jpeg", "dxf", "dwg"],
    )
    if uploaded is not None:
        ext = uploaded.name.rsplit(".", 1)[-1].lower()
        st.session_state.architecture_plan = {
            "filename": uploaded.name,
            "extension": ext,
            "size_bytes": uploaded.size,
            "uploaded_at": datetime.now().isoformat(),
            "status": "UPLOADED — ENGINEER VERIFICATION REQUIRED",
            "content_bytes": uploaded.getvalue(),
        }
        if ext in ["png", "jpg", "jpeg"]:
            st.image(uploaded, caption=uploaded.name, use_container_width=True)
        else:
            st.success(f"Uploaded: {uploaded.name}")
    if st.session_state.architecture_plan:
        st.json(st.session_state.architecture_plan)
        download_json(
            "Download Architecture Metadata",
            "architecture_plan_BUILD23.json",
            st.session_state.architecture_plan,
        )
    st.warning(
        "This build stores the architectural reference and does not automatically "
        "extract construction geometry from DWG/PDF. Verify dimensions manually."
    )

elif module == "📐 BUILD 24 — Architecture Reader":
    st.header("📐 BUILD 24 — Architecture Geometry Reader")
    st.caption("Engineer-verified geometry input for the structural proposal.")
    c1, c2 = st.columns(2)
    with c1:
        length = st.number_input("Overall Length X (m)", min_value=0.1, value=12.0, step=0.1)
        width = st.number_input("Overall Width Y (m)", min_value=0.1, value=9.0, step=0.1)
        major_openings = st.number_input("Major Openings / Voids", min_value=0, value=0, step=1)
    with c2:
        staircases = st.number_input("Staircases", min_value=0, value=1, step=1)
        wall_notes = st.text_area("Wall / Opening Notes", "")
        verification = st.checkbox("Engineer verified dimensions", value=False)
    if st.button("Save Architecture Geometry", type="primary"):
        st.session_state.architecture_geometry = {
            "length_m": length,
            "width_m": width,
            "major_openings": major_openings,
            "staircases": staircases,
            "notes": wall_notes,
            "engineer_verified": verification,
            "saved_at": datetime.now().isoformat(),
        }
        st.success("Architecture geometry saved.")
    if st.session_state.architecture_geometry:
        st.json(st.session_state.architecture_geometry)
        download_json(
            "Download Geometry",
            "architecture_geometry_BUILD24.json",
            st.session_state.architecture_geometry,
        )
    if not verification:
        st.warning("Do not approve the structural proposal until dimensions are verified.")

elif module == "🏗️ BUILD 25 — Structural Proposal":
    st.header("🏗️ BUILD 25 — Architecture to Structural Proposal")
    arch = st.session_state.architecture_plan
    geo = st.session_state.architecture_geometry

    if not arch:
        st.error("Upload the architecture plan in BUILD 23 first.")
        st.stop()
    if not geo:
        st.error("Enter and save verified geometry in BUILD 24 first.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    with c1:
        length = st.number_input(
            "Building Length X (m)",
            min_value=0.1,
            value=safe_float(geo.get("length_m"), 12.0),
            step=0.1,
        )
        x_spacing = st.number_input(
            "Preferred X Grid Spacing (m)",
            min_value=1.0,
            value=4.0,
            step=0.1,
        )
    with c2:
        width = st.number_input(
            "Building Width Y (m)",
            min_value=0.1,
            value=safe_float(geo.get("width_m"), 9.0),
            step=0.1,
        )
        y_spacing = st.number_input(
            "Preferred Y Grid Spacing (m)",
            min_value=1.0,
            value=3.0,
            step=0.1,
        )
    with c3:
        storeys = st.number_input(
            "Storeys",
            min_value=1,
            value=safe_int(st.session_state.project.get("Number of Storeys"), 2),
            step=1,
        )
        floor_height = st.number_input(
            "Floor Height (m)",
            min_value=2.0,
            value=safe_float(st.session_state.project.get("Typical Floor Height"), 3.0),
            step=0.1,
        )

    tolerance = st.number_input(
        "Grid Tolerance (m)",
        min_value=0.001,
        value=0.05,
        step=0.005,
    )
    system = st.selectbox(
        "Structural System",
        [
            "RCC Moment Resisting Frame",
            "RCC Frame + Shear Wall",
            "Steel Frame",
            "Other",
        ],
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        col_b = st.number_input("Trial Column Width (mm)", min_value=150, value=300, step=25)
        col_d = st.number_input("Trial Column Depth (mm)", min_value=150, value=300, step=25)
    with c2:
        beam_b = st.number_input("Trial Beam Width (mm)", min_value=150, value=230, step=10)
        beam_d = st.number_input("Trial Beam Depth (mm)", min_value=200, value=450, step=25)
    with c3:
        slab_t = st.number_input("Trial Slab Thickness (mm)", min_value=100, value=150, step=10)

    if st.button("Generate Structural Proposal", type="primary"):
        x_positions = grid_positions(length, x_spacing)
        y_positions = grid_positions(width, y_spacing)

        columns = []
        for level in range(storeys + 1):
            z = level * floor_height
            for x in x_positions:
                for y in y_positions:
                    columns.append(
                        {"level": level, "x": x, "y": y, "z": z}
                    )

        beams = []
        for level in range(1, storeys + 1):
            z = level * floor_height
            for y in y_positions:
                for i in range(len(x_positions) - 1):
                    beams.append(
                        {
                            "level": level,
                            "axis": "X",
                            "x1": x_positions[i],
                            "y1": y,
                            "x2": x_positions[i + 1],
                            "y2": y,
                            "z": z,
                        }
                    )
            for x in x_positions:
                for i in range(len(y_positions) - 1):
                    beams.append(
                        {
                            "level": level,
                            "axis": "Y",
                            "x1": x,
                            "y1": y_positions[i],
                            "x2": x,
                            "y2": y_positions[i + 1],
                            "z": z,
                        }
                    )

        slab_panels = []
        for level in range(1, storeys + 1):
            for i in range(len(x_positions) - 1):
                for j in range(len(y_positions) - 1):
                    slab_panels.append(
                        {
                            "level": level,
                            "x1": x_positions[i],
                            "x2": x_positions[i + 1],
                            "y1": y_positions[j],
                            "y2": y_positions[j + 1],
                        }
                    )

        max_x_span = max(np.diff(x_positions), default=0.0)
        max_y_span = max(np.diff(y_positions), default=0.0)
        warnings = []

        if max_x_span > 7.5:
            warnings.append(
                "Large beam span in X exceeds preliminary 7.5 m screening limit."
            )
        if max_y_span > 7.5:
            warnings.append(
                "Large beam span in Y exceeds preliminary 7.5 m screening limit."
            )
        if max(max_x_span, max_y_span) > 6.0:
            warnings.append(
                "Slab span exceeds preliminary 6.0 m screening threshold."
            )

        proposal = {
            "status": "PENDING ENGINEER REVIEW",
            "created_at": datetime.now().isoformat(),
            "architecture": arch,
            "geometry": geo,
            "building": {
                "length_m": length,
                "width_m": width,
                "storeys": storeys,
                "floor_height_m": floor_height,
                "system": system,
            },
            "grid": {
                "x_positions_m": x_positions,
                "y_positions_m": y_positions,
                "tolerance_m": tolerance,
            },
            "trial_sizes_mm": {
                "column": [col_b, col_d],
                "beam": [beam_b, beam_d],
                "slab_thickness": slab_t,
            },
            "columns": columns,
            "beams": beams,
            "slab_panels": slab_panels,
            "screening": {
                "max_x_span_m": float(max_x_span),
                "max_y_span_m": float(max_y_span),
                "warnings": warnings,
            },
            "engineer_decision": "PENDING ENGINEER REVIEW",
        }

        st.session_state.structural_proposal = proposal
        st.success("Structural proposal generated. Engineer review is mandatory.")

    proposal = st.session_state.structural_proposal
    if proposal:
        st.subheader("Proposal Summary")
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("X Grid Lines", len(proposal["grid"]["x_positions_m"]))
        p2.metric("Y Grid Lines", len(proposal["grid"]["y_positions_m"]))
        p3.metric("Columns", len(proposal["columns"]))
        p4.metric("Beams", len(proposal["beams"]))

        for warning in proposal["screening"]["warnings"]:
            st.warning(warning)

        decisions = [
            "PENDING ENGINEER REVIEW",
            "APPROVED FOR STRUCTURAL MODEL",
            "MODIFICATION REQUIRED",
            "REJECTED",
        ]
        current = proposal.get("engineer_decision", decisions[0])
        decision = st.selectbox(
            "Engineer Decision",
            decisions,
            index=decisions.index(current) if current in decisions else 0,
        )

        if st.button("Save Engineer Decision"):
            proposal["engineer_decision"] = decision
            proposal["status"] = decision
            st.session_state.structural_proposal = proposal
            st.success("Engineer decision saved.")

        download_json(
            "Download Proposal",
            "structural_proposal_BUILD25.json",
            proposal,
        )

        if proposal.get("engineer_decision") == "APPROVED FOR STRUCTURAL MODEL":
            if st.button(
                "Create Structural Model from Approved Proposal",
                type="primary",
            ):
                nodes = []
                node_id = 1
                for level in range(storeys + 1):
                    z = level * floor_height
                    for x in proposal["grid"]["x_positions_m"]:
                        for y in proposal["grid"]["y_positions_m"]:
                            nodes.append(
                                {
                                    "id": node_id,
                                    "x": x,
                                    "y": y,
                                    "z": z,
                                    "level": level,
                                }
                            )
                            node_id += 1

                st.session_state.structural_model = {
                    "source": "BUILD 25 approved proposal",
                    "nodes": nodes,
                    "beams": proposal["beams"],
                    "columns": proposal["columns"],
                    "slab_panels": proposal["slab_panels"],
                    "created_at": datetime.now().isoformat(),
                }
                st.success("Structural model created from approved proposal.")

elif module == "🧠 BUILD 26 — Architecture Intelligence":
    st.header("🧠 BUILD 26 — Architecture Intelligence")
    st.caption("DXF geometry extraction + editable verification + controlled hand-off to BUILD 25.")

    arch = st.session_state.architecture_plan
    if not arch:
        st.error("Upload an architecture plan in BUILD 23 first.")
        st.stop()

    ext = str(arch.get("extension", "")).lower()
    if ext == "dxf" and arch.get("content_bytes"):
        if st.button("🔎 Extract DXF Architecture Geometry", type="primary"):
            extraction = dxf_extract_geometry(arch["content_bytes"])
            st.session_state.architecture_extraction = extraction
            st.success("DXF extraction completed. Review the extracted geometry before using it.")
    elif ext == "dwg":
        st.warning("DWG direct parsing is not enabled in this Streamlit build. Export the architectural plan as DXF, then upload the DXF in BUILD 23.")
    elif ext in ["pdf", "png", "jpg", "jpeg"]:
        st.info("PDF/image plans are retained as references. Automatic wall/room vectorization is not claimed here; use the verified geometry fields in BUILD 24.")
    else:
        st.info("No supported geometry extraction source is available.")

    extraction = st.session_state.architecture_extraction
    if extraction:
        st.subheader("1. Extraction Summary")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Status", extraction.get("status", "—"))
        with c2:
            st.metric("Layers", len(extraction.get("layers", [])))
        with c3:
            counts = extraction.get("entity_counts", {})
            st.metric("Entities", sum(counts.values()))

        dims = extraction.get("inferred_dimensions_m")
        if dims:
            st.success(f"Inferred extents: X = {dims['length_x']:.3f} m, Y = {dims['width_y']:.3f} m. Confirm drawing units before treating these as metres.")
        if extraction.get("warnings"):
            for warning in extraction["warnings"]:
                st.warning(warning)

        st.subheader("2. Layers / Entity Types")
        st.write("Layers:", ", ".join(extraction.get("layers", [])) or "None")
        st.dataframe(pd.DataFrame([extraction.get("entity_counts", {})]), use_container_width=True)

        preview = architecture_geometry_preview(extraction)
        st.subheader("3. Extracted Geometry Preview")
        if not preview.empty:
            st.dataframe(preview, use_container_width=True, height=360)
            st.download_button(
                "Download Extracted Geometry CSV",
                preview.to_csv(index=False).encode("utf-8"),
                "architecture_geometry_BUILD26.csv",
                "text/csv",
            )
        else:
            st.info("No LINE/POLYLINE preview available.")

        st.subheader("4. Engineer Verification")
        b = extraction.get("inferred_dimensions_m") or {}
        default_x = safe_float(b.get("length_x"), safe_float(st.session_state.architecture_geometry.get("length_m"), 12.0))
        default_y = safe_float(b.get("width_y"), safe_float(st.session_state.architecture_geometry.get("width_m"), 9.0))
        c1, c2 = st.columns(2)
        with c1:
            verified_x = st.number_input("Verified Building X (m)", min_value=0.1, value=max(default_x, 0.1), step=0.1)
        with c2:
            verified_y = st.number_input("Verified Building Y (m)", min_value=0.1, value=max(default_y, 0.1), step=0.1)
        unit_note = st.text_input("Drawing unit / scale note", value="Verify DXF units against architectural dimensions")
        engineer_ok = st.checkbox("I have checked the extracted geometry against the architectural drawing.")
        if st.button("✅ Save Verified Architecture Geometry", type="primary"):
            st.session_state.architecture_geometry = {
                **st.session_state.architecture_geometry,
                "length_m": verified_x,
                "width_m": verified_y,
                "source": "BUILD 26 DXF extraction + engineer verification",
                "drawing_unit_note": unit_note,
                "engineer_verified": engineer_ok,
                "verified_at": datetime.now().isoformat(),
            }
            st.success("Verified architecture geometry saved. BUILD 25 can now use these dimensions.")

        st.subheader("5. Controlled Structural Hand-off")
        if st.session_state.architecture_geometry.get("engineer_verified"):
            st.success("Architecture geometry is engineer-verified. Proceed to BUILD 25 for structural proposal generation.")
            st.info("BUILD 26 does not automatically change walls, rooms, stairs, openings, or the building boundary. Any structural grid change remains an engineer decision.")
        else:
            st.warning("Engineer verification is still pending. Do not approve a structural proposal yet.")

        download_json(
            "Download BUILD 26 Extraction JSON",
            "architecture_extraction_BUILD26.json",
            extraction,
        )

elif module == "🏠 Dashboard":
    st.header("🏠 Project Dashboard")
    if st.session_state.project:
        st.dataframe(
            pd.DataFrame([st.session_state.project]),
            use_container_width=True,
        )
    else:
        st.warning("Project information is not entered yet.")

    items = [
        ("Architecture Plan", bool(st.session_state.architecture_plan)),
        ("Architecture Geometry", bool(st.session_state.architecture_geometry)),
        ("Structural Proposal", bool(st.session_state.structural_proposal)),
        ("Structural Model", bool(st.session_state.structural_model)),
        ("Analysis", bool(st.session_state.analysis_results)),
        ("Beam Design", bool(st.session_state.beam_design)),
        ("Slab Design", bool(st.session_state.slab_design)),
        ("Column Design", bool(st.session_state.column_design)),
        ("Foundation", bool(st.session_state.foundation_design)),
        ("Safety & QC", bool(st.session_state.safety_qc)),
        ("BBS", bool(st.session_state.bbs_data)),
        ("BOQ", bool(st.session_state.boq_data)),
    ]
    st.subheader("Workflow Status")
    st.dataframe(
        pd.DataFrame(items, columns=["Module", "Completed"]),
        use_container_width=True,
    )

elif module == "📋 Project Input":
    st.header("📋 Project Input")
    defaults = st.session_state.project
    fields = [
        ("Project Name", "RAZA TEST RCC BUILDING"),
        ("Client", "Raza Consultancy"),
        ("Location", "Varanasi"),
        ("Building Use", "Residential"),
        ("Number of Storeys", 2),
        ("Typical Floor Height", 3.0),
        ("Approx. Building Height", 6.0),
        ("Concrete Grade", "M25"),
        ("Reinforcement Grade", "Fe500"),
        ("Exposure Condition", "Moderate"),
        ("Soil Type", "Sand"),
        ("Assumed SBC", 150.0),
        ("Water Table Depth", 5.0),
        ("Foundation Type", "Isolated Footing"),
        ("Seismic Zone", "III"),
        ("Structural System", "RCC Moment Resisting Frame"),
    ]

    values = {}
    c1, c2 = st.columns(2)
    for i, (name, default) in enumerate(fields):
        target = c1 if i % 2 == 0 else c2
        with target:
            if isinstance(default, int):
                values[name] = st.number_input(
                    name,
                    min_value=1,
                    value=safe_int(defaults.get(name), default),
                    step=1,
                )
            elif isinstance(default, float):
                values[name] = st.number_input(
                    name,
                    min_value=0.0,
                    value=safe_float(defaults.get(name), default),
                    step=0.1,
                )
            else:
                values[name] = st.text_input(
                    name,
                    value=str(defaults.get(name, default)),
                )

    if st.button("Save Project", type="primary"):
        st.session_state.project = values
        st.success("Project saved.")

    if st.session_state.project:
        download_json(
            "Download Project JSON",
            "project_BUILD02.json",
            st.session_state.project,
        )

elif module == "🧱 Material Database":
    st.header("🧱 Material Database")
    st.session_state.materials = material_defaults()

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Concrete")
        st.write(", ".join(st.session_state.materials["Concrete"]))
    with c2:
        st.subheader("Reinforcement")
        st.write(", ".join(st.session_state.materials["Steel"]))

    diameter = st.number_input(
        "Bar Diameter (mm)",
        min_value=6.0,
        value=16.0,
        step=1.0,
    )
    st.metric("Bar Area", f"{bar_area(diameter):.2f} mm²")

    st.dataframe(
        pd.DataFrame(
            list(st.session_state.materials["Bar Areas"].items()),
            columns=["Diameter (mm)", "Area (mm²)"],
        )
    )

    st.write("Primary references:", ", ".join(code_list()[:2]))

elif module == "⚖️ Load Engine":
    st.header("⚖️ Load Engine")

    c1, c2, c3 = st.columns(3)
    with c1:
        slab_t = st.number_input(
            "Slab Thickness (mm)",
            min_value=75,
            value=150,
            step=5,
        )
        finish = st.number_input(
            "Floor Finish (kN/m²)",
            min_value=0.0,
            value=1.0,
            step=0.1,
        )
        ceiling = st.number_input(
            "Ceiling/Plaster (kN/m²)",
            min_value=0.0,
            value=0.3,
            step=0.1,
        )
    with c2:
        live = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            value=2.0,
            step=0.1,
        )
        wall_t = st.number_input(
            "Wall Thickness (m)",
            min_value=0.05,
            value=0.23,
            step=0.01,
        )
        wall_h = st.number_input(
            "Wall Height (m)",
            min_value=1.0,
            value=3.0,
            step=0.1,
        )
    with c3:
        wall_density = st.number_input(
            "Wall Density (kN/m³)",
            min_value=5.0,
            value=20.0,
            step=0.5,
        )
        beam_self = st.number_input(
            "Beam Self Weight (kN/m)",
            min_value=0.0,
            value=2.5,
            step=0.1,
        )
        parapet = st.number_input(
            "Parapet Load (kN/m)",
            min_value=0.0,
            value=2.0,
            step=0.1,
        )

    slab_sw = 25.0 * slab_t / 1000.0
    wall_line = wall_t * wall_h * wall_density
    dead_area = slab_sw + finish + ceiling
    total_gravity = dead_area + live

    combos = {
        "1.5(DL+LL)": 1.5 * total_gravity,
        "1.2(DL+LL)": 1.2 * total_gravity,
        "1.5DL": 1.5 * dead_area,
        "0.9DL": 0.9 * dead_area,
    }

    st.session_state.load_data = {
        "slab_self_weight": slab_sw,
        "floor_finish": finish,
        "ceiling_plaster": ceiling,
        "live_load": live,
        "wall_line_load": wall_line,
        "beam_self_weight": beam_self,
        "parapet_load": parapet,
        "dead_area_load": dead_area,
        "service_gravity": total_gravity,
        "combinations": combos,
        "references": ["IS 875 Part 1", "IS 875 Part 2"],
    }

    a, b, c = st.columns(3)
    a.metric("Slab Self Weight", f"{slab_sw:.2f} kN/m²")
    b.metric("Wall Line Load", f"{wall_line:.2f} kN/m")
    c.metric(
        "Factored Area Load",
        f"{combos['1.5(DL+LL)']:.2f} kN/m²",
    )

    st.dataframe(
        pd.DataFrame(
            list(combos.items()),
            columns=["Combination", "Load"],
        )
    )

    download_json(
        "Download Load Data",
        "load_data_BUILD04.json",
        st.session_state.load_data,
    )

elif module == "🧩 Structural Model":
    st.header("🧩 Structural Model")

    proposal = st.session_state.structural_proposal
    if proposal and proposal.get("engineer_decision") == "APPROVED FOR STRUCTURAL MODEL":
        st.success("Approved BUILD 25 proposal is available.")
    else:
        st.warning(
            "For controlled workflow, approve BUILD 25 before creating the structural model."
        )

    c1, c2, c3 = st.columns(3)
    with c1:
        length = st.number_input(
            "Model X Length (m)",
            min_value=1.0,
            value=12.0,
        )
        x_spacing = st.number_input(
            "X Spacing (m)",
            min_value=1.0,
            value=4.0,
        )
    with c2:
        width = st.number_input(
            "Model Y Width (m)",
            min_value=1.0,
            value=9.0,
        )
        y_spacing = st.number_input(
            "Y Spacing (m)",
            min_value=1.0,
            value=3.0,
        )
    with c3:
        storeys = st.number_input(
            "Storeys",
            min_value=1,
            value=2,
            step=1,
        )
        floor_h = st.number_input(
            "Floor Height (m)",
            min_value=2.0,
            value=3.0,
        )

    if st.button("Generate Model"):
        xs = grid_positions(length, x_spacing)
        ys = grid_positions(width, y_spacing)
        nodes = []
        nid = 1

        for level in range(storeys + 1):
            for x in xs:
                for y in ys:
                    nodes.append(
                        {
                            "id": nid,
                            "x": x,
                            "y": y,
                            "z": level * floor_h,
                            "level": level,
                        }
                    )
                    nid += 1

        st.session_state.structural_model = {
            "nodes": nodes,
            "x_positions": xs,
            "y_positions": ys,
            "storeys": storeys,
            "floor_height": floor_h,
            "created_at": datetime.now().isoformat(),
        }
        st.success(f"Model created: {len(nodes)} nodes.")

    if st.session_state.structural_model:
        st.dataframe(
            pd.DataFrame(st.session_state.structural_model.get("nodes", [])),
            use_container_width=True,
        )
        download_json(
            "Download Structural Model",
            "structural_model_BUILD05.json",
            st.session_state.structural_model,
        )

elif module == "📊 Analysis Engine":
    st.header("📊 Preliminary Analysis Engine")

    model = st.session_state.structural_model
    loads = st.session_state.load_data

    if not model:
        st.error("Create the structural model first.")
        st.stop()

    if not loads:
        st.warning("Load data not found. Enter loads first.")

    span = st.number_input(
        "Representative Beam Span (m)",
        min_value=1.0,
        value=4.0,
    )
    line_load = st.number_input(
        "Representative Beam Factored Load (kN/m)",
        min_value=0.0,
        value=20.0,
    )
    column_area = st.number_input(
        "Tributary Area per Column (m²)",
        min_value=1.0,
        value=16.0,
    )

    if st.button("Run Preliminary Gravity Analysis", type="primary"):
        moment = line_load * span * span / 8.0
        shear = line_load * span / 2.0
        pu = line_load * column_area
        sbc = safe_float(
            st.session_state.project.get("Assumed SBC"),
            150.0,
        )
        footing_area = pu / max(sbc, 1.0)

        st.session_state.analysis_results = {
            "beam_Mmax_kNm": moment,
            "beam_Vmax_kN": shear,
            "column_axial_preliminary_kN": pu,
            "preliminary_footing_area_m2": footing_area,
            "method": "Tributary-area / simply-supported screening",
            "status": "PRELIMINARY — NOT A FULL FEM ANALYSIS",
            "limitations": [
                "No full 3D stiffness matrix solver",
                "No modal analysis",
                "No response spectrum solver",
                "No wind dynamic analysis",
                "No P-Delta solver",
            ],
            "created_at": datetime.now().isoformat(),
        }
        st.success("Preliminary gravity screening completed.")

    if st.session_state.analysis_results:
        st.json(st.session_state.analysis_results)
        download_json(
            "Download Analysis",
            "analysis_results_BUILD06.json",
            st.session_state.analysis_results,
        )

elif module == "🔩 RCC Beam Design":
    st.header("🔩 RCC Beam Design — Preliminary")

    c1, c2, c3 = st.columns(3)
    with c1:
        b = st.number_input("Beam Width b (mm)", min_value=150, value=230)
        D = st.number_input("Overall Depth D (mm)", min_value=200, value=450)
        cover = st.number_input("Clear Cover (mm)", min_value=15, value=25)
    with c2:
        fck = st.number_input("Concrete fck (MPa)", min_value=15.0, value=25.0)
        fy = st.number_input("Steel fy (MPa)", min_value=250.0, value=500.0)
        Mu = st.number_input("Design Moment Mu (kNm)", min_value=0.0, value=80.0)
    with c3:
        Vu = st.number_input("Design Shear Vu (kN)", min_value=0.0, value=60.0)
        main_d = st.number_input(
            "Main Bar Diameter (mm)",
            min_value=8,
            value=16,
        )
        stirrup_d = st.number_input(
            "Stirrup Diameter (mm)",
            min_value=6,
            value=8,
        )

    d = D - cover - stirrup_d - main_d / 2.0
    ast = Mu * 1e6 / max(0.87 * fy * 0.9 * d, 1.0)
    ast_min = 0.85 * b * d / max(fy, 1.0)
    ast_req = max(ast, ast_min)
    n = max(2, math.ceil(ast_req / bar_area(main_d)))
    ast_prov = n * bar_area(main_d)
    shear_stress = Vu * 1000.0 / max(b * d, 1.0)

    beam_data = {
        "b_mm": b,
        "D_mm": D,
        "d_mm": d,
        "fck_MPa": fck,
        "fy_MPa": fy,
        "Mu_kNm": Mu,
        "Vu_kN": Vu,
        "Ast_required_mm2": ast_req,
        "Ast_provided_mm2": ast_prov,
        "main_bars": n,
        "shear_stress_MPa": shear_stress,
        "status": "PRELIMINARY SCREENING",
    }

    st.session_state.beam_design = beam_data
    st.metric("Required Ast", f"{ast_req:.0f} mm²")
    st.metric("Provided Ast", f"{ast_prov:.0f} mm²")
    st.write(f"Trial reinforcement: **{n} nos Ø{main_d} mm**")
    st.warning(
        "Beam shear, torsion, anchorage and ductile detailing require full "
        "IS 456/IS 13920 verification."
    )
    download_json(
        "Download Beam Design",
        "RCC_beam_design_BUILD07.json",
        beam_data,
    )

elif module == "▱ RCC Slab Design":
    st.header("▱ RCC Slab Design — Preliminary")

    c1, c2, c3 = st.columns(3)
    with c1:
        Lx = st.number_input("Short Span Lx (m)", min_value=0.5, value=4.0)
        Ly = st.number_input("Long Span Ly (m)", min_value=0.5, value=5.0)
        t = st.number_input("Thickness (mm)", min_value=75, value=150)
    with c2:
        finish = st.number_input(
            "Floor Finish (kN/m²)",
            min_value=0.0,
            value=1.0,
        )
        live = st.number_input(
            "Live Load (kN/m²)",
            min_value=0.0,
            value=2.0,
        )
        fck = st.number_input(
            "fck (MPa)",
            min_value=15.0,
            value=25.0,
        )
    with c3:
        fy = st.number_input(
            "fy (MPa)",
            min_value=250.0,
            value=500.0,
        )
        bar_d = st.number_input(
            "Main Bar Ø (mm)",
            min_value=8,
            value=10,
        )
        cover = st.number_input(
            "Cover (mm)",
            min_value=10,
            value=20,
        )

    ratio = Ly / max(Lx, 0.001)
    self_weight = 25.0 * t / 1000.0
    wu = 1.5 * (self_weight + finish + live)
    mux = wu * Lx * Lx / 8.0
    muy = mux if ratio < 2.0 else mux * 0.35
    d = t - cover - bar_d / 2.0
    ast_x = mux * 1e6 / max(0.87 * fy * 0.9 * d, 1.0)
    ast_y = muy * 1e6 / max(0.87 * fy * 0.9 * d, 1.0)
    ast_min = 0.0012 * 1000.0 * t
    ast_x = max(ast_x, ast_min)
    ast_y = max(ast_y, ast_min)

    slab_data = {
        "Lx_m": Lx,
        "Ly_m": Ly,
        "ratio": ratio,
        "type": "Two-way" if ratio < 2 else "One-way",
        "thickness_mm": t,
        "factored_load_kNm2": wu,
        "Mux_kNm": mux,
        "Muy_kNm": muy,
        "Ast_x_mm2_per_m": ast_x,
        "Ast_y_mm2_per_m": ast_y,
        "status": "PRELIMINARY SCREENING",
    }

    st.session_state.slab_design = slab_data
    st.json(slab_data)
    st.warning(
        "Moment coefficients, shear and deflection must be checked against "
        "the selected code provisions."
    )
    download_json(
        "Download Slab Design",
        "RCC_slab_design_BUILD08.json",
        slab_data,
    )

elif module == "🏢 RCC Column Design":
    st.header("🏢 RCC Column Design — Preliminary")

    c1, c2, c3 = st.columns(3)
    with c1:
        b = st.number_input("Column b (mm)", min_value=150, value=300)
        h = st.number_input("Column h (mm)", min_value=150, value=300)
        Pu = st.number_input("Pu (kN)", min_value=0.0, value=500.0)
    with c2:
        fck = st.number_input("fck (MPa)", min_value=15.0, value=25.0)
        fy = st.number_input("fy (MPa)", min_value=250.0, value=500.0)
        bar_d = st.number_input(
            "Longitudinal Bar Ø (mm)",
            min_value=8,
            value=16,
        )
    with c3:
        cover = st.number_input("Cover (mm)", min_value=20, value=40)
        tie_d = st.number_input("Tie Ø (mm)", min_value=6, value=8)
        effective_length = st.number_input(
            "Effective Length (m)",
            min_value=1.0,
            value=3.0,
        )

    Ag = b * h
    ast_min = 0.008 * Ag
    ast_max = 0.06 * Ag
    n = max(4, math.ceil(ast_min / bar_area(bar_d)))
    ast = n * bar_area(bar_d)
    pu_capacity = 0.4 * fck * (Ag - ast) + 0.67 * fy * ast
    slenderness = effective_length * 1000.0 / min(b, h)

    column_data = {
        "b_mm": b,
        "h_mm": h,
        "Ag_mm2": Ag,
        "Pu_kN": Pu,
        "Ast_min_mm2": ast_min,
        "Ast_max_mm2": ast_max,
        "bars": n,
        "bar_d_mm": bar_d,
        "Ast_provided_mm2": ast,
        "Puz_kN": pu_capacity / 1000.0,
        "slenderness_ratio": slenderness,
        "status": "PRELIMINARY SCREENING",
    }

    st.session_state.column_design = column_data
    st.json(column_data)

    if slenderness > 12:
        st.warning(
            "Slenderness exceeds preliminary short-column screening; "
            "detailed slender-column design required."
        )

    download_json(
        "Download Column Design",
        "RCC_column_design_BUILD09.json",
        column_data,
    )

elif module == "⬛ Foundation Design":
    st.header("⬛ Isolated Footing — Preliminary")

    c1, c2, c3 = st.columns(3)
    with c1:
        Pu_service = st.number_input(
            "Service Column Load (kN)",
            min_value=0.0,
            value=500.0,
        )
        Pu_factored = st.number_input(
            "Factored Column Load (kN)",
            min_value=0.0,
            value=750.0,
        )
        sbc = st.number_input(
            "SBC (kN/m²)",
            min_value=20.0,
            value=150.0,
        )
    with c2:
        col_b = st.number_input(
            "Column Width (m)",
            min_value=0.1,
            value=0.3,
        )
        col_d = st.number_input(
            "Column Depth (m)",
            min_value=0.1,
            value=0.3,
        )
        D = st.number_input(
            "Footing Depth (mm)",
            min_value=150,
            value=450,
        )
    with c3:
        cover = st.number_input(
            "Footing Cover (mm)",
            min_value=25,
            value=50,
        )
        bar_d = st.number_input(
            "Footing Bar Ø (mm)",
            min_value=8,
            value=12,
        )
        water = st.number_input(
            "Water Table Depth (m)",
            min_value=0.0,
            value=5.0,
        )

    area = 1.1 * Pu_service / max(sbc, 1.0)
    side = math.sqrt(area)
    q_service = Pu_service / max(side * side, 0.001)
    projection = max((side - col_b) / 2.0, 0.0)
    d = D - cover - bar_d / 2.0
    moment = Pu_factored * projection * projection / 2.0 / max(side, 0.001)
    ast = moment * 1e6 / max(0.87 * 500.0 * 0.9 * d, 1.0)
    ast_min = 0.0012 * 1000.0 * D

    foundation_data = {
        "required_area_m2": area,
        "trial_side_m": side,
        "service_pressure_kPa": q_service,
        "projection_m": projection,
        "effective_depth_mm": d,
        "Ast_required_mm2_per_m": max(ast, ast_min),
        "Ast_min_mm2_per_m": ast_min,
        "water_table_m": water,
        "status": "PRELIMINARY SCREENING",
    }

    st.session_state.foundation_design = foundation_data
    st.json(foundation_data)
    st.warning(
        "Punching shear, one-way shear, bearing capacity, settlement and "
        "detailing require detailed verification."
    )
    download_json(
        "Download Foundation Design",
        "foundation_design_BUILD10.json",
        foundation_data,
    )

elif module == "🛡️ Safety & QC":
    st.header("🛡️ Safety & Quality Control")

    checks = [
        ("Project input", bool(st.session_state.project)),
        ("Architecture plan", bool(st.session_state.architecture_plan)),
        ("Architecture geometry", bool(st.session_state.architecture_geometry)),
        ("Structural proposal", bool(st.session_state.structural_proposal)),
        ("Structural model", bool(st.session_state.structural_model)),
        ("Analysis", bool(st.session_state.analysis_results)),
        ("Beam design", bool(st.session_state.beam_design)),
        ("Slab design", bool(st.session_state.slab_design)),
        ("Column design", bool(st.session_state.column_design)),
        ("Foundation design", bool(st.session_state.foundation_design)),
    ]

    failed = [name for name, ok in checks if not ok]
    status = "GREEN" if not failed else "AMBER — REVIEW REQUIRED"

    st.session_state.safety_qc = {
        "status": status,
        "checks": [
            {"item": name, "pass": ok}
            for name, ok in checks
        ],
        "limitations": [
            "Preliminary automation only.",
            "Final design requires competent structural engineer review.",
            "Full FEM, seismic, wind, P-Delta and detailed code checks "
            "are not replaced by this QC.",
        ],
        "checked_at": datetime.now().isoformat(),
    }

    if status == "GREEN":
        st.success(
            "Workflow inputs are present. This does NOT mean construction approval."
        )
    else:
        st.warning("Missing workflow items: " + ", ".join(failed))

    st.dataframe(
        pd.DataFrame(checks, columns=["Check", "Available"]),
        use_container_width=True,
    )

    download_json(
        "Download Safety QC",
        "safety_qc_BUILD11.json",
        st.session_state.safety_qc,
    )

elif module == "📐 Structural Drawings":
    st.header("📐 Structural Drawing Manager")

    model = st.session_state.structural_model
    if not model:
        st.warning("Structural model is not available.")

    drawing_type = st.selectbox(
        "Drawing Type",
        [
            "Column Layout",
            "Beam Layout",
            "Foundation Layout",
            "Slab Layout",
            "Sections",
            "Schedules",
        ],
    )
    floor = st.number_input(
        "Floor / Level",
        min_value=0,
        value=1,
        step=1,
    )
    paper = st.selectbox("Paper", ["A1", "A2", "A3"])
    scale = st.selectbox(
        "Scale",
        ["1:50", "1:75", "1:100", "1:150"],
    )

    existing = (
        st.session_state.drawing_sheets
        if isinstance(st.session_state.drawing_sheets, list)
        else []
    )

    sheet = {
        "sheet_no": f"S-{len(existing) + 1:02d}",
        "title": drawing_type,
        "floor": floor,
        "paper": paper,
        "scale": scale,
        "title_block": title_block(),
    }

    if st.button("Add Drawing Sheet"):
        existing.append(sheet)
        st.session_state.drawing_sheets = existing
        st.success("Drawing sheet added.")

    if st.session_state.drawing_sheets:
        st.dataframe(
            pd.DataFrame(st.session_state.drawing_sheets),
            use_container_width=True,
        )
        download_json(
            "Download Drawing Sheets",
            "drawing_sheets_BUILD18.json",
            st.session_state.drawing_sheets,
        )

elif module == "🧲 BBS & Reinforcement":
    st.header("🧲 Bar Bending Schedule")

    rows = []
    n = st.number_input(
        "Number of BBS Rows",
        min_value=1,
        value=3,
        step=1,
    )

    for i in range(n):
        c1, c2, c3, c4 = st.columns(4)

        with c1:
            mark = st.text_input(
                f"Bar Mark {i + 1}",
                value=f"B{i + 1}",
            )
            dia = st.number_input(
                f"Ø {i + 1}",
                min_value=6,
                value=12,
                step=1,
            )

        with c2:
            qty = st.number_input(
                f"Qty {i + 1}",
                min_value=1,
                value=4,
                step=1,
            )
            length = st.number_input(
                f"Cut Length {i + 1} (m)",
                min_value=0.1,
                value=4.0,
                step=0.1,
            )

        with c3:
            element = st.text_input(
                f"Element {i + 1}",
                value="Beam",
            )
            floor = st.text_input(
                f"Floor {i + 1}",
                value="GF",
            )

        with c4:
            total_length = qty * length
            unit_weight = dia * dia / 162.0
            total_weight = total_length * unit_weight
            st.metric(
                f"Weight {i + 1}",
                f"{total_weight:.2f} kg",
            )

        rows.append(
            {
                "Bar Mark": mark,
                "Element": element,
                "Floor": floor,
                "Diameter mm": dia,
                "Quantity": qty,
                "Cut Length m": length,
                "Total Length m": total_length,
                "Unit Weight kg/m": unit_weight,
                "Total Weight kg": total_weight,
            }
        )

    df = pd.DataFrame(rows)
    st.session_state.bbs_data = {
        "rows": rows,
        "created_at": datetime.now().isoformat(),
    }

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "Download BBS CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="BBS_BUILD13.csv",
        mime="text/csv",
    )

    download_json(
        "Download BBS JSON",
        "bbs_data_BUILD13.json",
        st.session_state.bbs_data,
    )

elif module == "🧾 BOQ & Quantity":
    st.header("🧾 BOQ & Quantity Estimation")

    items = [
        ("RCC", "m³", 10.0, 8500.0),
        ("Reinforcement Steel", "kg", 1000.0, 75.0),
        ("PCC", "m³", 5.0, 5000.0),
        ("Excavation", "m³", 25.0, 250.0),
        ("Brickwork", "m³", 20.0, 6500.0),
        ("Plaster", "m²", 200.0, 220.0),
        ("Floor Finish", "m²", 120.0, 900.0),
        ("Waterproofing", "m²", 60.0, 500.0),
    ]

    rows = []
    for item, unit, default_qty, rate in items:
        qty = st.number_input(
            f"{item} Quantity ({unit})",
            min_value=0.0,
            value=default_qty,
            step=1.0,
        )
        rows.append(
            {
                "Item": item,
                "Unit": unit,
                "Quantity": qty,
                "Rate": rate,
                "Amount": qty * rate,
            }
        )

    df = pd.DataFrame(rows)
    subtotal = df["Amount"].sum()

    contingency = st.number_input(
        "Contingency (%)",
        min_value=0.0,
        value=3.0,
        step=0.5,
    )
    total = subtotal * (1.0 + contingency / 100.0)

    st.session_state.boq_data = {
        "items": rows,
        "subtotal": subtotal,
        "contingency_percent": contingency,
        "grand_total": total,
        "created_at": datetime.now().isoformat(),
    }

    st.dataframe(df, use_container_width=True)
    st.metric("Grand Total", f"₹ {total:,.2f}")

    st.download_button(
        "Download BOQ CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="BOQ_BUILD14.csv",
        mime="text/csv",
    )

    download_json(
        "Download BOQ JSON",
        "boq_data_BUILD14.json",
        st.session_state.boq_data,
    )

elif module == "📄 Final Structural Report":
    st.header("📄 Final Structural Report")

    report = {
        "title": "FINAL STRUCTURAL REPORT",
        "firm": "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI",
        "project": st.session_state.project,
        "design_basis": {
            "codes": code_list(),
            "workflow_status": "ENGINEER REVIEW REQUIRED",
        },
        "modules": {
            "architecture": st.session_state.architecture_plan,
            "geometry": st.session_state.architecture_geometry,
            "proposal": st.session_state.structural_proposal,
            "model": st.session_state.structural_model,
            "analysis": st.session_state.analysis_results,
            "beam": st.session_state.beam_design,
            "slab": st.session_state.slab_design,
            "column": st.session_state.column_design,
            "foundation": st.session_state.foundation_design,
            "safety_qc": st.session_state.safety_qc,
            "bbs": st.session_state.bbs_data,
            "boq": st.session_state.boq_data,
        },
        "limitations": [
            "This software is an engineering assistance and preliminary design platform.",
            "AI/proposal functions do not replace engineering judgment.",
            "Construction issue drawings require final verification and approval "
            "by a competent structural engineer.",
        ],
        "generated_at": datetime.now().isoformat(),
    }

    download_json(
        "Download Complete Report Data",
        "final_structural_report.json",
        report,
    )

    st.success("Report data package is ready.")
    st.warning(
        "PDF/report outputs must be independently verified before construction."
    )

elif module == "🗂️ BUILD 16 — Auto DXF":
    st.header("🗂️ BUILD 16 — Auto DXF")

    if not EZDXF_AVAILABLE:
        st.error("ezdxf is not installed. Add ezdxf to requirements.txt.")
    else:
        if st.button("Generate Basic DXF"):
            doc = ezdxf.new("R2018")
            msp = doc.modelspace()

            for layer in [
                "GRID",
                "COLUMN",
                "BEAM",
                "TEXT",
                "DIMENSION",
                "TITLEBLOCK",
            ]:
                if layer not in doc.layers:
                    doc.layers.add(layer)

            model = st.session_state.structural_model
            xs = model.get("x_positions", [0, 4, 8, 12])
            ys = model.get("y_positions", [0, 3, 6, 9])

            for i, x in enumerate(xs):
                msp.add_line(
                    (x, min(ys)),
                    (x, max(ys)),
                    dxfattribs={"layer": "GRID"},
                )
                msp.add_text(
                    f"X{i + 1}",
                    dxfattribs={"layer": "TEXT", "height": 0.2},
                ).set_placement((x, max(ys) + 0.3))

            for i, y in enumerate(ys):
                msp.add_line(
                    (min(xs), y),
                    (max(xs), y),
                    dxfattribs={"layer": "GRID"},
                )
                msp.add_text(
                    f"Y{i + 1}",
                    dxfattribs={"layer": "TEXT", "height": 0.2},
                ).set_placement((max(xs) + 0.3, y))

            stream = BytesIO()
            doc.write(stream)
            st.session_state.dxf_data = stream.getvalue()

        if st.session_state.dxf_data:
            st.download_button(
                "Download DXF",
                st.session_state.dxf_data,
                "structural_layout_BUILD16.dxf",
                "application/dxf",
            )

elif module == "🧲 BUILD 17 — Detailing DXF":
    st.header("🧲 BUILD 17 — Reinforcement Detailing DXF")

    if not EZDXF_AVAILABLE:
        st.error("ezdxf is not installed.")
    else:
        if st.button("Generate Detailing DXF"):
            doc = ezdxf.new("R2018")
            msp = doc.modelspace()

            for layer in [
                "REINFORCEMENT",
                "STIRRUP",
                "TEXT",
                "SECTION",
                "SCHEDULE",
            ]:
                if layer not in doc.layers:
                    doc.layers.add(layer)

            msp.add_lwpolyline(
                [
                    (0, 0),
                    (4, 0),
                    (4, 0.45),
                    (0, 0.45),
                    (0, 0),
                ],
                dxfattribs={"layer": "SECTION"},
            )

            msp.add_line(
                (0.2, 0.1),
                (3.8, 0.1),
                dxfattribs={"layer": "REINFORCEMENT"},
            )
            msp.add_line(
                (0.2, 0.35),
                (3.8, 0.35),
                dxfattribs={"layer": "REINFORCEMENT"},
            )

            msp.add_text(
                "BEAM REINFORCEMENT — PRELIMINARY",
                dxfattribs={"layer": "TEXT", "height": 0.18},
            ).set_placement((0, 0.8))

            stream = BytesIO()
            doc.write(stream)
            st.session_state.dxf_data = stream.getvalue()

        if st.session_state.dxf_data:
            st.download_button(
                "Download Detailing DXF",
                st.session_state.dxf_data,
                "detailing_BUILD17.dxf",
                "application/dxf",
            )

elif module == "📑 BUILD 18 — Drawing Sheets":
    st.header("📑 BUILD 18 — Professional Drawing Sheets")

    sheet_types = [
        "S-01 General Notes",
        "S-02 Grid & Column Layout",
        "S-03 Beam Layout",
        "S-04 Slab Layout",
        "S-05 Foundation Layout",
        "S-06 Sections",
        "S-07 Schedules",
    ]

    st.session_state.drawing_sheets = [
        {
            "Sheet": s.split(" ", 1)[0],
            "Title": s.split(" ", 1)[1],
            "Paper": "A1",
            "Scale": "1:100",
            "Revision": "R0",
        }
        for s in sheet_types
    ]

    st.dataframe(
        pd.DataFrame(st.session_state.drawing_sheets),
        use_container_width=True,
    )

    download_json(
        "Download Sheet Index",
        "drawing_sheets_BUILD18.json",
        st.session_state.drawing_sheets,
    )

elif module == "🖥️ BUILD 19 — Model Drawing":
    st.header("🖥️ BUILD 19 — Model Drawing")

    model = st.session_state.structural_model
    if not model:
        st.warning("Create a structural model first.")
    else:
        nodes = pd.DataFrame(model.get("nodes", []))
        st.subheader("Node / Grid Model")
        st.dataframe(nodes, use_container_width=True)
        st.caption(
            "This view is a model-data preview; it is not a construction drawing approval."
        )

elif module == "🎨 BUILD 20 — Graphical Drawing":
    st.header("🎨 BUILD 20 — Graphical Structural Drawing")

    model = st.session_state.structural_model
    if not model:
        st.warning("Structural model not available.")
    else:
        xs = model.get("x_positions", [])
        ys = model.get("y_positions", [])

        if xs and ys:
            chart_df = pd.DataFrame(
                [(x, y) for x in xs for y in ys],
                columns=["X", "Y"],
            )
            st.scatter_chart(
                chart_df,
                x="X",
                y="Y",
                use_container_width=True,
            )

        st.caption(
            "Graphical preview is for engineering coordination, not final construction issue."
        )

elif module == "📐 BUILD 21 — CAD Drawing":
    st.header("📐 BUILD 21 — CAD Drawing")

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
        "STAIR",
        "WALL",
        "OPENING",
        "CENTERLINE",
        "STRUCTURAL-NOTES",
        "BBS",
        "SCHEDULE",
        "TITLEBLOCK",
    ]

    st.dataframe(
        pd.DataFrame(
            {
                "Layer": layers,
                "Status": "ACTIVE",
            }
        ),
        use_container_width=True,
    )

    download_json(
        "Download CAD Metadata",
        "cad_drawing_BUILD21.json",
        {
            "layers": layers,
            "title_block": title_block(),
        },
    )

elif module == "📦 BUILD 22 — Drawing Package":
    st.header("📦 BUILD 22 — Drawing Package")

    package = {
        "project": project_name(),
        "firm": "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI",
        "sheets": st.session_state.drawing_sheets,
        "title_block": title_block(),
        "revision": "R0",
        "status": "ENGINEER REVIEW / APPROVAL REQUIRED",
        "generated_at": datetime.now().isoformat(),
    }

    st.session_state.drawing_package = package

    if st.session_state.drawing_sheets:
        st.dataframe(
            pd.DataFrame(st.session_state.drawing_sheets),
            use_container_width=True,
        )
    else:
        st.info("No sheets yet.")

    download_json(
        "Download Drawing Package",
        "drawing_package_BUILD22.json",
        package,
    )

st.sidebar.markdown("---")
st.sidebar.caption("RAZA STRUCTURAL AUTOMATION")
st.sidebar.caption("AI proposes • Engineering engine calculates • Engineer approves")
