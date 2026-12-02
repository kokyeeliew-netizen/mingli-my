"""统一命令入口：python -m mingli <子命令> ...

  python -m mingli bazi 1990 5 17 14 30 男 [--place 槟城|100.33|0] [--tz Asia/Hong_Kong]
  python -m mingli ziwei 1985 1 15 13 20 女 [--place 古晋]
  python -m mingli meihua time 2026 11 25 20 30
  python -m mingli meihua num 7 5
  python -m mingli qimen 2027 3 15 10 30
  python -m mingli qimen ju 阳 3 庚午 [甲子]
  python -m mingli cities
  python -m mingli ask                     # 问答模式：一步一步问，出生地从列表里选
  python -m mingli code 19870305-0100-M-KualaLumpur [--ziwei] [--clock] [--past]   # 用客户资料表的"资料码"排盘
  python -m mingli desk [资料码] [y]       # 桌面用：问资料码 → 八字+紫微存成 txt 并打开（Windows 双击 排盘.bat）
"""
import argparse
import os
import shutil
import subprocess
import sys

from . import bazi, meihua, qimen
import datetime

from .mytime import PLACES, parse_place, resolve_place

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _birth_args(p):
    for n in ("year", "month", "day", "hour", "minute"):
        p.add_argument(n, type=int)
    p.add_argument("sex", nargs="?", default="男", choices=["男", "女", "M", "F"])
    p.add_argument("--place", default="吉隆坡",
                   help="出生地：城市名（见 cities，含台湾）或东经度数；0 = 不做真太阳时校正。默认吉隆坡")
    p.add_argument("--tz", default=None,
                   help="IANA 时区名，默认按经度判断西马/东马，例如 Asia/Hong_Kong")


def _choose(title, items, ask):
    """显示编号列表，直到输入有效编号为止，返回下标"""
    print(title)
    for i, it in enumerate(items, 1):
        print(f"  {i:>2}. {it}")
    while True:
        v = ask("请输入编号：").strip()
        if v.isdigit() and 1 <= int(v) <= len(items):
            return int(v) - 1
        print(f"  请输入 1 到 {len(items)} 之间的数字。")


def _ask_until(prompt, conv, ask):
    while True:
        v = ask(prompt).strip()
        try:
            return conv(v)
        except (ValueError, TypeError):
            print("  格式不对，请照例子再输入一次。")


def interactive(ask=input):
    """问答模式：日期、时间、性别、出生地都用选择或固定格式，避免打错字"""
    kind = _choose("要排什么？", ["八字（含生命灵数）", "紫微斗数", "八字 + 紫微"], ask)
    d = _ask_until("出生日期（例 1990-05-17）：",
                   lambda v: datetime.datetime.strptime(v, "%Y-%m-%d").date(), ask)
    t = _ask_until("出生时间，24 小时制（例 14:30）：",
                   lambda v: datetime.datetime.strptime(v, "%H:%M").time(), ask)
    sex = ["男", "女"][_choose("性别：", ["男", "女"], ask)]
    where = _choose("出生地：", ["马来西亚／新加坡／台湾（从列表选城市）", "其他国家（自己输入经度和时区）",
                                 "不做真太阳时校正（照钟表时间）"], ask)
    tz = None
    if where == 0:
        st = PLACES[_choose("哪一州？", [f"{x['state']} {x['state_en']}" for x in PLACES], ask)]
        c = st["cities"][_choose(f"{st['state']}哪个城市？（不在列表就选最近的）",
                                 [f"{x['zh']} {x['en']}" for x in st["cities"]], ask)]
        place, lon, tz = c["zh"], c["lon"], st.get("tz")
    elif where == 1:
        lon = _ask_until("出生地东经度数（例 香港 114.17）：", float, ask)
        tz = ask("时区名（例 Asia/Hong_Kong）：").strip() or None
        place = f"东经 {lon}°"
    else:
        place, lon = "不校正", None
    print(f"\n确认：{d:%Y-%m-%d} {t:%H:%M}  {sex}  出生地 {place}\n")
    out = []
    if kind in (0, 2):
        out.append(bazi.run(d.year, d.month, d.day, t.hour, t.minute, sex, lon, tz))
    if kind in (1, 2):
        out.append(_ziwei(d.year, d.month, d.day, t.hour, t.minute, sex, lon, tz, capture=True))
    print("\n\n".join(out))


def _ziwei(y, m, d, h, mi, sex, lon, tz, capture=False):
    node = shutil.which("node")
    if not node:
        raise ValueError("找不到 Node.js，紫微斗数需要先安装 Node.js 并在项目根目录运行 npm install")
    cmd = [node, os.path.join(ROOT, "js", "ziwei.js"), f"{y}-{m}-{d}", f"{h}:{mi:02d}", sex,
           "0" if lon is None else str(lon)] + ([tz] if tz else [])
    if capture:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return subprocess.call(cmd, cwd=ROOT)


def parse_code(code):
    """资料码 19870305-0100-M-KualaLumpur → (年, 月, 日, 时, 分, 性别, 经度, 时区)"""
    try:
        ymd, hm, sx, place = code.strip().split("-", 3)
        dt = datetime.datetime.strptime(ymd + hm, "%Y%m%d%H%M")
        sex = {"M": "男", "F": "女", "男": "男", "女": "女"}[sx.upper() if sx in "mfMF" else sx]
    except (ValueError, KeyError):
        raise ValueError(f"资料码「{code}」格式不对，应该像 19870305-0100-M-KualaLumpur") from None
    return (dt.year, dt.month, dt.day, dt.hour, dt.minute, sex) + resolve_place(place)


