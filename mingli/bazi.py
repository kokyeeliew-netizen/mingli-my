"""八字排盘：四柱、十神、藏干、五行、强弱点数、量化五行力、寒暖燥湿、神煞、大运

方法出处见 README「参考书目」。23:00 起换日（早子时换日柱）。
年柱、月柱、起运按出生那一瞬间是否过节气（换算成北京时间再比）；日柱、时柱按真太阳时。
"""
import datetime

from lunar_python import Solar

from . import numerology
from .mytime import KL_LON, default_tz, fmt_lon, fmt_offset, to_beijing, true_solar

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
GAN_WX = dict(zip(GAN, "木木火火土土金金水水"))
GAN_YY = dict(zip(GAN, "阳阴阳阴阳阴阳阴阳阴"))
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
# 地支藏干（本气在前）
CANG = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙", "辰": "戊乙癸", "巳": "丙庚戊",
        "午": "丁己", "未": "己丁乙", "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def shishen(day, other):
    """日干 vs 其他天干 → 十神"""
    a, b = GAN_WX[day], GAN_WX[other]
    same = GAN_YY[day] == GAN_YY[other]
    if a == b:
        return "比肩" if same else "劫财"
    if SHENG[a] == b:
        return "食神" if same else "伤官"
    if KE[a] == b:
        return "偏财" if same else "正财"
    if KE[b] == a:
        return "七杀" if same else "正官"
    return "偏印" if same else "正印"


# 寒暖燥湿计分（暖燥为正，寒湿为负）
HN_GAN = dict(zip(GAN, [3, 1, 6, 4, 5, -4, -1, -3, -5, -6]))
HN_ZHI = dict(zip(ZHI, [-6, -4, 3, 1, -4, 5, 6, 3, -2, -3, 4, -5]))
HN_YUELING = dict(zip(ZHI, [-4, -4, 0, 1, 2, 3, 4, 3, 0, -1, -2, -3]))


def hannuan(pillars):
    """寒暖燥湿总分：八字相加 + 月令加分；±6 之内为中和"""
    s = sum(HN_GAN[p[0]] + HN_ZHI[p[1]] for p in pillars) + HN_YUELING[pillars[1][1]]
    if s > 6:
        v = "偏暖燥（需水调候，癸壬为先）"
    elif s < -6:
        v = "偏寒湿（需火调候，丙火为先）"
    else:
        v = "中和"
    return s, v


def tongfang(pillars):
    """日主同方／异方点数：天干＋地支本气记整数，地支附属之气另记（括号数）"""
    me = GAN_WX[pillars[2][0]]
    same = {me, [k for k, v in SHENG.items() if v == me][0]}
    main = {"同": 0, "异": 0}
    sub = {"同": 0, "异": 0}
    for i, p in enumerate(pillars):
        if i != 2:
            main["同" if GAN_WX[p[0]] in same else "异"] += 1
        cg = CANG[p[1]]
        main["同" if GAN_WX[cg[0]] in same else "异"] += 1
        for c in cg[1:]:
            sub["同" if GAN_WX[c] in same else "异"] += 1
    main["同"] += 1  # 日主本身
    return main, sub


GUIREN = {"甲": "丑未", "戊": "丑未", "庚": "丑未", "乙": "子申", "己": "子申", "丙": "亥酉", "丁": "亥酉",
          "辛": "寅午", "壬": "巳卯", "癸": "巳卯"}
WENCHANG = dict(zip(GAN, "巳午申酉申酉亥子寅卯"))
SANHE = {"申": "申子辰", "子": "申子辰", "辰": "申子辰", "寅": "寅午戌", "午": "寅午戌", "戌": "寅午戌",
         "巳": "巳酉丑", "酉": "巳酉丑", "丑": "巳酉丑", "亥": "亥卯未", "卯": "亥卯未", "未": "亥卯未"}
YIMA = {"申子辰": "寅", "寅午戌": "申", "巳酉丑": "亥", "亥卯未": "巳"}
TAOHUA = {"申子辰": "酉", "寅午戌": "卯", "巳酉丑": "午", "亥卯未": "子"}
HUAGAI = {"申子辰": "辰", "寅午戌": "戌", "巳酉丑": "丑", "亥卯未": "未"}
LUCKY = {"木": "3、8", "火": "2、7", "土": "5、0", "金": "4、9", "水": "1、6"}


