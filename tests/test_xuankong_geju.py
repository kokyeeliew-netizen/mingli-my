from mingli.xuankong import chart, geju


def g(yun, z):
    yp, sp, xp, zp, xpal = chart(yun, z)
    return "；".join(geju(yun, yp, sp, xp, zp, xpal))


def test_fanfu():
    # 《沈氏玄空学》：一运壬山丙向 双一到山、向星五入中顺飞＝伏吟；九运壬山丙向 双九到向、山星伏吟
    assert "双星到坐" in g(1, "壬") and "向星五入中顺飞＝伏吟" in g(1, "壬")
    assert "双星到向" in g(9, "壬") and "山星五入中顺飞＝伏吟" in g(9, "壬")
    # 《风水高手飞星秘笈》：一运子山午向 双一到向、向星五入中逆飞＝反吟
    assert "双星到向" in g(1, "子") and "向星五入中逆飞＝反吟" in g(1, "子")


def test_heshi():
    assert "向星与运盘合十" in g(9, "巽")   # 书例：九运坐巽向乾


def test_ruqiu_years():
    # 《沈氏玄空学》地运长短：一运戌向（辰山）二十年；乾巽一百六十年；酉卯一百四十年；艮坤一百二十年；午子一百年
    assert "约 20 年" in g(1, "辰") and "约 160 年" in g(1, "戌")
    assert "约 140 年" in g(5, "酉") and "约 120 年" in g(4, "艮") and "约 100 年" in g(5, "午")
    assert "约 80 年" in g(5, "子") and "五黄入中不囚" in g(9, "午")
