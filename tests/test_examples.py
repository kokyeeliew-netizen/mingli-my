"""用书中公开例子核对排盘结果（出处见 README「参考书目」）。运行：python -m pytest"""
import datetime
import os
import re
import shutil
import subprocess

import pytest

from mingli import bazi, meihua, numerology, qimen
from mingli.mytime import true_solar, utc_offset_hours

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------- 历史时区 ----------
@pytest.mark.parametrize("dt,tz,expect", [
    (datetime.datetime(1930, 6, 1), "Asia/Kuala_Lumpur", 7.0),
    (datetime.datetime(1975, 6, 1), "Asia/Kuala_Lumpur", 7.5),
    (datetime.datetime(1943, 6, 1), "Asia/Kuala_Lumpur", 9.0),   # 日据
    (datetime.datetime(1990, 6, 1), "Asia/Kuala_Lumpur", 8.0),
    (datetime.datetime(1975, 6, 1), "Asia/Kuching", 8.0),        # 东马 1982 前已是 UTC+8
])
def test_utc_offset(dt, tz, expect):
    assert utc_offset_hours(dt, tz) == pytest.approx(expect)


def test_east_malaysia_auto():
    """古晋经度自动用东马时区：1975 年按 UTC+8，不是 UTC+7:30"""
    _, corr, off = true_solar(datetime.datetime(1975, 6, 1, 12, 0), 110.34)
    assert off == 8.0
    assert round(corr) == -36


# ---------- 八字 ----------
def test_pillars_lu_example():
    """陆致极《八字命理学基础教程》例：2016-2-6 10 时 = 丙申 庚寅 戊午 丁巳"""
    assert bazi.pillars_at(datetime.datetime(2016, 2, 6, 10, 0)) == ["丙申", "庚寅", "戊午", "丁巳"]


def test_tongfang_hushi():
    """胡适（辛卯 庚子 丁丑 丁未）：同方 3(2) vs 异方 5(2)"""
    main, sub = bazi.tongfang(["辛卯", "庚子", "丁丑", "丁未"])
    assert (main["同"], sub["同"], main["异"], sub["异"]) == (3, 2, 5, 2)


def test_hannuan_wanganshi():
    """王安石（辛酉 庚子 癸未 丙辰）：寒暖燥湿 -18"""
    assert bazi.hannuan(["辛酉", "庚子", "癸未", "丙辰"])[0] == -18


def test_run_smoke():
    txt = bazi.run(1990, 5, 17, 14, 30, "男", this_year=2027)
    assert "四柱：" in txt and "大运：" in txt and "2027年=" in txt


# ---------- 生命灵数 ----------
def test_numerology_a():
    """《生命灵数全书》A 君 1973-1-21：主宰数 6，2020 年个人流年 8"""
    assert numerology.numerology(1973, 1, 21)["ruling"] == "6"
    assert numerology.personal_year(1, 21, 2020) == 8


def test_pyramid_queen():
    """英女王 1926-4-21：高峰 29/38/47/56 岁，峰值 7/3/10/4"""
    r = numerology.numerology(1926, 4, 21)["ruling"]
    pk = numerology.pyramid(1926, 4, 21, r)
    assert [a for _, a, _ in pk] == [29, 38, 47, 56]
    assert [v for v, _, _ in pk] == [7, 3, 10, 4]


# ---------- 梅花易数 ----------
def test_meihua_guanmei():
    """康节观梅占：辰年(5)+十二月+十七日=34 上兑；+申时(9)=43 下离，初爻动
    → 泽火革，互天风姤，变泽山咸，用克体"""
    txt = meihua.cast(34, 43, 43)
    for s in ("泽火革", "天风姤", "泽山咸", "用克体"):
        assert s in txt


# ---------- 奇门遁甲（唐颐《图解奇门遁甲大全》例子） ----------
def test_qimen_yang1_xinmao():
    r = qimen.build(True, 1, "辛卯")
    assert r["zhifu"] == "天冲" and r["zhifu_gong"] == 4
    assert r["zhishi"] == "伤门" and r["zhishi_gong"] == 1


def test_qimen_yang3_gengwu():
    r = qimen.build(True, 3, "庚午")
    assert r["zhifu"] == "天冲" and r["zhifu_gong"] == 2   # 中五寄坤二
    assert r["zhishi_gong"] == 9


