"""八宅（大游年）：宅卦八方吉凶 + 命卦东西四命
用法：
  python -m mingli bazhai 子              # 坐山（二十四山任一）→ 宅卦与八方星
  python -m mingli bazhai 子 1987 男      # 再加出生年（立春后）与性别 → 命卦、宅命合不合
依据：《阳宅十书·论大游年》游年歌：
  乾六天五祸绝延生，坎五天生延绝祸六，艮六绝祸生延天五，震延生祸绝五天六，
  巽天五六祸生绝延，离六五绝延祸生天，坤天延绝生祸五六，兑生祸延绝六五天。
（每句从本卦起，按 乾坎艮震巽离坤兑 的次序往后排）
"""
import sys

ORDER = "乾坎艮震巽离坤兑"
SONG = {"乾": "六天五祸绝延生", "坎": "五天生延绝祸六", "艮": "六绝祸生延天五", "震": "延生祸绝五天六",
        "巽": "天五六祸生绝延", "离": "六五绝延祸生天", "坤": "天延绝生祸五六", "兑": "生祸延绝六五天"}
STAR = {"生": "生气", "天": "天医", "延": "延年", "伏": "伏位", "祸": "祸害", "六": "六煞", "五": "五鬼", "绝": "绝命"}
GOOD = {"生气": "大吉（贪狼木）", "天医": "吉（巨门土）", "延年": "吉（武曲金）", "伏位": "小吉（辅弼木）",
        "祸害": "小凶（禄存土）", "六煞": "凶（文曲水）", "五鬼": "大凶（廉贞火）", "绝命": "大凶（破军金）"}
FANG = dict(zip(ORDER, ["西北", "北", "东北", "东", "东南", "南", "西南", "西"]))
MT = "壬子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥"
MT_GUA = "坎坎坎艮艮艮震震震巽巽巽离离离坤坤坤兑兑兑乾乾乾"
EAST = set("坎离震巽")
LUO = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}

# 爻变核对：伏位不变，生气上爻变，五鬼上中，延年三爻，六煞上下…（用于自检）
BITS = {"乾": "111", "兑": "011", "离": "101", "震": "001", "巽": "110", "坎": "010", "艮": "100", "坤": "000"}  # 上中下


def youan(gua):
    i = ORDER.index(gua)
    out = {gua: "伏位"}
    for k, ch in enumerate(SONG[gua]):
        out[ORDER[(i + 1 + k) % 8]] = STAR[ch]
    return out


def selfcheck():
    # 爻变规律：生气=上变，天医=上下变? 用八卦两两比对，同一种变法应得同一颗星
    inv = {v: k for k, v in BITS.items()}
    pattern = {}
    for g in ORDER:
        for h, s in youan(g).items():
            diff = "".join("1" if a != b else "0" for a, b in zip(BITS[g], BITS[h]))
            pattern.setdefault(s, set()).add(diff)
    return {s: p for s, p in pattern.items()}


def minggua(year, sex):
    yy = year % 100
    if sex == "男":
        n = (100 - yy) % 9 if year < 2000 else (99 - yy) % 9
        n = n or 9
        if n == 5: n = 2
    else:
        n = (yy - 4) % 9 if year < 2000 else (yy + 6) % 9
        n = n or 9
        if n == 5: n = 8
    return LUO[n]


def main(a):
    zuo = a[0]
    zg = MT_GUA[MT.index(zuo)]
    opp = MT[(MT.index(zuo) + 12) % 24]
    print(f"坐{zuo}向{opp}：坐{FANG[zg]}，{zg}宅（{'东四宅' if zg in EAST else '西四宅'}）")
    for g, s in sorted(youan(zg).items(), key=lambda x: list(GOOD).index(x[1])):
        print(f"  {s}  {FANG[g]}（{g}）  {GOOD[s]}")
    if len(a) >= 3:
        mg = minggua(int(a[1]), a[2])
        same = (mg in EAST) == (zg in EAST)
        print(f"命卦：{mg}（{'东四命' if mg in EAST else '西四命'}）  宅命{'相配' if same else '不相配'}")
        print("  个人四吉方：" + "、".join(f"{s}{FANG[g]}" for g, s in youan(mg).items() if s in ("生气", "天医", "延年", "伏位")))


if __name__ == "__main__":
    main(sys.argv[1:])
