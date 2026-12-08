"""大六壬起课（依徐伟刚《袖里乾坤》的取法）
用法：
  python -m mingli liuren 年 月 日 时 分            # 按公历时间起课，月将按中气自动换
  python -m mingli liuren ke 甲子 子 卯 [月支]      # 直接给 日干支 月将 占时（对书用），月支可省
  后面可加：命=卯 性别=男 岁=38            # 本命（出生年支）、行年（虚岁）
输出：天地盘、四课、三传（九宗门）、十二天将、旬空、遁干，
      以及「断法提示」：干支上神生克（说约）、初传旺衰／转煞／四废、三传空亡、
      毕法赋第 7、8、16、17、18、23、24、25、26、31、32、51、52、77、78、79、80、83/84、88 法的机械检查。
      提示只说明"课里有这个格"，最后仍要看所问之事的类神（见《大六壬说约》《毕法赋》）。
"""
import sys

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
WX_GAN = dict(zip(GAN, "木木火火土土金金水水"))
WX_ZHI = dict(zip(ZHI, "水土木木土火火土金金土水"))
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}   # 甲克乙：KE[甲]=乙
JIGONG = dict(zip(GAN, "寅辰巳未巳未申戌亥丑"))   # 日干寄宫
# 地支所寄天干（涉害计数用）
JI_GAN = {"寅": "甲", "辰": "乙", "巳": "丙戊", "未": "丁己", "申": "庚", "戌": "辛", "亥": "壬", "丑": "癸"}
JIANG_NAME = dict(zip("亥戌酉申未午巳辰卯寅丑子",
                      ["登明", "河魁", "从魁", "传送", "小吉", "胜光", "太乙", "天罡", "太冲", "功曹", "大吉", "神后"]))
# 中气 → 月将
QI_JIANG = {"雨水": "亥", "春分": "戌", "谷雨": "酉", "小满": "申", "夏至": "未", "大暑": "午",
            "处暑": "巳", "秋分": "辰", "霜降": "卯", "小雪": "寅", "冬至": "丑", "大寒": "子"}
TIANJIANG = ["贵人", "螣蛇", "朱雀", "六合", "勾陈", "青龙", "天空", "白虎", "太常", "玄武", "太阴", "天后"]
GUI = {"甲": "丑未", "戊": "丑未", "庚": "丑未", "乙": "子申", "己": "子申",
       "丙": "亥酉", "丁": "亥酉", "壬": "巳卯", "癸": "巳卯", "辛": "午寅"}   # 昼贵、夜贵
XING = {"子": "卯", "卯": "子", "寅": "巳", "巳": "申", "申": "寅",
        "丑": "戌", "戌": "未", "未": "丑", "辰": "辰", "午": "午", "酉": "酉", "亥": "亥"}
YIMA = {"申": "寅", "子": "寅", "辰": "寅", "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥", "亥": "巳", "卯": "巳", "未": "巳"}
GAN_HE = dict(zip(GAN, "己庚辛壬癸甲乙丙丁戊"))
SANHE = {"申": "申子辰", "子": "申子辰", "辰": "申子辰", "寅": "寅午戌", "午": "寅午戌", "戌": "寅午戌",
         "巳": "巳酉丑", "酉": "巳酉丑", "丑": "巳酉丑", "亥": "亥卯未", "卯": "亥卯未", "未": "亥卯未"}


def zi(i): return ZHI[i % 12]
def wx(c): return WX_GAN.get(c) or WX_ZHI[c]
def kes(a, b): return KE[wx(a)] == wx(b)          # a 克 b
def yang(c): return (GAN.index(c) if c in GAN else ZHI.index(c)) % 2 == 0


def tianpan(jiang, shi):
    d = ZHI.index(jiang) - ZHI.index(shi)
    return {z: zi(ZHI.index(z) + d) for z in ZHI}   # 地盘 z 上的天盘神


def sike(gan, zhi, tp):
    s1 = tp[JIGONG[gan]]; s2 = tp[s1]; s3 = tp[zhi]; s4 = tp[s3]
    return [(s1, gan), (s2, s1), (s3, zhi), (s4, s3)]   # (上神, 下)


