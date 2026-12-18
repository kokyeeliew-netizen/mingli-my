"""生命灵数（毕达哥拉斯九宫格体系）"""


def _red(n, keep=()):
    while n > 9 and n not in keep:
        n = sum(int(c) for c in str(n))
    return n


def numerology(y, m, d):
    """主宰数、九宫格、力量之箭／弱点之箭、日数"""
    digits = [int(c) for c in f"{m}{d}{y}"]
    grid = {k: digits.count(k) for k in range(1, 10)}
    tot = sum(digits)
    r = tot
    while r > 11 and r != 22:
        r = sum(int(c) for c in str(r))
    if r == 1:
        r = 10  # 毕达哥拉斯体系没有主宰数 1
    ruling = "22/4" if r == 22 else str(r)
    lines = {"计划者之箭(1-2-3)": (1, 2, 3), "意志之箭(4-5-6)": (4, 5, 6), "活动之箭(7-8-9)": (7, 8, 9),
             "务实之箭(1-4-7)": (1, 4, 7), "情绪平衡之箭(2-5-8)": (2, 5, 8), "智力之箭(3-6-9)": (3, 6, 9),
             "决心之箭(1-5-9)": (1, 5, 9), "灵性之箭(3-5-7)": (3, 5, 7)}
    weak = {(4, 5, 6): "挫折之箭", (7, 8, 9): "被动之箭", (1, 4, 7): "混乱之箭", (2, 5, 8): "超敏感之箭",
            (3, 6, 9): "记忆力差之箭", (1, 5, 9): "拖延之箭", (3, 5, 7): "怀疑（询问者）之箭"}
    strong = [k for k, v in lines.items() if all(grid[i] for i in v)]
    weak_l = [f"{n}({'-'.join(map(str, v))})" for v, n in weak.items() if not any(grid[i] for i in v)]
    day_num = d if d in (10, 11, 22) else (sum(int(c) for c in str(d)) if d > 9 else d)
    while day_num > 11 and day_num != 22:
        day_num = sum(int(c) for c in str(day_num))
    return dict(digits_sum=tot, ruling=ruling, grid=grid, strong=strong, weak=weak_l, day_number=day_num)


def pyramid(y, m, d, ruling):
    """四个高峰：P1=月+日, P2=日+年, P3=P1+P2, P4=月+年；
    10、11 只在第三、四高峰保留。首个高峰年龄 = 36 - 主宰数（22/4 按 4），之后每 9 年一个。
    返回 [(峰值, 年龄, 公历年), ...]"""
    mm, dd, yy = _red(m), _red(d), _red(sum(int(c) for c in str(y)))
    p1, p2 = _red(mm + dd), _red(dd + yy)
    p3, p4 = _red(p1 + p2, (10, 11)), _red(mm + yy, (10, 11))
    r = 4 if ruling == "22/4" else int(ruling)
    a = 36 - r
    return [(p1, a, y + a), (p2, a + 9, y + a + 9), (p3, a + 18, y + a + 18), (p4, a + 27, y + a + 27)]


def personal_year(m, d, year):
    """个人流年数"""
    v = sum(int(c) for c in f"{year}{m}{d}")
    while v > 9:
        v = sum(int(c) for c in str(v))
    return v


# 菲利普斯第 9 章：上一个流年数 → 过渡到下一个流年的大约日期（当年月份）
_SHIFT = {9: 10, 1: 11, 2: 9, 3: 10, 4: 11, 5: 9, 6: 10, 7: 8, 8: 9}


def personal_year_span(m, d, year):
    """个人流年实际作用期（菲利普斯）：从前一年某月 1 日起，到当年某月 1 日止（各流年 10 或 13 个月）"""
    n = personal_year(m, d, year)
    prev = 9 if n == 1 else n - 1
    return n, (year - 1, _SHIFT[prev]), (year, _SHIFT[n])


def render(y, m, d, this_year):
    nu = numerology(y, m, d)
    out = [f"生命灵数：数字总和 {nu['digits_sum']} → 主宰数 {nu['ruling']}；日数 {nu['day_number']}"]
    g = nu["grid"]
    for row in [(3, 6, 9), (2, 5, 8), (1, 4, 7)]:
        out.append("   " + " | ".join((str(k) * g[k]).ljust(4) if g[k] else "    " for k in row))
    out.append("   力量之箭：" + ("、".join(nu["strong"]) or "无"))
    out.append("   弱点之箭：" + ("、".join(nu["weak"]) or "无"))
    pk = pyramid(y, m, d, nu["ruling"])
    out.append("   四个高峰：" + "；".join(f"{a}岁({yy})峰值{v}" for v, a, yy in pk))
    out.append(f"   个人流年：{this_year}年={personal_year(m, d, this_year)}，"
               f"{this_year + 1}年={personal_year(m, d, this_year + 1)}")
    sp = []
    for yy in (this_year, this_year + 1):
        n, (a, am), (b, bm) = personal_year_span(m, d, yy)
        sp.append(f"{yy}年流年{n}约 {a}-{am:02d}-01 至 {b}-{bm:02d}-01")
    out.append("   菲利普斯过渡期：" + "；".join(sp) + "（交界前后 2–5 个月两种影响并存）")
    return "\n".join(out)


