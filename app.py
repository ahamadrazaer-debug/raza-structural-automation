import streamlit as st
import pandas as pd
import numpy as np
import math
import json
import io
from datetime import datetime

try:
    import ezdxf
    DXF_AVAILABLE = True
except Exception:
    DXF_AVAILABLE = False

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
# CONFIG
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
        "report_data": {},
        "drawing_data": {}
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


init_state()


# ============================================================
# GENERAL HELPERS
# ============================================================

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


def save_json(data, filename):

    return st.download_button(
        "⬇️ Download JSON",
        json.dumps(
            data,
            indent=2,
            default=str
        ),
        file_name=filename,
        mime="application/json"
    )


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
                )
            ]
        )
    )

    return table


# ============================================================
# PDF REPORT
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
            ParagraphStyle(
                "sub",
                parent=styles["Normal"],
                alignment=TA_CENTER,
                fontSize=9
            )
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "FINAL STRUCTURAL DESIGN REPORT",
            heading_style
        )
    )

    for section, content in report.items():

        story.append(
            Paragraph(
                str(section),
                heading_style
            )
        )

        if isinstance(content, dict):

            rows = [["Parameter", "Value"]]

            for key, value in content.items():

                rows.append(
                    [
                        str(key),
                        str(value)
                    ]
                )

        elif isinstance(content, list):

            if content and isinstance(
                content[0],
                dict
            ):

                keys = list(
                    content[0].keys()
                )

                rows = [keys]

                for item in content:

                    rows.append(
                        [
                            str(
                                item.get(
                                    key,
                                    ""
                                )
                            )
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
            "DISCLAIMER: Automated preliminary engineering "
            "output. Final structural design, detailing, "
            "geotechnical verification and construction issue "
            "shall be approved by the responsible qualified "
            "structural engineer.",
            normal_style
        )
    )

    document.build(story)

    return buffer.getvalue()


# ============================================================
# DXF HELPERS
# ============================================================

def add_text(
    msp,
    text,
    x,
    y,
    height=150,
    layer="TEXT"
):

    msp.add_text(
        str(text),
        dxfattribs={
            "layer": layer,
            "height": height
        }
    ).set_placement(
        (x, y)
    )


def add_line(
    msp,
    x1,
    y1,
    x2,
    y2,
    layer="GRID"
):

    msp.add_line(
        (x1, y1),
        (x2, y2),
        dxfattribs={
            "layer": layer
        }
    )


def add_rect(
    msp,
    x,
    y,
    w,
    h,
    layer="COLUMN"
):

    add_line(
        msp,
        x,
        y,
        x + w,
        y,
        layer
    )

    add_line(
        msp,
        x + w,
        y,
        x + w,
        y + h,
        layer
    )

    add_line(
        msp,
        x + w,
        y + h,
        x,
        y + h,
        layer
    )

    add_line(
        msp,
        x,
        y + h,
        x,
        y,
        layer
    )


def add_dimension(
    msp,
    x1,
    y1,
    x2,
    y2,
    offset=500,
    layer="DIMENSION"
):

    if abs(y2 - y1) < 0.001:

        yy = y1 + offset

        add_line(
            msp,
            x1,
            y1,
            x1,
            yy,
            layer
        )

        add_line(
            msp,
            x2,
            y2,
            x2,
            yy,
            layer
        )

        add_line(
            msp,
            x1,
            yy,
            x2,
            yy,
            layer
        )

        add_text(
            msp,
            f"{abs(x2-x1)/1000:.2f} m",
            (x1+x2)/2,
            yy + 120,
            100,
            layer
        )

    elif abs(x2 - x1) < 0.001:

        xx = x1 + offset

        add_line(
            msp,
            x1,
            y1,
            xx,
            y1,
            layer
        )

        add_line(
            msp,
            x2,
            y2,
            xx,
            y2,
            layer
        )

        add_line(
            msp,
            xx,
            y1,
            xx,
            y2,
            layer
        )

        add_text(
            msp,
            f"{abs(y2-y1)/1000:.2f} m",
            xx + 100,
            (y1+y2)/2,
            100,
            layer
        )