def shehai_depth_jigan(up, down, zei):
    """上神从所临地盘顺行回本家，数受克次数（地盘支 + 所寄天干）。
    zei=True：下贼上，数克上神者；False：上克下，数上神所克者。"""
    n = 0
    i = ZHI.index(down) if down in ZHI else ZHI.index(JIGONG[down])
    while True:
        i += 1; z = zi(i)
        for c in z + JI_GAN.get(z, ""):
            if (zei and kes(c, up)) or (not zei and kes(up, c)): n += 1
        if z == up: break
    return n


CANG = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙", "辰": "戊乙癸", "巳": "丙庚戊",
        "午": "丁己", "未": "己丁乙", "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
def shehai_depth_cang(up, down, zei):
    """《大六壬说约》的数法：路上地支本身＋所藏天干（不计本位）"""
    n = 0
    i = ZHI.index(down) if down in ZHI else ZHI.index(JIGONG[down])
    while True:
        i += 1; z = zi(i)
        if z == up: break
        for c in z + CANG[z]:
            if (zei and kes(c, up)) or (not zei and kes(up, c)): n += 1
    return n


def shehai_depth_yuan(up, down, zei):
    """袁树珊《大六壬探原》（依《课经》）：从上神所临之位（连所临之位本身）数到本位前一位，
    地支本身＋寄宫天干。用此法全部 720 课得涉害 63 课、复等 1 课，与《探原》所记相符。"""
    n = 0
    i = ZHI.index(down) if down in ZHI else ZHI.index(JIGONG[down])
    i -= 1
    while True:
        i += 1; z = zi(i)
        if z == up: break
        for c in z + JI_GAN.get(z, ""):
            if (zei and kes(c, up)) or (not zei and kes(up, c)): n += 1
    return n


def shehai_depth_mengzhong(up, down, zei):
    """古法（孟仲法）：不数深浅，全部当作一样深，直接取临孟、再临仲者为用。
    《大六壬指南》心印赋；《壬占汇选》邵彦和、方本、郭氏等古案 50 个涉害课中 48 个与此相符。"""
    return 0


shehai_depth = shehai_depth_mengzhong      # 程序默认：孟仲法（《大六壬指南》、《壬占汇选》古案）


def pick(cands, gan, ke, how):
    """cands: [(上神, 下, 课序)]，从多个中取一个"""
    uniq = {}
    for c in cands: uniq.setdefault(c[0], c)
    cands = list(uniq.values())
    if len(cands) == 1: return cands[0][0], how
    bi = [c for c in cands if yang(c[0]) == yang(gan)]
    if len(bi) == 1: return bi[0][0], "比用"
    pool = bi if bi else cands
    if how in ("遥克", "弹射", "蒿矢"):  # 遥克俱比俱不比：取近日（第二课→第四课）
        return pool[0][0], how + "（取近）"
    zei = (how == "重审")
    depth = [(shehai_depth(c[0], c[1], zei), c) for c in pool]
    m = max(d for d, _ in depth)
    top = [c for d, c in depth if d == m]
    if len(top) == 1: return top[0][0], "涉害"
    def ji(c):
        d = c[1] if c[1] in ZHI else JIGONG[c[1]]
        return "寅申巳亥子午卯酉辰戌丑未".index(d) // 4
    top.sort(key=ji)
    if ji(top[0]) < ji(top[1]): return top[0][0], "涉害（孟仲）"
    return (top[0][0] if False else (pool[0][0] if yang(gan) else None)), "涉害（复等）"