def test_qimen_yin9_shenpan():
    r = qimen.build(False, 9, "辛卯")
    assert r["shen"][6] == "值符" and r["shen"][4] == "白虎" and r["shen"][1] == "九天"


@pytest.mark.parametrize("args,ju,gong", [
    ((1997, 12, 27, 21, 0), 7, 3),
    ((1997, 1, 7, 20, 0), 2, 3),
])
def test_qimen_by_time(args, ju, gong):
    yang, j, p, *_ = qimen.locate(*args)
    assert yang and j == ju
    r = qimen.build(yang, j, p[3])
    assert r["zhifu"] == "天冲" and r["zhifu_gong"] == gong


@pytest.mark.parametrize("yang,ju,hour,word", [
    # 阳1局地盘己在坤二，地遁只能出在坤二（笔记 09 写"坎一"是笔误）
    (True, 4, "乙酉", "天遁"), (False, 6, "庚申", "天遁"),
    (True, 1, "辛卯", "坤二(西南)：地遁"), (True, 7, "丙子", "乾六(西北)：人遁"),
])
def test_qimen_sandun(yang, ju, hour, word):
    assert any(word in g for g in qimen.geju(qimen.build(yang, ju, hour)))


def test_qimen_fuyin_1997():
    yang, j, p, *_ = qimen.locate(1997, 12, 27, 21, 0)
    assert any("伏吟" in g for g in qimen.geju(qimen.build(yang, j, p[3])))


# ---------- 紫微（需要 Node.js 和 npm install） ----------
@pytest.mark.skipif(not shutil.which("node") or not os.path.isdir(os.path.join(ROOT, "node_modules", "iztro")),
                    reason="未安装 Node.js 或 iztro")
