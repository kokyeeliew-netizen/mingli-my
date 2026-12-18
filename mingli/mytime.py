"""真太阳时校正（含马来西亚／新加坡／台湾历史时区）

出生时间先换成真太阳时，再排盘。历史时区用 IANA 时区数据库（zoneinfo），
自动处理：
- 西马、新加坡：1982 年前 UTC+7:30，1941 年 9 月前 UTC+7:20 / +7，1942–45 日据 UTC+9
- 东马（沙巴、砂拉越）：1933 年后一直是 UTC+8（日据 UTC+9）
- 台湾：1937–45 UTC+9；1945–61、1974–75、1979 年夏天实施夏令时间（UTC+9）
"""
import datetime
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

KL_LON = 101.69

# 城市表：mingli/places.json（按州分组，中英名、东经度数）。网页资料表用同一份。
PLACES = json.loads((Path(__file__).with_name("places.json")).read_text(encoding="utf-8"))


def _norm(name):
    return name.strip().lower().replace(" ", "")


CITIES = {}       # 显示名 → 经度（cities 子命令列出）
_LOOKUP = {}      # 各种写法（中文、英文、别名，不分大小写空格）→ (显示名, 经度, 时区或 None)
for _st in PLACES:
    for _c in _st["cities"]:
        CITIES[_c["zh"]] = _c["lon"]
        for _n in [_c["zh"], _c["en"]] + _c.get("alias", []):
            _LOOKUP[_norm(_n)] = (_c["zh"], _c["lon"], _st.get("tz"))


def _pinyin(text):
    try:
        from pypinyin import lazy_pinyin
    except ImportError:
        return None
    return "".join(lazy_pinyin(text))


def suggest(name, n=3):
    """打错字时找最接近的城市：先比读音（古今→古晋），再比字形／英文拼写"""
    import difflib
    key = _norm(name)
    py = _pinyin(key)
    hits = []
    if py:
        for k, (zh, *_) in _LOOKUP.items():
            if _pinyin(k) == py and zh not in hits:
                hits.append(zh)
    for k in difflib.get_close_matches(key, list(_LOOKUP), n=n, cutoff=0.5):
        zh = _LOOKUP[k][0]
        if zh not in hits:
            hits.append(zh)
    if py and len(hits) < n:
        pys = {_pinyin(k): k for k in _LOOKUP}
        for p in difflib.get_close_matches(py, list(pys), n=n, cutoff=0.75):
            zh = _LOOKUP[pys[p]][0]
            if zh not in hits:
                hits.append(zh)
    return hits[:n]


def fmt_offset(off):
    """UTC 偏移小时 → 'UTC+7:30'、'UTC-5:00'"""
    mins = round(abs(off) * 60)
    return f"UTC{'-' if off < 0 else '+'}{mins // 60}:{mins % 60:02d}"


def fmt_lon(lon):
    return f"{abs(lon)}°{'W' if lon < 0 else 'E'}"


def default_tz(lon):
    """没有指定时区时：东经 109° 以东当作东马（砂拉越、沙巴），否则西马／新加坡。
    马来西亚以外的地点请用城市名（台湾城市已内建时区）或另给时区。"""
    return "Asia/Kuching" if lon >= 109 else "Asia/Kuala_Lumpur"


def utc_offset_hours(dt, tz):
    """某地当时钟表时间的 UTC 偏移（小时）"""
    return dt.replace(tzinfo=ZoneInfo(tz)).utcoffset().total_seconds() / 3600


def to_beijing(dt, tz):
    """某地钟表时间 → 同一瞬间的北京时间（UTC+8）。

    节气是全球同一瞬间，底层历法的节气表用北京时间，所以比节气前要先换算。
    """
    return dt - datetime.timedelta(hours=utc_offset_hours(dt, tz) - 8)


def equation_of_time(dt):
    """均时差（分钟），近似公式，误差约 ±1 分钟"""
    n = dt.timetuple().tm_yday
    b = 2 * math.pi * (n - 81) / 364
    return 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)


def true_solar(dt, lon=KL_LON, tz=None):
    """钟表时间 → 真太阳时。

    lon=None 表示不校正（照钟表时间）。
    返回 (真太阳时, 校正分钟, 当时 UTC 偏移小时)。
    """
    if lon is None:
        return dt, 0.0, None
    tz = tz or default_tz(lon)
    off = utc_offset_hours(dt, tz)
    corr = (lon - off * 15) * 4 + equation_of_time(dt)
    return dt + datetime.timedelta(minutes=corr), corr, off


def parse_place(value):
    """'吉隆坡' / '101.69' / '0'(不校正) → 经度或 None"""
    return resolve_place(value)[0]


def resolve_place(value):
    """出生地 → (经度或 None, 时区或 None)。城市名带出它所在地区的时区（例：台北 → Asia/Taipei）"""
    if value is None:
        return KL_LON, None
    if value in ("0", "none", "钟表", "clock"):
        return None, None
    hit = _LOOKUP.get(_norm(value))
    if hit:
        return hit[1], hit[2]
    try:
        return float(value), None
    except ValueError:
        pass
    sug = suggest(value)
    tip = f"是不是：{'、'.join(sug)}？" if sug else "请用 python -m mingli cities 查看城市列表，"
    raise ValueError(f"认不出出生地「{value}」。{tip}或改用问答模式 python -m mingli ask 从列表里选") from None
