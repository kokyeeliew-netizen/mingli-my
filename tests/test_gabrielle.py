from mingli.numerology import gabrielle

# Tania Gabrielle《The Ultimate Guide to Numerology》第 1、2 章六个名人例子
CASES = [((1981, 1, 31), "Justin Randall Timberlake", "31/4", "24/6", "89/17/8"),
         ((1961, 11, 22), "Mariel Hadley Hemingway", "22/4", "23/5", "110/2"),
         ((1967, 10, 28), "Julia Fiona Roberts", "28/10/1", "34/7", "78/15/6"),
         ((1954, 10, 29), "Oprah Gail Winfrey", "29/11/2", "31/4", "97/16/7"),
         ((1960, 2, 29), "Anthony J Mahavoric", "29/11/2", "29/11/2", "80/8"),
         ((1929, 1, 15), "Michael King", "15/6", "28/10/1", "56/11/2")]


def test_book_cases():
    # 书中 Justin Timberlake 正文写 98/17/8，但表格逐字加总是 89，98 是书本笔误
    for (y, m, d), name, day, lp, dest in CASES:
        r = gabrielle(y, m, d, name)
        assert (r["day"], r["life_purpose"], r["destiny"]) == (day, lp, dest), name
