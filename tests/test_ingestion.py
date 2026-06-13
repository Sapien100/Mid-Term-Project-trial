import pytest
import pandas as pd
from io import StringIO
from moffit.ingestion.paysim_loader import PaySimLoader

@pytest.fixture
def sample_csv_data():
    """Returns 50 rows of inline PaySim CSV data."""
    csv_data = "step,type,amount,nameOrig,oldbalanceOrg,newbalanceOrig,nameDest,oldbalanceDest,newbalanceDest,isFraud,isFlaggedFraud\n"
    # Generate 50 rows of dummy data
    for i in range(1, 51):
        step = i % 5 + 1
        tx_type = "PAYMENT" if i % 2 == 0 else "TRANSFER"
        amount = 100.0 * i
        nameOrig = f"C{i}"
        oldbalanceOrg = 1000.0 + amount
        newbalanceOrig = 1000.0
        nameDest = f"M{i}"
        oldbalanceDest = 0.0
        newbalanceDest = amount
        isFraud = 1 if i % 10 == 0 else 0
        isFlaggedFraud = 0
        csv_data += f"{step},{tx_type},{amount},{nameOrig},{oldbalanceOrg},{newbalanceOrig},{nameDest},{oldbalanceDest},{newbalanceDest},{isFraud},{isFlaggedFraud}\n"
    return csv_data

@pytest.fixture
def loader():
    return PaySimLoader()

def test_load_csv(loader, sample_csv_data, tmp_path):
    """Test loading CSV file into DataFrame."""
    # Create a temporary CSV file
    file_path = tmp_path / "paysim.csv"
    with open(file_path, "w") as f:
        f.write(sample_csv_data)

    df = loader.load_csv(str(file_path))
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 50
    assert list(df.columns) == ["step", "type", "amount", "nameOrig", "oldbalanceOrg", "newbalanceOrig", "nameDest", "oldbalanceDest", "newbalanceDest", "isFraud", "isFlaggedFraud"]

def test_normalize(loader, sample_csv_data):
    """Test normalizing DataFrame."""
    df_raw = pd.read_csv(StringIO(sample_csv_data))
    df_norm = loader.normalize(df_raw)

    expected_columns = [
        "step", "tx_type", "amount", "sender_id", "sender_balance_before",
        "sender_balance_after", "receiver_id", "receiver_balance_before",
        "receiver_balance_after", "is_fraud", "is_flagged"
    ]
    assert list(df_norm.columns) == expected_columns
    assert df_norm["step"].dtype == int
    assert df_norm["amount"].dtype == float
    assert df_norm["is_fraud"].dtype == bool
    assert df_norm["is_fraud"].sum() == 5  # 50 / 10 = 5 frauds

def test_filter_by_account(loader, sample_csv_data):
    """Test filtering transactions by account ID."""
    df_raw = pd.read_csv(StringIO(sample_csv_data))
    df_norm = loader.normalize(df_raw)

    # Filter for account C1 (which should have 1 sent transaction)
    df_c1 = loader.filter_by_account(df_norm, "C1")
    assert len(df_c1) == 1
    assert df_c1.iloc[0]["sender_id"] == "C1"

    # Filter for account M2 (which should have 1 received transaction)
    df_m2 = loader.filter_by_account(df_norm, "M2")
    assert len(df_m2) == 1
    assert df_m2.iloc[0]["receiver_id"] == "M2"

def test_filter_by_timerange(loader, sample_csv_data):
    """Test filtering transactions by step range."""
    df_raw = pd.read_csv(StringIO(sample_csv_data))
    df_norm = loader.normalize(df_raw)

    df_time = loader.filter_by_timerange(df_norm, 1, 2)
    assert len(df_time) > 0
    assert df_time["step"].min() >= 1
    assert df_time["step"].max() <= 2
    # Expect 20 rows because steps are 1, 2, 3, 4, 5 repeating 10 times. (10 rows of step 1, 10 rows of step 2)
    assert len(df_time) == 20

def test_get_account_history(loader, sample_csv_data):
    """Test retrieving account history and statistics."""
    df_raw = pd.read_csv(StringIO(sample_csv_data))
    df_norm = loader.normalize(df_raw)

    history = loader.get_account_history(df_norm, "C1")
    assert "sent" in history
    assert "received" in history
    assert "total_sent" in history
    assert "total_received" in history
    assert "tx_count" in history

    assert len(history["sent"]) == 1
    assert len(history["received"]) == 0
    assert history["tx_count"] == 1
    assert history["total_sent"] == 100.0
    assert history["total_received"] == 0.0