def create_dxf(
    project,
    model,
    drawing_options
):

    if not DXF_AVAILABLE:
        raise RuntimeError(
            "ezdxf is not installed."
        )

    doc = ezdxf.new(
        "R2010"
    )

    msp = doc.modelspace()

    # --------------------------------------------------------
    # LAYERS
    # --------------------------------------------------------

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
        "BBS",
        "TITLEBLOCK"
    ]

    for layer in layers:

        if layer not in doc.layers:

            doc.layers.add(
                layer
            )

    # --------------------------------------------------------
    # MODEL SETTINGS
    # --------------------------------------------------------

    nodes = model.get(
        "nodes",
        []
    )

    columns = model.get(
        "columns",
        []
    )

    beams = model.get(
        "beams",
        []
    )

    slabs = model.get(
        "slabs",
        []
    )

    if not nodes:

        raise RuntimeError(
            "Structural model not available. "
            "Create Structural Model first."
        )

    # --------------------------------------------------------
    # COORDINATE SYSTEM
    # Convert m to mm
    # --------------------------------------------------------

    node_map = {}

    for node in nodes:

        node_map[
            node["id"]
        ] = (
            node["x"] * 1000,
            node["y"] * 1000,
            node["z"] * 1000
        )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    add_text(
        msp,
        "RAZA CONSULTANCY ASSOCIATES",
        0,
        -3500,
        300,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        "SHIVPUR VARANASI",
        0,
        -3900,
        180,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        "STRUCTURAL DRAWING - AUTO GENERATED",
        0,
        -4200,
        180,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        project.get(
            "Project Name",
            "STRUCTURAL PROJECT"
        ),
        0,
        -4500,
        150,
        "TITLEBLOCK"
    )

    # --------------------------------------------------------
    # GRID
    # --------------------------------------------------------

    unique_x = sorted(
        list(
            set(
                round(
                    n["x"] * 1000,
                    3
                )
                for n in nodes
            )
        )
    )

    unique_y = sorted(
        list(
            set(
                round(
                    n["y"] * 1000,
                    3
                )
                for n in nodes
            )
        )
    )

    if drawing_options.get(
        "grid",
        True
    ):

        for i, x in enumerate(
            unique_x
        ):

            add_line(
                msp,
                x,
                unique_y[0],
                x,
                unique_y[-1],
                "GRID"
            )

            add_text(
                msp,
                chr(
                    65 + i
                ),
                x,
                unique_y[-1] + 600,
                150,
                "GRID"
            )

        for j, y in enumerate(
            unique_y
        ):

            add_line(
                msp,
                unique_x[0],
                y,
                unique_x[-1],
                y,
                "GRID"
            )

            add_text(
                msp,
                str(j + 1),
                unique_x[0] - 600,
                y,
                150,
                "GRID"
            )

        for i in range(
            len(unique_x) - 1
        ):

            add_dimension(
                msp,
                unique_x[i],
                unique_y[0],
                unique_x[i + 1],
                unique_y[0],
                -500,
                "DIMENSION"
            )

        for j in range(
            len(unique_y) - 1
        ):

            add_dimension(
                msp,
                unique_x[0],
                unique_y[j],
                unique_x[0],
                unique_y[j + 1],
                -500,
                "DIMENSION"
            )

    # --------------------------------------------------------
    # COLUMN LAYOUT
    # --------------------------------------------------------

    if drawing_options.get(
        "columns",
        True
    ):

        column_size = model.get(
            "sizes",
            {}
        ).get(
            "column",
            (
                300,
                450
            )
        )

        cb = float(
            column_size[0]
        )

        cd = float(
            column_size[1]
        )

        for node in nodes:

            if node["level"] == 0:

                x = (
                    node["x"] *
                    1000 -
                    cb / 2
                )

                y = (
                    node["y"] *
                    1000 -
                    cd / 2
                )

                add_rect(
                    msp,
                    x,
                    y,
                    cb,
                    cd,
                    "COLUMN"
                )

                add_text(
                    msp,
                    f"C{node['id']}",
                    x + cb / 2,
                    y + cd + 100,
                    100,
                    "TEXT"
                )

    # --------------------------------------------------------
    # BEAM LAYOUT
    # --------------------------------------------------------

    if drawing_options.get(
        "beams",
        True
    ):

        for beam in beams:

            ni = node_map.get(
                beam["i"]
            )

            nj = node_map.get(
                beam["j"]
            )

            if ni and nj:

                add_line(
                    msp,
                    ni[0],
                    ni[1],
                    nj[0],
                    nj[1],
                    "BEAM"
                )

                midx = (
                    ni[0] +
                    nj[0]
                ) / 2

                midy = (
                    ni[1] +
                    nj[1]
                ) / 2

                add_text(
                    msp,
                    f"B{beam['id']}",
                    midx,
                    midy + 80,
                    80,
                    "TEXT"
                )

    # --------------------------------------------------------
    # SLAB PANELS
    # --------------------------------------------------------

    if drawing_options.get(
        "slabs",
        True
    ):

        for slab in slabs:

            x1 = slab["x1"] * 1000
            x2 = slab["x2"] * 1000
            y1 = slab["y1"] * 1000
            y2 = slab["y2"] * 1000

            add_line(
                msp,
                x1,
                y1,
                x2,
                y1,
                "SLAB"
            )

            add_line(
                msp,
                x2,
                y1,
                x2,
                y2,
                "SLAB"
            )

            add_line(
                msp,
                x2,
                y2,
                x1,
                y2,
                "SLAB"
            )

            add_line(
                msp,
                x1,
                y2,
                x1,
                y1,
                "SLAB"
            )

            add_text(
                msp,
                f"S{slab['id']}",
                (x1+x2)/2,
                (y1+y2)/2,
                80,
                "TEXT"
            )

    # --------------------------------------------------------
    # FOUNDATION LAYOUT
    # --------------------------------------------------------

    if drawing_options.get(
        "foundation",
        True
    ):

        footing = st.session_state.get(
            "foundation_design",
            {}
        )

        provided_area = footing.get(
            "Provided Area",
            4.0
        )

        side = math.sqrt(
            max(
                float(
                    provided_area
                ),
                1.0
            )
        ) * 1000

        for node in nodes:

            if node["level"] == 0:

                x = (
                    node["x"] *
                    1000 -
                    side / 2
                )

                y = (
                    node["y"] *
                    1000 -
                    side / 2
                )

                add_rect(
                    msp,
                    x,
                    y,
                    side,
                    side,
                    "FOUNDATION"
                )

                add_text(
                    msp,
                    f"F{node['id']}",
                    x,
                    y - 150,
                    100,
                    "TEXT"
                )

    # --------------------------------------------------------
    # STRUCTURAL NOTES
    # --------------------------------------------------------

    notes_x = (
        max(unique_x) +
        2500
    )

    notes_y = (
        max(unique_y)
    )

    notes = [

        "STRUCTURAL NOTES",

        "1. All dimensions are in mm unless noted.",

        "2. Verify architectural dimensions before construction.",

        "3. Concrete and reinforcement grades shall follow approved design.",

        "4. Reinforcement detailing shall comply with applicable IS Codes.",

        "5. Do not modify structural members without engineer approval.",

        "6. Final construction drawing requires structural engineer approval.",

        "7. Soil bearing capacity shall be confirmed by geotechnical investigation.",

        "8. Seismic and wind design shall be verified for project location.",

        "9. This DXF is an automated preliminary drawing.",

        "10. RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
    ]

    if drawing_options.get(
        "notes",
        True
    ):

        for index, note in enumerate(
            notes
        ):

            add_text(
                msp,
                note,
                notes_x,
                notes_y - index * 350,
                110 if index else 160,
                "STRUCTURAL-NOTES"
            )

    # --------------------------------------------------------
    # SCHEDULES
    # --------------------------------------------------------

    schedule_x = notes_x
    schedule_y = (
        notes_y -
        len(notes) * 350 -
        500
    )

    if drawing_options.get(
        "schedule",
        True
    ):

        add_text(
            msp,
            "COLUMN SCHEDULE",
            schedule_x,
            schedule_y,
            160,
            "TITLEBLOCK"
        )

        add_text(
            msp,
            "MARK    SIZE",
            schedule_x,
            schedule_y - 300,
            120,
            "TEXT"
        )

        col_size = model.get(
            "sizes",
            {}
        ).get(
            "column",
            (
                300,
                450
            )
        )

        add_text(
            msp,
            f"COLUMN    {col_size[0]}x{col_size[1]}",
            schedule_x,
            schedule_y - 550,
            110,
            "TEXT"
        )

        schedule_y -= 1100

        add_text(
            msp,
            "BEAM SCHEDULE",
            schedule_x,
            schedule_y,
            160,
            "TITLEBLOCK"
        )

        beam_size = model.get(
            "sizes",
            {}
        ).get(
            "beam",
            (
                230,
                450
            )
        )

        add_text(
            msp,
            f"BEAM    {beam_size[0]}x{beam_size[1]}",
            schedule_x,
            schedule_y - 300,
            110,
            "TEXT"
        )

    # --------------------------------------------------------
    # SAVE TO BYTES
    # --------------------------------------------------------

    output = io.StringIO()

    doc.write(
        output
    )

    return output.getvalue().encode(
        "utf-8"
    )


