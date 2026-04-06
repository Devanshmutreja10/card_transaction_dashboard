"""
Sidebar component with filters
"""
import streamlit as st
import pandas as pd

def render_sidebar(df):
    """Render sidebar with filters"""
    st.sidebar.header("🎛️ Dashboard Controls")
    
    # Data refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 Filters")
    
    # Date range filter
    min_date = pd.to_datetime(df['timestamp']).min().date()
    max_date = pd.to_datetime(df['timestamp']).max().date()
    
    date_range = st.sidebar.date_input(
        "Date Range",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    # Bank filter
    banks = ['All'] + sorted(df['bank_name'].unique())
    selected_bank = st.sidebar.selectbox("Select Bank", banks)
    
    # Status filter
    statuses = ['All'] + sorted(df['transaction_status'].unique())
    selected_status = st.sidebar.selectbox("Transaction Status", statuses)
    
    # Card type filter
    card_types = ['All'] + sorted(df['card_type'].unique())
    selected_card_type = st.sidebar.selectbox("Card Type", card_types)
    
    # Risk threshold
    risk_threshold = st.sidebar.slider(
        "Minimum Risk Score", 
        0, 100, 0,
        help="Filter transactions by minimum risk score"
    )
    
    # Additional filters (collapsible)
    with st.sidebar.expander("Advanced Filters"):
        # Merchant category
        merchant_cats = ['All'] + sorted(df['merchant_category'].unique())
        selected_merchant = st.selectbox("Merchant Category", merchant_cats)
        
        # City
        cities = ['All'] + sorted(df['city'].unique())
        selected_city = st.selectbox("City", cities)
        
        # Customer segment
        segments = ['All'] + sorted(df['customer_segment'].unique())
        selected_segment = st.selectbox("Customer Segment", segments)
    
    # Download button
    st.sidebar.markdown("---")
    if st.sidebar.button("📥 Download Filtered Data"):
        csv = df.to_csv(index=False)
        st.sidebar.download_button(
            label="Click to Download CSV",
            data=csv,
            file_name=f"transaction_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    return {
        'date_range': date_range,
        'bank': selected_bank,
        'status': selected_status,
        'card_type': selected_card_type,
        'risk_threshold': risk_threshold,
        'merchant_category': selected_merchant,
        'city': selected_city,
        'customer_segment': selected_segment
    }