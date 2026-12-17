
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
    "graphical_drawings", "cad_drawings", "architecture_extraction", "architecture_intelligence", "master_workflow",
]

for key in STATE_KEYS:
    if key not in st.session_state:
        st.session_state[key] = {}

def safe_float(value, default=0.0):
    try:
