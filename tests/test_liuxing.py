"""流年月日时紫白：白鹤鸣《飞星改运显锋芒》下册三个实例"""
import datetime as dt
import pytest
from mingli.liuxing import stars, board


@pytest.mark.parametrize("when,expect", [
    (dt.datetime(1998, 2, 20, 12), (2, 2, 5, 1)),     # 戊寅正月廿四 午时（pg 97–101）
    (dt.datetime(1998, 6, 22, 10), (2, 7, 9, 4)),     # 戊寅五月廿八 巳时（pg 103–109）
    (dt.datetime(1997, 7, 15, 12), None),
])
def test_book_examples(when, expect):
    s = stars(when)
    if expect:
        assert s == expect
    else:  # 1997 丁丑六月十一 戊午日：年三碧、月九紫、日九紫（pg 57–59）
        assert s[:3] == (3, 9, 9)


def test_year_stars():
    assert stars(dt.datetime(2026, 6, 1))[0] == 1
    assert stars(dt.datetime(2027, 6, 1))[0] == 9
    assert stars(dt.datetime(2027, 1, 20))[0] == 1   # 立春前仍属丙午年


def test_board_shunfei():
    b = board(3)          # 1997 年三碧入中，五黄到西（兑 7）
    assert b[7] == 5
    assert board(4)[4] == 3   # 1996 甄宅：四绿入中，三碧到东南
