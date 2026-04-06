"""
Risk analysis page
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

def render_risk_analysis(df):
    """Render risk analysis page"""
    
    st.subheader("⚠️ Transaction Risk Analysis")
    
    # Risk score distribution
    col1, col2 = st.columns(2)
    
    with col1:
        fig_risk_dist = px.histogram(
            df,
            x='risk_score',
            nbins=30,
            title="Risk Score Distribution",
            labels={'risk_score': 'Risk Score', 'count': 'Number of Transactions'},
            color_discrete_sequence=['#FF6B6B'],
            marginal='box'
        )
        fig_risk_dist.add_vline(x=70, line_dash="dash", line_color="red", 
                               annotation_text="High Risk Threshold")
        fig_risk_dist.add_vline(x=40, line_dash="dash", line_color="orange",
                               annotation_text="Medium Risk Threshold")
        st.plotly_chart(fig_risk_dist, use_container_width=True)
    
    with col2:
        # Risk by category
        risk_by_category = df.groupby('risk_category').size()
        fig_risk_pie = px.pie(
            values=risk_by_category.values,
            names=risk_by_category.index,
            title="Risk Category Distribution",
            color_discrete_sequence=px.colors.sequential.Reds_r,
            hole=0.3
        )
        st.plotly_chart(fig_risk_pie, use_container_width=True)
    
    # Risk factors analysis
    st.subheader("Risk Factors Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Risk by amount category
        risk_by_amount = df.groupby('amount_category')['risk_score'].mean().sort_values()
        fig_amount_risk = px.bar(
            x=risk_by_amount.values,
            y=risk_by_amount.index,
            orientation='h',
            title="Average Risk Score by Amount Category",
            labels={'x': 'Average Risk Score', 'y': 'Amount Category'},
            color=risk_by_amount.values,
            color_continuous_scale='RdYlGn_r'
        )
        st.plotly_chart(fig_amount_risk, use_container_width=True)
    
    with col2:
        # Risk by card type
        risk_by_card = df.groupby('card_type')['risk_score'].mean().sort_values()
        fig_card_risk = px.bar(
            x=risk_by_card.values,
            y=risk_by_card.index,
            orientation='h',
            title="Average Risk Score by Card Type",
            labels={'x': 'Average Risk Score', 'y': 'Card Type'},
            color=risk_by_card.values,
            color_continuous_scale='RdYlGn_r'
        )
        st.plotly_chart(fig_card_risk, use_container_width=True)
    
    with col3:
        # Risk by time of day
        risk_by_time = df.groupby('time_of_day')['risk_score'].mean().sort_values()
        fig_time_risk = px.bar(
            x=risk_by_time.values,
            y=risk_by_time.index,
            orientation='h',
            title="Average Risk Score by Time of Day",
            labels={'x': 'Average Risk Score', 'y': 'Time of Day'},
            color=risk_by_time.values,
            color_continuous_scale='RdYlGn_r'
        )
        st.plotly_chart(fig_time_risk, use_container_width=True)
    
    # High risk transaction patterns
    st.subheader("High-Risk Transaction Patterns")
    
    high_risk_df = df[df['risk_score'] > 70]
    
    if len(high_risk_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            # High risk by merchant
            high_risk_merchants = high_risk_df['merchant_category'].value_counts().head(10)
            fig_high_risk_merch = px.bar(
                x=high_risk_merchants.values,
                y=high_risk_merchants.index,
                orientation='h',
                title="High-Risk Transactions by Merchant Category",
                labels={'x': 'Number of High-Risk Transactions', 'y': 'Merchant Category'},
                color=high_risk_merchants.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_high_risk_merch, use_container_width=True)
        
        with col2:
            # High risk by city
            high_risk_cities = high_risk_df['city'].value_counts().head(10)
            fig_high_risk_cities = px.bar(
                x=high_risk_cities.values,
                y=high_risk_cities.index,
                orientation='h',
                title="High-Risk Transactions by City",
                labels={'x': 'Number of High-Risk Transactions', 'y': 'City'},
                color=high_risk_cities.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_high_risk_cities, use_container_width=True)
        
        # Heatmap of risk factors
        st.subheader("Risk Factor Correlation Matrix")
        
        # Select numerical columns for correlation
        numerical_cols = ['amount', 'risk_score', 'customer_age']
        correlation_matrix = df[numerical_cols].corr()
        
        fig_corr = px.imshow(
            correlation_matrix,
            text_auto=True,
            title="Correlation Between Risk Factors",
            color_continuous_scale='RdBu_r',
            aspect='auto'
        )
        st.plotly_chart(fig_corr, use_container_width=True)
    
    else:
        st.info("No high-risk transactions found in the selected period.")