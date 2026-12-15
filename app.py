import streamlit as st
import pandas as pd
import numpy as np
import json
import math
import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# ============================================================
# APP CONFIG
# ============================================================

st.set_page_config(
    page_title="RAZA Structural Automation",
    page_icon="🏗️",
    layout="wide"
)


# ============================================================
# SESSION STATE
# ============================================================

def init_state():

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
        "bbs_data": [],
        "boq_data": {},
        "report_data": {}
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


init_state()


# ============================================================
# GENERAL HELPERS
# ============================================================

def save_json(data, filename):

    return st.download_button(
        "⬇️ Download JSON",
        json.dumps(data, indent=2, default=str),
        file_name=filename,
        mime="application/json"
    )


def bar_area(d):

    return math.pi * d * d / 4.0


def select_bars(
    ast_required,
    diameters=(8, 10, 12, 16, 20, 25, 28, 32)
):

    for n in range(2, 41):

        for d in diameters:

            provided = n * bar_area(d)

            if provided >= ast_required:

                return n, d, provided

    return 40, 32, 40 * bar_area(32)


def make_pdf_table(data):

    table = Table(
        data,
        repeatRows=1
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#1f4e78")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.grey
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#eef3f7")
                    ]
                )
            ]
        )
    )

    return table


# ============================================================
# PDF REPORT ENGINE
# IMPORTANT: Defined BEFORE main if/elif chain
# ============================================================

def build_report_pdf(report):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=28,
        leftMargin=28,
        topMargin=32,
        bottomMargin=32
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=16,
        leading=20
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        fontSize=11,
        spaceBefore=8,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=9
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=8,
        leading=10
    )

    story = []

    story.append(
        Paragraph(
            "RAZA CONSULTANCY ASSOCIATES",
            title_style
        )
    )

    story.append(
        Paragraph(
            "SHIVPUR VARANASI",
            subtitle_style
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "FINAL STRUCTURAL DESIGN REPORT",
            heading_style
        )
    )

    story.append(
        Paragraph(
            "PRELIMINARY AUTOMATION / ENGINEER REVIEW",
            subtitle_style
        )
    )

    story.append(Spacer(1, 10))

    for section, content in report.items():

        story.append(
            Paragraph(
                str(section),
                heading_style
            )
        )

        if isinstance(content, dict):

            rows = [
                ["Parameter", "Value"]
            ]

            for key, value in content.items():

                rows.append(
                    [
                        str(key),
                        str(value)
                    ]
                )

        elif isinstance(content, list):

            if content and isinstance(content[0], dict):

                keys = list(content[0].keys())

                rows = [keys]

                for item in content:

                    rows.append(
                        [
                            str(item.get(key, ""))
                            for key in keys
                        ]
                    )

            else:

                rows = [
                    ["Item", "Value"],
                    ["Information", str(content)]
                ]

        else:

            rows = [
                ["Item", "Value"],
                ["Information", str(content)]
            ]

        story.append(
            make_pdf_table(rows)
        )

        story.append(
            Spacer(1, 6)
        )

    story.append(
        Paragraph(
            "DISCLAIMER: This is an automated preliminary "
            "engineering report. Final structural design, "
            "code verification, detailing, geotechnical "
            "verification and construction issue shall be "
            "approved by the responsible qualified structural engineer.",
            normal_style
        )
    )

    document.build(story)

    return buffer.getvalue()


# ============================================================
# MAIN TITLE
# ============================================================

st.title("🏗️ RAZA STRUCTURAL AUTOMATION")

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)


# ============================================================
# SIDEBAR MODULES
# ============================================================

modules = [

    "🏠 Project",

    "🧱 Material Database",

    "⚖️ Load Engine",

    "🧩 Structural Model",

    "📐 Analysis Engine",

    "🟩 RCC Beam Design",

    "🟦 RCC Slab Design",

    "🟥 RCC Column Design",

    "⬛ Foundation Design",

    "🛡️ Safety & QC",

    "📏 Structural Drawings",

    "🧲 BBS & Reinforcement",

    "📦 BOQ & Quantity",

    "📑 Final Structural Report"

]


module = st.sidebar.radio(
    "Module",
    modules
)


# ============================================================
# BUILD 02
# PROJECT
# ============================================================

