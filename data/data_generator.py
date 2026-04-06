"""
Synthetic data generation for card transactions
"""
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
from .config import DataConfig

class CardTransactionGenerator:
    def __init__(self):
        self.fake = Faker('en_IN')
        self.config = DataConfig()
        
    def generate_transaction(self, transaction_id):
        """Generate a single transaction record"""
        bank = random.choice(self.config.INDIAN_BANKS)
        card_type = random.choice(self.config.CARD_TYPES)
        status = random.choice(self.config.TRANSACTION_STATUS)
        
        # Generate amount based on status
        amount = self._generate_amount(status)
        
        # Generate timestamp within last N days
        transaction_time = self.fake.date_time_between(
            start_date=f'-{self.config.DEFAULT_DATE_RANGE_DAYS}d', 
            end_date='now'
        )
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(amount, card_type, status)
        
        # Determine if transaction is fraudulent
        is_fraud = self._determine_fraud(status, risk_score, amount)
        
        return {
            'transaction_id': transaction_id,
            'timestamp': transaction_time,
            'bank_name': bank,
            'card_type': card_type,
            'amount': amount,
            'merchant_category': random.choice(self.config.MERCHANT_CATEGORIES),
            'merchant_name': self.fake.company(),
            'city': random.choice(self.config.CITIES),
            'transaction_status': status,
            'decline_reason': random.choice(self.config.DECLINE_REASONS) if status == 'Declined' else None,
            'customer_age': random.randint(18, 80),
            'customer_segment': random.choice(self.config.CUSTOMER_SEGMENTS),
            'risk_score': risk_score,
            'is_fraud': is_fraud,
            'device_type': random.choice(['Mobile', 'Desktop', 'Tablet']),
            'is_international': random.choice([True, False]) if random.random() < 0.1 else False
        }
    
    def _generate_amount(self, status):
        """Generate transaction amount based on status"""
        if status == 'Declined':
            # Higher chance of unusual amounts for declined transactions
            if random.random() < 0.3:
                return round(np.random.uniform(50000, 500000), 2)
            return round(np.random.uniform(100, 50000), 2)
        else:
            return round(np.random.uniform(100, 100000), 2)
    
    def _calculate_risk_score(self, amount, card_type, status):
        """Calculate risk score based on transaction parameters"""
        base_score = 0
        
        # Amount-based risk
        if amount > self.config.LARGE_LIMIT:
            base_score += 40
        elif amount > self.config.MEDIUM_LIMIT:
            base_score += 25
        elif amount > self.config.SMALL_LIMIT:
            base_score += 15
        
        # Card type risk
        if card_type == 'Prepaid':
            base_score += 20
        elif card_type == 'Credit':
            base_score += 10
        
        # Status-based adjustment
        if status == 'Declined':
            base_score += 30
        elif status == 'Flagged for Review':
            base_score += 20
        
        # Random variation
        base_score += random.randint(-10, 10)
        
        return min(max(base_score, 0), 100)
    
    def _determine_fraud(self, status, risk_score, amount):
        """Determine if transaction is fraudulent"""
        if status in ['Declined', 'Flagged for Review'] and risk_score > 70:
            return 1
        if amount > self.config.HIGH_RISK_AMOUNT_THRESHOLD and random.random() < 0.3:
            return 1
        return 0
    
    def generate_dataset(self, num_transactions=None):
        """Generate complete dataset"""
        if num_transactions is None:
            num_transactions = self.config.DEFAULT_TRANSACTION_COUNT
            
        transactions = []
        for i in range(num_transactions):
            transactions.append(self.generate_transaction(i))
        
        df = pd.DataFrame(transactions)
        return df
    
    def generate_bank_specific_data(self, bank_name, num_transactions=1000):
        """Generate data for a specific bank"""
        transactions = []
        for i in range(num_transactions):
            transaction = self.generate_transaction(i)
            transaction['bank_name'] = bank_name
            transactions.append(transaction)
        
        return pd.DataFrame(transactions)