# ============================================================
# TITLE
# ============================================================

st.title(
    "🏗️ RAZA STRUCTURAL AUTOMATION"
)

st.caption(
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI"
)


# ============================================================
# SIDEBAR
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

    "📑 Final Structural Report",

    "🗂️ BUILD 16 — Auto DXF"
]

module = st.sidebar.radio(
    "Module",
    modules
)


# ============================================================
# PROJECT
# ============================================================

if module == "🏠 Project":

    st.header(
        "🏠 Project Input & Summary"
    )

    project = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:

        project_name = st.text_input(
            "Project Name",
            project.get(
                "Project Name",
                ""
            )
        )

        client = st.text_input(
            "Client",
            project.get(
                "Client",
                ""
            )
        )

        location = st.text_input(
            "Location",
            project.get(
                "Location",
                "Varanasi"
            )
        )

        building_use = st.selectbox(
            "Building Use",
            [
                "Residential",
                "Commercial",
                "Institutional",
                "Industrial",
                "Other"
            ]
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
            )
        )

    with c2:

        building_height = st.number_input(
            "Approx. Building Height (m)",
            1.0,
            500.0,
            float(
                project.get(
                    "Approx. Building Height",
                    6.0
                )
            )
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
            ]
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
                "Clay",
                "Gravel",
                "Rock",
                "Mixed"
            ]
        )

        sbc = st.number_input(
            "Assumed SBC (kN/m²)",
            25.0,
            2000.0,
            float(
                project.get(
                    "Assumed SBC",
                    150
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
                    5
                )
            )
        )

        foundation = st.selectbox(
            "Foundation Type",
            [
                "Isolated Footing",
                "Combined Footing",
                "Raft",
                "Pile"
            ]
        )

        seismic_zone = st.selectbox(
            "Seismic Zone",
            [
                "II",
                "III",
                "IV",
                "V"
            ]
        )

        structural_system = st.selectbox(
            "Structural System",
            [
                "RCC Moment Resisting Frame",
                "RCC Shear Wall + Frame",
                "Load Bearing",
                "Steel Frame",
                "Other"
            ]
        )

    if st.button(
        "💾 Save Project"
    ):

        st.session_state.project = {

            "Project Name":
                project_name,

            "Client":
                client,

            "Location":
                location,

            "Building Use":
                building_use,

            "Number of Storeys":
                storeys,

            "Typical Floor Height":
                floor_height,

            "Approx. Building Height":
                building_height,

            "Concrete Grade":
                concrete,

            "Reinforcement Grade":
                steel,

            "Exposure Condition":
                exposure,

            "Soil Type":
                soil,

            "Assumed SBC":
                sbc,

            "Water Table Depth":
                water_table,

            "Foundation Type":
                foundation,

            "Seismic Zone":
                seismic_zone,

            "Structural System":
                structural_system
        }

        st.success(
            "Project saved."
        )