if module == "🏠 Project":

    st.header("🏠 Project Input & Summary")

    project = st.session_state.project

    col1, col2 = st.columns(2)

    with col1:

        project_name = st.text_input(
            "Project Name",
            project.get("Project Name", "")
        )

        client = st.text_input(
            "Client",
            project.get("Client", "")
        )

        location = st.text_input(
            "Location",
            project.get("Location", "Varanasi")
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Institutional",
                "Industrial",
                "Other"
            ],
            index=[
                "Residential",
                "Commercial",
                "Institutional",
                "Industrial",
                "Other"
            ].index(
                project.get(
                    "Building Use",
                    "Residential"
                )
            )
        )

        storeys = st.number_input(
            "Number of Storeys",
            1,
            100,
            int(
                project.get(
                    "Number of Storeys",
                    2
                )
            )
        )

        floor_height = st.number_input(
            "Typical Floor Height (m)",
            2.0,
            10.0,
            float(
                project.get(
                    "Typical Floor Height",
                    3.0
                )
            ),
            0.1
        )

    with col2:

        building_height = st.number_input(
            "Approx. Building Height (m)",
            1.0,
            500.0,
            float(
                project.get(
                    "Approx. Building Height",
                    storeys * floor_height
                )
            ),
            0.1
        )

        concrete = st.selectbox(
            "Concrete Grade",
            [
                "M20",
                "M25",
                "M30",
                "M35",
                "M40",
                "M45",
                "M50"
            ],
            index=[
                "M20",
                "M25",
                "M30",
                "M35",
                "M40",
                "M45",
                "M50"
            ].index(
                project.get(
                    "Concrete Grade",
                    "M25"
                )
            )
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
            ],
            index=[
                "Fe415",
                "Fe415D",
                "Fe500",
                "Fe500D",
                "Fe550",
                "Fe550D",
                "Fe600"
            ].index(
                project.get(
                    "Reinforcement Grade",
                    "Fe500"
                )
            )
        )

        exposure = st.selectbox(
            "Exposure Condition",
            [
                "Mild",
                "Moderate",
                "Severe",
                "Very Severe",
                "Extreme"
            ],
            index=[
                "Mild",
                "Moderate",
                "Severe",
                "Very Severe",
                "Extreme"
            ].index(
                project.get(
                    "Exposure Condition",
                    "Moderate"
                )
            )
        )

        soil = st.selectbox(
            "Soil Type",
            [
                "Sand",
                "Clay",
                "Gravel",
                "Rock",
                "Mixed"
            ],
            index=[
                "Sand",
                "Clay",
                "Gravel",
                "Rock",
                "Mixed"
            ].index(
                project.get(
                    "Soil Type",
                    "Sand"
                )
            )
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            25.0,
            2000.0,
            float(
                project.get(
                    "Assumed SBC",
                    150.0
                )
            )
        )

        water_table = st.number_input(
            "Water Table Depth (m)",
            0.0,
            100.0,
            float(
                project.get(
                    "Water Table Depth",
                    5.0
                )
            ),
            0.1
        )

        foundation = st.selectbox(
            "Foundation Type",
            [
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile"
            ],
            index=[
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile"
            ].index(
                project.get(
                    "Foundation Type",
                    "Isolated Footing"
                )
            )
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            [
                "II",
                "III",
                "IV",
                "V"
            ],
            index=[
                "II",
                "III",
                "IV",
                "V"
            ].index(
                project.get(
                    "Seismic Zone",
                    "III"
                )
            )
        )

        structural_system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Shear Wall + Frame",
                "Load Bearing",
                "Steel Frame",
                "Other"
            ],
            index=[
                "RCC Moment Resisting Frame",
                "RCC Shear Wall + Frame",
                "Load Bearing",
                "Steel Frame",
                "Other"
            ].index(
                project.get(
                    "Structural System",
                    "RCC Moment Resisting Frame"
                )
            )
        )

    if st.button("💾 Save Project"):

        st.session_state.project = {

            "Project Name": project_name,

            "Client": client,

            "Location": location,

            "Building Use": building_use,

            "Number of Storeys": storeys,

            "Typical Floor Height": floor_height,

            "Approx. Building Height": building_height,

            "Concrete Grade": concrete,

            "Reinforcement Grade": steel,

            "Exposure Condition": exposure,

            "Soil Type": soil,

            "Assumed SBC": sbc,

            "Water Table Depth": water_table,

            "Foundation Type": foundation,

            "Seismic Zone": seismic_zone,

            "Structural System": structural_system

        }

        st.success(
            "Project saved successfully."
        )

    if st.session_state.project:

        st.subheader(
            "Project Summary"
        )

        summary_df = pd.DataFrame(
            list(
                st.session_state.project.items()
            ),
            columns=[
                "Parameter",
                "Value"
            ]
        )

        st.dataframe(
            summary_df,
            use_container_width=True
        )

        save_json(
            st.session_state.project,
            "project_BUILD02.json"
        )


# ============================================================
# BUILD 03
# MATERIAL DATABASE
# ============================================================

elif module == "🧱 Material Database":

    st.header(
        "🧱 Material Database"
    )

    concrete_df = pd.DataFrame(
        {
            "Grade": [
                "M20",
                "M25",
                "M30",
                "M35",
                "M40",
                "M45",
                "M50"
            ],
            "fck (MPa)": [
                20,
                25,
                30,
                35,
                40,
                45,
                50
            ]
        }
    )

    steel_df = pd.DataFrame(
        {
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
        }
    )

    st.subheader(
        "Concrete"
    )

    st.dataframe(
        concrete_df,
        use_container_width=True
    )

    st.subheader(
        "Reinforcement Steel"
    )

    st.dataframe(
        steel_df,
        use_container_width=True
    )

    diameter = st.number_input(
        "Bar Diameter (mm)",
        6,
        50,
        16
    )

    st.metric(
        "Bar Area",
        f"{bar_area(diameter):.2f} mm²"
    )

    st.info(
        "References: IS 456 and IS 1786. "
        "Applicable edition/amendments must be verified before final issue."
    )


