"""姓名学：康熙笔画、六格、三才、81 数（白鹤鸣《教你帮人改好名》）

笔画：先把简体转繁体，再用 Unihan kRSKangXi（康熙部首.余画）算——
部首按原部首算足笔画（氵=水4、扌=手4、艹=艸6、阝左=阜8、阝右=邑7、王旁=玉5、月肉=肉6…），
所以 陳=16、郁=13、四=5（白鹤鸣按字形算，不按数目字算）。
六格：白鹤鸣派单姓天格、单名地格都"加 0"；坊间（熊崎氏）加 1，可用 school="坊间" 对照。
81 数吉凶：照书第 52–93 页逐数核对（书中第 138、158 页标题误印成四十三、六十三，实为四十二、六十二）。
超过 81 画减 80。
"""
import json
from pathlib import Path

_D = json.loads((Path(__file__).parent / "data" / "kangxi.json").read_text(encoding="utf-8"))
RS, TRAD, AMB = _D["rs"], _D["trad"], _D["amb"]
# 作姓氏时本身就是正字、不转繁体（如 郁≠鬱、范≠範、沈≠瀋、于≠於、姜≠薑）
KEEP_SURNAME = set("郁范沈于余后干谷姜台云叶肖")

# 214 部首的笔画（康熙部首号 → 笔画）
_RAD_RANGES = [(1, 6, 1), (7, 29, 2), (30, 60, 3), (61, 94, 4), (95, 117, 5), (118, 146, 6), (147, 166, 7),
               (167, 175, 8), (176, 186, 9), (187, 194, 10), (195, 200, 11), (201, 204, 12), (205, 208, 13),
               (209, 210, 14), (211, 211, 15), (212, 213, 16), (214, 214, 17)]

FU_XING = ("欧阳 歐陽 司马 司馬 上官 诸葛 諸葛 东方 東方 皇甫 尉迟 尉遲 公孙 公孫 慕容 长孙 長孫 宇文 司徒 夏侯 "
           "轩辕 軒轅 令狐 端木 澹台 南宫 南宮 西门 西門 申屠 万俟 萬俟 呼延 闻人 聞人 濮阳 濮陽").split()

# 1–81：吉／凶／J=吉中带凶／X=凶中带吉
_S81 = "吉凶吉凶吉吉吉吉凶凶吉凶吉凶吉吉吉吉凶凶吉凶吉吉吉XJ凶吉J吉吉吉凶吉凶吉X吉J吉JJ凶吉凶吉吉凶JJ吉J凶J凶XX凶凶J凶吉凶吉凶吉吉凶凶J凶吉凶J凶JX凶J吉"
_LAB = {"吉": "吉", "凶": "凶", "J": "吉中带凶", "X": "凶中带吉"}
WUXING = "水木木火火土土金金水"  # 个位 0–9
_SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
_KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def rad_strokes(r):
    for a, b, s in _RAD_RANGES:
        if a <= r <= b:
            return s
    raise ValueError(r)


def to_trad(ch, surname=False):
    if surname and ch in KEEP_SURNAME:
        return ch
    return TRAD.get(ch, ch)


def strokes(ch, surname=False):
    t = to_trad(ch, surname)
    if t not in RS:
        raise KeyError(f"字库没有「{ch}」的康熙笔画，请用 字=笔画 自己填")
    r, rest = RS[t]
    return rad_strokes(r) + rest


def ji_xiong(n):
    while n > 81:
        n -= 80
    return _LAB[_S81[n - 1]] if n >= 1 else "—"


def wx(n):
    return WUXING[n % 10]


def rel(a, b):
    """a 对 b 的关系"""
    if a == b:
        return "比和"
    if _SHENG[a] == b:
        return "生"
    if _KE[a] == b:
        return "克"
    if _SHENG[b] == a:
        return "被生"
    return "被克"


def split_name(name):
    if "/" in name:
        x, m = name.split("/", 1)
        return x, m
    for f in FU_XING:
        if name.startswith(f):
            return name[:len(f)], name[len(f):]
    return name[:1], name[1:]