def shensha(pillars):
    """常用神煞：天乙贵人、文昌、驿马、桃花、华盖"""
    dg = pillars[2][0]
    zs = [p[1] for p in pillars]
    names = "年月日时"
    out = []
    for i, z in enumerate(zs):
        tags = []
        if z in GUIREN[dg]:
            tags.append("天乙贵人")
        if z == WENCHANG[dg]:
            tags.append("文昌")
        for base, lab in ((zs[0], "年"), (zs[2], "日")):
            g = SANHE[base]
            if z == YIMA[g]:
                tags.append(f"驿马(以{lab}支)")
            if z == TAOHUA[g]:
                tags.append(f"桃花(以{lab}支)")
            if z == HUAGAI[g] and i != (0 if lab == "年" else 2):
                tags.append(f"华盖(以{lab}支)")
        if tags:
            out.append(f"{names[i]}支{z}：" + "、".join(dict.fromkeys(tags)))
    return out


# 量化五行力（简化版）：十神分值 × 位置分值 × 藏干比例；禄根整支 +100；天干得禄根增值
SS_SCORE = {"比肩": 100, "劫财": 100, "正印": 80, "偏印": 80, "食神": -45, "伤官": -45,
            "正财": -60, "偏财": -60, "正官": -75, "七杀": -75}
POS_GAN = [45, 55, 0, 50]
POS_ZHI = [45, 100, 55, 50]
LUGEN = {"木": "寅卯", "火": "巳午", "土": "巳午", "金": "申酉", "水": "亥子"}


def _zhi_ratio(z):
    c = CANG[z]
    return [1.0] if len(c) == 1 else ([0.63, 0.37] if len(c) == 2 else [0.5, 0.25, 0.25])


def lianghua(pillars):
    dg = pillars[2][0]
    total = 0.0
    detail = []
    for i, p in enumerate(pillars):
        g, z = p[0], p[1]
        if i != 2:
            gs = SS_SCORE[shishen(dg, g)] * POS_GAN[i] / 100
            # 天干得禄根增值：同柱×1.5、邻柱×1.4、隔一柱×1.3、隔二柱×1.2，取最近一个
            roots = [abs(i - j) for j, q in enumerate(pillars) if q[1] in LUGEN[GAN_WX[g]]]
            if roots:
                gs *= {0: 1.5, 1: 1.4, 2: 1.3, 3: 1.2}[min(roots)]
            total += gs
            detail.append(f"{g}{gs:+.0f}")
        if z in LUGEN[GAN_WX[dg]]:
            base = 100
        else:
            base = sum(r * SS_SCORE[shishen(dg, c)] for r, c in zip(_zhi_ratio(z), CANG[z]))
        zs = base * POS_ZHI[i] / 100
        total += zs
        detail.append(f"{z}{zs:+.0f}")
    return total, " ".join(detail)


def eight_char(ts):
    """真太阳时 datetime → lunar_python EightChar（23:00 起换日）"""
    ec = Solar.fromYmdHms(ts.year, ts.month, ts.day, ts.hour, ts.minute, 0).getLunar().getEightChar()
    ec.setSect(1)
    return ec


def pillars_at(ts, bj=None):
    """四柱。ts = 真太阳时（定日柱、时柱）；bj = 同一瞬间的北京时间（定年柱、月柱），不给就用 ts"""
    ec = eight_char(ts)
    term = eight_char(bj) if bj else ec
    return [term.getYear(), term.getMonth(), ec.getDay(), ec.getTime()]


def jie_note(bj, minutes=120):
    """出生时间离「节」（换月的节气）不到两小时就提醒，钟表差一点月柱就会不同"""
    lun = Solar.fromYmdHms(bj.year, bj.month, bj.day, bj.hour, bj.minute, 0).getLunar()
    for jie, word in ((lun.getPrevJie(), "刚过"), (lun.getNextJie(), "快到")):
        s = jie.getSolar()
        t = datetime.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute(), s.getSecond())
        gap = abs((bj - t).total_seconds()) / 60
        if gap < minutes:
            return f"⚠ 出生时间{word}节气「{jie.getName()}」，只差约 {gap:.0f} 分钟；出生时间若有误差，月柱（立春连年柱）会不同，要核对"
    return None