# ============================================================
# BUILD 04
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.header(
        "⚖️ Load Engine"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        slab_t = st.number_input(
            "Slab Thickness (mm)",
            75,
            500,
            125
        )

        finish = st.number_input(
            "Floor Finish (kN/m²)",
            0.0,
            5.0,
            1.0
        )

        ceiling = st.number_input(
            "Ceiling / Plaster (kN/m²)",
            0.0,
            3.0,
            0.5
        )

    with col2:

        live = st.number_input(
            "Live Load (kN/m²)",
            0.5,
            20.0,
            2.0
        )

        wall_t = st.number_input(
            "Wall Thickness (m)",
            0.05,
            0.5,
            0.23
        )

        wall_h = st.number_input(
            "Wall Height (m)",
            1.0,
            10.0,
            3.0
        )

    with col3:

        wall_gamma = st.number_input(
            "Wall Unit Weight (kN/m³)",
            8.0,
            25.0,
            20.0
        )

        beam_b = st.number_input(
            "Beam Width (m)",
            0.1,
            1.0,
            0.23
        )

        beam_D = st.number_input(
            "Beam Depth (m)",
            0.15,
            1.5,
            0.45
        )

    slab_self_weight = (
        25.0 * slab_t / 1000.0
    )

    wall_load = (
        wall_gamma *
        wall_t *
        wall_h
    )

    beam_self_weight = (
        25.0 *
        beam_b *
        beam_D
    )

    total_gravity = (
        slab_self_weight +
        finish +
        ceiling +
        live
    )

    loads = {

        "Slab self-weight":
            slab_self_weight,

        "Floor finish":
            finish,

        "Ceiling/plaster":
            ceiling,

        "Wall load per m":
            wall_load,

        "Beam self-weight per m":
            beam_self_weight,

        "Live load":
            live,

        "DL + LL":
            total_gravity
    }

    st.dataframe(
        pd.DataFrame(
            loads.items(),
            columns=[
                "Load",
                "Value"
            ]
        ),
        use_container_width=True
    )

    combinations = {

        "1.5(DL+LL)":
            1.5 * total_gravity,

        "1.2(DL+LL)":
            1.2 * total_gravity,

        "1.5DL":
            1.5 *
            (total_gravity - live),

        "0.9DL":
            0.9 *
            (total_gravity - live)

    }

    st.subheader(
        "Basic Load Combinations"
    )

    st.dataframe(
        pd.DataFrame(
            combinations.items(),
            columns=[
                "Combination",
                "Factored Load"
            ]
        ),
        use_container_width=True
    )

    st.info(
        "References: IS 875 Part 1 and Part 2. "
        "Wind and seismic loads require project-specific analysis."
    )

    st.session_state.load_data = {

        "loads": loads,

        "combinations": combinations

    }

    save_json(
        st.session_state.load_data,
        "load_data_BUILD04.json"
    )


# ============================================================
# BUILD 05
# STRUCTURAL MODEL
# ============================================================

elif module == "🧩 Structural Model":

    st.header(
        "🧩 Structural Model Engine"
    )

    col1, col2 = st.columns(2)

    with col1:

        nx = st.number_input(
            "X Grid Count",
            2,
            30,
            4
        )

        sx = st.number_input(
            "X Grid Spacing (m)",
            2.0,
            20.0,
            4.0
        )

        ny = st.number_input(
            "Y Grid Count",
            2,
            30,
            4
        )

        sy = st.number_input(
            "Y Grid Spacing (m)",
            2.0,
            20.0,
            4.0
        )

    with col2:

        ns = st.number_input(
            "Storeys",
            1,
            50,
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
            8.0,
            float(
                st.session_state.project.get(
                    "Typical Floor Height",
                    3.0
                )
            )
        )

        column_b = st.number_input(
            "Column b (mm)",
            150,
            1000,
            300
        )

        column_D = st.number_input(
            "Column D (mm)",
            150,
            1000,
            450
        )

        beam_b = st.number_input(
            "Beam b (mm)",
            150,
            800,
            230
        )

        beam_D = st.number_input(
            "Beam D (mm)",
            200,
            1200,
            450
        )

    nodes = []

    node_id = 1

    for level in range(ns + 1):

        z = level * floor_h

        for j in range(ny):

            for i in range(nx):

                nodes.append(
                    {
                        "id": node_id,
                        "x": i * sx,
                        "y": j * sy,
                        "z": z,
                        "level": level
                    }
                )

                node_id += 1

    nodes_per_level = nx * ny

    columns = []

    beams = []

    slabs = []

    element_id = 1

    for level in range(ns):

        for j in range(ny):

            for i in range(nx):

                n1 = (
                    level *
                    nodes_per_level +
                    j * nx +
                    i +
                    1
                )

                n2 = (
                    (level + 1) *
                    nodes_per_level +
                    j * nx +
                    i +
                    1
                )

                columns.append(
                    {
                        "id": element_id,
                        "i": n1,
                        "j": n2,
                        "type": "Column"
                    }
                )

                element_id += 1

    for level in range(1, ns + 1):

        offset = level * nodes_per_level

        for j in range(ny):

            for i in range(nx - 1):

                beams.append(
                    {
                        "id": element_id,
                        "i": offset +
                        j * nx +
                        i +
                        1,

                        "j": offset +
                        j * nx +
                        i +
                        2,

                        "type": "Beam-X"
                    }
                )

                element_id += 1

        for j in range(ny - 1):

            for i in range(nx):

                beams.append(
                    {
                        "id": element_id,
                        "i": offset +
                        j * nx +
                        i +
                        1,

                        "j": offset +
                        (j + 1) * nx +
                        i +
                        1,

                        "type": "Beam-Y"
                    }
                )

                element_id += 1

        for j in range(ny - 1):

            for i in range(nx - 1):

                slabs.append(
                    {
                        "id": len(slabs) + 1,
                        "level": level,
                        "x1": i * sx,
                        "x2": (i + 1) * sx,
                        "y1": j * sy,
                        "y2": (j + 1) * sy
                    }
                )

    st.session_state.structural_model = {

        "nodes": nodes,

        "columns": columns,

        "beams": beams,

        "slabs": slabs,

        "sizes": {

            "column": (
                column_b,
                column_D
            ),

            "beam": (
                beam_b,
                beam_D
            )
        }
    }

    st.write(
        f"Nodes: {len(nodes)} | "
        f"Columns: {len(columns)} | "
        f"Beams: {len(beams)} | "
        f"Slabs: {len(slabs)}"
    )

    st.dataframe(
        pd.DataFrame(nodes).head(20),
        use_container_width=True
    )

    save_json(
        st.session_state.structural_model,
        "structural_model_BUILD05.json"
    )


# ============================================================
# BUILD 06
# ANALYSIS ENGINE
# ============================================================

elif module == "📐 Analysis Engine":

    st.header(
        "📐 Structural Analysis Engine"
    )

    model = st.session_state.structural_model

    loads = st.session_state.load_data

    if not model:

        st.warning(
            "Please create Structural Model first."
        )

    else:

        gravity = float(
            loads
            .get(
                "loads",
                {}
            )
            .get(
                "DL + LL",
                3.0
            )
        )

        spans = []

        for beam in model["beams"]:

            ni = model["nodes"][
                beam["i"] - 1
            ]

            nj = model["nodes"][
                beam["j"] - 1
            ]

            span = math.dist(
                (
                    ni["x"],
                    ni["y"]
                ),
                (
                    nj["x"],
                    nj["y"]
                )
            )

            spans.append(span)

        max_span = max(
            spans
        ) if spans else 4.0

        line_load = (
            gravity *
            max_span
        )

        Mmax = (
            line_load *
            max_span ** 2 /
            8.0
        )

        Vmax = (
            line_load *
            max_span /
            2.0
        )

        sbc = float(
            st.session_state.project.get(
                "Assumed SBC",
                150.0
            )
        )

        total_slab_area = sum(
            (
                slab["x2"] -
                slab["x1"]
            ) *
            (
                slab["y2"] -
                slab["y1"]
            )
            for slab in model["slabs"]
        )

        column_count = max(
            1,
            len(model["columns"])
        )

        Pu_service = (
            gravity *
            total_slab_area /
            column_count
        )

        footing_area = (
            Pu_service / sbc
            if sbc > 0
            else 0
        )

        results = {

            "beam": {

                "span": max_span,

                "line_load":
                    line_load,

                "Mmax":
                    Mmax,

                "Vmax":
                    Vmax
            },

            "column": {

                "Pu_service":
                    Pu_service
            },

            "foundation": {

                "required_area":
                    footing_area
            },

            "storeys":
                st.session_state.project.get(
                    "Number of Storeys",
                    1
                ),

            "note":
                "Preliminary gravity framework. "
                "Not a full FEM/modal/seismic/P-Delta solver."
        }

        st.session_state.analysis_results = results

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Governing Beam Moment",
                f"{Mmax:.2f} kN-m"
            )

        with col2:

            st.metric(
                "Governing Beam Shear",
                f"{Vmax:.2f} kN"
            )

        analysis_df = pd.DataFrame(
            [
                [
                    "Beam Moment",
                    Mmax
                ],
                [
                    "Beam Shear",
                    Vmax
                ],
                [
                    "Column Pu",
                    Pu_service
                ],
                [
                    "Required Footing Area",
                    footing_area
                ]
            ],
            columns=[
                "Result",
                "Value"
            ]
        )

        st.dataframe(
            analysis_df,
            use_container_width=True
        )

        save_json(
            results,
            "analysis_results_BUILD06.json"
        )


