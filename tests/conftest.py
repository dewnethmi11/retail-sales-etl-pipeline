
import pandas as pd
import pytest


@pytest.fixture
def sample_raw_data():
    return pd.DataFrame({
        "InvoiceNo": [
            "536365",
            "536365",
            "C536366",
            "536367",
            "536368",
            "A536369",
            "536370"
        ],
        "StockCode": [
            "85123A",
            "85123A",
            "85123A",
            "71053",
            "84406B",
            "B",
            "71053"
        ],
        "Description": [
            "HEART HOLDER",
            "HEART HOLDER",
            "HEART HOLDER",
            "METAL LANTERN",
            None,
            "ADJUSTMENT",
            "METAL LANTERN"
        ],
        "Quantity": [6, 6, -2, 3, 1, 1, -1],
        "InvoiceDate": [
            "12/1/2010 8:26",
            "12/1/2010 8:26",
            "12/2/2010 9:30",
            "12/3/2010 10:00",
            "12/4/2010 11:00",
            "12/5/2010 12:00",
            "12/6/2010 13:00"
        ],
        "UnitPrice": [
            2.55, 2.55, 2.55, 3.39, 0.0, -10.0, 0.0
        ],
        "CustomerID": [
            17850, 17850, 17850, 13047, None, None, None
        ],
        "Country": ["United Kingdom"] * 7
    })
