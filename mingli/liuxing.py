"""流年、流月、流日、流时紫白飞星入中宫（白鹤鸣《飞星改运显锋芒》下册）
年：以立春分年，2025 乙巳年二黑入中，每年退一。
月：以节分月；子午卯酉年正月八白、辰戌丑未年正月五黄、寅申巳亥年正月二黑入中，每月退一。
日：交冬至起阳遁：冬至当天或之前最近的甲子日一白入中，此后每日进一，连续数到夏至
    （所以雨水前后的甲子自然是七赤、谷雨前后的甲子是四绿）；交夏至起阴遁：夏至当天或之前
    最近的甲子日九紫入中，每日退一，连续数到冬至（处暑前后甲子三碧、霜降前后甲子六白）。
    核对：书中两例（1997-07-15 戊午日九紫、1998-06-22 庚子日九紫）＋白鹤鸣《择日通胜万年历》
    1926 年 8 月至 1927 年 2 月逐日紫白 15 个抽样日全部相同。
    注意：书中速查表"按中气那一栏查干支"的做法，在一个中气段里出现第二个甲子时会算错
    （例 1926-12-05 戊辰日，查表得二黑，万年历与连续数法都是五黄）。
时：冬至后子午卯酉日子时一白、辰戌丑未日子时四绿、寅申巳亥日子时七赤入中，每时辰进一；
    夏至后分别九紫、六白、三碧入中，每时辰退一。
入中之后一律按洛书顺飞布九宫（书中 1997-07-15 高宅、1996 甄宅两例都是顺布）。
"""
import datetime as dt
from lunar_python import Solar

Z = "子丑寅卯辰巳午未申酉戌亥"
G = "甲乙丙丁戊己庚辛壬癸"

def _n(x):
    return (x - 1) % 9 + 1

def _sx(gz):  # 干支在六十甲子中的序号
    g, z = G.index(gz[0]), Z.index(gz[1])
    return [i for i in range(60) if i % 10 == g and i % 12 == z][0]

def _zhi_anchor(day):
    """day 之前最近的冬至或夏至，以及该至之前（含当天）最近的甲子日：(甲子日, 起星, 方向)"""
    out = []
    for y in (day.year - 1, day.year):
        t = Solar.fromYmd(y, 6, 1).getLunar().getJieQiTable()
        for k, st, d in (("冬至", 1, 1), ("夏至", 9, -1), ("DONG_ZHI", 1, 1)):
            x = t[k]
            out.append((dt.date(x.getYear(), x.getMonth(), x.getDay()), st, d))
    z, st, d = [x for x in sorted(set(out)) if x[0] <= day][-1]
    gz = Solar.fromYmd(z.year, z.month, z.day).getLunar().getDayInGanZhi()
    return z - dt.timedelta(days=_sx(gz)), st, d

def stars(when: dt.datetime):
    """返回 (年星, 月星, 日星, 时星)"""
    l = Solar.fromYmdHms(when.year, when.month, when.day, when.hour, when.minute, 0).getLunar()
    yz = l.getYearInGanZhiByLiChun()
    ystar = _n(2 - (_sx(yz) - _sx("乙巳")))
    m = (Z.index(l.getMonthInGanZhiExact()[1]) - 2) % 12          # 寅月=0（正月）
    mstart = {0: 8, 1: 5, 2: 2}[Z.index(yz[1]) % 3]                 # 子=0 → 八白
    mstar = _n(mstart - m)
    a, st, d = _zhi_anchor(when.date())
    dstar = _n(st + d * (when.date() - a).days)
    # 时：以冬至、夏至交节时刻分阴阳；用 23 点换日的日支
    t = l.getJieQiTable()
    def at(s): return dt.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute())
    jie = sorted([(at(t[k]), k) for k in ("冬至", "夏至", "DONG_ZHI")] +
                 [(at(Solar.fromYmd(when.year - 1, 6, 1).getLunar().getJieQiTable()["夏至"]), "夏至")])
    yang = [k for d, k in jie if d <= when][-1] in ("冬至", "DONG_ZHI")
    dz = Z.index(l.getDayInGanZhiExact()[1]); h = Z.index(l.getTimeZhi())
    hstart = {0: 1, 1: 4, 2: 7}[dz % 3] if yang else {0: 9, 1: 6, 2: 3}[dz % 3]
    hstar = _n(hstart + h) if yang else _n(hstart - h)
    return ystar, mstar, dstar, hstar

SEQ = [5, 6, 7, 8, 9, 1, 2, 3, 4]
def board(c):
    """c 入中，顺飞九宫：{宫位洛书数: 星}"""
    return {p: _n(c + i) for i, p in enumerate(SEQ)}