SHENGXIAO = dict(zip(ZHI, "鼠牛虎兔龙蛇马羊猴鸡狗猪"))


# ---------------- 旺衰三档、从格判断、取用方法提示（李洪成讲义、徐乐吾《子平粹言》） ----------------
def wx_weights(pillars):
    """各五行的字数：天干 1；地支按藏干比例分（辰戌丑未杂气本气只算六成，余气分其余）"""
    w = {k: 0.0 for k in "木火土金水"}
    for p in pillars:
        w[GAN_WX[p[0]]] += 1
        z = p[1]
        cg = CANG[z]
        ratios = [0.6, 0.2, 0.2] if z in "辰戌丑未" else _zhi_ratio(z)
        for r, c in zip(ratios, cg):
            w[GAN_WX[c]] += r
    return w


def wx_level(x):
    """李洪成：8 个字分给五行平均 1.6 个，大约两个字算中和"""
    if x < 0.8:
        return "很弱"
    if x < 1.3:
        return "偏弱"
    if x <= 2.7:
        return "中和"
    if x <= 4.0:
        return "偏旺"
    return "太旺·成势"


def has_root(pillars):
    """日主在地支有没有根（任何一支藏有同五行的天干，比劫或禄刃）"""
    me = GAN_WX[pillars[2][0]]
    return [("年月日时")[i] + "支" + p[1] for i, p in enumerate(pillars) if any(GAN_WX[c] == me for c in CANG[p[1]])]


def strength3(total):
    """量化总分 → 李洪成三档（中和带约占全部八字的两成）"""
    if total > 170:
        return "太旺"
    if total > 30:
        return "偏强"
    if total >= -30:
        return "中和偏强" if total > 0 else "中和偏弱"
    if total >= -150:
        return "偏弱"
    return "太弱"


MEDIATE = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}   # 甲克乙时，用"甲所生"通关


def quyong(pillars):
    """取用方法提示（徐乐吾《子平粹言》五法 + 李洪成）：只列出适用的方法，最后由人判断"""
    me = GAN_WX[pillars[2][0]]
    order = "木火土金水"
    i = order.index(me)
    yin, cai, guan, shi = order[(i - 1) % 5], order[(i + 2) % 5], order[(i + 3) % 5], order[(i + 1) % 5]
    total = lianghua(pillars)[0]
    lv = strength3(total)
    w = wx_weights(pillars)
    roots = has_root(pillars)
    out = [f"日主旺衰（李洪成三档）：{lv}（量化总分 {total:+.0f}；±30 内算中和）"]
    out.append("各五行字数：" + "  ".join(f"{k}{v:.1f}({wx_level(v)})" for k, v in w.items())
               + "　← 约 2 个字为中和")
    out.append("日主的根：" + ("、".join(roots) if roots else "没有根"))
    m, _ = tongfang(pillars)
    if (m["同"] > m["异"]) != (total > 0) or m["同"] == m["异"]:
        out.append(f"⚠ 同方／异方点数（{m['同']} 对 {m['异']}）跟量化总分（{total:+.0f}）看法不一致或打平，"
                   "强弱要人工再看：月令、透干、通根、合冲")
    # 1 扶抑 / 从格
    if lv == "太弱" and not roots:
        out.append(f"① 从格？日主太弱又完全没有根，可能是从格（顺从最旺的五行），要人工确认；真从格少见")
    elif lv in ("太弱", "偏弱"):
        extra = "（有根不从，仍按身弱扶抑）" if lv == "太弱" else ""
        out.append(f"① 扶抑：身弱{extra}，喜 印（{yin}）、比劫（{me}）帮身；忌 财（{cai}）、官杀（{guan}）、食伤（{shi}）"
                   + ("。⚠ 李洪成：身太弱时，岁运帮身若同时引动旺的官杀，反而凶" if lv == "太弱" else ""))
    elif lv in ("太旺", "偏强"):
        if lv == "太旺":
            out.append(f"① 扶抑／专旺：身太旺，先看能不能抑（官杀 {guan}、食伤 {shi}、财 {cai}）；"
                       f"如果全局几乎都是 {me}、{yin}，没有克泄，要考虑专旺格（顺其势，喜 {me}、{yin}）")
        else:
            out.append(f"① 扶抑：身强，喜 官杀（{guan}）、食伤（{shi}）、财（{cai}）克泄耗；忌 印（{yin}）、比劫（{me}）")
    else:
        weakest = min(w, key=w.get)
        out.append(f"① 扶抑：中和，日主用神不明显；以全局最弱的五行 {weakest} 为「全局用神」（李洪成），岁运不要再伤它")
    # 2 调候
    hv, hs = hannuan(pillars)
    yz = pillars[1][1]
    season = {"寅": "初春，还有余寒", "卯": "仲春", "辰": "暮春", "巳": "初夏", "午": "仲夏，最热", "未": "季夏，燥热",
              "申": "初秋", "酉": "仲秋", "戌": "暮秋，偏燥", "亥": "初冬", "子": "仲冬，最寒", "丑": "季冬，寒湿"}[yz]
    if hv > 6:
        out.append(f"② 调候：八字偏暖燥（{hv:+d}），生于{yz}月（{season}），要用水（壬癸）调候"
                   + ("，夏月出生调候尤其要优先" if yz in "巳午未" else ""))
    elif hv < -6:
        out.append(f"② 调候：八字偏寒湿（{hv:+d}），生于{yz}月（{season}），要用火（丙火）调候"
                   + ("，冬月出生调候尤其要优先" if yz in "亥子丑" else ""))
    else:
        out.append(f"② 调候：寒暖适中（{hv:+d}），生于{yz}月（{season}），不必特别调候")
    # 3 通关：两个相克的五行都很旺、势均力敌
    for a in order:
        b = KE[a]
        if w[a] >= 2.5 and w[b] >= 2.5 and abs(w[a] - w[b]) <= 1.2:
            m = MEDIATE[a]
            out.append(f"③ 通关：{a}（{w[a]:.1f}）克 {b}（{w[b]:.1f}）两边势均力敌，可取 {m} 通关（{a}生{m}、{m}生{b}）")
    if not any(x.startswith("③") for x in out):
        out.append("③ 通关：没有两股势均力敌、互相克的五行，不必通关")
    # 4 病药
    out.append("④ 病药：如果原本的用神被某个字克住（「病」），能去掉那个字的五行就是「药」，要人工看")
    weakest = min(w, key=w.get)
    out.append(f"⑤ 全局最弱的五行：{weakest}（{w[weakest]:.1f} 个字）——李洪成的「全局用神」，常对应身体，岁运不宜再伤")
    return out


