# app.py - Complete working version (copy this entire code)
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import plotly.express as px
import plotly.graph_objects as go
from faker import Faker

# Page configuration
st.set_page_config(
    page_title="Card Transaction Authorization Analytics Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background-color: #F3F4F6;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">💳 Card Transaction Authorization Analytics Dashboard</h1>', unsafe_allow_html=True)

# Data Generator Class
class CardTransactionGenerator:
    def __init__(self):
        self.fake = Faker('en_IN')
        self.indian_banks = [
            'State Bank of India', 'HDFC Bank', 'ICICI Bank', 'Axis Bank',
            'Kotak Mahindra Bank', 'Yes Bank', 'IndusInd Bank', 'Bank of Baroda',
            'Punjab National Bank', 'Canara Bank', 'IDFC First Bank', 'RBL Bank'
        ]
        self.card_types = ['Credit', 'Debit', 'Prepaid']
        self.transaction_status = ['Authorized', 'Declined', 'Flagged for Review']
        self.decline_reasons = [
            'Insufficient Funds', 'Suspected Fraud', 'Invalid PIN', 
            'Card Expired', 'Transaction Limit Exceeded', 'Card Blocked',
            'Technical Error', 'Velocity Check Failed'
        ]
        self.merchant_categories = [
            'Retail', 'Restaurant', 'Travel', 'E-commerce', 'Fuel', 
            'Healthcare', 'Entertainment', 'Grocery', 'Electronics', 'Education'
        ]
        self.cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
                      'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']

    def generate_transaction(self, transaction_id):
        bank = random.choice(self.indian_banks)
        card_type = random.choice(self.card_types)
        status = random.choice(self.transaction_status)
        
        if status == 'Declined':
            amount = round(np.random.uniform(100, 50000), 2)
        else:
            amount = round(np.random.uniform(100, 100000), 2)
        
        if status == 'Declined' and random.random() < 0.3:
            amount = round(np.random.uniform(50000, 500000), 2)
        
        transaction_time = self.fake.date_time_between(start_date='-30d', end_date='now')
        
        risk_score = self.calculate_risk_score(amount, card_type, status)
        
        return {
            'transaction_id': transaction_id,
            'timestamp': transaction_time,
            'bank_name': bank,
            'card_type': card_type,
            'amount': amount,
            'merchant_category': random.choice(self.merchant_categories),
            'merchant_name': self.fake.company(),
            'city': random.choice(self.cities),
            'transaction_status': status,
            'decline_reason': random.choice(self.decline_reasons) if status == 'Declined' else None,
            'customer_age': random.randint(18, 80),
            'customer_segment': random.choice(['Premium', 'Standard', 'Basic']),
            'risk_score': risk_score,
            'is_fraud': 1 if status in ['Declined', 'Flagged for Review'] and risk_score > 70 else 0
        }
    
    def calculate_risk_score(self, amount, card_type, status):
        base_score = 0
        if amount > 100000:
            base_score += 40
        elif amount > 50000:
            base_score += 25
        elif amount > 25000:
            base_score += 15
        
        if card_type == 'Prepaid':
            base_score += 20
        elif card_type == 'Credit':
            base_score += 10
        
        if status == 'Declined':
            base_score += 30
        elif status == 'Flagged for Review':
            base_score += 20
        
        base_score += random.randint(-10, 10)
        return min(max(base_score, 0), 100)
    
    def generate_dataset(self, num_transactions=10000):
        transactions = []
        for i in range(num_transactions):
            transactions.append(self.generate_transaction(i))
        df = pd.DataFrame(transactions)
        return df