def desk(code=None, clock=None, outdir="客户资料", ask=input):
    """桌面用：输入资料码，八字 + 紫微（可加照钟表时间的盘）存成 客户资料/资料码.txt，并用记事本打开"""
    while True:
        if not code:
            code = ask("请贴上资料码（例 19870305-0100-M-KualaLumpur），再按 Enter：").strip()
        try:
            y, m, d, h, mi, sex, lon, tz = parse_code(code)
            break
        except ValueError as e:
            print(f"  {e}")
            code = None
    if clock is None:
        clock = ask("要不要同时排照钟表时间的盘来定盘？（时间来源是家人记得、不太确定时要）输入 y 再按 Enter，不要就直接按 Enter：")
    clock = str(clock).strip().lower() in ("y", "yes", "1", "要")
    parts = [("真太阳时", lon, tz)] + ([("照钟表时间（定盘对照用）", None, None)] if clock else [])
    out = []
    for title, ln, z in parts:
        out.append(f"===== {title} =====")
        out.append(bazi.run(y, m, d, h, mi, sex, ln, z, past=True))
        try:
            out.append("\n" + _ziwei(y, m, d, h, mi, sex, ln, z, capture=True))
        except (ValueError, OSError, subprocess.CalledProcessError) as e:
            out.append(f"\n（紫微没排出来：{e}）")
        out.append("")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.abspath(os.path.join(outdir, code.strip() + ".txt"))
    with open(path, "w", encoding="utf-8-sig") as f:   # 带 BOM，Windows 记事本才不会乱码
        f.write("\n".join(out))
    print(f"完成，结果存在：{path}")
    if hasattr(os, "startfile"):
        try:
            os.startfile(path)
        except OSError:
            pass
    return path


def main(argv=None):
    try:
        _main(argv)
    except (ValueError, TypeError) as e:
        sys.exit(f"输入有误：{e}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\n已取消。")


def _main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows 终端显示中文
    ap = argparse.ArgumentParser(prog="python -m mingli", description="八字／紫微／梅花／奇门排盘（马来西亚、台湾历史时区）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    _birth_args(sub.add_parser("bazi", help="八字 + 生命灵数"))
    _birth_args(sub.add_parser("ziwei", help="紫微斗数（需要 Node.js）"))
    mh = sub.add_parser("meihua", help="梅花易数起卦")
    mh.add_argument("mode", choices=["time", "num"])
    mh.add_argument("nums", type=int, nargs="+")
    qm = sub.add_parser("qimen", help="时家奇门")
    qm.add_argument("args", nargs="+")
    sub.add_parser("cities", help="列出内建城市经度")
    sub.add_parser("ask", help="问答模式：出生地从列表选，不用自己打")
    dk = sub.add_parser("desk", help="桌面用：资料码 → 八字+紫微 txt 并打开")
    dk.add_argument("code", nargs="?")
    dk.add_argument("clock", nargs="?")
    dk.add_argument("--out", default="客户资料")
    cd = sub.add_parser("code", help="用客户资料表的资料码排盘")
    cd.add_argument("code")
    cd.add_argument("--ziwei", action="store_true", help="同时排紫微斗数")
    cd.add_argument("--clock", action="store_true", help="照钟表时间排（不做真太阳时校正），用来跟真太阳时的盘对照定盘")
    cd.add_argument("--past", action="store_true", help="加上过去印证资料：人生大事年份、过去 12 个月逐月引动")
    a = ap.parse_args(argv)
    if getattr(a, "sex", None) in ("M", "F"):
        a.sex = "男" if a.sex == "M" else "女"

    if a.cmd == "bazi":
        lon, tz = resolve_place(a.place)
        print(bazi.run(a.year, a.month, a.day, a.hour, a.minute, a.sex, lon, a.tz or tz))
    elif a.cmd == "ziwei":
        lon, tz = resolve_place(a.place)
        sys.exit(_ziwei(a.year, a.month, a.day, a.hour, a.minute, a.sex, lon, a.tz or tz))
    elif a.cmd == "ask":
        interactive()
    elif a.cmd == "desk":
        desk(a.code, a.clock, a.out)
    elif a.cmd == "code":
        y, m, d, h, mi, sex, lon, tz = parse_code(a.code)
        if a.clock:
            lon, tz = None, None
        print(bazi.run(y, m, d, h, mi, sex, lon, tz, past=a.past))
        if a.ziwei:
            print()
            print(_ziwei(y, m, d, h, mi, sex, lon, tz, capture=True))
    elif a.cmd == "meihua":
        print(meihua.by_time(*a.nums) if a.mode == "time" else meihua.by_numbers(*a.nums[:2]))
    elif a.cmd == "qimen":
        if a.args[0] == "ju":
            print(qimen.by_ju(*a.args[1:5]))
        else:
            print(qimen.by_time(*map(int, a.args)))
    elif a.cmd == "cities":
        for st in PLACES:
            print(f"【{st['state']} {st['state_en']}】")
            for c in st["cities"]:
                print(f"  {c['zh']}（{c['en']}）\t{c['lon']}")


if __name__ == "__main__":
    main()
