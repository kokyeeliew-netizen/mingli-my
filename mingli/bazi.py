"""八字排盘：四柱、十神、藏干、五行、强弱点数、量化五行力、寒暖燥湿、神煞、大运

方法出处见 README「参考书目」。23:00 起换日（早子时换日柱）。
"""
import datetime

from lunar_python import Solar

from . import numerology
from .mytime import KL_LON, true_solar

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


def pillars_at(ts):
    ec = eight_char(ts)
    return [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]


def run(y, mo, d, h, mi, sex="男", lon=KL_LON, tz=None, this_year=None, past=False, today=None):
    """完整八字报告（文字）。lon=None 不做真太阳时校正。past=True 加上过去印证资料。"""
    clock = datetime.datetime(y, mo, d, h, mi)
    ts, corr, off = true_solar(clock, lon, tz)
    lun = Solar.fromYmdHms(ts.year, ts.month, ts.day, ts.hour, ts.minute, 0).getLunar()
    ec = eight_char(ts)
    # 显示用农历日期：23:00 后按"子时换日"算次日
    disp = ts + datetime.timedelta(hours=1) if ts.hour == 23 else ts
    lun_disp = Solar.fromYmdHms(disp.year, disp.month, disp.day, disp.hour, disp.minute, 0).getLunar()
    pillars = [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]
    dg = pillars[2][0]
    out = []
    if lon is None:
        out.append(f"钟表时间 {clock:%Y-%m-%d %H:%M}（未做真太阳时校正）")
    else:
        h_, m_ = int(off), round((off - int(off)) * 60)
        out.append(f"钟表时间 {clock:%Y-%m-%d %H:%M}（当时 UTC+{h_}:{m_:02d}，经度 {lon}°E）"
                   f" → 真太阳时 {ts:%Y-%m-%d %H:%M}（校正 {corr:+.0f} 分钟）")
    out.append(f"农历 {lun_disp.getYearInGanZhi()}年 {lun_disp.getMonthInChinese()}月{lun_disp.getDayInChinese()}"
               f"  生肖{lun.getYearShengXiao()}（以立春为界）")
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
    out.append("幸运数字（喜用神五行的河图数）：" + " ".join(f"{k}={v}" for k, v in LUCKY.items()))
    lt, ld = lianghua(pillars)
    out.append(f"量化五行力（简化版）总分 {lt:+.0f} → {'身强' if lt > 0 else '身弱'}"
               f"（{ld}；未计透干增值与冲合，接近 0 时要人工复核）")
    hv, hs = hannuan(pillars)
    out.append(f"寒暖燥湿总分 {hv:+d} → {hs}（±6 之内为中和）")
    yun = ec.getYun(1 if sex in ("男", "M", "m") else 0)
    out.append(f"起运：出生后 {yun.getStartYear()}年{yun.getStartMonth()}个月{yun.getStartDay()}天 起运"
               f"（{yun.getStartSolar().toYmd()}）")
    dy = [f"{x.getStartAge()}岁({x.getStartYear()}) {x.getGanZhi()}" for x in yun.getDaYun()[1:9]]
    out.append("大运：" + " | ".join(dy))
    out.append(numerology.render(y, mo, d, this_year or datetime.date.today().year))
    if past:
        from . import past as past_mod
        out.append(past_mod.report(pillars, yun.getDaYun(), y, today))
    return "\n".join(out)
