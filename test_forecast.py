import pytest
from app.forecast import forecast

def test_picks_trend():
    r = forecast(range(60), 7)
    assert r["model"] == "linear_trend"
    assert r["forecast"][0]["value"] == pytest.approx(60)

def test_needs_history():
    with pytest.raises(ValueError):
        forecast(range(20), 7)
