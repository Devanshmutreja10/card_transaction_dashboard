"""
Data cleaning and preprocessing module
"""
import pandas as pd
import numpy as np
from datetime import datetime

class DataCleaner:
    def __init__(self, df):
        self.df = df.copy()
        
    def clean_data(self):
        """Perform comprehensive data cleaning"""
        
        # Remove duplicates
        self.df = self.df.drop_duplicates(subset=['transaction_id'])
        
        # Handle missing values
        self._handle_missing_values()
        
        # Remove outliers
        self._remove_outliers()
        
        # Feature engineering
        self._engineer_features()
        
        # Data type conversions
        self._convert_data_types()
        
        return self.df
    
    def _handle_missing_values(self):
        """Handle missing values in the dataset"""
        # Fill missing decline reasons
        self.df['decline_reason'] = self.df['decline_reason'].fillna('No Decline')
        
        # Fill missing device type with mode
        if 'device_type' in self.df.columns:
            self.df['device_type'] = self.df['device_type'].fillna(self.df['device_type'].mode()[0])
        
        # Fill missing customer age with median
        if 'customer_age' in self.df.columns:
            self.df['customer_age'] = self.df['customer_age'].fillna(self.df['customer_age'].median())
    
    def _remove_outliers(self):
        """Remove or cap outliers"""
        # Cap amount outliers at 99th percentile
        amount_99 = self.df['amount'].quantile(0.99)
        self.df['amount'] = self.df['amount'].clip(upper=amount_99)
        
        # Ensure risk_score is within bounds
        if 'risk_score' in self.df.columns:
            self.df['risk_score'] = self.df['risk_score'].clip(0, 100)
    
    def _engineer_features(self):
        """Create additional features from existing data"""
        
        # Date features
        self.df['date'] = pd.to_datetime(self.df['timestamp']).dt.date
        self.df['hour'] = pd.to_datetime(self.df['timestamp']).dt.hour
        self.df['day_of_week'] = pd.to_datetime(self.df['timestamp']).dt.day_name()
        self.df['month'] = pd.to_datetime(self.df['timestamp']).dt.month
        self.df['is_weekend'] = pd.to_datetime(self.df['timestamp']).dt.dayofweek.isin([5, 6]).astype(int)
        
        # Amount categories
        self.df['amount_category'] = pd.cut(
            self.df['amount'], 
            bins=[0, 1000, 10000, 50000, 100000, float('inf')],
            labels=['Micro', 'Small', 'Medium', 'Large', 'Very Large']
        )
        
        # Risk categories
        self.df['risk_category'] = pd.cut(
            self.df['risk_score'],
            bins=[0, 40, 70, 101],
            labels=['Low', 'Medium', 'High']
        )
        
        # Flag high-risk transactions
        self.df['high_risk'] = self.df['risk_score'] > 70
        
        # Time-based features
        self.df['time_of_day'] = pd.cut(
            self.df['hour'],
            bins=[0, 6, 12, 18, 24],
            labels=['Night', 'Morning', 'Afternoon', 'Evening']
        )
    
    def _convert_data_types(self):
        """Convert columns to appropriate data types"""
        if 'timestamp' in self.df.columns:
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        
        categorical_columns = ['bank_name', 'card_type', 'transaction_status', 
                              'merchant_category', 'city', 'customer_segment',
                              'device_type', 'amount_category', 'risk_category', 'time_of_day']
        
        for col in categorical_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype('category')
    
    def get_data_quality_report(self):
        """Generate comprehensive data quality report"""
        report = {
            'total_records': len(self.df),
            'unique_transactions': self.df['transaction_id'].nunique(),
            'missing_values': self.df.isnull().sum().to_dict(),
            'duplicate_records': self.df.duplicated().sum(),
            'unique_banks': self.df['bank_name'].nunique(),
            'date_range': f"{self.df['timestamp'].min()} to {self.df['timestamp'].max()}",
            'total_volume': self.df['amount'].sum(),
            'average_amount': self.df['amount'].mean(),
            'median_amount': self.df['amount'].median(),
            'data_completeness': (1 - self.df.isnull().sum().sum() / (len(self.df) * len(self.df.columns))) * 100
        }
        return report
    
    def get_summary_statistics(self):
        """Generate summary statistics for key metrics"""
        summary = {
            'transaction_status_counts': self.df['transaction_status'].value_counts().to_dict(),
            'bank_performance': self.df.groupby('bank_name').agg({
                'amount': ['sum', 'mean', 'count'],
                'transaction_status': lambda x: (x == 'Authorized').mean()
            }).round(2).to_dict(),
            'hourly_volume': self.df.groupby('hour').size().to_dict(),
            'risk_distribution': self.df['risk_category'].value_counts().to_dict(),
            'card_type_usage': self.df['card_type'].value_counts().to_dict()
        }
        return summary