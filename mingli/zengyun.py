"""白鹤鸣《八字摆阵抢旺运》室内方位增运：由日干、年支、月支算出各类增运方位（24 山）

正财位"日元克方位，阴阳相见"；偏财"同阴同阳"；升职＝克日干阴阳相异（正官）、权力＝同（七杀）；
名誉＝生日干阴阳相异（正印）；健康＝日干本位。
方位取法照书中速查表：目标天干若是甲乙丙丁庚辛壬癸，取该干及其禄位地支（辛→辛、酉；丙→丙、巳）；
目标是戊→辰、戌，己→丑、未（24 山没有戊己）。
"""
from .bazi import GAN, GAN_WX, GAN_YY, SHENG, KE

# 24 山中心度数
SHAN24 = "子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥壬"
DEG = {s: (i * 15) % 360 for i, s in enumerate(SHAN24)}
LU = dict(zip("甲乙丙丁庚辛壬癸", "寅卯巳午申酉亥子"))
TU = {"戊": "辰戌", "己": "丑未"}
WENCHANG = dict(zip(GAN, "巳午申酉申酉亥子寅卯"))
YUEDE = {**dict.fromkeys("寅午戌", "丙"), **dict.fromkeys("申子辰", "壬"),
         **dict.fromkeys("亥卯未", "甲"), **dict.fromkeys("巳酉丑", "庚")}
TIANDE = dict(zip("寅卯辰巳午未申酉戌亥子丑", "丁申壬辛亥甲癸寅丙乙巳庚"))
XIANCHI = {**dict.fromkeys("申子辰", "酉"), **dict.fromkeys("寅午戌", "卯"),
           **dict.fromkeys("巳酉丑", "午"), **dict.fromkeys("亥卯未", "子")}
HONGLUAN = dict(zip("子丑寅卯辰巳午未申酉戌亥", "卯寅丑子亥戌酉申未午巳辰"))
CHONG = dict(zip("子丑寅卯辰巳午未申酉戌亥", "午未申酉戌亥子丑寅卯辰巳"))


def fang(s):
    """24 山 → 八方白话（正东方、东偏东北…）"""
    d = DEG[s]
    main = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    k = round(d / 45) % 8
    off = d - k * 45
    if off > 180:
        off -= 360
    if off == 0:
        return ("正" if k % 2 == 0 else "") + main[k] + ("方" if k % 2 == 0 else "")
    nb = main[(k + (1 if off > 0 else -1)) % 8]
    return f"{main[k]}偏{nb}"


def pos(stem):
    if stem in TU:
        return list(TU[stem])
    return [stem, LU[stem]]


def target(day, rel, same):
    """rel: 'ke'=日干所克, 'kewo'=克日干, 'shengwo'=生日干, 'self'"""
    w = GAN_WX[day]
    tw = {"ke": KE[w], "kewo": [k for k, v in KE.items() if v == w][0],
          "shengwo": [k for k, v in SHENG.items() if v == w][0], "self": w}[rel]
    for g in GAN:
        if GAN_WX[g] == tw and (GAN_YY[g] == GAN_YY[day]) == same:
            return g


def fangwei(day, year_zhi, month_zhi):
    rows = []
    def add(name, ps, item):
        rows.append((name, "、".join(f"{p}（{fang(p)}）" for p in ps), item))
    add("正财", pos(target(day, "ke", False)), "招财宝盒")
    add("偏财", pos(target(day, "ke", True)), "招财宝盒")
    add("升职", pos(target(day, "kewo", False)), "玉印")
    add("权力", pos(target(day, "kewo", True)), "玉印")
    add("名誉", pos(target(day, "shengwo", False)), "玉塔")
    add("聪明（文昌）", [WENCHANG[day]], "文昌塔、书桌")
    add("健康", pos(day), "玉靠山或山水画")
    td, yd = TIANDE[month_zhi], YUEDE[month_zhi]
    add("贵人（天德、月德）", list(dict.fromkeys([td, yd])), "福星／福禄寿像")
    add("桃花（咸池）", [XIANCHI[year_zhi]], "花瓶插鲜花")
    add("婚嫁（红鸾）", [HONGLUAN[year_zhi]], "和合宝盒（红纸写两人姓名八字）")
    add("心愿（天喜）", [CHONG[HONGLUAN[year_zhi]]], "喜鹊图")
    return rows


def report(pillars):
    dg, yz, mz = pillars[2][0], pillars[0][1], pillars[1][1]
    L = ["方位增运（白鹤鸣《八字摆阵抢旺运》，在家中心用罗盘量 24 山）："]
    for name, ps, item in fangwei(dg, yz, mz):
        L.append(f"  {name}：{ps}　摆{item}")
    L.append("  （桃花另一法：男放床于正财位、女放床于正官位；效果因人而异，以喜用五行为最显著）")
    return L