# ===== 姓名数（菲利普斯《生命灵数全书》第 13 章）=====
LETTER = {c: i % 9 + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
VOWELS = set("AEIOU")
PLANE = {4: "身体", 7: "身体", 10: "身体", 2: "灵魂", 5: "灵魂", 8: "灵魂", 11: "灵魂",
         3: "心智", 6: "心智", 9: "心智", 22: "身体＋灵魂"}


def _red11(n, no_one=False):
    """加到 1–11 或 22 为止；no_one=True 时 1 改作 10（同主宰数）"""
    while n > 11 and n != 22:
        n = sum(int(c) for c in str(n))
    if no_one and n == 1:
        n = 10
    return n


def _soul(n):
    """灵魂内驱数范围 1–11（书中：22/4 只出现在外在表达数和完整姓名数），母音合计 22 化成 4"""
    n = _red11(n)
    return 4 if n == 22 else n


def _fmt(n):
    return "22/4" if n == 22 else str(n)


def split_word(word):
    """一个名字 → (母音数字列表, 子音数字列表)。Y 一般当子音(7)；名字里没有 AEIOU 时 Y 当母音（Lyn、Ty、Lynch）"""
    w = [c for c in word.upper() if c.isalpha()]
    y_vowel = not any(c in VOWELS for c in w)
    v = [LETTER[c] for c in w if c in VOWELS or (c == "Y" and y_vowel)]
    k = [LETTER[c] for c in w if not (c in VOWELS or (c == "Y" and y_vowel))]
    return v, k


def name_numbers(name):
    """name：日常使用的名字（可多个字，用空格分开；带连字符的当一个名字）。
    返回每个名字及合计的 灵魂内驱数(母音)、外在表达数(子音)、完整姓名数，以及姓名九宫格"""
    words = [x for x in name.replace("-", "").split() if any(c.isalpha() for c in x)]
    res, allv, allk = [], [], []
    for w in words:
        v, k = split_word(w)
        allv += v
        allk += k
        res.append(dict(word=w, vowels=v, consonants=k, soul=_soul(sum(v)) if v else None,
                        expression=_red11(sum(k)) if k else None, complete=_red11(sum(v) + sum(k), True)))
    digits = allv + allk
    grid = {i: digits.count(i) for i in range(1, 10)}
    total = dict(word=" ".join(words), vowels=allv, consonants=allk, soul=_soul(sum(allv)) if allv else None,
                 expression=_red11(sum(allk)) if allk else None, complete=_red11(sum(digits), True))
    return res, total, grid


ARROWS = {(1, 2, 3): "计划者之箭", (4, 5, 6): "意志之箭", (7, 8, 9): "活动之箭", (1, 4, 7): "务实之箭",
          (2, 5, 8): "情绪平衡之箭", (3, 6, 9): "智力之箭", (1, 5, 9): "决心之箭", (3, 5, 7): "灵性之箭"}
WEAK = {(4, 5, 6): "挫折之箭", (7, 8, 9): "被动之箭", (1, 4, 7): "混乱之箭", (2, 5, 8): "超敏感之箭",
        (3, 6, 9): "记忆力差之箭", (1, 5, 9): "拖延之箭", (3, 5, 7): "怀疑之箭"}


def _arrows(grid):
    return [v for v in ARROWS if all(grid[i] for i in v)], [v for v in WEAK if not any(grid[i] for i in v)]


def render_name(name, birth=None):
    res, tot, grid = name_numbers(name)
    out = [f"姓名数（菲利普斯第 13 章；只算日常真正使用的名字）：{tot['word']}"]
    for r in res + ([tot] if len(res) > 1 else []):
        lab = "合计" if r is tot else r["word"]
        out.append(f"  {lab}：母音 {'+'.join(map(str, r['vowels'])) or '无'} → 灵魂内驱数 {_fmt(r['soul']) if r['soul'] else '—'}；"
                   f"子音 {'+'.join(map(str, r['consonants'])) or '无'} → 外在表达数 {_fmt(r['expression']) if r['expression'] else '—'}；"
                   f"完整姓名数 {_fmt(r['complete'])}（{PLANE[r['complete']]}层面）")
    out.append("  姓名九宫格：")
    for row in [(3, 6, 9), (2, 5, 8), (1, 4, 7)]:
        out.append("   " + " | ".join((str(k) * grid[k]).ljust(6) if grid[k] else "      " for k in row))
    st, wk = _arrows(grid)
    out.append("  姓名图力量之箭：" + ("、".join(f"{ARROWS[v]}({'-'.join(map(str, v))})" for v in st) or "无"))
    if birth:
        y, m, d = birth
        nu = numerology(y, m, d)
        bst, bwk = _arrows(nu["grid"])
        rul = 22 if nu["ruling"] == "22/4" else int(nu["ruling"])
        c = tot["complete"]
        if c == rul:
            rel = "与主宰数相同：最大强化"
        elif PLANE[c] == PLANE[rul] or (22 in (c, rul) and set(PLANE[c].split("＋")) & set(PLANE[rul].split("＋"))):
            rel = "与主宰数同一层面：该层面平衡强化"
        else:
            rel = "与主宰数不同层面：开阔个性"
        out.append(f"  对照出生图（主宰数 {nu['ruling']}）：完整姓名数 {_fmt(c)} {rel}")
        fill = [f"{WEAK[v]}({'-'.join(map(str, v))})→姓名图补成{ARROWS[v]}" for v in bwk if v in st]
        part = [f"{WEAK[v]}({'-'.join(map(str, v))})→姓名图补了{'、'.join(str(i) for i in v if grid[i])}"
                for v in bwk if v not in st and any(grid[i] for i in v)]
        none = [f"{WEAK[v]}({'-'.join(map(str, v))})→姓名图也没有" for v in bwk if not any(grid[i] for i in v)]
        dup = [f"{ARROWS[v]}({'-'.join(map(str, v))})" for v in st if v in bst]
        missing = [i for i in range(1, 10) if not nu["grid"][i]]
        gained = [i for i in missing if grid[i]]
        out.append("  出生图弱点：" + ("；".join(fill + part + none) or "出生图没有弱点之箭"))
        out.append(f"  出生图缺的数字 {missing or '无'}，姓名图补上 {gained or '无'}")
        out.append("  ⚠ 与出生图相同的力量之箭（力量过度集中，书中认为最不理想）：" + ("、".join(dup) or "无"))
    return "\n".join(out)


# ===== 主流算法对照（Tania Gabrielle《The Ultimate Guide to Numerology》）=====
GB_MASTER = (11, 22, 33, 44)


def _compound(n, masters=GB_MASTER):
    """写成书中格式：复合数一路化到个位，中间各步都写出，例 98 → '98/17/8'、38 → '38/11/2'、25 → '25/7'"""
    chain = [n]
    while n > 9:
        n = sum(int(c) for c in str(n))
        chain.append(n)
    return "/".join(str(x) for x in chain)


def gabrielle(y, m, d, name=None, year=None):
    """Day of Birth、Life Purpose（全部数字相加）、Destiny（出生证明全名）；
    个人流年从生日那个月起换（不是 1 月 1 日），个人流月 = 月份 + 个人流年"""
    lp = sum(int(c) for c in f"{m}{d}{y}")
    out = dict(day=_compound(d, (11, 22)), life_purpose=_compound(lp))
    # 常见网上计算器：月、日、年各自化成个位（保留 11、22、33）再相加
    def red(n):
        while n > 9 and n not in (11, 22, 33):
            n = sum(int(c) for c in str(n))
        return n
    lp2 = red(m) + red(d) + red(sum(int(c) for c in str(y)))
    out["life_path_split"] = _compound(lp2, (11, 22, 33))
    if name:
        letters = [c for c in name.upper() if c.isalpha()]
        out["destiny"] = _compound(sum(LETTER[c] for c in letters))
    if year:
        py = personal_year(m, d, year)
        out["personal_year"] = (py, f"{year}-{m:02d} 起（生日那个月）")
    return out


def render_gabrielle(y, m, d, name=None, year=None):
    g = gabrielle(y, m, d, name, year)
    L = ["主流算法对照（Tania Gabrielle；客人用网上计算器可能看到这些）："]
    L.append(f"  Day of Birth {g['day']}；Life Purpose {g['life_purpose']}（全部数字相加）；"
             f"网上另一种 Life Path（月日年各自化简再加）{g['life_path_split']}")
    if name:
        L.append(f"  Destiny（出生证明全名 {name}）{g['destiny']}")
    if year:
        py, s = g["personal_year"]
        L.append(f"  个人流年 {py}，Gabrielle 从 {s} 算到下一个生日月前（菲利普斯、网上多从别的日期起算，见 04 号）")
    return "\n".join(L)
