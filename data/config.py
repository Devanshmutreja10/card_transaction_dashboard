"""
Configuration settings for data generation
"""
from datetime import datetime, timedelta

class DataConfig:
    # Bank configurations
    INDIAN_BANKS = [
        'State Bank of India', 'HDFC Bank', 'ICICI Bank', 'Axis Bank',
        'Kotak Mahindra Bank', 'Yes Bank', 'IndusInd Bank', 'Bank of Baroda',
        'Punjab National Bank', 'Canara Bank', 'IDFC First Bank', 'RBL Bank'
    ]
    
    # Transaction configurations
    CARD_TYPES = ['Credit', 'Debit', 'Prepaid']
    TRANSACTION_STATUS = ['Authorized', 'Declined', 'Flagged for Review']
    
    DECLINE_REASONS = [
        'Insufficient Funds', 'Suspected Fraud', 'Invalid PIN', 
        'Card Expired', 'Transaction Limit Exceeded', 'Card Blocked',
        'Technical Error', 'Velocity Check Failed', 'Invalid CVV',
        'Card Not Activated'
    ]
    
    MERCHANT_CATEGORIES = [
        'Retail', 'Restaurant', 'Travel', 'E-commerce', 'Fuel', 
        'Healthcare', 'Entertainment', 'Grocery', 'Electronics', 
        'Education', 'Hospitality', 'Transportation'
    ]
    
    CITIES = [
        'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
        'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow',
        'Chandigarh', 'Bhopal', 'Indore', 'Nagpur', 'Surat'
    ]
    
    CUSTOMER_SEGMENTS = ['Premium', 'Standard', 'Basic']
    
    # Risk thresholds
    HIGH_RISK_THRESHOLD = 70
    MEDIUM_RISK_THRESHOLD = 40
    
    # Amount thresholds (in INR)
    MICRO_LIMIT = 1000
    SMALL_LIMIT = 10000
    MEDIUM_LIMIT = 50000
    LARGE_LIMIT = 100000
    
    # Date range for data generation (days)
    DEFAULT_DATE_RANGE_DAYS = 30
    
    # Default number of transactions
    DEFAULT_TRANSACTION_COUNT = 10000
    
    # Fraud patterns
    FRAUD_PROBABILITY = 0.05
    HIGH_RISK_AMOUNT_THRESHOLD = 50000