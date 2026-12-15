import streamlit as st
import pandas as pd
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
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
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
        "drawing_data": {},
        "detailing_data": {}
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


def bar_weight(d):

    return d * d / 162.0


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


def add_text(
    msp,
    text,
    x,
    y,
    height=100,
    layer="TEXT"
):

    entity = msp.add_text(
        str(text),
        dxfattribs={
            "layer": layer,
            "height": height
        }
    )

    try:
        entity.set_placement(
            (x, y)
        )
    except Exception:
        pass

    return entity


def add_line(
    msp,
    x1,
    y1,
    x2,
    y2,
    layer="TEXT"
):

    return msp.add_line(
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
    layer="TEXT"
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


def add_circle(
    msp,
    x,
    y,
    radius,
    layer="REINFORCEMENT"
):

    return msp.add_circle(
        (x, y),
        radius,
        dxfattribs={
            "layer": layer
        }
    )


def add_dimension_horizontal(
    msp,
    x1,
    x2,
    y,
    offset,
    text
):

    yy = y + offset

    add_line(
        msp,
        x1,
        y,
        x1,
        yy,
        "DIMENSION"
    )

    add_line(
        msp,
        x2,
        y,
        x2,
        yy,
        "DIMENSION"
    )

    add_line(
        msp,
        x1,
        yy,
        x2,
        yy,
        "DIMENSION"
    )

    add_text(
        msp,
        text,
        (x1 + x2) / 2,
        yy + 100,
        90,
        "DIMENSION"
    )


def add_dimension_vertical(
    msp,
    x,
    y1,
    y2,
    offset,
    text
):

    xx = x + offset

    add_line(
        msp,
        x,
        y1,
        xx,
        y1,
        "DIMENSION"
    )

    add_line(
        msp,
        x,
        y2,
        xx,
        y2,
        "DIMENSION"
    )

    add_line(
        msp,
        xx,
        y1,
        xx,
        y2,
        "DIMENSION"
    )

    add_text(
        msp,
        text,
        xx + 100,
        (y1 + y2) / 2,
        90,
        "DIMENSION"
    )


# ============================================================
# PDF
# ============================================================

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
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ]
        )
    )

    return table


def build_report_pdf(report):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=28,
        leftMargin=28,
        topMargin=32,
        bottomMargin=32
    )

    styles = getSampleStyleSheet()

    title = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=16
    )

    heading = ParagraphStyle(
        "HeadingCustom",
        parent=styles["Heading2"],
        fontSize=11
    )

    story = []

    story.append(
        Paragraph(
            "RAZA CONSULTANCY ASSOCIATES",
            title
        )
    )

    story.append(
        Paragraph(
            "SHIVPUR VARANASI",
            ParagraphStyle(
                "Sub",
                parent=styles["Normal"],
                alignment=TA_CENTER,
                fontSize=9
            )
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "STRUCTURAL DESIGN REPORT",
            heading
        )
    )

    for section, content in report.items():

        story.append(
            Paragraph(
                str(section),
                heading
            )
        )

        rows = [
            ["Parameter", "Value"]
        ]

        if isinstance(content, dict):

            for key, value in content.items():

                rows.append(
                    [
                        str(key),
                        str(value)
                    ]
                )

        elif isinstance(content, list):

            for item in content:

                if isinstance(item, dict):

                    for key, value in item.items():

                        rows.append(
                            [
                                str(key),
                                str(value)
                            ]
                        )

                else:

                    rows.append(
                        [
                            "Item",
                            str(item)
                        ]
                    )

        else:

            rows.append(
                [
                    "Information",
                    str(content)
                ]
            )

        story.append(
            make_pdf_table(rows)
        )

        story.append(
            Spacer(1, 6)
        )

    story.append(
        Paragraph(
            "DISCLAIMER: Automated preliminary engineering "
            "output. Final structural design and construction "
            "issue drawings require qualified structural "
            "engineer verification and approval.",
            styles["Normal"]
        )
    )

    doc.build(story)

    return buffer.getvalue()


# ============================================================
# BUILD 17 DETAILING ENGINE
# ============================================================