# ============================================================
# MATERIAL
# ============================================================

elif module == "🧱 Material Database":

    st.header(
        "🧱 Material Database"
    )

    st.dataframe(
        pd.DataFrame(
            {
                "Concrete": [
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
            }
        ),
        use_container_width=True
    )

    st.dataframe(
        pd.DataFrame(
            {
                "Steel": [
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
            }
        ),
        use_container_width=True
    )

    dia = st.number_input(
        "Bar Diameter",
        6,
        50,
        16
    )

    st.metric(
        "Area",
        f"{bar_area(dia):.2f} mm²"
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.header(
        "⚖️ Load Engine"
    )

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

    live = st.number_input(
        "Live Load (kN/m²)",
        0.5,
        20.0,
        2.0
    )

    slab_sw = (
        25 *
        slab_t /
        1000
    )

    dl = (
        slab_sw +
        finish +
        ceiling
    )

    total = dl + live

    data = {

        "Slab Self Weight":
            slab_sw,

        "Floor Finish":
            finish,

        "Ceiling":
            ceiling,

        "Dead Load":
            dl,

        "Live Load":
            live,

        "DL + LL":
            total
    }

    st.dataframe(
        pd.DataFrame(
            data.items(),
            columns=[
                "Load",
                "kN/m²"
            ]
        ),
        use_container_width=True
    )

    st.session_state.load_data = {
        "loads": data
    }


# ============================================================
# STRUCTURAL MODEL
# ============================================================

elif module == "🧩 Structural Model":

    st.header(
        "🧩 Structural Model"
    )

    nx = st.number_input(
        "X Grid Count",
        2,
        30,
        4
    )

    ny = st.number_input(
        "Y Grid Count",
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

    sy = st.number_input(
        "Y Grid Spacing (m)",
        2.0,
        20.0,
        4.0
    )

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
        3.0
    )

    cb = st.number_input(
        "Column Width (mm)",
        150,
        1000,
        300
    )

    cd = st.number_input(
        "Column Depth (mm)",
        150,
        1000,
        450
    )

    bb = st.number_input(
        "Beam Width (mm)",
        150,
        800,
        230
    )

    bd = st.number_input(
        "Beam Depth (mm)",
        200,
        1200,
        450
    )

    nodes = []

    node_id = 1

    for level in range(
        ns + 1
    ):

        for j in range(ny):

            for i in range(nx):

                nodes.append(
                    {
                        "id": node_id,
                        "x": i * sx,
                        "y": j * sy,
                        "z": level * floor_h,
                        "level": level
                    }
                )

                node_id += 1

    npl = nx * ny

    columns = []

    beams = []

    slabs = []

    eid = 1

    for level in range(ns):

        for j in range(ny):

            for i in range(nx):

                ni = (
                    level *
                    npl +
                    j * nx +
                    i +
                    1
                )

                nj = (
                    (level + 1) *
                    npl +
                    j * nx +
                    i +
                    1
                )

                columns.append(
                    {
                        "id": eid,
                        "i": ni,
                        "j": nj,
                        "type": "Column"
                    }
                )

                eid += 1

    for level in range(
        1,
        ns + 1
    ):

        offset = level * npl

        for j in range(ny):

            for i in range(nx - 1):

                beams.append(
                    {
                        "id": eid,
                        "i": (
                            offset +
                            j * nx +
                            i +
                            1
                        ),
                        "j": (
                            offset +
                            j * nx +
                            i +
                            2
                        ),
                        "type": "Beam-X"
                    }
                )

                eid += 1

        for j in range(
            ny - 1
        ):

            for i in range(nx):

                beams.append(
                    {
                        "id": eid,
                        "i": (
                            offset +
                            j * nx +
                            i +
                            1
                        ),
                        "j": (
                            offset +
                            (j + 1) *
                            nx +
                            i +
                            1
                        ),
                        "type": "Beam-Y"
                    }
                )

                eid += 1

        for j in range(
            ny - 1
        ):

            for i in range(
                nx - 1
            ):

                slabs.append(
                    {
                        "id":
                            len(slabs) + 1,

                        "level":
                            level,

                        "x1":
                            i * sx,

                        "x2":
                            (i + 1) * sx,

                        "y1":
                            j * sy,

                        "y2":
                            (j + 1) * sy
                    }
                )

    st.session_state.structural_model = {

        "nodes": nodes,

        "columns": columns,

        "beams": beams,

        "slabs": slabs,

        "sizes": {

            "column":
                (
                    cb,
                    cd
                ),

            "beam":
                (
                    bb,
                    bd
                )
        }
    }

    st.success(
        f"Model generated: "
        f"{len(nodes)} nodes, "
        f"{len(columns)} columns, "
        f"{len(beams)} beams, "
        f"{len(slabs)} slabs."
    )


# ============================================================
# ANALYSIS
# ============================================================

elif module == "📐 Analysis Engine":

    st.header(
        "📐 Analysis Engine"
    )

    model = (
        st.session_state
        .structural_model
    )

    if not model:

        st.warning(
            "Create Structural Model first."
        )

    else:

        load = (
            st.session_state
            .load_data
            .get(
                "loads",
                {}
            )
        )

        gravity = float(
            load.get(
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

            span = math.sqrt(
                (
                    ni["x"] -
                    nj["x"]
                ) ** 2 +

                (
                    ni["y"] -
                    nj["y"]
                ) ** 2
            )

            spans.append(
                span
            )

        span = (
            max(spans)
            if spans
            else 4
        )

        line_load = (
            gravity *
            span
        )

        M = (
            line_load *
            span ** 2 /
            8
        )

        V = (
            line_load *
            span /
            2
        )

        result = {

            "Beam Span":
                span,

            "Line Load":
                line_load,

            "Mmax":
                M,

            "Vmax":
                V,

            "Status":
                "PRELIMINARY"
        }

        st.session_state.analysis_results = result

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


# ============================================================
# BEAM DESIGN
# ============================================================

elif module == "🟩 RCC Beam Design":

    st.header(
        "🟩 RCC Beam Design"
    )

    b = st.number_input(
        "Beam Width (mm)",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Beam Depth (mm)",
        200,
        1500,
        450
    )

    cover = st.number_input(
        "Cover (mm)",
        20,
        75,
        30
    )

    fy = st.number_input(
        "fy (MPa)",
        250.0,
        700.0,
        500.0
    )

    Mu = st.number_input(
        "Mu (kN-m)",
        0.0,
        5000.0,
        float(
            st.session_state
            .analysis_results
            .get(
                "Mmax",
                100
            )
        )
    )

    d = (
        D -
        cover -
        16
    )

    Ast = (
        Mu * 1e6 /
        (
            0.87 *
            fy *
            0.9 *
            d
        )
    )

    n, dia, provided = select_bars(
        Ast
    )

    result = {

        "Mu":
            Mu,

        "Effective Depth":
            d,

        "Ast Required":
            Ast,

        "Ast Provided":
            provided,

        "Main Bars":
            f"{n}-{dia} mm",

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


# ============================================================
# SLAB
# ============================================================

elif module == "🟦 RCC Slab Design":

    st.header(
        "🟦 RCC Slab Design"
    )

    Lx = st.number_input(
        "Lx (m)",
        1.0,
        15.0,
        4.0
    )

    Ly = st.number_input(
        "Ly (m)",
        1.0,
        20.0,
        5.0
    )

    t = st.number_input(
        "Thickness (mm)",
        80,
        500,
        125
    )

    live = st.number_input(
        "Live Load",
        0.5,
        20.0,
        2.0
    )

    finish = st.number_input(
        "Finish",
        0.0,
        5.0,
        1.0
    )

    wu = 1.5 * (
        25 * t / 1000 +
        live +
        finish
    )

    M = (
        wu *
        Lx ** 2 /
        8
    )

    d = (
        t -
        25
    )

    Ast = (
        M * 1e6 /
        (
            0.87 *
            500 *
            0.9 *
            d
        )
    )

    Ast_min = (
        0.0012 *
        1000 *
        t
    )

    required = max(
        Ast,
        Ast_min
    )

    n, dia, provided = select_bars(
        required,
        (
            8,
            10,
            12,
            16
        )
    )

    result = {

        "Type":
            "One-way"
            if Ly / Lx >= 2
            else "Two-way",

        "Factored Load":
            wu,

        "Moment":
            M,

        "Ast Required":
            required,

        "Ast Provided":
            provided,

        "Main Bars":
            f"{n}-{dia} mm"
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


# ============================================================
# COLUMN
# ============================================================

elif module == "🟥 RCC Column Design":

    st.header(
        "🟥 RCC Column Design"
    )

    b = st.number_input(
        "b (mm)",
        150,
        1500,
        300
    )

    D = st.number_input(
        "D (mm)",
        150,
        1500,
        450
    )

    fck = st.number_input(
        "fck",
        15.0,
        80.0,
        25.0
    )

    fy = st.number_input(
        "fy",
        250.0,
        700.0,
        500.0
    )

    Pu = st.number_input(
        "Pu (kN)",
        0.0,
        20000.0,
        500.0
    )

    Ag = b * D

    Asc = max(
        0.008 * Ag,
        (
            Pu * 1000 -
            0.4 *
            fck *
            0.8 *
            Ag
        ) /
        (
            0.67 *
            fy
        )
    )

    n, dia, provided = select_bars(
        Asc,
        (
            12,
            16,
            20,
            25,
            28,
            32
        )
    )

    result = {

        "Ag":
            Ag,

        "Ast Required":
            Asc,

        "Ast Provided":
            provided,

        "Longitudinal Bars":
            f"{n}-{dia} mm",

        "Steel %":
            100 *
            provided /
            Ag,

        "Status":
            "PASS / REVIEW"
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


# ============================================================
# FOUNDATION
# ============================================================

elif module == "⬛ Foundation Design":

    st.header(
        "⬛ Foundation Design"
    )

    Pu = st.number_input(
        "Service Pu (kN)",
        10.0,
        50000.0,
        500.0
    )

    sbc = st.number_input(
        "SBC (kN/m²)",
        25.0,
        2000.0,
        float(
            st.session_state
            .project
            .get(
                "Assumed SBC",
                150
            )
        )
    )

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

    area = L * B

    q = Pu / area

    result = {

        "Required Area":
            Pu / sbc,

        "Provided Area":
            area,

        "Soil Pressure":
            q,

        "Status":
            "PASS / REVIEW"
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


# ============================================================
# SAFETY
# ============================================================

elif module == "🛡️ Safety & QC":

    st.header(
        "🛡️ Structural Safety & QC"
    )

    checks = {

        "Project":
            bool(
                st.session_state.project
            ),

        "Loads":
            bool(
                st.session_state.load_data
            ),

        "Structural Model":
            bool(
                st.session_state
                .structural_model
            ),

        "Analysis":
            bool(
                st.session_state
                .analysis_results
            ),

        "Beam Design":
            bool(
                st.session_state
                .beam_design
            ),

        "Slab Design":
            bool(
                st.session_state
                .slab_design
            ),

        "Column Design":
            bool(
                st.session_state
                .column_design
            ),

        "Foundation":
            bool(
                st.session_state
                .foundation_design
            ),

        "Seismic FEM":
            False,

        "Wind Analysis":
            False,

        "P-Delta":
            False,

        "Engineer Approval":
            False
    }

    status = []

    for key, value in checks.items():

        status.append(
            [
                key,
                "PASS"
                if value
                else "REVIEW"
            ]
        )

    st.dataframe(
        pd.DataFrame(
            status,
            columns=[
                "Check",
                "Status"
            ]
        ),
        use_container_width=True
    )

    st.warning(
        "Preliminary QC only. Final structural safety "
        "verification requires qualified engineer review."
    )

    st.session_state.safety_qc = {
        "checks": status
    }


# ============================================================
# DRAWING FRAMEWORK
# ============================================================

elif module == "📏 Structural Drawings":

    st.header(
        "📏 Structural Drawing Framework"
    )

    drawing_set = [

        "Grid & Setting Out",

        "Column Layout",

        "Beam Layout",

        "Foundation Layout",

        "Column Schedule",

        "Beam Schedule",

        "Footing Schedule",

        "Slab Reinforcement",

        "Structural Sections",

        "Structural Notes",

        "Title Block",

        "DXF"
    ]

    st.dataframe(
        pd.DataFrame(
            {
                "Drawing":
                    drawing_set
            }
        ),
        use_container_width=True
    )


# ============================================================
# BBS
# ============================================================

elif module == "🧲 BBS & Reinforcement":

    st.header(
        "🧲 BBS & Reinforcement"
    )

    if st.button(
        "Generate Basic BBS"
    ):

        rows = []

        for name, data in [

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
            )
        ]:

            text = data.get(
                "Main Bars",
                data.get(
                    "Longitudinal Bars",
                    ""
                )
            )

            if "-" in str(text):

                try:

                    q, d = (
                        str(text)
                        .split("-")
                    )

                    q = int(q)

                    d = float(
                        d.replace(
                            "mm",
                            ""
                        )
                    )

                    length = 4.0

                    total = (
                        q *
                        length
                    )

                    weight = (
                        total *
                        bar_area(d) *
                        7850 /
                        1e9
                    )

                    rows.append(
                        {
                            "Element":
                                name,

                            "Diameter":
                                d,

                            "Quantity":
                                q,

                            "Cut Length":
                                length,

                            "Total Length":
                                total,

                            "Weight kg":
                                weight
                        }
                    )

                except Exception:
                    pass

        st.session_state.bbs_data = rows

    if st.session_state.bbs_data:

        df = pd.DataFrame(
            st.session_state.bbs_data
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            "⬇️ BBS CSV",
            df.to_csv(
                index=False
            ),
            file_name="BBS_BUILD13.csv",
            mime="text/csv"
        )


# ============================================================
# BOQ
# ============================================================

elif module == "📦 BOQ & Quantity":

    st.header(
        "📦 BOQ & Quantity"
    )

    rcc = st.number_input(
        "RCC Quantity (m³)",
        0.0,
        100000.0,
        20.0
    )

    steel = sum(
        x.get(
            "Weight kg",
            0
        )
        for x in
        st.session_state.bbs_data
    )

    rcc_rate = st.number_input(
        "RCC Rate ₹/m³",
        1000.0,
        50000.0,
        9000.0
    )

    steel_rate = st.number_input(
        "Steel Rate ₹/kg",
        20.0,
        300.0,
        80.0
    )

    total = (
        rcc * rcc_rate +
        steel * steel_rate
    )

    st.metric(
        "Estimated Total",
        f"₹{total:,.0f}"
    )

    st.session_state.boq_data = {

        "RCC Quantity":
            rcc,

        "Steel Quantity":
            steel,

        "RCC Amount":
            rcc * rcc_rate,

        "Steel Amount":
            steel * steel_rate,

        "Grand Total":
            total
    }


# ============================================================
# FINAL REPORT
# ============================================================

elif module == "📑 Final Structural Report":

    st.header(
        "📑 Final Structural Report"
    )

    report = {

        "Project Information":
            st.session_state.project,

        "Load Summary":
            st.session_state.load_data,

        "Structural Model":
            {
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
                    )
            },

        "Analysis":
            st.session_state.analysis_results,

        "Beam Design":
            st.session_state.beam_design,

        "Slab Design":
            st.session_state.slab_design,

        "Column Design":
            st.session_state.column_design,

        "Foundation":
            st.session_state.foundation_design,

        "Safety QC":
            st.session_state.safety_qc,

        "BBS":
            st.session_state.bbs_data,

        "BOQ":
            st.session_state.boq_data
    }

    st.session_state.report_data = report

    pdf = build_report_pdf(
        report
    )

    st.download_button(
        "📄 Download Final PDF",
        pdf,
        file_name=
        "RAZA_Final_Structural_Report_BUILD15.pdf",
        mime="application/pdf"
    )

    st.download_button(
        "⬇️ Download Report JSON",
        json.dumps(
            report,
            indent=2,
            default=str
        ),
        file_name=
        "RAZA_Final_Report_BUILD15.json",
        mime="application/json"
    )


# ============================================================
# BUILD 16
# AUTO DXF
# ============================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.header(
        "🗂️ BUILD 16 — Professional Auto-DXF Drawing Engine"
    )

    st.success(
        "BUILD 16 — DXF structural drawing generation"
    )

    if not DXF_AVAILABLE:

        st.error(
            "ezdxf library is not available."
        )

        st.code(
            "ezdxf"
        )

        st.info(
            "Add ezdxf to requirements.txt and redeploy "
            "the Streamlit application."
        )

    else:

        model = (
            st.session_state
            .structural_model
        )

        project = (
            st.session_state
            .project
        )

        if not model:

            st.warning(
                "⚠️ First open Structural Model and generate "
                "the structural model."
            )

        else:

            st.subheader(
                "Drawing Selection"
            )

            c1, c2 = st.columns(2)

            with c1:

                grid = st.checkbox(
                    "Grid & Dimensions",
                    True
                )

                columns = st.checkbox(
                    "Column Layout",
                    True
                )

                beams = st.checkbox(
                    "Beam Layout",
                    True
                )

                slabs = st.checkbox(
                    "Slab Panels",
                    True
                )

            with c2:

                foundation = st.checkbox(
                    "Foundation Layout",
                    True
                )

                schedule = st.checkbox(
                    "Member Schedules",
                    True
                )

                notes = st.checkbox(
                    "Structural Notes",
                    True
                )

            st.subheader(
                "DXF Drawing Information"
            )

            st.write(
                "Project:",
                project.get(
                    "Project Name",
                    "Structural Project"
                )
            )

            st.write(
                "Location:",
                project.get(
                    "Location",
                    "Varanasi"
                )
            )

            st.write(
                "Structural System:",
                project.get(
                    "Structural System",
                    "RCC Frame"
                )
            )

            st.write(
                "Nodes:",
                len(
                    model.get(
                        "nodes",
                        []
                    )
                )
            )

            st.write(
                "Columns:",
                len(
                    model.get(
                        "columns",
                        []
                    )
                )
            )

            st.write(
                "Beams:",
                len(
                    model.get(
                        "beams",
                        []
                    )
                )
            )

            st.write(
                "Slabs:",
                len(
                    model.get(
                        "slabs",
                        []
                    )
                )
            )

            options = {

                "grid":
                    grid,

                "columns":
                    columns,

                "beams":
                    beams,

                "slabs":
                    slabs,

                "foundation":
                    foundation,

                "schedule":
                    schedule,

                "notes":
                    notes
            }

            if st.button(
                "🏗️ GENERATE PROFESSIONAL DXF",
                type="primary"
            ):

                try:

                    dxf_bytes = create_dxf(
                        project,
                        model,
                        options
                    )

                    st.session_state.drawing_data = {

                        "generated":
                            True,

                        "date":
                            datetime.now()
                            .strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),

                        "options":
                            options,

                        "format":
                            "DXF",

                        "layers": [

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
                            "BBS",
                            "TITLEBLOCK"
                        ]
                    }

                    st.success(
                        "✅ DXF generated successfully."
                    )

                    st.download_button(
                        "📥 DOWNLOAD STRUCTURAL DXF",
                        dxf_bytes,
                        file_name=
                        "RAZA_STRUCTURAL_DRAWING_BUILD16.dxf",
                        mime=
                        "application/dxf"
                    )

                except Exception as error:

                    st.error(
                        "DXF generation failed."
                    )

                    st.code(
                        str(error)
                    )

            if st.session_state.drawing_data:

                st.subheader(
                    "Generated Drawing Information"
                )

                st.dataframe(
                    pd.DataFrame(
                        [
                            [
                                "Format",
                                st.session_state
                                .drawing_data
                                .get(
                                    "format"
                                )
                            ],
                            [
                                "Generated",
                                st.session_state
                                .drawing_data
                                .get(
                                    "generated"
                                )
                            ],
                            [
                                "Date",
                                st.session_state
                                .drawing_data
                                .get(
                                    "date"
                                )
                            ]
                        ],
                        columns=[
                            "Parameter",
                            "Value"
                        ]
                    ),
                    use_container_width=True
                )

                st.subheader(
                    "DXF Layers"
                )

                st.dataframe(
                    pd.DataFrame(
                        {
                            "Layer":
                                st.session_state
                                .drawing_data
                                .get(
                                    "layers",
                                    []
                                )
                        }
                    ),
                    use_container_width=True
                )

                st.warning(
                    "⚠️ This DXF is an automated preliminary "
                    "structural drawing. Verify architectural "
                    "dimensions, member sizes, reinforcement, "
                    "openings, levels and design calculations "
                    "before construction issue."
                )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI | "
    "Automated preliminary engineering workflow"
    )
