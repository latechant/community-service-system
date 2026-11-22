import pytest
from portal.rules import reservation_error, search_term


@pytest.mark.parametrize("logged,available,existing,expected", [
    (False, 1, False, "请先登录"),
    (True, 1, True, "已预约该场次"),
    (True, 0, False, "该时段已满"),
    (True, 1, False, None),
])
def test_reservation(logged, available, existing, expected):
    assert reservation_error(logged, available, existing) == expected


@pytest.mark.parametrize("value", ["", "家", "家"*50])
def test_search_accepts(value):
    assert search_term(value) == value


def test_search_rejects_over_limit():
    with pytest.raises(ValueError):
        search_term("家"*51)