# Data Cleaner Class
class DataCleaner:
    def __init__(self, df):
        self.df = df.copy()
    
    def clean_data(self):
        self.df = self.df.drop_duplicates(subset=['transaction_id'])
        self.df['decline_reason'] = self.df['decline_reason'].fillna('No Decline')
        amount_99 = self.df['amount'].quantile(0.99)
        self.df['amount'] = self.df['amount'].clip(upper=amount_99)
        self.df['risk_score'] = self.df['risk_score'].clip(0, 100)
        self.df['date'] = pd.to_datetime(self.df['timestamp']).dt.date
        self.df['hour'] = pd.to_datetime(self.df['timestamp']).dt.hour
        self.df['day_of_week'] = pd.to_datetime(self.df['timestamp']).dt.day_name()
        self.df['amount_category'] = pd.cut(self.df['amount'], 
                                            bins=[0, 1000, 10000, 50000, 100000, float('inf')],
                                            labels=['Micro', 'Small', 'Medium', 'Large', 'Very Large'])
        self.df['high_risk'] = self.df['risk_score'] > 70
        return self.df

# Initialize session state
if 'data' not in st.session_state:
    with st.spinner("Generating synthetic transaction data..."):
        generator = CardTransactionGenerator()
        raw_data = generator.generate_dataset(5000)  # Using 5000 for faster loading
        cleaner = DataCleaner(raw_data)
        cleaned_data = cleaner.clean_data()
        st.session_state.data = cleaned_data
        st.success(f"✅ Generated {len(cleaned_data):,} transactions!")

# Load data from session state
df = st.session_state.data

# Sidebar filters
st.sidebar.header("🎛️ Dashboard Controls")

# Data refresh button
if st.sidebar.button("🔄 Generate New Data"):
    st.cache_data.clear()
    st.session_state.pop('data', None)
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

# Risk score filter
risk_threshold = st.sidebar.slider("Risk Score Threshold", 0, 100, 50)

# Apply filters
filtered_df = df.copy()
filtered_df['timestamp'] = pd.to_datetime(filtered_df['timestamp'])

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df['timestamp'].dt.date >= date_range[0]) & 
        (filtered_df['timestamp'].dt.date <= date_range[1])
    ]

if selected_bank != 'All':
    filtered_df = filtered_df[filtered_df['bank_name'] == selected_bank]

if selected_status != 'All':
    filtered_df = filtered_df[filtered_df['transaction_status'] == selected_status]

if selected_card_type != 'All':
    filtered_df = filtered_df[filtered_df['card_type'] == selected_card_type]

# KPI Row
st.subheader("📈 Key Performance Indicators")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_transactions = len(filtered_df)
    st.metric("Total Transactions", f"{total_transactions:,}")

with col2:
    total_volume = filtered_df['amount'].sum()
    st.metric("Total Volume", f"₹{total_volume:,.2f}")

with col3:
    auth_rate = (filtered_df['transaction_status'] == 'Authorized').mean() * 100
    st.metric("Authorization Rate", f"{auth_rate:.1f}%")

with col4:
    decline_rate = (filtered_df['transaction_status'] == 'Declined').mean() * 100
    st.metric("Decline Rate", f"{decline_rate:.1f}%")

with col5:
    high_risk_rate = (filtered_df['risk_score'] > risk_threshold).mean() * 100
    st.metric("High Risk Transactions", f"{high_risk_rate:.1f}%")

st.markdown("---")