def create_detailing_dxf(
    project,
    model,
    beam,
    slab,
    column,
    foundation,
    options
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
        "TITLEBLOCK"
    ]

    for layer in layers:

        if layer not in doc.layers:

            doc.layers.add(
                layer
            )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    add_text(
        msp,
        "RAZA CONSULTANCY ASSOCIATES",
        0,
        12500,
        300,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        "SHIVPUR VARANASI",
        0,
        12100,
        180,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        "REINFORCEMENT DETAILING DRAWING",
        0,
        11800,
        220,
        "TITLEBLOCK"
    )

    add_text(
        msp,
        project.get(
            "Project Name",
            "STRUCTURAL PROJECT"
        ),
        0,
        11500,
        150,
        "TITLEBLOCK"
    )

    # ========================================================
    # BEAM DETAIL
    # ========================================================

    bx = 0
    by = 7500

    b_width = float(
        beam.get(
            "Beam Width",
            230
        )
    )

    b_depth = float(
        beam.get(
            "Beam Depth",
            450
        )
    )

    beam_span = float(
        beam.get(
            "Span",
            4000
        )
    )

    cover = float(
        beam.get(
            "Cover",
            30
        )
    )

    main_dia = float(
        beam.get(
            "Main Bar Dia",
            16
        )
    )

    main_qty = int(
        beam.get(
            "Main Bar Qty",
            4
        )
    )

    stirrup_dia = float(
        beam.get(
            "Stirrup Dia",
            8
        )
    )

    stirrup_spacing = float(
        beam.get(
            "Stirrup Spacing",
            150
        )
    )

    if options.get(
        "beam",
        True
    ):

        add_text(
            msp,
            "BEAM REINFORCEMENT DETAIL",
            bx,
            by + 1000,
            160,
            "TITLEBLOCK"
        )

        add_rect(
            msp,
            bx,
            by,
            beam_span,
            b_depth,
            "BEAM"
        )

        # Bottom bars

        for i in range(
            min(main_qty, 6)
        ):

            xx = (
                bx +
                cover +
                80 +
                i *
                (
                    (
                        beam_span -
                        2 * cover -
                        160
                    )
                    /
                    max(
                        min(
                            main_qty,
                            6
                        ) - 1,
                        1
                    )
                )
            )

            add_line(
                msp,
                xx,
                by + cover,
                xx + 80,
                by + cover,
                "REINFORCEMENT"
            )

        # Top bars

        top_qty = max(
            2,
            min(
                main_qty,
                4
            )
        )

        for i in range(
            top_qty
        ):

            xx = (
                bx +
                cover +
                80 +
                i *
                (
                    (
                        beam_span -
                        2 * cover -
                        160
                    )
                    /
                    max(
                        top_qty - 1,
                        1
                    )
                )
            )

            add_line(
                msp,
                xx,
                by + b_depth - cover,
                xx + 80,
                by + b_depth - cover,
                "REINFORCEMENT"
            )

        # Stirrups

        stirrup_count = max(
            2,
            int(
                beam_span /
                stirrup_spacing
            )
        )

        for i in range(
            stirrup_count + 1
        ):

            xx = (
                bx +
                cover +
                i *
                (
                    (
                        beam_span -
                        2 * cover
                    )
                    /
                    max(
                        stirrup_count,
                        1
                    )
                )
            )

            add_rect(
                msp,
                xx - 15,
                by + cover,
                30,
                b_depth - 2 * cover,
                "STIRRUP"
            )

        add_dimension_horizontal(
            msp,
            bx,
            bx + beam_span,
            by,
            -500,
            f"{beam_span:.0f} mm"
        )

        add_dimension_vertical(
            msp,
            bx,
            by,
            by + b_depth,
            -500,
            f"{b_depth:.0f} mm"
        )

        add_text(
            msp,
            f"B1: {b_width:.0f}x{b_depth:.0f}",
            bx,
            by - 900,
            120,
            "SCHEDULE"
        )

        add_text(
            msp,
            f"Bottom: {main_qty}-{main_dia:.0f}Ø",
            bx,
            by - 1200,
            110,
            "REINFORCEMENT"
        )

        add_text(
            msp,
            f"Top: {top_qty}-{main_dia:.0f}Ø",
            bx,
            by - 1450,
            110,
            "REINFORCEMENT"
        )

        add_text(
            msp,
            f"Stirrups: {stirrup_dia:.0f}Ø @ {stirrup_spacing:.0f} c/c",
            bx,
            by - 1700,
            110,
            "STIRRUP"
        )

    # ========================================================
    # COLUMN DETAIL
    # ========================================================

    cx = 7500
    cy = 7500

    col_b = float(
        column.get(
            "Width",
            300
        )
    )

    col_d = float(
        column.get(
            "Depth",
            450
        )
    )

    col_bar_dia = float(
        column.get(
            "Bar Dia",
            16
        )
    )

    col_bar_qty = int(
        column.get(
            "Bar Qty",
            8
        )
    )

    tie_dia = float(
        column.get(
            "Tie Dia",
            8
        )
    )

    tie_spacing = float(
        column.get(
            "Tie Spacing",
            150
        )
    )

    if options.get(
        "column",
        True
    ):

        add_text(
            msp,
            "COLUMN REINFORCEMENT DETAIL",
            cx,
            cy + 2500,
            160,
            "TITLEBLOCK"
        )

        add_rect(
            msp,
            cx,
            cy,
            col_b,
            col_d,
            "COLUMN"
        )

        # Corner bars

        positions = [

            (
                cx + cover,
                cy + cover
            ),

            (
                cx + col_b - cover,
                cy + cover
            ),

            (
                cx + cover,
                cy + col_d - cover
            ),

            (
                cx + col_b - cover,
                cy + col_d - cover
            )
        ]

        for px, py in positions:

            add_circle(
                msp,
                px,
                py,
                col_bar_dia / 2,
                "REINFORCEMENT"
            )

        # Intermediate bars

        if col_bar_qty > 4:

            remaining = col_bar_qty - 4

            for i in range(
                remaining
            ):

                px = (
                    cx +
                    cover +
                    (
                        i + 1
                    ) *
                    (
                        col_b -
                        2 * cover
                    ) /
                    (
                        remaining + 1
                    )
                )

                add_circle(
                    msp,
                    px,
                    cy + cover,
                    col_bar_dia / 2,
                    "REINFORCEMENT"
                )

                add_circle(
                    msp,
                    px,
                    cy + col_d - cover,
                    col_bar_dia / 2,
                    "REINFORCEMENT"
                )

        # Tie rectangle

        add_rect(
            msp,
            cx + cover,
            cy + cover,
            col_b - 2 * cover,
            col_d - 2 * cover,
            "STIRRUP"
        )

        add_dimension_horizontal(
            msp,
            cx,
            cx + col_b,
            cy,
            -500,
            f"{col_b:.0f} mm"
        )

        add_dimension_vertical(
            msp,
            cx,
            cy,
            cy + col_d,
            -500,
            f"{col_d:.0f} mm"
        )

        add_text(
            msp,
            f"C1: {col_b:.0f}x{col_d:.0f}",
            cx,
            cy - 900,
            120,
            "SCHEDULE"
        )

        add_text(
            msp,
            f"Longitudinal: {col_bar_qty}-{col_bar_dia:.0f}Ø",
            cx,
            cy - 1200,
            110,
            "REINFORCEMENT"
        )

        add_text(
            msp,
            f"Ties: {tie_dia:.0f}Ø @ {tie_spacing:.0f} c/c",
            cx,
            cy - 1450,
            110,
            "STIRRUP"
        )

    # ========================================================
    # FOOTING DETAIL
    # ========================================================

    fx = 0
    fy = 1500

    footing_L = float(
        foundation.get(
            "Length",
            2000
        )
    )

    footing_B = float(
        foundation.get(
            "Width",
            2000
        )
    )

    footing_D = float(
        foundation.get(
            "Depth",
            450
        )
    )

    footing_bar_dia = float(
        foundation.get(
            "Bar Dia",
            12
        )
    )

    footing_spacing = float(
        foundation.get(
            "Spacing",
            150
        )
    )

    if options.get(
        "footing",
        True
    ):

        add_text(
            msp,
            "ISOLATED FOOTING REINFORCEMENT",
            fx,
            fy + footing_B + 1600,
            160,
            "TITLEBLOCK"
        )

        add_rect(
            msp,
            fx,
            fy,
            footing_L,
            footing_B,
            "FOUNDATION"
        )

        # X reinforcement

        count_x = max(
            2,
            int(
                footing_B /
                footing_spacing
            )
        )

        for i in range(
            count_x + 1
        ):

            yy = (
                fy +
                100 +
                i *
                (
                    (
                        footing_B -
                        200
                    )
                    /
                    max(
                        count_x,
                        1
                    )
                )
            )

            add_line(
                msp,
                fx + 100,
                yy,
                fx + footing_L - 100,
                yy,
                "REINFORCEMENT"
            )

        # Y reinforcement

        count_y = max(
            2,
            int(
                footing_L /
                footing_spacing
            )
        )

        for i in range(
            count_y + 1
        ):

            xx = (
                fx +
                100 +
                i *
                (
                    (
                        footing_L -
                        200
                    )
                    /
                    max(
                        count_y,
                        1
                    )
                )
            )

            add_line(
                msp,
                xx,
                fy + 100,
                xx,
                fy + footing_B - 100,
                "REINFORCEMENT"
            )

        # Column at center

        add_rect(
            msp,
            fx +
            footing_L / 2 -
            150,
            fy +
            footing_B / 2 -
            150,
            300,
            300,
            "COLUMN"
        )

        add_dimension_horizontal(
            msp,
            fx,
            fx + footing_L,
            fy,
            -500,
            f"{footing_L:.0f} mm"
        )

        add_dimension_vertical(
            msp,
            fx,
            fy,
            fy + footing_B,
            -500,
            f"{footing_B:.0f} mm"
        )

        add_text(
            msp,
            f"F1: {footing_L:.0f}x{footing_B:.0f}x{footing_D:.0f}",
            fx,
            fy - 900,
            120,
            "SCHEDULE"
        )

        add_text(
            msp,
            f"Bottom: {footing_bar_dia:.0f}Ø @ {footing_spacing:.0f} c/c BOTH WAYS",
            fx,
            fy - 1200,
            110,
            "REINFORCEMENT"
        )

    # ========================================================
    # SLAB DETAIL
    # ========================================================

    sx = 7500
    sy = 1500

    slab_Lx = float(
        slab.get(
            "Lx",
            4000
        )
    )

    slab_Ly = float(
        slab.get(
            "Ly",
            5000
        )
    )

    slab_t = float(
        slab.get(
            "Thickness",
            125
        )
    )

    slab_bar = float(
        slab.get(
            "Bar Dia",
            10
        )
    )

    slab_spacing = float(
        slab.get(
            "Spacing",
            150
        )
    )

    if options.get(
        "slab",
        True
    ):

        add_text(
            msp,
            "SLAB REINFORCEMENT LAYOUT",
            sx,
            sy + slab_Ly + 1200,
            160,
            "TITLEBLOCK"
        )

        add_rect(
            msp,
            sx,
            sy,
            slab_Lx,
            slab_Ly,
            "SLAB"
        )

        # Main reinforcement

        count = max(
            2,
            int(
                slab_Ly /
                slab_spacing
            )
        )

        for i in range(
            count + 1
        ):

            yy = (
                sy +
                i *
                (
                    slab_Ly /
                    max(
                        count,
                        1
                    )
                )
            )

            add_line(
                msp,
                sx + 80,
                yy,
                sx + slab_Lx - 80,
                yy,
                "REINFORCEMENT"
            )

        # Distribution

        count_y = max(
            2,
            int(
                slab_Lx /
                slab_spacing
            )
        )

        for i in range(
            count_y + 1
        ):

            xx = (
                sx +
                i *
                (
                    slab_Lx /
                    max(
                        count_y,
                        1
                    )
                )
            )

            add_line(
                msp,
                xx,
                sy + 80,
                xx,
                sy + slab_Ly - 80,
                "REINFORCEMENT"
            )

        add_dimension_horizontal(
            msp,
            sx,
            sx + slab_Lx,
            sy,
            -500,
            f"{slab_Lx:.0f} mm"
        )

        add_dimension_vertical(
            msp,
            sx,
            sy,
            sy + slab_Ly,
            -500,
            f"{slab_Ly:.0f} mm"
        )

        add_text(
            msp,
            f"SLAB t = {slab_t:.0f} mm",
            sx,
            sy - 900,
            120,
            "SCHEDULE"
        )

        add_text(
            msp,
            f"Main: {slab_bar:.0f}Ø @ {slab_spacing:.0f} c/c",
            sx,
            sy - 1200,
            110,
            "REINFORCEMENT"
        )

        add_text(
            msp,
            f"Distribution: {slab_bar:.0f}Ø @ {slab_spacing:.0f} c/c",
            sx,
            sy - 1450,
            110,
            "REINFORCEMENT"
        )

    # ========================================================
    # BBS / BAR MARKS
    # ========================================================

    if options.get(
        "bbs",
        True
    ):

        bx = 11500
        by = 7500

        add_text(
            msp,
            "BAR BENDING / BAR MARK SUMMARY",
            bx,
            by + 1800,
            160,
            "TITLEBLOCK"
        )

        rows = [

            (
                "B1",
                "Beam Bottom",
                main_qty,
                main_dia,
                beam_span
            ),

            (
                "B2",
                "Beam Stirrups",
                int(
                    beam_span /
                    max(
                        stirrup_spacing,
                        1
                    )
                ) + 1,
                stirrup_dia,
                (
                    2 *
                    (
                        b_width +
                        b_depth
                    )
                )
            ),

            (
                "C1",
                "Column Bars",
                col_bar_qty,
                col_bar_dia,
                3000
            ),

            (
                "C2",
                "Column Ties",
                20,
                tie_dia,
                1400
            ),

            (
                "F1",
                "Footing Bars X",
                count_x,
                footing_bar_dia,
                footing_L
            ),

            (
                "F2",
                "Footing Bars Y",
                count_y,
                footing_bar_dia,
                footing_B
            ),

            (
                "S1",
                "Slab Main",
                count,
                slab_bar,
                slab_Lx
            )
        ]

        y = by + 1300

        headers = [
            "MARK",
            "DESCRIPTION",
            "QTY",
            "DIA",
            "LENGTH"
        ]

        for i, header in enumerate(
            headers
        ):

            add_text(
                msp,
                header,
                bx + i * 900,
                y,
                100,
                "SCHEDULE"
            )

        y -= 300

        for row in rows:

            for i, value in enumerate(
                row
            ):

                add_text(
                    msp,
                    value,
                    bx + i * 900,
                    y,
                    90,
                    "BBS"
                )

            y -= 250

    # ========================================================
    # GENERAL NOTES
    # ========================================================

    nx = 11500
    ny = 3000

    notes = [

        "GENERAL REINFORCEMENT NOTES",

        "1. All dimensions are in mm unless noted.",

        "2. Reinforcement shown is automated preliminary detailing.",

        "3. Verify bar development length and anchorage.",

        "4. Verify lap locations before construction.",

        "5. Stirrups / ties shall have proper hooks and anchorage.",

        "6. Clear cover shall comply with approved design.",

        "7. Reinforcement shall comply with IS 456 / IS 13920 as applicable.",

        "8. Final detailing shall be checked by structural engineer.",

        "9. Do not scale drawing for construction dimensions.",

        "10. Architecture and structural coordination is mandatory.",

        "11. This drawing is not a construction issue drawing until approved."
    ]

    for i, note in enumerate(
        notes
    ):

        add_text(
            msp,
            note,
            nx,
            ny - i * 300,
            110 if i else 150,
            "STRUCTURAL-NOTES"
        )

    # ========================================================
    # SAVE
    # ========================================================

    stream = io.StringIO()

    doc.write(
        stream
    )

    return stream.getvalue().encode(
        "utf-8"
    )


