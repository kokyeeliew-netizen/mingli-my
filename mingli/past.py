"""过去印证：找出人生中容易发生大事的年份，以及过去 12 个月逐月的引动。

只做硬性推算（干支冲合刑害、换大运、岁运并临），不下吉凶结论；
吉凶要配合喜用神由人判断。喜忌只按量化五行力的正负给初步参考。
"""
import datetime

from lunar_python import Solar

from .bazi import GAN_WX, ZHI_WX, lianghua, shishen

CHONG = {frozenset(p) for p in ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]}
HE = {frozenset(p) for p in ["子丑", "寅亥", "卯戌", "辰酉", "巳申", "午未"]}
HAI = {frozenset(p) for p in ["子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"]}
XING = {("寅", "巳"), ("巳", "申"), ("申", "寅"), ("丑", "戌"), ("戌", "未"), ("未", "丑"),
        ("子", "卯"), ("卯", "子")}
GAN_HE = {frozenset(p) for p in ["甲己", "乙庚", "丙辛", "丁壬", "戊癸"]}
GAN_CHONG = {frozenset(p) for p in ["甲庚", "乙辛", "丙壬", "丁癸"]}
PALACE = ["年柱（长辈、家族、外在环境）", "月柱（父母兄弟、工作环境）",
          "日支（配偶、自己、住所）", "时柱（子女、下属、计划）"]
PALACE_SHORT = ["年柱", "月柱", "日支", "时柱"]
# 十神 → 容易对应的生活事件（挑客户记得住的大类）
SS_HINT = {"正印": "读书、考证、长辈、文件", "偏印": "进修、宗教玄学、长辈、想法多",
           "比肩": "朋友同事、竞争、合作", "劫财": "破财、被分钱、借钱合伙",
           "食神": "表现、创意、吃喝玩乐", "伤官": "口舌是非、想转变、才艺",
           "正财": "正职收入、（男命）伴侣", "偏财": "外快、投资、意外开销、父亲",
           "正官": "工作职位、上司、规矩、（女命）伴侣", "七杀": "压力、竞争、突发事、（女命）伴侣"}


def zhi_rel(a, b):
    """两个地支的关系，没有关系返回空列表"""
    out = []
    if a == b:
        out.append("伏吟")
    if frozenset((a, b)) in CHONG:
        out.append("冲")
    if frozenset((a, b)) in HE and a != b:
        out.append("合")
    if (a, b) in XING or (b, a) in XING or (a == b and a in "辰午酉亥"):
        out.append("刑")
    if frozenset((a, b)) in HAI:
        out.append("害")
    return out


def gan_rel(a, b):
    if frozenset((a, b)) in GAN_HE and a != b:
        return "合"
    if frozenset((a, b)) in GAN_CHONG:
        return "冲"
    return ""


def xiji(pillars):
    """按量化五行力正负给初步喜忌（五行集合）。身强喜克泄耗，身弱喜生扶。"""
    me = GAN_WX[pillars[2][0]]
    order = "木火土金水"
    i = order.index(me)
    same, sheng_me = me, order[(i - 1) % 5]
    others = {order[(i + 1) % 5], order[(i + 2) % 5], order[(i + 3) % 5]}
    strong = lianghua(pillars)[0] > 0
    xi = others if strong else {same, sheng_me}
    return xi, strong


def touch(gz, pillars):
    """某个干支（流年或流月）对原局四柱的引动：天干合冲、地支冲合刑害"""
    g, z = gz[0], gz[1]
    hits = []
    for i, p in enumerate(pillars):
        name = "日柱" if i == 2 else PALACE_SHORT[i]
        gr, zr = gan_rel(g, p[0]), zhi_rel(z, p[1])
        if gr == "冲" and "冲" in zr:
            hits.append(f"天克地冲{name}")
            continue
        if gz == p:
            hits.append(f"伏吟{name}")
            continue
        if gr:
            hits.append(f"天干{gr}{'日主' if i == 2 else PALACE_SHORT[i] + '干'}")
        for r in zr:
            if r != "伏吟":
                hits.append(f"{r}{PALACE_SHORT[i]}")
    return hits