def analyse(name, override=None, school="白鹤鸣"):
    override = override or {}
    xing, ming = split_name(name)
    if not xing or not ming:
        raise ValueError("姓名至少要两个字（复姓可写成 欧阳/娜娜）")
    def st(c, sur=False):
        return override[c] if c in override else strokes(c, sur)
    xs, ms = [st(c, True) for c in xing], [st(c) for c in ming]
    add = 1 if school == "坊间" else 0
    tian = sum(xs) + (add if len(xs) == 1 else 0)
    ren = xs[-1] + ms[0]
    di = sum(ms) + (add if len(ms) == 1 else 0)
    zong = sum(xs) + sum(ms)
    wai = zong - ren + (add if (len(xs) == 1 or len(ms) == 1) else 0)
    if school == "坊间" and len(xs) == 1 and len(ms) == 1:
        wai = 2
    ge = {"天格": tian, "人格": ren, "地格": di, "外格": wai, "总格": zong}
    sancai = None
    if len(xs) == 1 and len(ms) == 2:
        sancai = [wx(xs[0]), wx(ms[0]), wx(ms[1])]
    return {"xing": xing, "ming": ming, "trad": "".join(to_trad(c, True) for c in xing) + "".join(to_trad(c) for c in ming),
            "amb": [c for c in ming if c in AMB and c not in override] + [c for c in xing if c in AMB and c not in KEEP_SURNAME and c not in override],
            "strokes": list(zip(xing + ming, xs + ms)), "ge": ge, "sancai": sancai, "school": school}


def report(name, override=None, school="白鹤鸣", xi=None):
    a = analyse(name, override, school)
    L = [f"姓名：{a['xing']}{a['ming']}（繁体：{a['trad']}）　算法：{school}派"
         + ("（单姓天格、单名地格加 0）" if school == "白鹤鸣" else "（单姓天格、单名地格加 1）")]
    tr = a["trad"]
    L.append("康熙笔画：" + "　".join(f"{c}{tr[i] if tr[i] != c else ''}={n}" for i, (c, n) in enumerate(a["strokes"])))
    for c in a["amb"]:
        L.append(f"  ⚠ 「{c}」简转繁不止一个（{'／'.join(AMB[c])}），程序用了第一个；不对就加 {c}=笔画 改正")
    L.append("")
    note = {"天格": "祖荫，1–15 岁", "人格": "主运、个性，最重要", "地格": "早运，16–30 岁",
            "外格": "副运、人缘，31–45 岁", "总格": "晚运，46–60 岁"}
    for k, n in a["ge"].items():
        if n == 0:
            L.append(f"{k}： 0 画　水　—     （单姓单名：零画当十论五行，属水；书中不论吉凶）")
            continue
        L.append(f"{k}：{n:>2} 画　{wx(n)}　{ji_xiong(n):<4}　（{note[k]}）")
    g = a["ge"]
    if g["外格"] >= 0:
        r = rel(wx(g["外格"]), wx(g["人格"]))
        verdict = {"生": "外格生人格＝主臣相配，吉", "比和": "外格人格比和，平吉",
                   "克": "外格克人格＝奴欺主，凶", "被生": "人格生外格（泄），欠佳", "被克": "人格克外格，平"}[r]
        L.append(f"内格（外格对人格）：{wx(g['外格'])}→{wx(g['人格'])} {verdict}")
    if a["sancai"]:
        t, r_, d = a["sancai"]
        r1, r2 = rel(t, r_), rel(r_, d)
        if r1 in ("生", "被生", "比和") and r2 in ("生", "被生", "比和"):
            v = "相生／比和，吉"
        elif r1 == "克" and r2 == "克":
            v = "顺克，最凶"
        elif r1 == "克" and rel(d, r_) == "克":
            v = "人才被天才、地才两边克，凶"
        elif "克" in (r1, r2) or "被克" in (r1, r2):
            v = "有相克，欠佳"
        else:
            v = "平"
        L.append(f"三才（姓→名上→名下，按各字笔画）：{t}→{r_}→{d}　{v}")
    if xi:
        hit = [k for k in ("人格", "总格") if wx(g[k]) in xi]
        L.append(f"八字喜用 {''.join(xi)}：" + ("、".join(hit) + " 五行合喜用" if hit else "人格、总格五行都不在喜用，宜再挑"))
    L.append("")
    L.append("提醒：字库按 Unihan 康熙部首推算，简转繁一对多的字（如 发/後/里）要自己确认；改名效果因人而异，须配合八字喜用及大运。")
    return "\n".join(L)


def main(args):
    """args: 姓名 [字=笔画 ...] [坊间] [喜=金水]"""
    name, ov, school, xi = args[0], {}, "白鹤鸣", None
    for x in args[1:]:
        if x == "坊间":
            school = "坊间"
        elif x.startswith("喜="):
            xi = list(x[2:])
        elif "=" in x:
            c, n = x.split("=", 1)
            ov[c] = int(n)
        else:
            raise SystemExit(f"看不懂参数：{x}")
    print(report(name, ov, school, xi))
