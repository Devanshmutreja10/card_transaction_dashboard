# test_dashboard.py
import streamlit as st

st.set_page_config(page_title="Test Dashboard", page_icon="✅")

st.title("Test Dashboard")
st.write("If you can see this, Streamlit is working correctly!")

# Check imports
try:
    import pandas as pd
    st.success("✓ Pandas imported successfully")
except Exception as e:
    st.error(f"✗ Pandas import error: {e}")

try:
    import plotly.express as px
    st.success("✓ Plotly imported successfully")
except Exception as e:
    st.error(f"✗ Plotly import error: {e}")

# Simple plot
import pandas as pd
import numpy as np

data = pd.DataFrame({
    'x': np.arange(10),
    'y': np.random.randn(10)
})
st.line_chart(data.set_index('x'))

st.info("If you can see this chart, everything is working!")