def sanchuan(gan, zhi, jiang, shi):
    tp = tianpan(jiang, shi)
    k = sike(gan, zhi, tp)
    fuyin = jiang == shi
    fanyin = all(ZHI.index(tp[z]) == (ZHI.index(z) + 6) % 12 for z in ZHI)
    up1, up3 = k[0][0], k[2][0]
    nxt = lambda z: tp[z]
    zei = [(u, d, i) for i, (u, d) in enumerate(k) if kes(d, u)]
    ke_ = [(u, d, i) for i, (u, d) in enumerate(k) if kes(u, d)]

    if fuyin:
        if zei or ke_:
            chu = (zei or ke_)[0][0]; how = "伏吟（有克）"
        else:
            chu = up1 if yang(gan) else up3; how = "伏吟"
        zhong = XING[chu]
        if zhong == chu: zhong = up3 if chu == up1 else up1   # 初传自刑：干上发用取支，支上发用取干
        mo = XING[zhong]
        if mo == zhong or mo == chu: mo = zi(ZHI.index(zhong) + 6)
        return tp, k, [chu, zhong, mo], how
    if fanyin and not (zei or ke_):
        return tp, k, [YIMA[zhi], up3, up1], "返吟（无克，井栏射）"

    if zei or ke_:
        if zei: chu, how = pick(zei, gan, k, "重审")
        else: chu, how = pick(ke_, gan, k, "元首")
        if how == "涉害（复等）": chu = up1 if yang(gan) else up3
        if fanyin: how = "返吟（" + how + "）"
        return tp, k, [chu, nxt(chu), nxt(nxt(chu))], how

    bazhuan = JIGONG[gan] == zhi
    if bazhuan:   # 八专日无克：不论遥克
        if yang(gan): chu = zi(ZHI.index(up1) + 2)
        else: chu = zi(ZHI.index(k[3][0]) - 2)
        return tp, k, [chu, up1, up1], "八专"
    # 遥克：二三四课上神与日干
    shen_ke = [(u, d, i) for i, (u, d) in enumerate(k) if i > 0 and kes(u, gan)]
    ri_ke = [(u, d, i) for i, (u, d) in enumerate(k) if i > 0 and kes(gan, u)]
    if shen_ke or ri_ke:
        if shen_ke: chu, how = pick(shen_ke, gan, k, "蒿矢")
        else: chu, how = pick(ri_ke, gan, k, "弹射")
        return tp, k, [chu, nxt(chu), nxt(nxt(chu))], "遥克·" + how

    distinct = len({(u, JIGONG.get(d, d)) for u, d in k})   # 日干按寄宫比较
    if distinct == 4:        # 昴星
        if yang(gan):
            return tp, k, [tp["酉"], up3, up1], "昴星（虎视）"
        di = [z for z in ZHI if tp[z] == "酉"][0]
        return tp, k, [di, up1, up3], "昴星（冬蛇掩目）"
    # 别责
    if yang(gan):
        chu = tp[JIGONG[GAN_HE[gan]]]
    else:
        s = SANHE[zhi]; chu = s[(s.index(zhi) + 1) % 3]
    return tp, k, [chu, up1, up1], "别责"


def tianjiang(gan, jiang, shi, tp):
    zhou = shi in "卯辰巳午未申"
    g = GUI[gan][0 if zhou else 1]
    pos = [z for z in ZHI if tp[z] == g][0]
    shun = pos in "亥子丑寅卯辰"
    m = {}
    for i, name in enumerate(TIANJIANG):
        m[zi(ZHI.index(g) + (i if shun else -i))] = name
    return m, ("昼" if zhou else "夜"), shun


def xunkong(gan, zhi):
    d = (ZHI.index(zhi) - GAN.index(gan)) % 12
    return zi(d + 10) + zi(d + 11)


LIUQIN = {0: "兄弟", 1: "子孙", 2: "妻财", 3: "官鬼", 4: "父母"}
def liuqin(gan, z):
    order = "木火土金水"
    d = (order.index(wx(z)) - order.index(wx(gan))) % 5
    return {0: "兄弟", 1: "子孙", 2: "妻财", 3: "官鬼", 4: "父母"}[d]