def test_ziwei_matches_python_correction():
    """JS 版真太阳时校正要与 Python 版一致（古晋 1975，东马 UTC+8）"""
    out = subprocess.run(["node", "js/ziwei.js", "1975-6-1", "12:00", "男", "110.34"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    assert re.search(r"校正 -36 分钟", out)
    assert "命宫在" in out and "自化：" in out


# ---------- 出生地：选择与打错字提示 ----------
from mingli import mytime  # noqa: E402


@pytest.mark.parametrize("typo,expect", [("古今", "古晋"), ("亚比", "亚庇"), ("诗无", "诗巫"),
                                         ("吉龙坡", "吉隆坡"), ("新三", "新山")])
def test_place_typo_suggests_not_accepts(typo, expect):
    """打错字绝不自动接受，只在错误信息里提示"""
    with pytest.raises(ValueError, match=expect):
        mytime.parse_place(typo)


@pytest.mark.parametrize("name,lon", [("古晋", 110.34), ("Kuching", 110.34), ("kota kinabalu", 116.07),
                                      ("槟城", 100.33), ("PENANG", 100.33), ("0", None), ("114.17", 114.17)])
def test_place_names(name, lon):
    assert mytime.parse_place(name) == lon


def test_places_east_west():
    """沙巴、砂拉越、纳闽的城市都在东经 109° 以东（自动用东马时区），其余都在以西"""
    for st in mytime.PLACES:
        if st.get("tz"):          # 台湾、新加坡有自己的时区，不靠经度判断
            continue
        for c in st["cities"]:
            assert (c["lon"] >= 109) == (st["state_en"] in ("Sarawak", "Sabah", "Labuan")), c


def test_interactive_retries_bad_input(capsys):
    from mingli.__main__ import interactive
    answers = iter(["1", "1975/6/1", "1975-06-01", "noon", "12:00", "2", "1", "99", "13", "1"])
    interactive(lambda _: next(answers))
    out = capsys.readouterr().out
    assert "出生地 古晋" in out and "校正 -36 分钟" in out


def test_web_intake_in_sync():
    """web/intake.html 里嵌的城市表要和 places.json 一致（改了城市表要运行 tools/build_web.py）"""
    import json
    html = open(os.path.join(ROOT, "web", "intake.html"), encoding="utf-8").read()
    data = json.dumps(mytime.PLACES, ensure_ascii=False, separators=(",", ":"))
    assert data in html


def test_every_city_english_name_works_in_cli():
    """网页生成的指令用英文名去空格（例 --place KotaKinabalu），每个都要认得"""
    for st in mytime.PLACES:
        for c in st["cities"]:
            assert mytime.parse_place(c["en"].replace(" ", "")) == c["lon"]


def test_ref_code():
    """客户资料表的资料码可以直接排盘"""
    from mingli.__main__ import parse_code
    assert parse_code("19870305-0100-M-KualaLumpur") == (1987, 3, 5, 1, 0, "男", 101.69, None)
    assert parse_code("19750601-1200-F-KotaKinabalu")[5:] == ("女", 116.07, None)
    assert parse_code("19750701-1200-M-NewTaipei")[6:] == (121.46, "Asia/Taipei")
    with pytest.raises(ValueError, match="格式不对"):
        parse_code("1987-03-05")
    with pytest.raises(ValueError, match="古晋"):
        parse_code("19750601-1200-F-古今")


def test_web_page_has_no_command():
    """客户看得到的网页和讯息里不能出现排盘指令"""
    html = open(os.path.join(ROOT, "web", "intake.template.html"), encoding="utf-8").read()
    assert "mingli bazi" not in html and "排盘指令" not in html


def test_web_has_lunar_and_time_source():
    html = open(os.path.join(ROOT, "web", "intake.template.html"), encoding="utf-8").read()
    assert "lunar-javascript@1.7.8" in html and 'name="src"' in html and "刘老师" in html


# ---------- 台湾 ----------
@pytest.mark.parametrize("dt,expect", [
    (datetime.datetime(1940, 6, 1), 9.0),    # 日据，东京时间
    (datetime.datetime(1955, 7, 1), 9.0),    # 夏令时间
    (datetime.datetime(1955, 1, 1), 8.0),
    (datetime.datetime(1979, 7, 15), 9.0),   # 1979 夏令时间
    (datetime.datetime(1985, 7, 1), 8.0),
])
def test_taiwan_offsets(dt, expect):
    assert utc_offset_hours(dt, "Asia/Taipei") == pytest.approx(expect)


def test_taiwan_city_uses_taipei_tz():
    """台湾城市用台湾时区，不会因为经度 >109° 被当成东马"""
    assert mytime.resolve_place("台北") == (121.56, "Asia/Taipei")
    assert mytime.resolve_place("臺南") == (120.21, "Asia/Taipei")
    assert mytime.resolve_place("Kaohsiung") == (120.30, "Asia/Taipei")
    assert mytime.resolve_place("古晋") == (110.34, None)


def test_taiwan_summer_time_birth():
    """台北 1975-07-01 12:00 出生：当时是夏令时间 UTC+9，真太阳时约 11:02"""
    from mingli.__main__ import parse_code
    y, m, d, h, mi, sex, lon, tz = parse_code("19750701-1200-M-Taipei")
    ts, corr, off = true_solar(datetime.datetime(y, m, d, h, mi), lon, tz)
    assert off == 9.0 and round(corr) == -57 and (ts.hour, ts.minute) == (11, 2)


def test_desk_writes_file(tmp_path):
    """桌面用：资料码打错会要求重输，最后存成 txt"""
    from mingli.__main__ import desk
    answers = iter(["19870305-0100-M-古今", "19870305-0100-M-KualaLumpur"])
    path = desk(None, "y", str(tmp_path), ask=lambda _: next(answers))
    txt = open(path, encoding="utf-8-sig").read()
    assert "壬子" in txt and "照钟表时间" in txt and "癸丑  癸丑" in txt


# ---------- 过去印证 ----------
def test_past_life_events_and_months():
    """1987-3-5 子时：2016 年换己亥运且天克地冲月柱（本人确实 30 岁左右换工作）；过去 12 个月逐月不重复"""
    from mingli import past
    from lunar_python import Solar
    ts = datetime.datetime(1987, 3, 4, 23, 34)
    p = bazi.pillars_at(ts)
    ec = bazi.eight_char(ts)
    ev = past.life_events(p, ec.getYun(1).getDaYun(), 1987, 2026)
    row = next(r for r in ev if r[1] == 2016)
    assert any("换大运" in h for h in row[5]) and "天克地冲月柱" in row[5]
    ms, xi, strong = past.last_12_months(p, datetime.date(2026, 12, 2))
    assert len(ms) == 12 and len({m[3] for m in ms}) == 12
    assert ms[-1][3] == "己亥" and ms[-1][0] == "2026-11-07"
    assert past.zhi_rel("子", "午") == ["冲"] and "刑" in past.zhi_rel("子", "卯")
