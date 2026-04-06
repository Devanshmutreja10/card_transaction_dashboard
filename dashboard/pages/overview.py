"""
Overview page with high-level analytics
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def render_overview(df):
    """Render overview page"""
    
    st.subheader("📈 Transaction Trends & Patterns")
    
    # Row 1: Time series and distribution
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily transaction volume
        daily_volume = df.groupby(df['timestamp'].dt.date)['amount'].sum().reset_index()
        daily_volume.columns = ['date', 'volume']
        
        fig_daily = px.line(
            daily_volume,
            x='date',
            y='volume',
            title="Daily Transaction Volume",
            labels={'volume': 'Volume (₹)', 'date': 'Date'},
            markers=True
        )
        fig_daily.update_layout(hovermode='x unified')
        st.plotly_chart(fig_daily, use_container_width=True)
    
    with col2:
        # Hourly transaction pattern
        hourly_data = df.groupby('hour').size().reset_index(name='count')
        fig_hourly = px.bar(
            hourly_data,
            x='hour',
            y='count',
            title="Transaction Volume by Hour",
            labels={'hour': 'Hour of Day', 'count': 'Number of Transactions'},
            color='count',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig_hourly, use_container_width=True)
    
    # Row 2: Status distribution and merchant analysis
    col1, col2 = st.columns(2)
    
    with col1:
        # Transaction status distribution
        status_counts = df['transaction_status'].value_counts()
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Transaction Status Distribution",
            hole=0.3,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_status.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col2:
        # Top merchants by volume
        top_merchants = df.groupby('merchant_category')['amount'].sum().sort_values(ascending=True).tail(10)
        fig_merchants = px.bar(
            x=top_merchants.values,
            y=top_merchants.index,
            orientation='h',
            title="Top Merchant Categories by Volume",
            labels={'x': 'Volume (₹)', 'y': 'Merchant Category'},
            color=top_merchants.values,
            color_continuous_scale='Plasma'
        )
        st.plotly_chart(fig_merchants, use_container_width=True)
    
    # Row 3: Geographic and card type analysis
    st.subheader("📍 Geographic & Product Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        # City-wise transaction volume
        city_volume = df.groupby('city')['amount'].sum().sort_values(ascending=True).tail(10)
        fig_cities = px.bar(
            x=city_volume.values,
            y=city_volume.index,
            orientation='h',
            title="Top Cities by Transaction Volume",
            labels={'x': 'Volume (₹)', 'y': 'City'},
            color=city_volume.values,
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_cities, use_container_width=True)
    
    with col2:
        # Card type performance
        card_performance = df.groupby('card_type').agg({
            'amount': ['sum', 'mean'],
            'transaction_id': 'count'
        }).round(2)
        card_performance.columns = ['Total Volume', 'Average Amount', 'Transaction Count']
        
        fig_cards = go.Figure(data=[
            go.Bar(name='Total Volume (Millions)', 
                   x=card_performance.index, 
                   y=card_performance['Total Volume'] / 1e6,
                   marker_color='lightblue'),
            go.Bar(name='Average Amount (Thousands)', 
                   x=card_performance.index, 
                   y=card_performance['Average Amount'] / 1000,
                   marker_color='lightgreen')
        ])
        fig_cards.update_layout(
            title="Card Type Performance",
            xaxis_title="Card Type",
            yaxis_title="Value",
            barmode='group'
        )
        st.plotly_chart(fig_cards, use_container_width=True)