def show(gz, jiang, shi, extra="", yuezhi=None, ming=None, sex=None, age=None):
    gan, zhi = gz[0], gz[1]
    tp, k, sc, how = sanchuan(gan, zhi, jiang, shi)
    tj, zy, shun = tianjiang(gan, jiang, shi, tp)
    print(f"{extra}{gz}日 {JIANG_NAME[jiang]}{jiang}将 {shi}时  旬空：{xunkong(gan, zhi)}  "
          f"贵人：{zy}贵 {'顺' if shun else '逆'}行")
    if shi in "寅酉":
        other = GUI[gan][1 if zy == "昼" else 0]
        pos = [z for z in ZHI if tp[z] == other][0]; sh2 = pos in "亥子丑寅卯辰"
        tj2 = {zi(ZHI.index(other) + (n if sh2 else -n)): nm for n, nm in enumerate(TIANJIANG)}
        print(f"  ※ {shi}时是昼夜交界：古人按季节（夏天日长）常改用{'夜' if zy == '昼' else '昼'}贵，"
              f"那样三传天将是 " + "、".join(tj2[z] for z in sanchuan(gan, zhi, jiang, shi)[2]))
    print("天地盘（地盘→天盘·天将）：")
    print("  " + "  ".join(f"{z}→{tp[z]}·{tj[tp[z]]}" for z in ZHI))
    print("四课：  " + "   ".join(f"{u}/{d}" for u, d in reversed(k)) + "   （第四课…第一课，上神/下）")
    print(f"三传：{how}")
    if "涉害" in how:
        global shehai_depth
        alts = {}
        for name, f in (("袁树珊《探原》深浅法", shehai_depth_yuan), ("《袖里乾坤》深浅法", shehai_depth_jigan)):
            _o = shehai_depth; shehai_depth = f
            try: alt = sanchuan(gan, zhi, jiang, shi)[2]
            finally: shehai_depth = _o
            if alt != sc: alts.setdefault("".join(alt), []).append(name)
        for a, names in alts.items():
            print(f"  ※ 按{'、'.join(names)}，三传会是 {a}；程序用古法孟仲取（《大六壬指南》、《壬占汇选》古案）")
    for name, z in zip("初中末", sc):
        print(f"  {name}传 {z}  {liuqin(gan, z)}  {tj[z]}  遁{dungan(gan, zhi, z) or '空'}")
    if ming or (sex and age):
        show_nianming(gan, tp, tj, ming, sex, age)
    print("断法提示（只列符合条件的，最后要结合所问之事的类神判断）：")
    for t in tishi(gan, zhi, tp, k, sc, tj, yuezhi):
        print("  · " + t)
    return sc, how


# ---------------- 断法提示（大六壬说约 + 毕法赋，只做机械条件检查） ----------------
LU = dict(zip(GAN, "寅卯巳午巳午申酉亥子"))
CS = {"木": "亥", "火": "寅", "金": "巳", "水": "申", "土": "申"}      # 五行长生（土随水）
STAGE = "长生 沐浴 冠带 临官 帝旺 衰 病 死 墓 绝 胎 养".split()
LIUHE = {a: b for p in ["子丑", "寅亥", "卯戌", "辰酉", "巳申", "午未"] for a, b in (p, p[::-1])}
LIUHAI = {a: b for p in ["子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"] for a, b in (p, p[::-1])}
SEASON = {"寅": "木", "卯": "木", "巳": "火", "午": "火", "申": "金", "酉": "金", "亥": "水", "子": "水",
          "辰": "土", "戌": "土", "丑": "土", "未": "土"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}


def stage(c, z):
    """c（干或支）的五行，在地支 z 处于十二长生的哪一位"""
    return STAGE[(ZHI.index(z) - ZHI.index(CS[wx(c)])) % 12]


def sheng(a, b): return SHENG[wx(a)] == wx(b)          # a 生 b


def wangshuai(z, yuezhi):
    ling = SEASON[yuezhi]; w = wx(z)
    if w == ling: return "旺"
    if SHENG[ling] == w: return "相"
    if SHENG[w] == ling: return "休"
    if KE[w] == ling: return "囚"
    return "死"


def dungan(gan, zhi, z):
    xs = (ZHI.index(zhi) - GAN.index(gan)) % 12     # 旬首（甲）所在地支
    d = (ZHI.index(z) - xs) % 12
    return GAN[d] if d < 10 else None


def chong(a, b): return (ZHI.index(a) - ZHI.index(b)) % 12 == 6
def xing(a, b): return XING[a] == b or XING[b] == a


