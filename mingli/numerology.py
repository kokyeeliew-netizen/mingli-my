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
    return "\n".join(out)