def _strength(hits):
    w = 0
    for h in hits:
        if h.startswith("天克地冲"):
            w += 5
        elif h.startswith("伏吟"):
            w += 3
        elif h.startswith("冲日支") or h.startswith("冲月柱"):
            w += 3
        elif h.startswith("冲"):
            w += 2
        elif h.startswith("刑") or h.startswith("合日支"):
            w += 1.5
        else:
            w += 1
    return w


def life_events(pillars, dayun, birth_year, this_year, top=8):
    """人生中较可能有大事的年份（15 岁起到去年）：换大运、天克地冲、冲日支／月柱、岁运并临等"""
    rows = []
    for yr in range(birth_year + 15, this_year):
        ly = Solar.fromYmd(yr, 6, 1).getLunar().getYearInGanZhiByLiChun()
        dy = next((d for d in dayun if d.getStartYear() <= yr <= d.getEndYear()), None)
        dgz = dy.getGanZhi() if dy else ""
        hits = touch(ly, pillars)
        if dy and dy.getStartYear() == yr and dgz:
            hits.insert(0, f"换大运（进入{dgz}运）")
        if dgz and ly == dgz:
            hits.append("岁运并临")
        w = _strength(hits) + (3 if any(h.startswith("换大运") for h in hits) else 0) \
            + (3 if "岁运并临" in hits else 0)
        if w >= 3:
            rows.append((w, yr, yr - birth_year, ly, dgz, hits))
    rows.sort(key=lambda r: (-r[0], r[1]))
    return sorted(rows[:top], key=lambda r: r[1])


def last_12_months(pillars, today):
    """过去 12 个节气月（含本月）：月柱、天干十神、对原局的引动、初步喜忌"""
    xi, strong = xiji(pillars)
    months = []
    d = today - datetime.timedelta(days=372)
    prev = None
    while d <= today:
        lun = Solar.fromYmdHms(d.year, d.month, d.day, 12, 0, 0).getLunar()
        mgz = lun.getMonthInGanZhiExact()
        if mgz != prev:   # 节气换月的那一天（以中午为准）
            jie = lun.getPrevJie(True)
            months.append((jie.getSolar().toYmd(), jie.getName(), lun.getYearInGanZhiByLiChun(), mgz))
            prev = mgz
        d += datetime.timedelta(days=1)
    months = months[1:] if len(months) > 12 else months   # 第一笔是起点所在月份，不完整
    months = months[-12:]
    dg = pillars[2][0]
    out = []
    for start, jie, ygz, mgz in months:
        g, z = mgz[0], mgz[1]
        ss = shishen(dg, g)
        mark = "".join("喜" if w in xi else "忌" for w in (GAN_WX[g], ZHI_WX[z]))
        out.append((start, jie, ygz, mgz, ss, mark, touch(mgz, pillars)))
    return out, xi, strong


def report(pillars, dayun, birth_year, today=None):
    today = today or datetime.date.today()
    lines = ["", "【过去印证资料】（只列干支引动，吉凶要配合喜用神判断）"]
    lines.append("宫位含义：" + "；".join(PALACE))
    lines.append("一、人生中较可能有大事的年份（15 岁起）")
    for w, yr, age, ly, dgz, hits in life_events(pillars, dayun, birth_year, today.year):
        lines.append(f"  {yr} 年（{age} 岁）流年{ly}，大运{dgz or '未起运'}：{'、'.join(hits)}")
    ms, xi, strong = last_12_months(pillars, today)
    from .bazi import strength3
    lv = strength3(lianghua(pillars)[0])
    tip = "；中和命，喜忌不明显，要看全局用神" if lv.startswith("中和") else ""
    lines.append(f"二、过去 12 个月逐月（按节气分月；初步喜忌：{lv}{tip}，"
                 f"喜{''.join(sorted(xi, key='木火土金水'.index))}，需人工复核）")
    for start, jie, ygz, mgz, ss, mark, hits in ms:
        lines.append(f"  {start} 起（{jie}）{ygz}年 {mgz}月：天干{ss}（{SS_HINT[ss]}），干支{mark}；"
                     f"{'、'.join(hits) if hits else '与原局无冲合刑害'}")
    return "\n".join(lines)
