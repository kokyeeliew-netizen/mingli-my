"""梅花易数起卦（年月日时法 / 数字法）

卦除以八，爻除以六；先天数 乾1兑2离3震4巽5坎6艮7坤8。
"""
import datetime

from lunar_python import Solar

NAMES = ["乾", "兑", "离", "震", "巽", "坎", "艮", "坤"]
LINES = {"乾": (1, 1, 1), "兑": (1, 1, 0), "离": (1, 0, 1), "震": (1, 0, 0),
         "巽": (0, 1, 1), "坎": (0, 1, 0), "艮": (0, 0, 1), "坤": (0, 0, 0)}  # 由下而上
WX = {"乾": "金", "兑": "金", "离": "火", "震": "木", "巽": "木", "坎": "水", "艮": "土", "坤": "土"}
XIANG = {"乾": "天", "兑": "泽", "离": "火", "震": "雷", "巽": "风", "坎": "水", "艮": "山", "坤": "地"}
G64 = {
    "乾": ["乾为天", "天泽履", "天火同人", "天雷无妄", "天风姤", "天水讼", "天山遁", "天地否"],
    "兑": ["泽天夬", "兑为泽", "泽火革", "泽雷随", "泽风大过", "泽水困", "泽山咸", "泽地萃"],
    "离": ["火天大有", "火泽睽", "离为火", "火雷噬嗑", "火风鼎", "火水未济", "火山旅", "火地晋"],
    "震": ["雷天大壮", "雷泽归妹", "雷火丰", "震为雷", "雷风恒", "雷水解", "雷山小过", "雷地豫"],
    "巽": ["风天小畜", "风泽中孚", "风火家人", "风雷益", "巽为风", "风水涣", "风山渐", "风地观"],
    "坎": ["水天需", "水泽节", "水火既济", "水雷屯", "水风井", "坎为水", "水山蹇", "水地比"],
    "艮": ["山天大畜", "山泽损", "山火贲", "山雷颐", "山风蛊", "山水蒙", "艮为山", "山地剥"],
    "坤": ["地天泰", "地泽临", "地火明夷", "地雷复", "地风升", "地水师", "地山谦", "坤为地"],
}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
ZHI = "子丑寅卯辰巳午未申酉戌亥"


def tri(n):
    n %= 8
    return NAMES[(n or 8) - 1]


def from_lines(lines):
    for k, v in LINES.items():
        if v == tuple(lines):
            return k


def name(up, lo):
    return G64[up][NAMES.index(lo)]


def relation(ti, yong):
    a, b = WX[ti], WX[yong]
    if a == b:
        return "比和（吉）"
    if SHENG[b] == a:
        return "用生体（大吉，有进益）"
    if SHENG[a] == b:
        return "体生用（泄气，有耗损）"
    if KE[a] == b:
        return "体克用（吉，但要费力）"
    return "用克体（凶）"


def cast(up_n, lo_n, dong_n):
    """上卦数、下卦数、动爻数 → 本卦、互卦、变卦、体用（文字）"""
    up, lo = tri(up_n), tri(lo_n)
    dong = dong_n % 6 or 6
    six = list(LINES[lo]) + list(LINES[up])
    hu_lo, hu_up = from_lines(six[1:4]), from_lines(six[2:5])
    ch = six[:]
    ch[dong - 1] ^= 1
    bian_lo, bian_up = from_lines(ch[:3]), from_lines(ch[3:])
    ti, yong = (up, lo) if dong <= 3 else (lo, up)  # 动爻所在为用卦
    end = bian_up if dong > 3 else bian_lo
    out = [f"本卦：{name(up, lo)}（上{up}{XIANG[up]} 下{lo}{XIANG[lo]}），{dong}爻动",
           f"互卦：{name(hu_up, hu_lo)}（上{hu_up} 下{hu_lo}）",
           f"变卦：{name(bian_up, bian_lo)}（上{bian_up} 下{bian_lo}）",
           f"体卦：{ti}（{WX[ti]}）  用卦：{yong}（{WX[yong]}）  → 体用关系：{relation(ti, yong)}",
           f"变卦中原用卦位置变为 {end}（{WX[end]}）→ 对体：{relation(ti, end)}（看结局）"]
    return "\n".join(out)


def by_time(y, m, d, h, mi=0):
    """公历时间起卦：年支数 + 农历月 + 农历日 为上卦，再加时支数为下卦与动爻"""
    lun = Solar.fromYmdHms(y, m, d, h, mi, 0).getLunar()
    yz = ZHI.index(lun.getYearZhi()) + 1
    lm = abs(lun.getMonth())
    ld = lun.getDay()
    hz = ZHI.index(lun.getTimeZhi()) + 1
    s = yz + lm + ld
    head = (f"农历 {lun.getYearInGanZhi()}年{lun.getMonthInChinese()}月{lun.getDayInChinese()} "
            f"{lun.getTimeZhi()}时：年支数{yz}+月{lm}+日{ld}={s}；+时支数{hz}={s + hz}")
    return head + "\n" + cast(s, s + hz, s + hz)


def by_numbers(a, b, now=None):
    """两个数字起卦：动爻 = (a + b + 时支数) % 6，时支用起卦当下时间"""
    now = now or datetime.datetime.now()
    hz = ZHI.index(Solar.fromDate(now).getLunar().getTimeZhi()) + 1
    return f"上卦数{a} 下卦数{b} 时支数{hz}\n" + cast(a, b, a + b + hz)