GAN_START_MONTH = {"甲": "丙", "己": "丙", "乙": "戊", "庚": "戊", "丙": "庚", "辛": "庚",
                   "丁": "壬", "壬": "壬", "戊": "甲", "癸": "甲"}       # 五虎遁：寅月月干
GAN_START_HOUR = {"甲": "甲", "己": "甲", "乙": "丙", "庚": "丙", "丙": "戊", "辛": "戊",
                  "丁": "庚", "壬": "庚", "戊": "壬", "癸": "壬"}        # 五鼠遁：子时时干


def check_pillars(y, m, d, h):
    """检查书上或别人给的四柱是否自相矛盾（五虎遁定月干、五鼠遁定时干、干支阴阳），返回问题列表"""
    errs = []
    for name, p in zip("年月日时", (y, m, d, h)):
        if len(p) != 2 or p[0] not in GAN or p[1] not in ZHI:
            errs.append(f"{name}柱「{p}」不是干支")
        elif (GAN.index(p[0]) - ZHI.index(p[1])) % 2:
            errs.append(f"{name}柱「{p}」干支阴阳不配，不存在这个干支")
    if errs:
        return errs
    mg = GAN[(GAN.index(GAN_START_MONTH[y[0]]) + (ZHI.index(m[1]) - 2) % 12) % 10]
    if mg != m[0]:
        errs.append(f"{y[0]}年{m[1]}月的月干应是{mg}（五虎遁），不是{m[0]}")
    hg = GAN[(GAN.index(GAN_START_HOUR[d[0]]) + ZHI.index(h[1])) % 10]
    if hg != h[0]:
        errs.append(f"{d[0]}日{h[1]}时的时干应是{hg}（五鼠遁），不是{h[0]}")
    return errs


