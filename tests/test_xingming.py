from mingli import xingming as xm


def test_kangxi_strokes():
    # 部首按原部首算足：陳 阜8+8、郁 邑7+6、四 按字形 5、劉 刀2+13
    assert [xm.strokes(c) for c in "陈四刘国义"] == [16, 5, 15, 11, 13] and xm.strokes("郁", surname=True) == 13


def test_81():
    assert xm.ji_xiong(9) == "凶" and xm.ji_xiong(26) == "凶中带吉" and xm.ji_xiong(27) == "吉中带凶"
    assert xm.ji_xiong(42) == "吉中带凶" and xm.ji_xiong(62) == "凶" and xm.ji_xiong(81) == "吉"
    assert xm.ji_xiong(82) == xm.ji_xiong(2)  # 超过 81 减 80


def test_book_example_li_yi():
    # 书第 83–84 页「李義」：书中李作 8 画（康熙应为 7），天8 人21 地13 外0 总21，外格零画当十属水生人格
    a = xm.analyse("李义", {"李": 8})
    assert a["ge"] == {"天格": 8, "人格": 21, "地格": 13, "外格": 0, "总格": 21}
    assert xm.wx(0) == "水" and xm.rel("水", xm.wx(21)) == "生"


def test_fangjian():
    a = xm.analyse("陈大文", school="坊间")
    assert a["ge"] == {"天格": 17, "人格": 19, "地格": 7, "外格": 5, "总格": 23}
    assert xm.analyse("欧阳娜娜")["xing"] == "欧阳"
