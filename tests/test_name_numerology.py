from mingli.numerology import name_numbers


def nums(n):
    r = name_numbers(n)[0][0]
    return r["soul"], r["expression"], r["complete"]


def test_book_examples():
    # 菲利普斯第 13 章：Abraham 3/5、Elizabeth 2/5（完整 7，同女王主宰数）、John 6/5
    assert nums("Abraham")[:2] == (3, 5)
    assert nums("Elizabeth") == (2, 5, 7)
    assert nums("John")[:2] == (6, 5)


def test_soul_list():
    # 灵魂内驱数举例：Ann 1、Anna 2、Amanda 3、Paul 4、Mike 5、Charles 6、Joan 7、Bruce 8、Jim 9、Lisa 10、Robert 11
    got = [nums(n)[0] for n in "Ann Anna Amanda Paul Mike Charles Joan Bruce Jim Lisa Robert".split()]
    assert got == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]


def test_expression_list():
    # 外在表达数举例：Sue 1、Samantha 2、Keith 3、Rod 4、Andrew 5、James 6、Megan 7、Adam 8、Sarah 9、Paul 10、Allen 11、Robert 22/4
    got = [nums(n)[1] for n in "Sue Samantha Keith Rod Andrew James Megan Adam Sarah Paul Allen Robert".split()]
    assert got == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 22]


def test_y():
    # Y 一般是子音 7；名字没有 AEIOU 时当母音（Lyn、Ty）
    assert name_numbers("Lyn")[0][0]["vowels"] == [7]
    assert name_numbers("Kelly")[0][0]["vowels"] == [5]
