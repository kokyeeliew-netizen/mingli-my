"""时家奇门（转盘）排盘

步骤：定时 → 定局 → 布地盘奇仪 → 取值符值使 → 转天盘／人盘／神盘。
定局用"拆补法"（交节即换节气，按日柱符头定上中下元）。置闰法在超神／接气期间
局数可能不同。按输入的钟表时间排盘，不做真太阳时校正。
"""
from lunar_python import Solar

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
QIYI = "戊己庚辛壬癸丁丙乙"          # 六仪三奇排布次序
XUN_YI = {"甲子": "戊", "甲戌": "己", "甲申": "庚", "甲午": "辛", "甲辰": "壬", "甲寅": "癸"}
GONG_NAME = {1: "坎一(北)", 2: "坤二(西南)", 3: "震三(东)", 4: "巽四(东南)", 5: "中五",
             6: "乾六(西北)", 7: "兑七(西)", 8: "艮八(东北)", 9: "离九(南)"}
STAR0 = {1: "天蓬", 2: "天芮", 3: "天冲", 4: "天辅", 5: "天禽", 6: "天心", 7: "天柱", 8: "天任", 9: "天英"}
DOOR0 = {1: "休门", 2: "死门", 3: "伤门", 4: "杜门", 6: "开门", 7: "惊门", 8: "生门", 9: "景门"}
RING = [1, 8, 3, 4, 9, 2, 7, 6]        # 转盘顺时针宫序（不含中五）
SHEN_YANG = ["值符", "腾蛇", "太阴", "六合", "勾陈", "朱雀", "九地", "九天"]   # 阳遁顺时针
SHEN_YIN = ["值符", "腾蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]    # 阴遁逆时针
# 拆补法：节气 -> (上, 中, 下) 元局数
JU = {"冬至": (1, 7, 4), "惊蛰": (1, 7, 4), "小寒": (2, 8, 5), "大寒": (3, 9, 6), "春分": (3, 9, 6),
      "立春": (8, 5, 2), "雨水": (9, 6, 3), "清明": (4, 1, 7), "立夏": (4, 1, 7), "谷雨": (5, 2, 8),
      "小满": (5, 2, 8), "芒种": (6, 3, 9),
      "夏至": (9, 3, 6), "白露": (9, 3, 6), "小暑": (8, 2, 5), "大暑": (7, 1, 4), "秋分": (7, 1, 4),
      "立秋": (2, 5, 8), "处暑": (1, 4, 7), "霜降": (5, 8, 2), "小雪": (5, 8, 2), "大雪": (4, 7, 1),
      "寒露": (6, 9, 3), "立冬": (6, 9, 3)}
YANG_JQ = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏", "小满", "芒种"]


def g5(p):
    return 2 if p == 5 else p          # 中五寄坤二


def ring_shift(p, k):
    return RING[(RING.index(p) + k) % 8]


def jiazi_index(gz):
    for i in range(60):
        if GAN[i % 10] + ZHI[i % 12] == gz:
            return i
    raise ValueError(f"「{gz}」不是六十甲子里的干支")


def xunshou(gz):
    i = jiazi_index(gz)
    s = i - i % 10
    return GAN[s % 10] + ZHI[s % 12]


def yuan_of_day(day_gz):
    """拆补法：日柱所属符头（甲或己日，每 5 日一元）→ (0上/1中/2下元, 符头)"""
    i = jiazi_index(day_gz)
    head = i - i % 5
    hz = ZHI[head % 12]
    if hz in "子午卯酉":
        return 0, GAN[head % 10] + hz
    if hz in "寅申巳亥":
        return 1, GAN[head % 10] + hz
    return 2, GAN[head % 10] + hz


def build(yang, ju, hour_gz):
    """阴阳遁、局数、时柱 → 盘面 dict"""
    # 1. 地盘奇仪
    di = {}
    for k, q in enumerate(QIYI):
        p = (ju - 1 + k) % 9 + 1 if yang else (ju - 1 - k) % 9 + 1
        di[p] = q
    pos_of = {v: k for k, v in di.items()}
    # 2. 旬首 → 值符、值使
    xs = xunshou(hour_gz)
    yi = XUN_YI[xs]
    xs_gong = pos_of[yi]
    zhifu = STAR0[xs_gong] if xs_gong != 5 else "天禽(寄坤，或作天芮)"
    zhishi = DOOR0[g5(xs_gong)]
    # 3. 天盘：值符随时干（时干为甲则用旬首六仪）
    hg = hour_gz[0]
    target = pos_of[yi] if hg == "甲" else pos_of[hg]
    src, dst = g5(xs_gong), g5(target)
    shift = (RING.index(dst) - RING.index(src)) % 8
    tian_star, tian_gan = {}, {}
    for p0 in RING:
        p1 = ring_shift(p0, shift)
        tian_star[p1] = STAR0[p0] + ("、天禽" if p0 == 2 else "")
        tian_gan[p1] = di[p0] + (("、" + di[5]) if p0 == 2 else "")
    # 4. 人盘：值使随时支（从旬首宫起，阳顺阴逆按九宫数数到时支）
    steps = jiazi_index(hour_gz) - jiazi_index(xs)
    dp = (xs_gong - 1 + steps) % 9 + 1 if yang else (xs_gong - 1 - steps) % 9 + 1
    dshift = (RING.index(g5(dp)) - RING.index(g5(xs_gong))) % 8
    door = {ring_shift(p0, dshift): DOOR0[p0] for p0 in RING}
    # 5. 神盘：值符随天盘值符，阳遁顺时针、阴遁逆时针
    shen = {}
    seq = SHEN_YANG if yang else SHEN_YIN
    for k, n in enumerate(seq):
        shen[ring_shift(dst, k if yang else -k)] = n
    return dict(di=di, xs=xs, yi=yi, zhifu=zhifu, zhishi=zhishi, star=tian_star, tgan=tian_gan,
                door=door, shen=shen, zhishi_gong=g5(dp), zhifu_gong=dst)


PAIR_GE = {("戊", "丙"): "青龙返首（吉）", ("丙", "戊"): "飞鸟跌穴（吉）",
           ("乙", "辛"): "青龙逃走（凶）", ("辛", "乙"): "白虎猖狂（凶）", ("丁", "癸"): "朱雀投江（凶）",
           ("癸", "丁"): "螣蛇夭矫（凶）", ("丙", "庚"): "荧入太白（凶）", ("庚", "丙"): "太白入荧（凶）",
           ("庚", "癸"): "大格（凶）", ("庚", "壬"): "上格（凶）", ("庚", "己"): "刑格（凶）",
           ("庚", "乙"): "奇格（凶）", ("庚", "丁"): "奇格（凶）", ("庚", "戊"): "伏宫格（凶）",
           ("戊", "庚"): "飞宫格（凶）", ("癸", "癸"): "天网四张（凶）"}
DE_SHI = {"乙": "己辛", "丙": "戊庚", "丁": "壬癸"}          # 三奇得使
RU_MU = {"乙": 2, "丙": 6, "丁": 8}                        # 三奇入墓宫
JI_XING = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}  # 六仪击刑
GONG_WX = {1: "水", 2: "土", 3: "木", 4: "木", 6: "金", 7: "金", 8: "土", 9: "火"}
DOOR_WX = {"休门": "水", "生门": "土", "伤门": "木", "杜门": "木", "景门": "火", "死门": "土", "惊门": "金", "开门": "金"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
BUYU = {"甲": "庚午", "乙": "辛巳", "丙": "壬辰", "丁": "癸卯", "戊": "甲寅", "己": "乙丑", "庚": "丙子",
        "辛": "丁酉", "壬": "戊申", "癸": "己未"}


def geju(r, day_gan=None, hour_gz=None, day_gz=None):
    """自动判吉凶格局"""
    out = []
    for p in RING:
        tg = r["tgan"][p].split("、")
        dg = [r["di"][p]] + ([r["di"][5]] if p == 2 else [])
        for t in tg:
            for d in dg:
                if (t, d) in PAIR_GE:
                    out.append(f"{GONG_NAME[p]}：天{t}加地{d} = {PAIR_GE[(t, d)]}")
                if t in DE_SHI and d in DE_SHI[t]:
                    out.append(f"{GONG_NAME[p]}：{t}奇得使（吉）")
            if t in RU_MU and RU_MU[t] == p:
                out.append(f"{GONG_NAME[p]}：{t}奇入墓（凶，百事不宜）")
            if t in JI_XING and JI_XING[t] == p and t == r["yi"]:
                out.append(f"{GONG_NAME[p]}：六仪击刑（凶，一动有灾伤）")
        d = r["door"][p]
        if "丙" in tg and d == "生门" and "丁" in dg:
            out.append(f"{GONG_NAME[p]}：天遁（丙+生门+地丁，大吉）")
        if "乙" in tg and d == "开门" and "己" in dg:
            out.append(f"{GONG_NAME[p]}：地遁（乙+开门+地己，大吉）")
        if "丁" in tg and d == "休门" and r["shen"].get(p) == "太阴":
            out.append(f"{GONG_NAME[p]}：人遁（丁+休门+太阴，大吉）")
        if KE[DOOR_WX[d]] == GONG_WX[p]:
            out.append(f"{GONG_NAME[p]}：{d}迫（门克宫，凶）")
    if r["di"].get(r["zhishi_gong"]) == "丁":
        out.append("玉女守门（值使落地盘丁奇：宜喜庆、婚姻、宴会）")
    sh = (RING.index(r["zhifu_gong"]) - RING.index(g5(next(k for k, v in r["di"].items() if v == r["yi"])))) % 8
    if sh == 0:
        out.append("伏吟（星不动：主迟滞，利主不利客）")
    if sh == 4:
        out.append("反吟（星到对宫：主反复、速变，利客不利主）")
    if day_gz:
        dgan = day_gz[0] if day_gz[0] != "甲" else XUN_YI[xunshou(day_gz)]
        for p in RING:
            tg = r["tgan"][p].split("、")
            dgl = [r["di"][p]] + ([r["di"][5]] if p == 2 else [])
            if "庚" in tg and dgan in dgl and dgan != "庚":
                out.append(f"{GONG_NAME[p]}：伏干格（庚加日干，主客都不利）")
            if dgan in tg and "庚" in dgl and dgan != "庚":
                out.append(f"{GONG_NAME[p]}：飞干格（日干加庚，主客都不利）")
    if day_gan and hour_gz and BUYU[day_gan] == hour_gz:
        out.append("五不遇时（时干克日干：百事不宜）")
    return out


def show(r, head, day_gan=None, hour_gz=None, day_gz=None):
    out = [head, f"旬首 {r['xs']}（遁于{r['yi']}）  值符 {r['zhifu']} → {GONG_NAME[r['zhifu_gong']]}"
                 f"   值使 {r['zhishi']} → {GONG_NAME[r['zhishi_gong']]}"]
    for p in [4, 9, 2, 3, 5, 7, 8, 1, 6]:
        if p == 5:
            out.append(f"  {GONG_NAME[5]:<8} 地盘:{r['di'][5]}（寄坤二）")
            continue
        out.append(f"  {GONG_NAME[p]:<8} 神:{r['shen'][p]:<3} 星:{r['star'][p]:<6} 门:{r['door'][p]}"
                   f"  天盘:{r['tgan'][p]:<4} 地盘:{r['di'][p]}")
    g = geju(r, day_gan, hour_gz, day_gz)
    out.append("格局：" + ("；".join(g) if g else "无常见吉凶格"))
    return "\n".join(out)


def locate(y, m, d, h, mi=0):
    """公历时间 → (阳遁?, 局数, 四柱, 节气, 元, 符头)"""
    lun = Solar.fromYmdHms(y, m, d, h, mi, 0).getLunar()
    ec = lun.getEightChar()
    ec.setSect(1)
    jq = lun.getPrevJieQi(True).getName()   # 当前所处节气（含节与中气）
    yi, head = yuan_of_day(ec.getDay())
    pillars = [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]
    return jq in YANG_JQ, JU[jq][yi], pillars, jq, yi, head


def by_time(y, m, d, h, mi=0):
    yang, ju, p, jq, yi, head = locate(y, m, d, h, mi)
    hd = (f"{y}-{m:02d}-{d:02d} {h:02d}:{mi:02d}  四柱 {' '.join(p)}\n"
          f"节气 {jq}，符头 {head} → {'上中下'[yi]}元 → {'阳' if yang else '阴'}遁{ju}局（拆补法）")
    return show(build(yang, ju, p[3]), hd, p[2][0], p[3], p[2])


def by_ju(yin_yang, ju, hour_gz, day_gz=None):
    """直接指定局：('阳', 3, '庚午', '甲子')"""
    head = f"{yin_yang}遁{ju}局 {hour_gz}时" + (f"（{day_gz}日）" if day_gz else "")
    return show(build(yin_yang == "阳", int(ju), hour_gz), head,
                day_gz[0] if day_gz else None, hour_gz, day_gz)
