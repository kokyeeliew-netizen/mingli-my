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


def test_all_book_names():
    # 书中第 13 章全部举例名字（79 个）；Jonathan 书中列在外在表达 11，实算 1+5+2+8+5=21→3，书本错误
    S = {1: "Ann Jack", 2: "Anna Elizabeth Adam Oliver", 3: "Amanda Joanne Samantha", 4: "Stuart Una Angus Paul",
         5: "Mike Shirley Keith Drew", 6: "Charles Allen Megan Jane", 7: "Joan Angela Hamilton Marianne",
         8: "Joanna Bruce Jonathan", 9: "Samuel Claude Jim", 10: "Lisa Craig David Douglas", 11: "Robert Errol Cleo"}
    E = {1: "Sue Joe", 2: "Samantha Jose Nicholas", 3: "Sacha Keith Jody Beth", 4: "Eloise Ada Rod Angus",
         5: "Dianna Andrew Stuart Rachel", 6: "James Jane Douglas Angela", 7: "Oliver Philip Megan",
         8: "Adam Samuel Bill", 9: "Sarah Pat Don", 10: "Craig Paul Shirley Claude Ann", 11: "Allen Joanne Kara",
         22: "Hamilton Robert"}
    for k, v in S.items():
        for w in v.split():
            assert nums(w)[0] == k, w
    for k, v in E.items():
        for w in v.split():
            assert nums(w)[1] == k, w
    assert nums("Jonathan")[1] == 3


def test_soul_22_reduces():
    # 灵魂内驱数范围 1–11：Mike Turner 母音 9+5+3+5=22 → 4；外在表达 31 → 4；完整 53 → 8
    r = name_numbers("Mike Turner")[1]
    assert (r["soul"], r["expression"], r["complete"]) == (4, 4, 8)


def test_personal_year_span():
    from mingli.numerology import personal_year_span
    # 7 月 14 日：2027 年流年 5，从 2026-11-01（4→5）到 2027-09-01（5→6），共 10 个月
    assert personal_year_span(7, 14, 2027) == (5, (2026, 11), (2027, 9))
    # 九年合计 108 个月
    tot = 0
    for yy in range(2020, 2029):
        n, (a, am), (b, bm) = personal_year_span(7, 14, yy)
        tot += (b - a) * 12 + bm - am
    assert tot == 108