def rel(up, down):
    """上神对下（干或支）的关系，从下的角度讲"""
    if wx(up) == wx(down): return "比和"
    if sheng(up, down): return "生（得助）"
    if kes(up, down): return "克（受压）"
    if sheng(down, up): return "泄（脱气、耗力）"
    return "我克（财，要出力去拿）"


def tishi(gan, zhi, tp, k, sc, tj, yuezhi=None):
    kong = xunkong(gan, zhi)
    gs, zs = k[0][0], k[2][0]          # 干上神、支上神
    chu, zhong, mo = sc
    out = []
    out.append(f"干上{gs}对日干{gan}：{rel(gs, gan)}　支上{zs}对日支{zhi}：{rel(zs, zhi)}"
               "　（说约：生干吉，克干凶；干＝自己，支＝对方／家宅）")
    if yuezhi:
        ws = wangshuai(chu, yuezhi)
        out.append(f"初传{chu}在{yuezhi}月为「{ws}」　（旺相有力；休囚死无力）")
        season = {"寅卯辰": "春", "巳午未": "夏", "申酉戌": "秋", "亥子丑": "冬"}
        ss = [v for kk, v in season.items() if yuezhi in kk][0]
        if chu == {"春": "卯", "夏": "午", "秋": "酉", "冬": "子"}[ss]:
            out.append("初传是转煞（当季最旺之神）：物极必反，吉不能保，凶也将消")
        if chu == {"春": "酉", "夏": "子", "秋": "卯", "冬": "午"}[ss]:
            out.append("初传是四废：百事难成；要等废神当令的月份才有转机")
    ksc = [z for z in sc if z in kong]
    if ksc:
        msg = "三传旬空：" + "、".join(f"{n}传{z}" for n, z in zip("初中末", sc) if z in kong)
        if chu in kong: msg += "（初传空：事情起不来／消息不实）"
        if mo in kong: msg += "（末传空：没有结果）"
        out.append(msg)
    # 毕法赋
    if gs == LU[gan]: out.append("第7法 旺禄临身：干上是日禄，宜守成，谋事省力；乘玄武白虎或空亡则禄被夺")
    if stage(gan, gs) == "帝旺" and gs != LU[gan]: out.append("第7法 旺神临身：干上是日干帝旺，宜守不宜动")
    if zs == LU[gan]: out.append("第8法 权摄不正（禄临支）：自己做不了主，受制于人")
    if gs in kong and tj[gs] == "天空": out.append("第16法 空上乘空：干上空亡又乘天空，全是空话，事莫追")
    if all((ZHI.index(sc[i + 1]) - ZHI.index(sc[i])) % 12 == 1 for i in range(2)) and ksc:
        out.append("第17法 进茹空亡：三传顺进而逢空，宜退不宜进")
    if all((ZHI.index(sc[i]) - ZHI.index(sc[i + 1])) % 12 == 1 for i in range(2)) and ksc:
        out.append("第18法 踏脚空亡：三传退行而逢空，宜进不宜退")
    if chu == zs and mo == gs: out.append("第23法 支传干：别人来求我办事，吉凶皆成")
    if chu == gs and mo == zs: out.append("第24法 干传支：我去求别人，事多勉强")
    dg = {z: dungan(gan, zhi, z) for z in set(sc + [gs, zs])}
    if "丁" in dg.values():
        where = "、".join(z for z, g in dg.items() if g == "丁")
        if wx(gan) == "金": out.append(f"第25法 金日逢丁：{where}遁丁克金，主有凶事变动")
        elif wx(gan) == "水": out.append(f"第26法 水日逢丁：{where}遁丁为财，主财动")
        else: out.append(f"{where}遁丁（丁神主动）：事情有变动、出行之象")
    if sheng(chu, zhong) and sheng(zhong, mo) and sheng(mo, gan) or \
       sheng(mo, zhong) and sheng(zhong, chu) and sheng(chu, gan):
        out.append("第31法 三传递生到干：有人层层推荐、扶持")
    if kes(chu, zhong) and kes(zhong, mo) and kes(mo, gan) or \
       kes(mo, zhong) and kes(zhong, chu) and kes(chu, gan):
        out.append("第32法 三传递克到干：众人相欺、群起攻之")
    if set(sc) == set(SANHE[chu]):
        fan = [x for x in (gs, zs) if chong(x, zhong) or LIUHAI[x] == zhong or xing(x, zhong)]
        out.append("第83法 三传三合局：万事喜合，易成" + (
            f"；但干支上神{''.join(fan)}冲／刑／害中传{zhong}＝第84法 合中犯杀，笑里藏刀" if fan else ""))
    if sheng(gs, zhi) and sheng(zs, gan): out.append("第77法 互生：干上生支、支上生干，彼此有益，利合作")
    if sheng(gs, gan) and sheng(zs, zhi): out.append("第77法 俱生：干支各得上神生，凡事有益")
    if stage(gan, gs) == "帝旺" and stage(zhi, zs) == "帝旺": out.append("第78法 皆旺：宜坐守，不宜远谋")
    if stage(zhi, gs) == "帝旺" and stage(gan, zs) == "帝旺": out.append("第78法 互旺：宜坐享其成，不宜妄动")
    if stage(gan, gs) == "绝" and stage(zhi, zs) == "绝": out.append("第79法 干支值绝：旧事了结，宜结束不宜开始")
    if stage(gan, gs) == "死" and stage(zhi, zs) == "死": out.append("第80法 人宅皆死：诸事宜止，不宜谋动")
    if stage(gan, gs) == "墓": out.append("第88法 干乘墓：人昏沉，事暗昧不明")
    if stage(zhi, zs) == "墓": out.append("第88法 支乘墓：家宅／对方昏沉不振")
    if tp["亥"] == "戌" and "戌" in sc + [gs, zs]: out.append("第51法 魁度天门（戌加亥）：诸事被阻")
    if tp["寅"] == "辰" and "辰" in sc + [gs, zs]: out.append("第52法 罡塞鬼户（辰加寅）：谋事无阻")
    return out


