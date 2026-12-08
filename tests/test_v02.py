"""0.2.0 新功能：大六壬、玄空飞星（含替卦）、八宅、四柱检查、取用方法提示。
例子出处见各笔记（15、21、22、25、27 号六壬；17 号玄空、八宅；23 号四柱检查）。"""
import datetime

import pytest

from mingli import bazhai, bazi, liuren, xuankong


def chuan(gz, jiang, shi):
    return "".join(liuren.sanchuan(gz[0], gz[1], jiang, shi)[2])


# ---------- 大六壬：九宗门（《袖里乾坤》例） ----------
@pytest.mark.parametrize("gz,jiang,shi,expect", [
    ("丙戌", "申", "巳", "申亥寅"),   # 重审
    ("甲子", "子", "卯", "午卯子"),   # 元首
    ("壬辰", "辰", "巳", "戌酉申"),   # 比用
    ("辛巳", "寅", "戌", "酉丑巳"),
    ("甲午", "午", "辰", "辰午申"),   # 涉害（两派相同）
    ("庚午", "寅", "卯", "午巳辰"),   # 遥克
    ("庚戌", "亥", "申", "寅巳申"),   # 弹射
    ("戊申", "辰", "卯", "戌酉午"),   # 昴星 虎视
    ("丁丑", "丑", "辰", "子辰戌"),   # 冬蛇掩目
    ("戊午", "午", "巳", "寅午午"),   # 别责
    ("丁酉", "卯", "巳", "丑巳巳"),
    ("甲寅", "亥", "寅", "丑亥亥"),   # 八专
    ("丁未", "午", "卯", "亥戌戌"),
    ("丁未", "申", "寅", "巳丑丑"),   # 返吟
    ("丁丑", "卯", "酉", "亥未丑"),   # 井栏射
    ("壬戌", "子", "子", "亥戌未"),   # 伏吟（书中笔误"亥戌丑"）
])
def test_liuren_jiuzongmen(gz, jiang, shi, expect):
    assert chuan(gz, jiang, shi) == expect


# ---------- 大六壬：涉害默认孟仲法（《壬占汇选》古案），另列袁树珊深浅法 ----------
def test_shehai_mengzhong_default():
    assert chuan("庚辰", "寅", "辰") == "午辰寅"      # 汇选 方本／邵案
    assert chuan("甲辰", "戌", "寅") == "戌午寅"      # 汇选；袁树珊会取子申辰


def test_shehai_yuan_stats():
    """袁树珊深浅法跑 720 课：涉害 63、复等 1（与《大六壬探原》自记相同）"""
    old = liuren.shehai_depth
    liuren.shehai_depth = liuren.shehai_depth_yuan
    try:
        n = {"涉害": 0, "复等": 0}
        for i in range(60):
            g, z = liuren.GAN[i % 10], liuren.ZHI[i % 12]
            for j in liuren.ZHI:
                how = liuren.sanchuan(g, z, j, "子")[3]
                if how == "涉害":
                    n["涉害"] += 1
                if how == "涉害（复等）":
                    n["复等"] += 1
        assert n == {"涉害": 63, "复等": 1}
        assert "".join(liuren.sanchuan("甲", "辰", "亥", "卯")[2]) == "子申辰"   # 探原自举例
    finally:
        liuren.shehai_depth = old


def test_liuren_xingnian():
    """邵彦和断案中写明的行年"""
    assert liuren.xingnian("男", 38)[1] == "卯"
    assert liuren.xingnian("男", 33) == "戊戌"
    assert liuren.xingnian("男", 39) == "甲辰"
    assert liuren.xingnian("男", 40) == "乙巳"
    assert liuren.xingnian("男", 59) == "甲子"
    assert liuren.xingnian("男", 60) == "乙丑"
    assert liuren.xingnian("女", 1) == "壬申"


def test_liuren_bifa():
    """毕法赋例课：第 24 法干传支、第 80 法人宅皆死、第 78 法皆旺、第 8 法禄临支"""
    def tips(gz, j, s):
        g, z = gz
        tp, k, sc, how = liuren.sanchuan(g, z, j, s)
        tj = liuren.tianjiang(g, j, s, tp)[0]
        return " ".join(liuren.tishi(g, z, tp, k, sc, tj))
    assert "第24法" in tips("丁亥", "酉", "未")
    assert "第80法" in tips("庚寅", "子", "申")
    assert "第80法" in tips("乙丑", "午", "辰")
    assert "第78法 皆旺" in tips("甲申", "卯", "寅")
    assert "第8法" in tips("甲子", "寅", "子")


