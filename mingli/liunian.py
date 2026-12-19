"""紫微流年简盘（詹惟中《开运农民历》的看法）

流年命宫固定在流年地支（2027 丁未年 → 未宫是"本命宫"），再按个人的
  农历出生月：天姚（桃花）、左辅右弼（人脉）、天刑（血光）
  出生时辰：  文昌文曲（功名考运）、地空地劫（破财）
  农历出生年尾数（年干）：天魁天钺（贵人）、禄存（财运）、擎羊陀罗（疾厄）
排进十二宫，看今年每颗星落在哪一宫。
星的位置用紫微斗数通行安星法（与 iztro 一致），书中 12 个月、12 时辰、10 个尾数的分组全部吻合。
"""
import datetime
from lunar_python import Solar

ZHI = "子丑寅卯辰巳午未申酉戌亥"
GAN = "甲乙丙丁戊己庚辛壬癸"
GONG = ["本命", "兄弟", "夫妻", "子女", "财帛", "疾厄", "迁移", "奴仆", "官禄", "田宅", "福德", "父母"]
LU = dict(zip(GAN, "寅卯巳午巳午申酉亥子"))
KUIYUE = {"甲": "丑未", "戊": "丑未", "庚": "丑未", "乙": "子申", "己": "子申",
          "丙": "亥酉", "丁": "亥酉", "辛": "午寅", "壬": "卯巳", "癸": "卯巳"}
MEANING = {"天姚": "桃花", "左辅": "人脉", "右弼": "人脉", "天刑": "血光",
           "文昌": "功名考运", "文曲": "功名才艺", "地空": "破财（突然）", "地劫": "破财（慢慢漏）",
           "天魁": "贵人（男）", "天钺": "贵人（女）", "禄存": "财运", "擎羊": "疾厄（急）", "陀罗": "疾厄（慢）"}


# 詹惟中 2027 书把两个时辰放同一页（宫位一样，但星名对调），页面上标的星名只对其中一个时辰
SWAP_GONGMING = set("子丑寅申亥")   # 这些时辰：书页上写"文昌"的宫其实是文曲，反之亦然
SWAP_POCAI = set("丑寅卯辰巳")      # 这些时辰：书页上写"天空"的宫其实是地劫，反之亦然


def _z(base, step):
    return ZHI[(ZHI.index(base) + step) % 12]


def stars(year_gan, lunar_month, hour_zhi):
    """出生年干、农历月（1–12）、时支 → {星: 地支}"""
    m, h = lunar_month - 1, ZHI.index(hour_zhi)
    lu = LU[year_gan]
    kui, yue = KUIYUE[year_gan]
    return {"天姚": _z("丑", m), "左辅": _z("辰", m), "右弼": _z("戌", -m), "天刑": _z("酉", m),
            "文昌": _z("戌", -h), "文曲": _z("辰", h), "地劫": _z("亥", h), "地空": _z("亥", -h),
            "天魁": kui, "天钺": yue, "禄存": lu, "擎羊": _z(lu, 1), "陀罗": _z(lu, -1)}


def gong(zhi, year_zhi):
    """流年命宫在 year_zhi，逆时针排十二宫"""
    return GONG[(ZHI.index(year_zhi) - ZHI.index(zhi)) % 12]


def birth_info(ts):
    """真太阳时 → (农历年干, 农历月, 时支, 是否闰月)。23:00 后算次日（子时换日）。"""
    d = ts + datetime.timedelta(hours=1) if ts.hour == 23 else ts
    lu = Solar.fromYmdHms(d.year, d.month, d.day, d.hour, d.minute, 0).getLunar()
    mon = lu.getMonth()
    leap = mon < 0
    mon = abs(mon)
    if leap and lu.getDay() > 15:        # 闰月下半月算下一个月（与紫微程序 iztro 相同）
        mon = mon % 12 + 1
    return lu.getYearGan(), mon, ZHI[((ts.hour + 1) // 2) % 12], leap


def render(ts, year):
    yg, mon, hz, leap = birth_info(ts)
    yz = Solar.fromYmd(year, 7, 1).getLunar().getYearZhi()
    s = stars(yg, mon, hz)
    out = [f"【紫微流年简盘 {year} 年（詹惟中看法）】流年命宫在 {yz} 宫",
           f"  农历出生：年干 {yg}（尾数 {(GAN.index(yg) + 4) % 10}）"
           f"、{mon} 月{'（闰月：十五以前算本月，十六以后算下月）' if leap else ''}、{hz} 时"]
    for k in ("天姚", "左辅", "右弼", "天刑", "文昌", "文曲", "地空", "地劫", "天魁", "天钺", "禄存", "擎羊", "陀罗"):
        out.append(f"  {k}（{MEANING[k]}）→ {s[k]}宫 = {gong(s[k], yz)}宫")
    if year == 2027:
        if hz in SWAP_GONGMING:
            out.append(f"  ⚠ 詹惟中书中{hz}时和另一个时辰同页，页上的文昌、文曲对调了；以上面程序结果为准")
        if hz in SWAP_POCAI:
            out.append(f"  ⚠ 詹惟中书中{hz}时和另一个时辰同页，页上的地空、地劫对调了；以上面程序结果为准")
    return "\n".join(out)
