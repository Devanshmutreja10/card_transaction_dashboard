"""
KPI cards component
"""
import streamlit as st
import pandas as pd

def render_kpi_cards(df):
    """Render KPI metrics in cards"""
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        total_transactions = len(df)
        st.metric(
            "Total Transactions", 
            f"{total_transactions:,}",
            delta=None,
            help="Total number of transactions in selected period"
        )
    
    with col2:
        total_volume = df['amount'].sum()
        st.metric(
            "Total Volume", 
            f"₹{total_volume:,.0f}",
            help="Total transaction volume in INR"
        )
    
    with col3:
        avg_amount = df['amount'].mean()
        st.metric(
            "Average Amount", 
            f"₹{avg_amount:,.0f}",
            delta=None,
            help="Average transaction amount"
        )
    
    with col4:
        auth_rate = (df['transaction_status'] == 'Authorized').mean() * 100
        st.metric(
            "Authorization Rate", 
            f"{auth_rate:.1f}%",
            delta=f"{auth_rate - 95:.1f}%" if auth_rate != 95 else None,
            delta_color="normal",
            help="Percentage of successfully authorized transactions"
        )
    
    with col5:
        decline_rate = (df['transaction_status'] == 'Declined').mean() * 100
        st.metric(
            "Decline Rate", 
            f"{decline_rate:.1f}%",
            delta=f"-{decline_rate:.1f}%" if decline_rate > 0 else None,
            delta_color="inverse",
            help="Percentage of declined transactions"
        )
    
    with col6:
        high_risk_rate = (df['risk_score'] > 70).mean() * 100
        st.metric(
            "High Risk Rate", 
            f"{high_risk_rate:.1f}%",
            delta=f"+{high_risk_rate - 10:.1f}%" if high_risk_rate > 10 else None,
            delta_color="inverse",
            help="Percentage of high-risk transactions"
        )