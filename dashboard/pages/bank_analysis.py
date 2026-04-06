"""
Bank-specific analysis page
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_bank_analysis(df):
    """Render bank analysis page"""
    
    st.subheader("🏦 Bank Performance Analytics")
    
    # Bank comparison metrics
    bank_metrics = df.groupby('bank_name').agg({
        'amount': ['sum', 'mean', 'count'],
        'transaction_status': lambda x: (x == 'Authorized').mean() * 100,
        'risk_score': 'mean'
    }).round(2)
    
    bank_metrics.columns = ['Total Volume', 'Average Amount', 'Transaction Count', 
                           'Authorization Rate (%)', 'Average Risk Score']
    bank_metrics = bank_metrics.sort_values('Total Volume', ascending=False)
    
    # Top banks by volume
    col1, col2 = st.columns(2)
    
    with col1:
        fig_top_banks = px.bar(
            x=bank_metrics.head(10)['Total Volume'],
            y=bank_metrics.head(10).index,
            orientation='h',
            title="Top 10 Banks by Transaction Volume",
            labels={'x': 'Volume (₹)', 'y': 'Bank Name'},
            color=bank_metrics.head(10)['Total Volume'],
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig_top_banks, use_container_width=True)
    
    with col2:
        # Bank performance comparison
        performance_df = bank_metrics.head(10)[['Authorization Rate (%)', 'Average Risk Score']].reset_index()
        fig_performance = go.Figure()
        fig_performance.add_trace(go.Bar(
            name='Authorization Rate (%)',
            x=performance_df['bank_name'],
            y=performance_df['Authorization Rate (%)'],
            marker_color='lightgreen'
        ))
        fig_performance.add_trace(go.Bar(
            name='Average Risk Score',
            x=performance_df['bank_name'],
            y=performance_df['Average Risk Score'],
            marker_color='coral'
        ))
        fig_performance.update_layout(
            title="Bank Performance Metrics",
            xaxis_title="Bank Name",
            yaxis_title="Percentage / Score",
            barmode='group',
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig_performance, use_container_width=True)
    
    # Bank-wise detailed analysis
    st.subheader("Detailed Bank Analysis")
    
    selected_bank_detail = st.selectbox(
        "Select Bank for Detailed Analysis",
        options=['All'] + sorted(df['bank_name'].unique())
    )
    
    if selected_bank_detail != 'All':
        bank_df = df[df['bank_name'] == selected_bank_detail]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Transactions", f"{len(bank_df):,}")
        with col2:
            st.metric("Total Volume", f"₹{bank_df['amount'].sum():,.2f}")
        with col3:
            auth_rate = (bank_df['transaction_status'] == 'Authorized').mean() * 100
            st.metric("Authorization Rate", f"{auth_rate:.1f}%")
        
        # Bank-specific charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Transaction status for selected bank
            status_dist = bank_df['transaction_status'].value_counts()
            fig_status = px.pie(
                values=status_dist.values,
                names=status_dist.index,
                title=f"Transaction Status - {selected_bank_detail}",
                hole=0.3
            )
            st.plotly_chart(fig_status, use_container_width=True)
        
        with col2:
            # Card type distribution
            card_dist = bank_df['card_type'].value_counts()
            fig_cards = px.pie(
                values=card_dist.values,
                names=card_dist.index,
                title=f"Card Type Distribution - {selected_bank_detail}",
                hole=0.3
            )
            st.plotly_chart(fig_cards, use_container_width=True)
        
        # Risk profile for selected bank
        fig_risk = px.histogram(
            bank_df,
            x='risk_score',
            nbins=20,
            title=f"Risk Score Distribution - {selected_bank_detail}",
            labels={'risk_score': 'Risk Score', 'count': 'Number of Transactions'},
            color_discrete_sequence=['#FF9999']
        )
        st.plotly_chart(fig_risk, use_container_width=True)
    
    else:
        # Overall bank comparison heatmap
        bank_pivot = df.pivot_table(
            values='amount',
            index='bank_name',
            columns='card_type',
            aggfunc='sum',
            fill_value=0
        )
        
        fig_heatmap = px.imshow(
            bank_pivot,
            text_auto=True,
            title="Transaction Volume Heatmap: Bank vs Card Type",
            labels={'x': 'Card Type', 'y': 'Bank Name', 'color': 'Volume (₹)'},
            color_continuous_scale='Viridis',
            aspect='auto'
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        # Bank performance table
        st.subheader("Complete Bank Performance Metrics")
        st.dataframe(bank_metrics.style.background_gradient(cmap='Blues'))