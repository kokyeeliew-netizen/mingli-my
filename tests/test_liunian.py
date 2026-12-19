import datetime
from mingli.liunian import stars, gong, birth_info


def test_book_months_2027():
    # 詹惟中 2027：农历 1 月 天姚迁移、左辅子女、右弼田宅、天刑福德；2 月 天姚疾厄、左夫妻右福德、天刑田宅；4 月 左右都在本命
    s = stars("甲", 1, "子")
    assert [gong(s[k], "未") for k in ("天姚", "左辅", "右弼", "天刑")] == ["迁移", "子女", "田宅", "福德"]
    s = stars("甲", 2, "子")
    assert [gong(s[k], "未") for k in ("天姚", "左辅", "右弼", "天刑")] == ["疾厄", "夫妻", "福德", "田宅"]
    s = stars("甲", 4, "子")
    assert gong(s["左辅"], "未") == gong(s["右弼"], "未") == "本命"


def test_book_hours_and_digits_2027():
    s = stars("甲", 1, "巳")                      # 丑时、巳时页：文昌夫妻、文曲福德（巳时）
    assert (gong(s["文昌"], "未"), gong(s["文曲"], "未")) == ("夫妻", "福德")
    s = stars("庚", 1, "子")                      # 尾数 0：禄存父母宫
    assert gong(s["禄存"], "未") == "父母"
    assert stars("丙", 1, "子")["禄存"] == stars("戊", 1, "子")["禄存"]   # 书中尾数 6、8 同页


def test_leap_month_like_iztro():
    # 1960 闰六月廿三（8 月 15 日）→ 下半月算七月
    assert birth_info(datetime.datetime(1960, 8, 15, 0, 30))[1:] == (7, "子", True)