def run(y, mo, d, h, mi, sex="男", lon=KL_LON, tz=None, this_year=None, past=False, today=None):
    """完整八字报告（文字）。lon=None 不做真太阳时校正。past=True 加上过去印证资料。"""
    clock = datetime.datetime(y, mo, d, h, mi)
    ts, corr, off = true_solar(clock, lon, tz)
    if lon is not None and tz is None:
        tz = default_tz(lon)
    bj = to_beijing(clock, tz) if tz else clock      # 没有时区资料时，当作北京时间（UTC+8）
    term = eight_char(bj)                            # 年柱、月柱、起运
    # 显示用农历日期：23:00 后按"子时换日"算次日
    disp = ts + datetime.timedelta(hours=1) if ts.hour == 23 else ts
    lun_disp = Solar.fromYmdHms(disp.year, disp.month, disp.day, disp.hour, disp.minute, 0).getLunar()
    pillars = pillars_at(ts, bj)
    dg = pillars[2][0]
    out = []
    if lon is None:
        out.append(f"钟表时间 {clock:%Y-%m-%d %H:%M}（未做真太阳时校正）")
    else:
        out.append(f"钟表时间 {clock:%Y-%m-%d %H:%M}（当时 {fmt_offset(off)}，经度 {fmt_lon(lon)}）"
                   f" → 真太阳时 {ts:%Y-%m-%d %H:%M}（校正 {corr:+.0f} 分钟）")
    sx, sx_ly = SHENGXIAO[pillars[0][1]], SHENGXIAO[lun_disp.getYearInGanZhi()[1]]
    other = "" if sx == sx_ly else f"；照农历新年算是{sx_ly}"
    out.append(f"农历 {lun_disp.getYearInGanZhi()}年 {lun_disp.getMonthInChinese()}月{lun_disp.getDayInChinese()}"
               f"  生肖{sx}（以立春为界{other}）")
    note = jie_note(bj)
    if note:
        out.append(note)
    out.append("四柱：" + "  ".join(pillars))
    wx = {k: 0 for k in "木火土金水"}
    for i, p in enumerate(pillars):
        g, z = p[0], p[1]
        wx[GAN_WX[g]] += 1
        wx[ZHI_WX[z]] += 1
        ss = "日主" if i == 2 else shishen(dg, g)
        cg = " ".join(f"{c}{shishen(dg, c)}" for c in CANG[z])
        out.append(f"  {'年月日时'[i]}柱 {p}  天干{g}({GAN_WX[g]})={ss}  地支{z}({ZHI_WX[z]}) 藏干:{cg}")
    out.append(f"日主：{dg}{GAN_WX[dg]}（{GAN_YY[dg]}）")
    out.append("八字五行个数（只数表面 8 字）：" + " ".join(f"{k}{v}" for k, v in wx.items()))
    m, sb = tongfang(pillars)
    out.append(f"日主同方 {m['同']}({sb['同']})  vs  日主异方 {m['异']}({sb['异']})  ← 括号 = 地支附属之气")
    ss_ = shensha(pillars)
    out.append("神煞：" + ("；".join(ss_) if ss_ else "无常用神煞"))
    from .zengyun import report as _zy
    out.extend(_zy(pillars))
    out.append("幸运数字（喜用神五行的河图数）：" + " ".join(f"{k}={v}" for k, v in LUCKY.items()))
    lt, ld = lianghua(pillars)
    out.append(f"量化五行力（简化版）总分 {lt:+.0f} → {'身强' if lt > 0 else '身弱'}"
               f"（{ld}；未计透干增值与冲合，接近 0 时要人工复核）")
    hv, hs = hannuan(pillars)
    out.append(f"寒暖燥湿总分 {hv:+d} → {hs}（±6 之内为中和）")
    out.append("—— 取用方法提示（只是起点，最后要人工判断）——")
    out.extend("  " + x for x in quyong(pillars))
    yun = term.getYun(1 if sex in ("男", "M", "m") else 0)
    out.append(f"起运：出生后 {yun.getStartYear()}年{yun.getStartMonth()}个月{yun.getStartDay()}天 起运"
               f"（{yun.getStartSolar().toYmd()}）")
    dy = [f"{x.getStartAge()}岁({x.getStartYear()}) {x.getGanZhi()}" for x in yun.getDaYun()[1:9]]
    out.append("大运：" + " | ".join(dy))
    out.append(numerology.render(y, mo, d, this_year or datetime.date.today().year))
    if past:
        from . import past as past_mod
        out.append(past_mod.report(pillars, yun.getDaYun(), y, today))
    return "\n".join(out)