# ============================================================
# HEADER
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
    "🗂️ BUILD 16 — Auto DXF",
    "🧲 BUILD 17 — Detailing DXF"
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

    p = st.session_state.project

    c1, c2 = st.columns(2)

    with c1:

        project_name = st.text_input(
            "Project Name",
            p.get(
                "Project Name",
                ""
            )
        )

        client = st.text_input(
            "Client",
            p.get(
                "Client",
                ""
            )
        )

        location = st.text_input(
            "Location",
            p.get(
                "Location",
                "Varanasi"
            )
        )

        use = st.selectbox(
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
                p.get(
                    "Number of Storeys",
                    2
                )
            )
        )

        floor_height = st.number_input(
            "Floor Height (m)",
            2.0,
            10.0,
            float(
                p.get(
                    "Typical Floor Height",
                    3.0
                )
            )
        )

    with c2:

        height = st.number_input(
            "Building Height (m)",
            1.0,
            500.0,
            float(
                p.get(
                    "Approx. Building Height",
                    6.0
                )
            )
        )

        concrete = st.selectbox(
            "Concrete",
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
            "Steel",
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

        sbc = st.number_input(
            "SBC kN/m²",
            25.0,
            2000.0,
            float(
                p.get(
                    "Assumed SBC",
                    150
                )
            )
        )

        water = st.number_input(
            "Water Table Depth m",
            0.0,
            100.0,
            float(
                p.get(
                    "Water Table Depth",
                    5
                )
            )
        )

        zone = st.selectbox(
            "Seismic Zone",
            [
                "II",
                "III",
                "IV",
                "V"
            ]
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
                use,

            "Number of Storeys":
                storeys,

            "Typical Floor Height":
                floor_height,

            "Approx. Building Height":
                height,

            "Concrete Grade":
                concrete,

            "Reinforcement Grade":
                steel,

            "Assumed SBC":
                sbc,

            "Water Table Depth":
                water,

            "Seismic Zone":
                zone,

            "Foundation Type":
                foundation,

            "Structural System":
                "RCC Moment Resisting Frame"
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
                "Concrete":
                    [
                        "M20",
                        "M25",
                        "M30",
                        "M35",
                        "M40",
                        "M45",
                        "M50"
                    ],

                "fck MPa":
                    [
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
                "Steel":
                    [
                        "Fe415",
                        "Fe415D",
                        "Fe500",
                        "Fe500D",
                        "Fe550",
                        "Fe550D",
                        "Fe600"
                    ],

                "fy MPa":
                    [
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

    d = st.number_input(
        "Bar Diameter",
        6,
        50,
        16
    )

    st.metric(
        "Bar Area",
        f"{bar_area(d):.2f} mm²"
    )

    st.metric(
        "Unit Weight",
        f"{bar_weight(d):.3f} kg/m"
    )


# ============================================================
# LOAD ENGINE
# ============================================================

elif module == "⚖️ Load Engine":

    st.header(
        "⚖️ Load Engine"
    )

    t = st.number_input(
        "Slab Thickness mm",
        75,
        500,
        125
    )

    finish = st.number_input(
        "Floor Finish kN/m²",
        0.0,
        5.0,
        1.0
    )

    ceiling = st.number_input(
        "Ceiling / Plaster kN/m²",
        0.0,
        3.0,
        0.5
    )

    live = st.number_input(
        "Live Load kN/m²",
        0.5,
        20.0,
        2.0
    )

    slab_sw = (
        25 *
        t /
        1000
    )

    dl = (
        slab_sw +
        finish +
        ceiling
    )

    total = dl + live

    result = {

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

    st.session_state.load_data = {
        "loads": result
    }

    st.dataframe(
        pd.DataFrame(
            result.items(),
            columns=[
                "Load",
                "kN/m²"
            ]
        ),
        use_container_width=True
    )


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
        "X Grid Spacing m",
        2.0,
        20.0,
        4.0
    )

    sy = st.number_input(
        "Y Grid Spacing m",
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

    fh = st.number_input(
        "Floor Height m",
        2.0,
        8.0,
        3.0
    )

    cb = st.number_input(
        "Column Width mm",
        150,
        1000,
        300
    )

    cd = st.number_input(
        "Column Depth mm",
        150,
        1000,
        450
    )

    bb = st.number_input(
        "Beam Width mm",
        150,
        800,
        230
    )

    bd = st.number_input(
        "Beam Depth mm",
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
                        "z": level * fh,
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
                        "j": nj
                    }
                )

                eid += 1

    for level in range(
        1,
        ns + 1
    ):

        off = level * npl

        for j in range(ny):

            for i in range(nx - 1):

                beams.append(
                    {
                        "id": eid,
                        "i":
                            off +
                            j * nx +
                            i +
                            1,

                        "j":
                            off +
                            j * nx +
                            i +
                            2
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
                        "i":
                            off +
                            j * nx +
                            i +
                            1,

                        "j":
                            off +
                            (j + 1) *
                            nx +
                            i +
                            1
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

        "nodes":
            nodes,

        "columns":
            columns,

        "beams":
            beams,

        "slabs":
            slabs,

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
        f"{len(nodes)} nodes | "
        f"{len(columns)} columns | "
        f"{len(beams)} beams | "
        f"{len(slabs)} slabs"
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

        loads = (
            st.session_state
            .load_data
            .get(
                "loads",
                {}
            )
        )

        w = loads.get(
            "DL + LL",
            3.0
        )

        span = 4.0

        if model.get(
            "beams"
        ):

            b = model["beams"][0]

            ni = model["nodes"][
                b["i"] - 1
            ]

            nj = model["nodes"][
                b["j"] - 1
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

        line_load = w * span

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

        st.session_state.analysis_results = {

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

        st.dataframe(
            pd.DataFrame(
                st.session_state
                .analysis_results
                .items(),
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
        "Beam Width mm",
        150,
        1000,
        230
    )

    D = st.number_input(
        "Beam Depth mm",
        200,
        1500,
        450
    )

    cover = st.number_input(
        "Cover mm",
        20,
        75,
        30
    )

    Mu = st.number_input(
        "Mu kN-m",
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

    fy = 500.0

    d = D - cover - 16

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

    st.session_state.beam_design = {

        "Beam Width":
            b,

        "Beam Depth":
            D,

        "Cover":
            cover,

        "Mu":
            Mu,

        "Ast Required":
            Ast,

        "Ast Provided":
            provided,

        "Main Bar Qty":
            n,

        "Main Bar Dia":
            dia,

        "Beam Span":
            st.session_state
            .analysis_results
            .get(
                "Beam Span",
                4000
            )
    }

    st.dataframe(
        pd.DataFrame(
            st.session_state
            .beam_design
            .items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )


# ============================================================
# SLAB DESIGN
# ============================================================

elif module == "🟦 RCC Slab Design":

    st.header(
        "🟦 RCC Slab Design"
    )

    Lx = st.number_input(
        "Lx mm",
        1000,
        15000,
        4000
    )

    Ly = st.number_input(
        "Ly mm",
        1000,
        20000,
        5000
    )

    thickness = st.number_input(
        "Slab Thickness mm",
        80,
        500,
        125
    )

    bar = st.number_input(
        "Trial Bar Diameter",
        8,
        20,
        10
    )

    spacing = st.number_input(
        "Spacing mm",
        75,
        300,
        150
    )

    st.session_state.slab_design = {

        "Lx":
            Lx,

        "Ly":
            Ly,

        "Thickness":
            thickness,

        "Bar Dia":
            bar,

        "Spacing":
            spacing,

        "Type":
            "One-way"
            if Ly / Lx >= 2
            else "Two-way"
    }

    st.dataframe(
        pd.DataFrame(
            st.session_state
            .slab_design
            .items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )


# ============================================================
# COLUMN DESIGN
# ============================================================

elif module == "🟥 RCC Column Design":

    st.header(
        "🟥 RCC Column Design"
    )

    b = st.number_input(
        "Column Width mm",
        150,
        1500,
        300
    )

    D = st.number_input(
        "Column Depth mm",
        150,
        1500,
        450
    )

    Pu = st.number_input(
        "Pu kN",
        0.0,
        20000.0,
        500.0
    )

    bar_dia = st.number_input(
        "Longitudinal Bar",
        12,
        32,
        16
    )

    bar_qty = st.number_input(
        "Number of Bars",
        4,
        32,
        8
    )

    tie_dia = st.number_input(
        "Tie Diameter",
        6,
        16,
        8
    )

    tie_spacing = st.number_input(
        "Tie Spacing",
        75,
        300,
        150
    )

    st.session_state.column_design = {

        "Width":
            b,

        "Depth":
            D,

        "Pu":
            Pu,

        "Bar Dia":
            bar_dia,

        "Bar Qty":
            bar_qty,

        "Tie Dia":
            tie_dia,

        "Tie Spacing":
            tie_spacing
    }

    st.dataframe(
        pd.DataFrame(
            st.session_state
            .column_design
            .items(),
            columns=[
                "Parameter",
                "Value"
            ]
        ),
        use_container_width=True
    )


# ============================================================
# FOUNDATION DESIGN
# ============================================================

elif module == "⬛ Foundation Design":

    st.header(
        "⬛ Foundation Design"
    )

    L = st.number_input(
        "Footing Length mm",
        500,
        10000,
        2000
    )

    B = st.number_input(
        "Footing Width mm",
        500,
        10000,
        2000
    )

    D = st.number_input(
        "Footing Depth mm",
        250,
        1500,
        450
    )

    bar = st.number_input(
        "Footing Bar Dia",
        8,
        25,
        12
    )

    spacing = st.number_input(
        "Footing Bar Spacing",
        75,
        300,
        150
    )

    st.session_state.foundation_design = {

        "Length":
            L,

        "Width":
            B,

        "Depth":
            D,

        "Bar Dia":
            bar,

        "Spacing":
            spacing
    }

    st.dataframe(
        pd.DataFrame(
            st.session_state
            .foundation_design
            .items(),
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

        "Full FEM":
            False,

        "P-Delta":
            False,

        "Engineer Approval":
            False
    }

    st.dataframe(
        pd.DataFrame(
            [
                [
                    key,
                    "PASS"
                    if value
                    else "REVIEW"
                ]
                for key, value
                in checks.items()
            ],
            columns=[
                "Check",
                "Status"
            ]
        ),
        use_container_width=True
    )

    st.warning(
        "Automated preliminary QC only."
    )


# ============================================================
# DRAWINGS
# ============================================================

elif module == "📏 Structural Drawings":

    st.header(
        "📏 Structural Drawings"
    )

    st.dataframe(
        pd.DataFrame(
            {
                "Drawing": [

                    "Grid Layout",
                    "Column Layout",
                    "Beam Layout",
                    "Foundation Layout",
                    "Column Schedule",
                    "Beam Schedule",
                    "Footing Schedule",
                    "Slab Reinforcement",
                    "Sections",
                    "Notes",
                    "DXF"
                ]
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

    rows = []

    bd = st.session_state.beam_design

    if bd:

        rows.append(
            {
                "Mark":
                    "B1",

                "Element":
                    "Beam Bottom",

                "Dia":
                    bd.get(
                        "Main Bar Dia",
                        16
                    ),

                "Qty":
                    bd.get(
                        "Main Bar Qty",
                        4
                    ),

                "Length":
                    bd.get(
                        "Beam Span",
                        4000
                    )
            }
        )

    cd = st.session_state.column_design

    if cd:

        rows.append(
            {
                "Mark":
                    "C1",

                "Element":
                    "Column",

                "Dia":
                    cd.get(
                        "Bar Dia",
                        16
                    ),

                "Qty":
                    cd.get(
                        "Bar Qty",
                        8
                    ),

                "Length":
                    3000
            }
        )

    fd = st.session_state.foundation_design

    if fd:

        rows.append(
            {
                "Mark":
                    "F1",

                "Element":
                    "Footing",

                "Dia":
                    fd.get(
                        "Bar Dia",
                        12
                    ),

                "Qty":
                    int(
                        fd.get(
                            "Width",
                            2000
                        ) /
                        fd.get(
                            "Spacing",
                            150
                        )
                    ),

                "Length":
                    fd.get(
                        "Length",
                        2000
                    )
            }
        )

    st.session_state.bbs_data = rows

    if rows:

        df = pd.DataFrame(
            rows
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download BBS CSV",
            df.to_csv(
                index=False
            ),
            file_name=
            "RAZA_BBS_BUILD17.csv",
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
        "RCC Quantity m³",
        0.0,
        100000.0,
        20.0
    )

    steel_qty = 0.0

    for row in (
        st.session_state.bbs_data
    ):

        steel_qty += (
            row.get(
                "Qty",
                0
            ) *
            row.get(
                "Length",
                0
            ) /
            1000 *
            bar_weight(
                row.get(
                    "Dia",
                    12
                )
            )
        )

    st.session_state.boq_data = {

        "RCC Quantity m3":
            rcc,

        "Steel Quantity kg":
            steel_qty
    }

    st.dataframe(
        pd.DataFrame(
            st.session_state
            .boq_data
            .items(),
            columns=[
                "Item",
                "Quantity"
            ]
        ),
        use_container_width=True
    )


# ============================================================
# FINAL REPORT
# ============================================================

elif module == "📑 Final Structural Report":

    st.header(
        "📑 Final Structural Report"
    )

    report = {

        "Project":
            st.session_state.project,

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
        "📄 Download PDF",
        pdf,
        file_name=
        "RAZA_Final_Report_BUILD17.pdf",
        mime="application/pdf"
    )


# ============================================================
# BUILD 16 DXF
# ============================================================

elif module == "🗂️ BUILD 16 — Auto DXF":

    st.header(
        "🗂️ BUILD 16 — Auto DXF"
    )

    if not DXF_AVAILABLE:

        st.error(
            "ezdxf is not installed."
        )

    elif not st.session_state.structural_model:

        st.warning(
            "Create Structural Model first."
        )

    else:

        st.success(
            "BUILD 16 DXF engine is available."
        )

        st.info(
            "Use BUILD 17 for detailed reinforcement "
            "drawings."
        )


# ============================================================
# BUILD 17
# ============================================================

elif module == "🧲 BUILD 17 — Detailing DXF":

    st.header(
        "🧲 BUILD 17 — Reinforcement Detailing + DXF"
    )

    st.success(
        "Professional reinforcement detailing engine"
    )

    if not DXF_AVAILABLE:

        st.error(
            "❌ ezdxf is not available."
        )

        st.info(
            "Check requirements.txt and add: ezdxf"
        )

    else:

        st.subheader(
            "1. Drawing Components"
        )

        c1, c2 = st.columns(2)

        with c1:

            beam_on = st.checkbox(
                "🟩 Beam Reinforcement",
                True
            )

            column_on = st.checkbox(
                "🟥 Column Reinforcement",
                True
            )

            footing_on = st.checkbox(
                "⬛ Footing Reinforcement",
                True
            )

        with c2:

            slab_on = st.checkbox(
                "🟦 Slab Reinforcement",
                True
            )

            bbs_on = st.checkbox(
                "📋 Bar Marks / BBS",
                True
            )

            notes_on = st.checkbox(
                "📝 Structural Notes",
                True
            )

        st.subheader(
            "2. Design Data Preview"
        )

        data_preview = {

            "Beam":
                bool(
                    st.session_state
                    .beam_design
                ),

            "Slab":
                bool(
                    st.session_state
                    .slab_design
                ),

            "Column":
                bool(
                    st.session_state
                    .column_design
                ),

            "Foundation":
                bool(
                    st.session_state
                    .foundation_design
                )
        }

        st.dataframe(
            pd.DataFrame(
                [
                    [
                        key,
                        "Available"
                        if value
                        else "Not Available"
                    ]
                    for key, value
                    in data_preview.items()
                ],
                columns=[
                    "Design Module",
                    "Status"
                ]
            ),
            use_container_width=True
        )

        st.subheader(
            "3. Drawing Settings"
        )

        scale = st.selectbox(
            "Drawing Scale",
            [
                "1:20",
                "1:25",
                "1:50",
                "1:100"
            ],
            index=2
        )

        units = st.selectbox(
            "Drawing Units",
            [
                "mm",
                "m"
            ]
        )

        options = {

            "beam":
                beam_on,

            "column":
                column_on,

            "footing":
                footing_on,

            "slab":
                slab_on,

            "bbs":
                bbs_on,

            "notes":
                notes_on,

            "scale":
                scale,

            "units":
                units
        }

        if st.button(
            "🏗️ GENERATE BUILD 17 DETAILING DXF",
            type="primary"
        ):

            model = (
                st.session_state
                .structural_model
            )

            try:

                dxf = create_detailing_dxf(

                    st.session_state.project,

                    model,

                    st.session_state
                    .beam_design,

                    st.session_state
                    .slab_design,

                    st.session_state
                    .column_design,

                    st.session_state
                    .foundation_design,

                    options
                )

                st.session_state.detailing_data = {

                    "Generated":
                        True,

                    "Date":
                        datetime.now()
                        .strftime(
                            "%Y-%m-%d %H:%M:%S"
                        ),

                    "Scale":
                        scale,

                    "Units":
                        units,

                    "Layers": [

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
                        "TITLEBLOCK"
                    ]
                }

                st.success(
                    "✅ BUILD 17 DXF generated successfully."
                )

                st.download_button(
                    "📥 DOWNLOAD BUILD 17 DETAILING DXF",
                    dxf,
                    file_name=
                    "RAZA_REINFORCEMENT_DETAILING_BUILD17.dxf",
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

        if st.session_state.detailing_data:

            st.subheader(
                "Generated Drawing Status"
            )

            st.dataframe(
                pd.DataFrame(
                    [
                        [
                            "Generated",
                            st.session_state
                            .detailing_data
                            .get(
                                "Generated"
                            )
                        ],

                        [
                            "Date",
                            st.session_state
                            .detailing_data
                            .get(
                                "Date"
                            )
                        ],

                        [
                            "Scale",
                            st.session_state
                            .detailing_data
                            .get(
                                "Scale"
                            )
                        ],

                        [
                            "Units",
                            st.session_state
                            .detailing_data
                            .get(
                                "Units"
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
                            .detailing_data
                            .get(
                                "Layers",
                                []
                            )
                    }
                ),
                use_container_width=True
            )

            st.warning(
                "⚠️ BUILD 17 output is automated preliminary "
                "reinforcement detailing. Verify development "
                "length, anchorage, lap zones, seismic detailing, "
                "bar congestion, constructability and all design "
                "calculations before issuing for construction."
            )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "RAZA STRUCTURAL AUTOMATION | "
    "RAZA CONSULTANCY ASSOCIATES — SHIVPUR VARANASI | "
    "BUILD 17"
        )
