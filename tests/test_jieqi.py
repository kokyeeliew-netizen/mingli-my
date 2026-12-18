"""节气交界：年柱、月柱、起运按出生瞬间（北京时间）比节气；生肖跟年柱走"""
import datetime

import pytest

from mingli import bazi
from mingli.mytime import to_beijing, true_solar


def _pillars(clock, lon, tz):
    return bazi.pillars_at(true_solar(clock, lon, tz)[0], to_beijing(clock, tz))


@pytest.mark.parametrize("clock,lon,tz,expect", [
    # 1991 立春 = 北京 2 月 4 日 16:08 = 纽约 03:08 = 吉隆坡 16:08（钟表）
    ((1991, 2, 4, 8, 0), -74.01, "America/New_York", ["辛未", "庚寅"]),
    ((1991, 2, 4, 2, 50), -74.01, "America/New_York", ["庚午", "己丑"]),
    ((1991, 2, 4, 16, 20), 101.69, "Asia/Kuala_Lumpur", ["辛未", "庚寅"]),   # 旧版排成庚午己丑
    ((1991, 2, 4, 16, 0), 101.69, "Asia/Kuala_Lumpur", ["庚午", "己丑"]),
    ((1991, 2, 4, 8, 20), -0.13, "Europe/London", ["辛未", "庚寅"]),
    ((1991, 2, 4, 8, 0), -0.13, "Europe/London", ["庚午", "己丑"]),
])
def test_term_boundary(clock, lon, tz, expect):
    assert _pillars(datetime.datetime(*clock), lon, tz)[:2] == expect


def test_old_malaysia_offset():
    """1982 年前西马 UTC+7:30：钟表 12:00 = 北京 12:30"""
    assert to_beijing(datetime.datetime(1975, 6, 1, 12, 0), "Asia/Kuala_Lumpur") == datetime.datetime(1975, 6, 1, 12, 30)


def test_known_charts_unchanged():
    assert _pillars(datetime.datetime(1992, 3, 24, 9, 40), -74.01, "America/New_York") == ["壬申", "癸卯", "己亥", "己巳"]
    assert _pillars(datetime.datetime(1994, 5, 28, 10, 45), 101.69, "Asia/Kuala_Lumpur") == ["甲戌", "己巳", "甲寅", "己巳"]


def test_zodiac_follows_year_pillar():
    """1990-02-01：已过农历新年、未到立春 → 年柱己巳，生肖蛇；1985-02-10 相反"""
    assert "生肖蛇（以立春为界；照农历新年算是马）" in bazi.run(1990, 2, 1, 10, 0, "女")
    assert "生肖牛（以立春为界；照农历新年算是鼠）" in bazi.run(1985, 2, 10, 10, 0, "女")
    assert "生肖马（以立春为界）" in bazi.run(1990, 5, 17, 14, 30, "男")


def test_report_header_and_warning():
    r = bazi.run(1991, 2, 4, 8, 0, "女", -74.01, "America/New_York")
    assert "UTC-5:00" in r and "74.01°W" in r and "辛未  庚寅" in r
    assert "刚过节气「立春」" in bazi.run(1991, 2, 4, 16, 20, "女")
    assert "⚠ 出生时间" not in bazi.run(1990, 5, 17, 14, 30, "男")


def test_clock_mode_keeps_timezone(capsys):
    """照钟表时间排（--clock）也要用当地时区比节气：1975 年西马 UTC+7:30"""
    from mingli.__main__ import main
    # 1975 立春 = 北京 2 月 4 日 18:59 = 西马钟表 18:29
    main(["code", "19750204-1840-F-KualaLumpur", "--clock"])
    assert "乙卯  戊寅" in capsys.readouterr().out