# ---------- 玄空飞星 ----------
def test_xuankong_bachun_ti():
    """《沈氏玄空学》卷五：山向俱替的八纯卦只有五运戌辰、辰戌、乾巽、巽乾、亥巳、巳亥六局"""
    found = []
    for y in range(1, 10):
        for z in xuankong.MT:
            yp, sp, xp, _, _ = xuankong.chart(y, z, True)
            if all(sp[p] == xp[p] for p in range(1, 10)):
                found.append(f"{y}{z}")
    assert sorted(found) == sorted(["5戌", "5辰", "5乾", "5巽", "5亥", "5巳"])


@pytest.mark.parametrize("yun,zuo,shan,xiang", [
    (5, "壬", 2, 7),    # 壬丙兼亥巳"不用一九而用二七"
])
def test_xuankong_ti_examples(yun, zuo, shan, xiang):
    _, sp, xp, _, _ = xuankong.chart(yun, zuo, True)
    assert (sp[5], xp[5]) == (shan, xiang)


def test_xuankong_cannot_ti():
    """24 山中 11 山不能替"""
    same = [m for i, m in enumerate(xuankong.MT) if xuankong.TI[m] == xuankong.PAL[i]]
    assert len(same) == 11


def test_xuankong_from_degree():
    assert xuankong.from_deg(180)[:3] == ("子", 0.0, False)
    zuo, off, ti, note = xuankong.from_deg(184)
    assert zuo == "子" and ti
    assert "空亡" in xuankong.from_deg(157.5)[3]


def test_chengmen():
    """城门诀：巽山乾向子方，二四五七九运可用"""
    ok = [y for y in range(1, 10) if any(p == 1 and good for p, s, good in xuankong.chengmen(y, "巽"))]
    assert ok == [2, 4, 5, 7, 9]


# ---------- 八宅 ----------
def test_bazhai_qian():
    """《八宅明镜》乾宅图"""
    y = bazhai.youan("乾")
    assert y["兑"] == "生气" and y["坤"] == "延年" and y["艮"] == "天医" and y["离"] == "绝命"


# ---------- 四柱检查（李洪成 1000 例中发现的错例） ----------
@pytest.mark.parametrize("p,bad", [
    (("甲午", "戊辰", "丙午", "己卯"), True),
    (("甲辰", "丙子", "庚戌", "庚戌"), True),
    (("甲辰", "甲辰", "戊子", "甲寅"), True),
    (("乙酉", "丙子", "壬申", "丙午"), True),
    (("乙巳", "丙寅", "丙午", "壬辰"), True),
    (("甲子", "庚午", "甲子", "庚午"), False),
    (("甲午", "癸酉", "己丑", "乙亥"), False),
])
def test_check_pillars(p, bad):
    assert bool(bazi.check_pillars(*p)) == bad


# ---------- 取用方法提示 ----------
def test_quyong_runs():
    p = bazi.pillars_at(datetime.datetime(2016, 2, 6, 10, 0))
    lines = bazi.quyong(p)
    assert lines[0].startswith("日主旺衰（李洪成三档）")
    assert any(x.startswith("① ") for x in lines)
    assert bazi.strength3(0) == "中和偏弱" and bazi.strength3(200) == "太旺"


# ---------- 指令输入检查：打错要给中文提示，不要一大串错误 ----------
@pytest.mark.parametrize("argv,msg", [
    (["liuren", "ke", "甲丑", "子", "卯"], "不是六十甲子"),
    (["liuren", "ke", "甲子", "子"], "格式"),
    (["liuren", "2026", "2", "30", "9", "0"], "不存在"),
    (["liuren", "2026", "12", "7", "9", "30", "命=X"], "命="),
    (["xuankong", "10", "子"], "运(1-9)"),
    (["xuankong", "9", "X"], "二十四山"),
    (["xuankong", "9", "向=abc"], "度数"),
    (["bazhai", "子", "1987"], "性别"),
])
def test_cli_bad_input(argv, msg, capsys):
    from mingli.__main__ import main
    with pytest.raises(SystemExit) as e:
        main(argv)
    assert msg in str(e.value)


def test_cli_version(capsys):
    from mingli import __version__
    from mingli.__main__ import main
    main(["version"])
    assert __version__ in capsys.readouterr().out
