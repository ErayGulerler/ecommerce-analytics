"""Shared fixtures for tests."""
import pytest
from src.data_generator import generate_merchants, generate_transactions
from src.cleaning import clean_merchants, clean_transactions, compute_merchant_metrics, segment_merchants


@pytest.fixture
def merchants():
    return generate_merchants(n=30)


@pytest.fixture
def transactions(merchants):
    return generate_transactions(merchants, n=1000)


@pytest.fixture
def clean_data(merchants, transactions):
    m = clean_merchants(merchants)
    t = clean_transactions(transactions)
    return m, t


@pytest.fixture
def metrics(clean_data):
    m, t = clean_data
    result = compute_merchant_metrics(m, t)
    return segment_merchants(result)
