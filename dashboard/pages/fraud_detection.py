"""
Fraud detection and prevention page
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_fraud_detection(df):
    """Render fraud detection page"""
    
    st.subheader("🔍 Fraud Detection & Prevention Insights")
    
    # Fraud metrics
    fraud_df = df[df['is_fraud'] == 1]
    flagged_df = df[df['transaction_status'] == 'Flagged for Review']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        fraud_count = len(fraud_df)
        fraud_rate = (fraud_count / len(df)) * 100
        st.metric("Suspected Fraud Cases", f"{fraud_count:,}", delta=f"{fraud_rate:.2f}%")
    
    with col2:
        flagged_count = len(flagged_df)
        flagged_rate = (flagged_count / len(df)) * 100
        st.metric("Flagged for Review", f"{flagged_count:,}", delta=f"{flagged_rate:.2f}%")
    
    with col3:
        fraud_volume = fraud_df['amount'].sum()
        st.metric("Fraudulent Volume", f"₹{fraud_volume:,.2f}")
    
    with col4:
        avg_fraud_amount = fraud_df['amount'].mean() if len(fraud_df) > 0 else 0
        st.metric("Avg Fraud Amount", f"₹{avg_fraud_amount:,.2f}")
    
    # Decline reasons analysis
    st.subheader("📋 Decline Reasons Analysis")
    
    decline_df = df[df['transaction_status'] == 'Declined']
    
    if len(decline_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            decline_reasons = decline_df['decline_reason'].value_counts().head(10)
            fig_decline = px.bar(
                x=decline_reasons.values,
                y=decline_reasons.index,
                orientation='h',
                title="Top Decline Reasons",
                labels={'x': 'Count', 'y': 'Decline Reason'},
                color=decline_reasons.values,
                color_continuous_scale='Oranges'
            )
            st.plotly_chart(fig_decline, use_container_width=True)
        
        with col2:
            # Decline reasons by bank
            bank_decline = decline_df.groupby(['bank_name', 'decline_reason']).size().unstack(fill_value=0)
            top_reasons = decline_reasons.head(5).index
            bank_decline_top = bank_decline[top_reasons]
            
            fig_bank_decline = px.bar(
                bank_decline_top,
                title="Decline Reasons by Bank",
                labels={'value': 'Number of Declines', 'bank_name': 'Bank'},
                barmode='group'
            )
            st.plotly_chart(fig_bank_decline, use_container_width=True)
    
    # Fraud patterns
    st.subheader("🎯 Fraud Pattern Analysis")
    
    if len(fraud_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            # Fraud by merchant category
            fraud_by_merchant = fraud_df['merchant_category'].value_counts().head(10)
            fig_fraud_merchant = px.bar(
                x=fraud_by_merchant.values,
                y=fraud_by_merchant.index,
                orientation='h',
                title="Fraud Cases by Merchant Category",
                labels={'x': 'Number of Fraud Cases', 'y': 'Merchant Category'},
                color=fraud_by_merchant.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_fraud_merchant, use_container_width=True)
        
        with col2:
            # Fraud by time of day
            fraud_by_time = fraud_df['time_of_day'].value_counts()
            fig_fraud_time = px.pie(
                values=fraud_by_time.values,
                names=fraud_by_time.index,
                title="Fraud Cases by Time of Day",
                hole=0.3,
                color_discrete_sequence=px.colors.sequential.Reds_r
            )
            st.plotly_chart(fig_fraud_time, use_container_width=True)
        
        # Fraud amount distribution
        fig_fraud_amount = px.box(
            fraud_df,
            x='card_type',
            y='amount',
            title="Fraud Amount Distribution by Card Type",
            labels={'amount': 'Amount (₹)', 'card_type': 'Card Type'},
            color='card_type'
        )
        st.plotly_chart(fig_fraud_amount, use_container_width=True)
        
        # Fraudulent transactions table
        st.subheader("Suspicious Transactions")
        suspicious_cols = ['transaction_id', 'timestamp', 'bank_name', 'amount', 
                          'merchant_category', 'city', 'risk_score']
        st.dataframe(
            fraud_df[suspicious_cols].head(100).style.background_gradient(subset=['risk_score'], cmap='Reds')
        )
    
    else:
        st.info("No fraudulent transactions detected in the selected period.")
    
    # Prevention recommendations
    st.subheader("💡 Fraud Prevention Recommendations")
    
    recommendations = [
        "Implement real-time transaction monitoring for high-risk merchant categories",
        "Enhance velocity checks for transactions above ₹50,000",
        "Deploy machine learning models for anomaly detection in real-time",
        "Increase scrutiny on international transactions",
        "Implement 2FA for high-value transactions",
        "Regular customer behavior profiling and pattern analysis"
    ]
    
    for rec in recommendations:
        st.markdown(f"- {rec}")
    
    # Risk score by bank heatmap
    st.subheader("Risk Score Heatmap by Bank and Card Type")
    
    risk_pivot = df.pivot_table(
        values='risk_score',
        index='bank_name',
        columns='card_type',
        aggfunc='mean'
    )
    
    fig_risk_heatmap = px.imshow(
        risk_pivot,
        text_auto=True,
        title="Average Risk Score: Bank vs Card Type",
        labels={'x': 'Card Type', 'y': 'Bank Name', 'color': 'Risk Score'},
        color_continuous_scale='RdYlGn_r',
        aspect='auto',
        zmin=0,
        zmax=100
    )
    st.plotly_chart(fig_risk_heatmap, use_container_width=True)