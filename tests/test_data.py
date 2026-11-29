import numpy as np
import pandas as pd
import pytest

from volatility_research.common import log_returns, validate_frame, load_config
from volatility_research.data import parse_author


def prices():
    return pd.DataFrame({"SPY": [100., 110., 99.], "EEM": [50., 55., 49.5]}, index=pd.date_range("2020-01-01", periods=3))


def test_known_percentage_log_returns():
    r = log_returns(prices())
    np.testing.assert_allclose(r.SPY, 100*np.log([1.1, .9]))
    assert r.index.equals(prices().index[1:])


@pytest.mark.parametrize("value", [np.nan, np.inf, 0., -1.])
def test_invalid_prices_rejected(value):
    p = prices()
    p.iloc[1, 0] = value
    with pytest.raises(ValueError):
        log_returns(p)


def test_duplicate_and_unordered_dates_rejected():
    p = prices()
    with pytest.raises(ValueError):
        validate_frame(p.iloc[::-1])
    p.index = pd.DatetimeIndex([p.index[0]]*3)
    with pytest.raises(ValueError):
        validate_frame(p)


def test_zero_returns_are_preserved():
    p = prices()
    p.iloc[1] = p.iloc[0]
    r = log_returns(p)
    assert len(r) == 2 and r.iloc[0].eq(0).all()


def test_wrong_author_schema_rejected(tmp_path):
    path = tmp_path/"author.txt"
    path.write_text("Date Wrong\n1988-08-23 100\n2000-08-22 120\n")
    with pytest.raises(ValueError, match="schema"):
        parse_author(path)