# Row 2: Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("Transaction Status Distribution")
    status_counts = filtered_df['transaction_status'].value_counts()
    fig_status = px.pie(
        values=status_counts.values,
        names=status_counts.index,
        title="Status Breakdown",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    st.plotly_chart(fig_status, use_container_width=True)

with col2:
    st.subheader("Top Banks by Transaction Volume")
    bank_volume = filtered_df.groupby('bank_name')['amount'].sum().sort_values(ascending=True).tail(10)
    fig_banks = px.bar(
        x=bank_volume.values,
        y=bank_volume.index,
        orientation='h',
        title="Transaction Volume by Bank",
        labels={'x': 'Volume (₹)', 'y': 'Bank'},
        color=bank_volume.values,
        color_continuous_scale='Viridis'
    )
    st.plotly_chart(fig_banks, use_container_width=True)

# Row 3: More Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("Risk Score Distribution")
    fig_risk = px.histogram(
        filtered_df,
        x='risk_score',
        nbins=30,
        title="Risk Score Distribution",
        labels={'risk_score': 'Risk Score', 'count': 'Number of Transactions'},
        color_discrete_sequence=['#FF6B6B']
    )
    fig_risk.add_vline(x=risk_threshold, line_dash="dash", line_color="red", 
                       annotation_text=f"Threshold: {risk_threshold}")
    st.plotly_chart(fig_risk, use_container_width=True)

with col2:
    st.subheader("Transactions by Hour of Day")
    hourly_data = filtered_df.groupby('hour').size().reset_index(name='count')
    fig_hourly = px.line(
        hourly_data,
        x='hour',
        y='count',
        title="Transaction Volume by Hour",
        labels={'hour': 'Hour of Day', 'count': 'Number of Transactions'},
        markers=True
    )
    fig_hourly.update_layout(hovermode='x unified')
    st.plotly_chart(fig_hourly, use_container_width=True)

# Advanced Analytics
st.markdown("---")
st.subheader("🔍 Advanced Analytics")

tab1, tab2, tab3 = st.tabs(["📊 Merchant Analysis", "💳 Card Type Analysis", "⚠️ Fraud Insights"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        top_merchants = filtered_df.groupby('merchant_category')['amount'].sum().sort_values(ascending=True)
        fig_merchants = px.bar(
            x=top_merchants.values,
            y=top_merchants.index,
            orientation='h',
            title="Transaction Volume by Merchant Category",
            labels={'x': 'Volume (₹)', 'y': 'Merchant Category'},
            color=top_merchants.values,
            color_continuous_scale='Plasma'
        )
        st.plotly_chart(fig_merchants, use_container_width=True)
    
    with col2:
        merchant_decline = filtered_df.groupby('merchant_category').apply(
            lambda x: (x['transaction_status'] == 'Declined').mean() * 100
        ).sort_values(ascending=False)
        
        fig_decline = px.bar(
            x=merchant_decline.values,
            y=merchant_decline.index,
            orientation='h',
            title="Decline Rate by Merchant Category (%)",
            labels={'x': 'Decline Rate (%)', 'y': 'Merchant Category'},
            color=merchant_decline.values,
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_decline, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        card_type_counts = filtered_df['card_type'].value_counts()
        fig_cards = px.pie(
            values=card_type_counts.values,
            names=card_type_counts.index,
            title="Card Type Distribution",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_cards, use_container_width=True)
    
    with col2:
        avg_amount = filtered_df.groupby('card_type')['amount'].mean().sort_values()
        fig_avg = px.bar(
            x=avg_amount.values,
            y=avg_amount.index,
            orientation='h',
            title="Average Transaction Amount by Card Type",
            labels={'x': 'Average Amount (₹)', 'y': 'Card Type'},
            color=avg_amount.values,
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig_avg, use_container_width=True)

with tab3:
    high_risk_df = filtered_df[filtered_df['risk_score'] > risk_threshold]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("High Risk Transactions", len(high_risk_df))
    
    with col2:
        high_risk_volume = high_risk_df['amount'].sum()
        st.metric("High Risk Volume", f"₹{high_risk_volume:,.2f}")
    
    with col3:
        avg_risk_amount = high_risk_df['amount'].mean() if len(high_risk_df) > 0 else 0
        st.metric("Avg High Risk Amount", f"₹{avg_risk_amount:,.2f}")
    
    decline_reasons = filtered_df[filtered_df['transaction_status'] == 'Declined']['decline_reason'].value_counts()
    if len(decline_reasons) > 0:
        fig_decline_reasons = px.bar(
            x=decline_reasons.values,
            y=decline_reasons.index,
            orientation='h',
            title="Top Decline Reasons",
            labels={'x': 'Count', 'y': 'Decline Reason'},
            color=decline_reasons.values,
            color_continuous_scale='Oranges'
        )
        st.plotly_chart(fig_decline_reasons, use_container_width=True)

# Data Viewer
with st.expander("📋 View Transaction Data"):
    st.dataframe(filtered_df)
    
    # Download button
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Data as CSV",
        data=csv,
        file_name=f"transaction_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🏦 Card Transaction Authorization Analytics Dashboard | Built with Streamlit</p>
    <p>Data includes synthetic transactions from major Indian banks</p>
    </div>
    """,
    unsafe_allow_html=True
)
