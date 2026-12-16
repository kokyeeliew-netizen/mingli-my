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


@pytest.mark.parametrize("ymd,star", [
    ((1926, 8, 8), 7), ((1926, 9, 2), 9), ((1926, 10, 8), 9), ((1926, 11, 5), 8),
    ((1926, 12, 5), 5), ((1926, 12, 21), 7), ((1926, 12, 23), 5), ((1927, 1, 6), 1),
    ((1927, 2, 1), 9),
])
def test_almanac_day_stars(ymd, star):
    """白鹤鸣《择日通胜万年历》1926–27 逐日紫白（第 59 页）"""
    assert stars(dt.datetime(*ymd, 12))[2] == star


def test_almanac_month_stars():
    assert stars(dt.datetime(1926, 9, 6))[1] == 5    # 七月丙申五黄
    assert stars(dt.datetime(1926, 12, 5))[1] == 2   # 十月己亥二黑
    assert stars(dt.datetime(1927, 2, 1))[1] == 9    # 十二月辛丑九紫