def xingnian(sex, age):
    """行年：男 1 岁起丙寅顺行，女 1 岁起壬申逆行（age 用虚岁；邵彦和有时以生日为界换行年）"""
    n = age - 1
    if sex == "男": return GAN[(2 + n) % 10] + ZHI[(2 + n) % 12]
    return GAN[(8 - n) % 10] + ZHI[(8 - n) % 12]


def show_nianming(gan, tp, tj, ming=None, sex=None, age=None):
    rows = []
    if ming: rows.append(("本命", ming))
    if sex and age: xn = xingnian(sex, age); rows.append((f"行年{xn}", xn[1]))
    for name, z in rows:
        up = tp[z]
        print(f"{name}（{z}）上神 {up}·{tj[up]}　{up}对{z}：{rel(up, z)}　{up}是日干的{liuqin(gan, up)}")


def by_time(y, mo, d, h, mi):
    from lunar_python import Solar
    s = Solar.fromYmdHms(y, mo, d, h, mi, 0); l = s.getLunar()
    gz = l.getDayInGanZhiExact()   # 23 点换日
    shi = l.getTimeZhi()
    qi = l.getPrevQi().getName()
    return gz, QI_JIANG[qi], shi, qi, l.getMonthZhiExact()


def main(argv):
    kw = dict(x.split("=", 1) for x in argv if "=" in x)
    a = [x for x in argv if "=" not in x]
    nm = dict(ming=kw.get("命"), sex=kw.get("性别"), age=int(kw["岁"]) if "岁" in kw else None)
    if a and a[0] == "ke":
        show(a[1], a[2], a[3], yuezhi=a[4] if len(a) > 4 else None, **nm)   # 可加第 5 个参数：月支
    else:
        y, mo, d, h, mi = map(int, a)
        gz, jiang, shi, qi, yz = by_time(y, mo, d, h, mi)
        show(gz, jiang, shi, extra=f"（{qi}后，{yz}月）", yuezhi=yz, **nm)


if __name__ == "__main__":
    main(sys.argv[1:])