# ============================================================
# BUILD 07
# RCC BEAM
# ============================================================

elif module == "🟩 RCC Beam Design":

    st.header(
        "🟩 RCC Beam Design"
    )

    analysis_beam = (
        st.session_state.analysis_results
        .get(
            "beam",
            {}
        )
    )

    b = st.number_input(
        "Beam b (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Beam D (mm)",
        200,
        1500,
        450
    )

    cover = st.number_input(
        "Clear Cover (mm)",
        20,
        75,
        30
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

    Mu = st.number_input(
        "Mu (kN-m)",
        0.0,
        5000.0,
        float(
            analysis_beam.get(
                "Mmax",
                100.0
            )
        )
    )

    Vu = st.number_input(
        "Vu (kN)",
        0.0,
        2000.0,
        float(
            analysis_beam.get(
                "Vmax",
                50.0
            )
        )
    )

    d = (
        D -
        cover -
        8 -
        8
    )

    if d > 0:

        Ast_flexure = (
            Mu * 1e6 /
            (
                0.87 *
                fy *
                0.9 *
                d
            )
        )

    else:

        Ast_flexure = 0

    Ast_min = (
        0.85 *
        b *
        d /
        fy
        if fy > 0
        else 0
    )

    Ast_required = max(
        Ast_flexure,
        Ast_min
    )

    n, dia, Ast_provided = select_bars(
        Ast_required
    )

    tau_v = (
        Vu * 1000 /
        (b * d)
        if b * d > 0
        else 0
    )

    stirrup_spacing = min(
        300,
        0.75 * d
    )

    result = {

        "b": b,

        "D": D,

        "effective_depth": d,

        "Mu": Mu,

        "Vu": Vu,

        "Ast_flexure":
            Ast_flexure,

        "Ast_min":
            Ast_min,

        "Ast_required":
            Ast_required,

        "Ast_provided":
            Ast_provided,

        "Main reinforcement":
            f"{n}-{dia} mm",

        "tau_v":
            tau_v,

        "Preliminary stirrup spacing":
            stirrup_spacing,

        "Status":
            "PASS / REVIEW"
    }

    st.session_state.beam_design = result

    st.dataframe(
        pd.DataFrame(
            result.items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )

    st.warning(
        "Beam design is a preliminary automation framework. "
        "Final IS 456 shear, torsion, anchorage and detailing "
        "verification is required."
    )

    save_json(
        result,
        "RCC_beam_design_BUILD07.json"
    )


# ============================================================
# BUILD 08
# RCC SLAB
# ============================================================

elif module == "🟦 RCC Slab Design":

    st.header(
        "🟦 RCC Slab Design"
    )

    Lx = st.number_input(
        "Short Span Lx (m)",
        1.0,
        15.0,
        4.0
    )

    Ly = st.number_input(
        "Long Span Ly (m)",
        1.0,
        20.0,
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
        50,
        20
    )

    fck = st.number_input(
        "Concrete fck",
        15.0,
        80.0,
        25.0
    )

    fy = st.number_input(
        "Steel fy",
        250.0,
        700.0,
        500.0
    )

    live = st.number_input(
        "Live Load (kN/m²)",
        0.5,
        20.0,
        2.0
    )

    finish = st.number_input(
        "Floor Finish (kN/m²)",
        0.0,
        5.0,
        1.0
    )

    slab_self_weight = (
        25 *
        thickness /
        1000
    )

    wu = 1.5 * (
        slab_self_weight +
        finish +
        live
    )

    Mu = (
        wu *
        Lx ** 2 /
        8
    )

    d = (
        thickness -
        cover -
        5
    )

    Ast_flexure = (
        Mu * 1e6 /
        (
            0.87 *
            fy *
            0.9 *
            d
        )
        if d > 0
        else 0
    )

    Ast_min = (
        0.0012 *
        1000 *
        thickness
    )

    Ast_required = max(
        Ast_flexure,
        Ast_min
    )

    n, dia, Ast_provided = select_bars(
        Ast_required,
        (8, 10, 12, 16, 20)
    )

    slab_type = (
        "One-way"
        if Ly / Lx >= 2
        else "Two-way"
    )

    result = {

        "Lx": Lx,

        "Ly": Ly,

        "Slab Type":
            slab_type,

        "Thickness":
            thickness,

        "Factored Load":
            wu,

        "Mu_x":
            Mu,

        "Ast_required":
            Ast_required,

        "Ast_provided":
            Ast_provided,

        "Main Bar":
            f"{n}-{dia} mm",

        "Status":
            "PASS / REVIEW",

        "Note":
            "Two-way coefficients require validated "
            "IS 456 table implementation."
    }

    st.session_state.slab_design = result

    st.dataframe(
        pd.DataFrame(
            result.items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )

    save_json(
        result,
        "RCC_slab_design_BUILD08.json"
    )


# ============================================================
# BUILD 09
# RCC COLUMN
# ============================================================

elif module == "🟥 RCC Column Design":

    st.header(
        "🟥 RCC Column Design"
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
        450
    )

    cover = st.number_input(
        "Clear Cover (mm)",
        25,
        100,
        40
    )

    tie_dia = st.number_input(
        "Tie Diameter (mm)",
        6,
        16,
        8
    )

    fck = st.number_input(
        "Concrete fck",
        15.0,
        80.0,
        25.0
    )

    fy = st.number_input(
        "Steel fy",
        250.0,
        700.0,
        500.0
    )

    Pu = st.number_input(
        "Pu (kN)",
        0.0,
        20000.0,
        float(
            st.session_state.analysis_results
            .get(
                "column",
                {}
            )
            .get(
                "Pu_service",
                500
            ) * 1.5
        )
    )

    Mx = st.number_input(
        "Mux (kN-m)",
        0.0,
        5000.0,
        50.0
    )

    My = st.number_input(
        "Muy (kN-m)",
        0.0,
        5000.0,
        50.0
    )

    effective_length = st.number_input(
        "Effective Length (m)",
        1.0,
        20.0,
        3.0
    )

    Ag = b * D

    concrete_area = (
        0.8 *
        Ag
    )

    Asc_required = (

        Pu * 1000 -
        0.4 * fck *
        concrete_area

    ) / (
        0.67 * fy
    )

    Asc_required = max(
        0.008 * Ag,
        Asc_required,
        0
    )

    n, dia, Asc_provided = select_bars(
        Asc_required,
        (
            12,
            16,
            20,
            25,
            28,
            32
        )
    )

    steel_percent = (
        100 *
        Asc_provided /
        Ag
        if Ag > 0
        else 0
    )

    slenderness = (
        effective_length * 1000 /
        min(b, D)
    )

    Mux_capacity = (
        0.87 *
        fy *
        Asc_provided *
        (D - cover) /
        1e6
    )

    Muy_capacity = (
        0.87 *
        fy *
        Asc_provided *
        (b - cover) /
        1e6
    )

    interaction = (

        (
            Mx /
            max(
                Mux_capacity,
                1e-9
            )
        ) ** 1.5

        +

        (
            My /
            max(
                Muy_capacity,
                1e-9
            )
        ) ** 1.5
    )

    tie_spacing = min(
        16 * dia,
        300,
        min(b, D)
    )

    result = {

        "Ag":
            Ag,

        "Asc_required":
            Asc_required,

        "Asc_provided":
            Asc_provided,

        "Longitudinal Bars":
            f"{n}-{dia} mm",

        "Steel Percentage":
            steel_percent,

        "Tie Diameter":
            tie_dia,

        "Tie Spacing":
            tie_spacing,

        "Slenderness":
            slenderness,

        "Biaxial Interaction Screen":
            interaction,

        "Status":
            "PASS / REVIEW",

        "Note":
            "Biaxial interaction is preliminary screening only."
    }

    st.session_state.column_design = result

    st.dataframe(
        pd.DataFrame(
            result.items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )

    save_json(
        result,
        "RCC_column_design_BUILD09.json"
    )


# ============================================================
# BUILD 10
# FOUNDATION
# ============================================================

elif module == "⬛ Foundation Design":

    st.header(
        "⬛ Foundation Design"
    )

    service_Pu = st.number_input(
        "Service Pu (kN)",
        10.0,
        50000.0,
        float(
            st.session_state.analysis_results
            .get(
                "column",
                {}
            )
            .get(
                "Pu_service",
                500
            )
        )
    )

    factored_Pu = st.number_input(
        "Factored Pu (kN)",
        10.0,
        80000.0,
        float(
            service_Pu * 1.5
        )
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        2000.0,
        float(
            st.session_state.project.get(
                "Assumed SBC",
                150
            )
        )
    )

    L = st.number_input(
        "Footing Length L (m)",
        0.5,
        10.0,
        2.0
    )

    B = st.number_input(
        "Footing Width B (m)",
        0.5,
        10.0,
        2.0
    )

    depth = st.number_input(
        "Footing Depth (m)",
        0.15,
        2.0,
        0.45
    )

    column_size = st.number_input(
        "Column Size (mm)",
        150,
        1500,
        300
    )

    Mx = st.number_input(
        "Mx (kN-m)",
        0.0,
        5000.0,
        0.0
    )

    My = st.number_input(
        "My (kN-m)",
        0.0,
        5000.0,
        0.0
    )

    area = L * B

    q_service = (
        service_Pu /
        area
    )

    ex = (
        My /
        service_Pu
        if service_Pu
        else 0
    )

    ey = (
        Mx /
        service_Pu
        if service_Pu
        else 0
    )

    qmax = q_service * (
        1 +
        6 * ex / L +
        6 * ey / B
    )

    qmin = q_service * (
        1 -
        6 * ex / L -
        6 * ey / B
    )

    projection = (
        L -
        column_size / 1000
    ) / 2

    effective_depth = (
        depth * 1000 -
        50 -
        8
    )

    Mu_x = (
        factored_Pu *
        projection ** 2 /
        (2 * B)
    )

    Mu_y = (
        factored_Pu *
        projection ** 2 /
        (2 * L)
    )

    Ast_x = (
        Mu_x * 1e6 /
        (
            0.87 *
            500 *
            0.9 *
            effective_depth
        )
    )

    Ast_y = (
        Mu_y * 1e6 /
        (
            0.87 *
            500 *
            0.9 *
            effective_depth
        )
    )

    result = {

        "Required Area":
            service_Pu / sbc,

        "Provided Area":
            area,

        "Service Soil Pressure":
            q_service,

        "qmax":
            qmax,

        "qmin":
            qmin,

        "Eccentricity ex":
            ex,

        "Eccentricity ey":
            ey,

        "Ast X":
            Ast_x,

        "Ast Y":
            Ast_y,

        "Status":
            "PASS / REVIEW",

        "Note":
            "Preliminary bearing/shear/punching framework. "
            "Final geotechnical verification required."
    }

    st.session_state.foundation_design = result

    st.dataframe(
        pd.DataFrame(
            result.items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )

    save_json(
        result,
        "foundation_design_BUILD10.json"
    )


# ============================================================
# BUILD 11
# SAFETY & QC
# ============================================================

elif module == "🛡️ Safety & QC":

    st.header(
        "🛡️ Structural Safety & QC Engine"
    )

    project = st.session_state.project

    model = st.session_state.structural_model

    analysis = st.session_state.analysis_results

    checks = []

    checks.append(
        (
            "Project Data",
            "PASS"
            if project
            else "MISSING"
        )
    )

    checks.append(
        (
            "Concrete / Steel",
            "PASS"
            if (
                project.get(
                    "Concrete Grade"
                )
                and
                project.get(
                    "Reinforcement Grade"
                )
            )
            else "MISSING"
        )
    )

    checks.append(
        (
            "Load Engine",
            "PASS"
            if st.session_state.load_data
            else "MISSING"
        )
    )

    checks.append(
        (
            "Structural Model",
            "PASS"
            if (
                model
                and
                model.get("nodes")
            )
            else "MISSING"
        )
    )

    checks.append(
        (
            "Gravity Analysis",
            "PASS"
            if analysis
            else "MISSING"
        )
    )

    checks.append(
        (
            "Beam Design",
            "REVIEW"
            if st.session_state.beam_design
            else "MISSING"
        )
    )

    checks.append(
        (
            "Slab Design",
            "REVIEW"
            if st.session_state.slab_design
            else "MISSING"
        )
    )

    checks.append(
        (
            "Column Design",
            "REVIEW"
            if st.session_state.column_design
            else "MISSING"
        )
    )

    checks.append(
        (
            "Foundation Design",
            "REVIEW"
            if st.session_state.foundation_design
            else "MISSING"
        )
    )

    checks.append(
        (
            "Seismic Analysis",
            "REVIEW"
        )
    )

    checks.append(
        (
            "Wind Analysis",
            "REVIEW"
        )
    )

    checks.append(
        (
            "P-Delta / Modal FEM",
            "REVIEW"
        )
    )

    checks.append(
        (
            "Engineer Approval",
            "REQUIRED"
        )
    )

    qc_df = pd.DataFrame(
        checks,
        columns=[
            "Check",
            "Status"
        ]
    )

    if (
        qc_df["Status"]
        .isin(
            [
                "FAIL",
                "MISSING"
            ]
        )
        .any()
    ):

        overall = "RED"

    elif (
        qc_df["Status"] != "PASS"
    ).any():

        overall = "AMBER"

    else:

        overall = "GREEN"

    st.metric(
        "Overall Status",
        overall
    )

    st.dataframe(
        qc_df,
        use_container_width=True
    )

    st.warning(
        "Automated preliminary QC only. "
        "This is NOT a structural safety certificate."
    )

    st.session_state.safety_qc = {

        "Overall Status":
            overall,

        "Checks":
            checks,

        "Applicable Codes": [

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

    save_json(
        st.session_state.safety_qc,
        "safety_qc_BUILD11.json"
    )


# ============================================================
# BUILD 12
# STRUCTURAL DRAWINGS
# ============================================================

elif module == "📏 Structural Drawings":

    st.header(
        "📏 Structural Drawing & Auto-Drawing Engine"
    )

    st.success(
        "Build 12 Drawing Framework"
    )

    drawing_items = [

        "Grid & Setting Out",

        "Column Layout",

        "Beam Layout",

        "Foundation Layout",

        "Column Schedule",

        "Beam Schedule",

        "Footing Schedule",

        "Slab Reinforcement Layout",

        "Structural Sections",

        "Staircase Reinforcement",

        "Structural Notes",

        "Title Block",

        "DXF Layer Framework"
    ]

    st.dataframe(
        pd.DataFrame(
            {
                "Drawing Set":
                    drawing_items
            }
        ),
        use_container_width=True
    )

    layers = [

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

        "BBS"
    ]

    st.subheader(
        "DXF Layer Structure"
    )

    st.dataframe(
        pd.DataFrame(
            {
                "DXF Layer":
                    layers
            }
        ),
        use_container_width=True
    )

    st.text_input(
        "Drawing Title",
        "STRUCTURAL DRAWING — RAZA CONSULTANCY ASSOCIATES"
    )

    st.info(
        "Final construction drawing requires engineer approval "
        "before issue."
    )


# ============================================================
# BUILD 13
# BBS
# ============================================================

elif module == "🧲 BBS & Reinforcement":

    st.header(
        "🧲 BBS & Reinforcement"
    )

    st.info(
        "Build 13 — Bar Bending Schedule and reinforcement database."
    )

    if st.button(
        "🔄 Generate Basic BBS"
    ):

        bbs_rows = []

        design_modules = [

            (
                "Beam",
                st.session_state.beam_design
            ),

            (
                "Slab",
                st.session_state.slab_design
            ),

            (
                "Column",
                st.session_state.column_design
            ),

            (
                "Foundation",
                st.session_state.foundation_design
            )
        ]

        for element, data in design_modules:

            bars = data.get(
                "Main Bar",
                data.get(
                    "Longitudinal Bars",
                    ""
                )
            )

            if "-" in str(bars):

                try:

                    parts = (
                        str(bars)
                        .split("-")
                    )

                    quantity = int(
                        parts[0]
                    )

                    diameter = float(
                        parts[1]
                        .replace(
                            "mm",
                            ""
                        )
                        .strip()
                    )

                    cut_length = 4.0

                    total_length = (
                        quantity *
                        cut_length
                    )

                    weight = (
                        total_length *
                        bar_area(diameter) *
                        7850 /
                        1e9
                    )

                    bbs_rows.append(
                        {
                            "Bar Mark":
                                f"{element[:1]}1",

                            "Element":
                                element,

                            "Diameter (mm)":
                                diameter,

                            "Quantity":
                                quantity,

                            "Cut Length (m)":
                                cut_length,

                            "Total Length (m)":
                                total_length,

                            "Weight (kg)":
                                weight
                        }
                    )

                except Exception:

                    pass

        st.session_state.bbs_data = (
            bbs_rows
        )

    if st.session_state.bbs_data:

        bbs_df = pd.DataFrame(
            st.session_state.bbs_data
        )

        st.dataframe(
            bbs_df,
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download BBS CSV",
            bbs_df.to_csv(
                index=False
            ),
            file_name="BBS_BUILD13.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Complete Beam / Slab / Column / Foundation design "
            "and then generate BBS."
        )


# ============================================================
# BUILD 14
# BOQ
# ============================================================

elif module == "📦 BOQ & Quantity":

    st.header(
        "📦 BOQ & Quantity Estimation"
    )

    col1, col2 = st.columns(2)

    with col1:

        floors = st.number_input(
            "Floors",
            1,
            100,
            int(
                st.session_state.project.get(
                    "Number of Storeys",
                    2
                )
            )
        )

        floor_area = st.number_input(
            "Typical Floor Area (m²)",
            10.0,
            100000.0,
            100.0
        )

        rcc_rate = st.number_input(
            "RCC Rate (₹/m³)",
            1000.0,
            50000.0,
            9000.0
        )

        steel_rate = st.number_input(
            "Steel Rate (₹/kg)",
            20.0,
            300.0,
            80.0
        )

    with col2:

        excavation = st.number_input(
            "Excavation Quantity (m³)",
            0.0,
            100000.0,
            20.0
        )

        pcc = st.number_input(
            "PCC Quantity (m³)",
            0.0,
            100000.0,
            5.0
        )

        plaster = st.number_input(
            "Plaster Quantity (m²)",
            0.0,
            500000.0,
            500.0
        )

        plaster_rate = st.number_input(
            "Plaster Rate (₹/m²)",
            50.0,
            2000.0,
            180.0
        )

    rcc_quantity = st.number_input(
        "RCC Quantity (m³)",
        0.0,
        100000.0,
        20.0
    )

    steel_quantity = sum(
        row.get(
            "Weight (kg)",
            0
        )
        for row in st.session_state.bbs_data
    )

    items = [

        [
            "RCC",
            "m³",
            rcc_quantity,
            rcc_rate,
            rcc_quantity *
            rcc_rate
        ],

        [
            "Steel",
            "kg",
            steel_quantity,
            steel_rate,
            steel_quantity *
            steel_rate
        ],

        [
            "Excavation",
            "m³",
            excavation,
            300,
            excavation * 300
        ],

        [
            "PCC",
            "m³",
            pcc,
            6500,
            pcc * 6500
        ],

        [
            "Plaster",
            "m²",
            plaster,
            plaster_rate,
            plaster *
            plaster_rate
        ]
    ]

    boq_df = pd.DataFrame(
        items,
        columns=[
            "Item",
            "Unit",
            "Quantity",
            "Rate",
            "Amount"
        ]
    )

    st.dataframe(
        boq_df,
        use_container_width=True
    )

    subtotal = boq_df[
        "Amount"
    ].sum()

    contingency = (
        0.03 *
        subtotal
    )

    grand_total = (
        subtotal +
        contingency
    )

    st.metric(
        "Grand Total",
        f"₹{grand_total:,.0f}"
    )

    st.session_state.boq_data = {

        "items":
            items,

        "subtotal":
            subtotal,

        "contingency":
            contingency,

        "grand_total":
            grand_total
    }

    st.download_button(
        "⬇️ BOQ CSV",
        boq_df.to_csv(
            index=False
        ),
        file_name="BOQ_BUILD14.csv",
        mime="text/csv"
    )

    save_json(
        st.session_state.boq_data,
        "boq_BUILD14.json"
    )


# ============================================================
# BUILD 15
# FINAL STRUCTURAL REPORT
# ============================================================

elif module == "📑 Final Structural Report":

    st.header(
        "📑 Final Structural Report — BUILD 15"
    )

    project = st.session_state.project

    if not project:

        st.warning(
            "Please save Project data first."
        )

    else:

        report = {

            "1. Project Information":

                project,

            "2. Design Basis": {

                "Structural System":
                    project.get(
                        "Structural System"
                    ),

                "Foundation":
                    project.get(
                        "Foundation Type"
                    ),

                "SBC":
                    project.get(
                        "Assumed SBC"
                    ),

                "Seismic Zone":
                    project.get(
                        "Seismic Zone"
                    )
            },

            "3. Applicable IS Codes": {

                "Codes":
                    "IS 456; IS 875 Part 1; "
                    "IS 875 Part 2; IS 875 Part 3; "
                    "IS 1893; IS 13920; IS 1786; "
                    "IS 1904; IS 6403; IS 2911; "
                    "IS 16700 where applicable"
            },

            "4. Material Properties": {

                "Concrete":
                    project.get(
                        "Concrete Grade"
                    ),

                "Reinforcement":
                    project.get(
                        "Reinforcement Grade"
                    )
            },

            "5. Load Summary":

                st.session_state.load_data.get(
                    "loads",
                    {}
                ),

            "6. Structural Model Summary": {

                "Nodes":
                    len(
                        st.session_state
                        .structural_model
                        .get(
                            "nodes",
                            []
                        )
                    ),

                "Columns":
                    len(
                        st.session_state
                        .structural_model
                        .get(
                            "columns",
                            []
                        )
                    ),

                "Beams":
                    len(
                        st.session_state
                        .structural_model
                        .get(
                            "beams",
                            []
                        )
                    ),

                "Slabs":
                    len(
                        st.session_state
                        .structural_model
                        .get(
                            "slabs",
                            []
                        )
                    )
            },

            "7. Preliminary Analysis Results":

                st.session_state.analysis_results,

            "8. RCC Beam Design":

                st.session_state.beam_design,

            "9. RCC Slab Design":

                st.session_state.slab_design,

            "10. RCC Column Design":

                st.session_state.column_design,

            "11. Foundation Design":

                st.session_state.foundation_design,

            "12. Structural Safety & QC":

                st.session_state.safety_qc,

            "13. BBS":

                st.session_state.bbs_data,

            "14. BOQ":

                st.session_state.boq_data,

            "15. Limitations": {

                "Statement":
                    "Preliminary automation only. "
                    "Final structural design, code verification, "
                    "geotechnical report, seismic/wind analysis, "
                    "detailing and construction issue require "
                    "qualified structural engineer approval."
            }
        }

        st.session_state.report_data = report

        st.success(
            "✅ Final report data compiled successfully."
        )

        st.subheader(
            "Report Contents"
        )

        report_sections = [
            "Project Information",
            "Design Basis",
            "Applicable IS Codes",
            "Material Properties",
            "Load Summary",
            "Structural Model Summary",
            "Preliminary Analysis Results",
            "RCC Beam Design",
            "RCC Slab Design",
            "RCC Column Design",
            "Foundation Design",
            "Structural Safety & QC",
            "BBS",
            "BOQ",
            "Limitations"
        ]

        st.dataframe(
            pd.DataFrame(
                {
                    "Section":
                        report_sections
                }
            ),
            use_container_width=True
        )

        st.download_button(
            "⬇️ Complete Report JSON",
            json.dumps(
                report,
                indent=2,
                default=str
            ),
            file_name=
            "RAZA_Final_Report_BUILD15.json",
            mime=
            "application/json"
        )

        pdf_bytes = build_report_pdf(
            report
        )

        st.download_button(
            "📄 Download Final PDF Report",
            pdf_bytes,
            file_name=
            "RAZA_Final_Structural_Report_BUILD15.pdf",
            mime=
            "application/pdf"
        )

        st.info(
            "PDF is a professional preliminary automation report. "
            "All calculations must be reviewed and approved by "
            "the responsible structural engineer before construction issue."
                )
