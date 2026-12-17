from mingli import zengyun as z

# 《八字摆阵抢旺运》第 96–97、104–105 页速查表
ZHENG = dict(zip("甲乙丙丁戊己庚辛壬癸", ["丑未", "辰戌", "酉辛", "申庚", "子癸", "亥壬", "卯乙", "寅甲", "午丁", "丙巳"]))
PIAN = dict(zip("甲乙丙丁戊己庚辛壬癸", ["辰戌", "丑未", "申庚", "酉辛", "亥壬", "子癸", "寅甲", "卯乙", "丙巳", "午丁"]))


def _ps(day, i):
    return set(c for c in z.fangwei(day, "子", "寅")[i][1] if c in z.SHAN24)


def test_caiwei():
    for d in ZHENG:
        assert _ps(d, 0) == set(ZHENG[d]), d
        assert _ps(d, 1) == set(PIAN[d]), d


def test_fang_labels():
    assert [z.fang(s) for s in "丑辰酉辛申庚癸寅甲巳丁"] == [
        "东北偏北", "东南偏东", "正西方", "西偏西北", "西南偏西", "西偏西南",
        "北偏东北", "东北偏东", "东偏东北", "东南偏南", "南偏西南"]


def test_book_examples():
    rows = {r[0]: r[1] for r in z.fangwei("戊", "子", "寅")}
    assert rows["升职"].startswith("乙") and "卯" in rows["升职"]   # 戊日 → 乙、卯
    assert rows["名誉"].startswith("丁") and "午" in rows["名誉"]   # 戊日 → 丁、午
    assert set(c for c in rows["贵人（天德、月德）"] if c in z.SHAN24) == {"丁", "丙"}  # 寅月
    assert rows["婚嫁（红鸾）"].startswith("卯")                    # 子年红鸾卯
    assert z.fangwei("甲", "寅", "寅")[8][1].startswith("卯")       # 寅年咸池卯
