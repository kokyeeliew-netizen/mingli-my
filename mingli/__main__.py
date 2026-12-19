"""统一命令入口：python -m mingli <子命令> ...

  python -m mingli bazi 1990 5 17 14 30 男 [--place 槟城|100.33|0] [--tz Asia/Hong_Kong]
  python -m mingli ziwei 1985 1 15 13 20 女 [--place 古晋]
  python -m mingli meihua time 2026 11 25 20 30
  python -m mingli meihua num 7 5
  python -m mingli qimen 2027 3 15 10 30
  python -m mingli qimen ju 阳 3 庚午 [甲子]
  python -m mingli liuren 2026 12 7 9 30 [命=卯 性别=男 岁=40]   # 大六壬（按钟表时间起课）
  python -m mingli liuren ke 庚辰 寅 辰 [月支]                    # 大六壬：直接给日干支、月将、占时
  python -m mingli xuankong 9 向=184                               # 玄空飞星：运 + 大门朝向罗盘度数（自动下卦／替卦）
  python -m mingli xuankong 9 子 [替]                              # 玄空飞星：运 + 坐山
  python -m mingli bazhai 子 1987 男                               # 八宅：坐山 + 出生年、性别 → 命卦、四吉方
  python -m mingli check 甲午 戊辰 丙午 己卯                       # 检查别人给的四柱有没有写错
  python -m mingli version
  python -m mingli cities
  python -m mingli ask                     # 问答模式：一步一步问，出生地从列表里选
  python -m mingli code 19870305-0100-M-KualaLumpur [--ziwei] [--clock] [--past]   # 用客户资料表的"资料码"排盘
  python -m mingli desk [资料码] [y]       # 桌面用：问资料码 → 八字+紫微存成 txt 并打开（Windows 双击 排盘.bat）
"""
import argparse
import re
import os
import shutil
import subprocess
import sys

from . import __version__, bazi, bazhai, liuren, meihua, qimen, xuankong
import datetime

from .mytime import PLACES, default_tz, parse_place, resolve_place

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
    parts = [("真太阳时", lon, tz)] + ([("照钟表时间（定盘对照用）", None, tz or (default_tz(lon) if lon is not None else None))] if clock else [])
    out = []
    for title, ln, z in parts:
        out.append(f"===== {title} =====")
        out.append(bazi.run(y, m, d, h, mi, sex, ln, z, past=True))
        try:
            out.append("\n" + _ziwei(y, m, d, h, mi, sex, ln, z if ln is not None else None, capture=True))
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


GZ60 = {bazi.GAN[i % 10] + bazi.ZHI[i % 12] for i in range(60)}
SHAN24 = "壬子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥"


def _check_liuren(args):
    pos = [x for x in args if "=" not in x]
    for x in args:
        if "=" in x:
            k, v = x.split("=", 1)
            if k not in ("命", "性别", "岁"):
                raise ValueError(f"认不出「{x}」，只能加 命=地支、性别=男/女、岁=虚岁")
            if k == "命" and v not in bazi.ZHI:
                raise ValueError(f"命= 要写出生年的地支（子丑寅卯……），不是「{v}」")
            if k == "性别" and v not in ("男", "女"):
                raise ValueError("性别= 只能写 男 或 女")
            if k == "岁" and not (v.isdigit() and 1 <= int(v) <= 120):
                raise ValueError("岁= 要写 1 到 120 的虚岁")
    if pos and pos[0] == "ke":
        if len(pos) not in (4, 5):
            raise ValueError("格式：liuren ke 日干支 月将 占时 [月支]，例：liuren ke 庚辰 寅 辰")
        if pos[1] not in GZ60:
            raise ValueError(f"「{pos[1]}」不是六十甲子里的日干支")
        for v in pos[2:]:
            if v not in bazi.ZHI:
                raise ValueError(f"月将、占时、月支都要写地支，「{v}」不对")
        return args
    if len(pos) != 5 or not all(v.isdigit() for v in pos):
        raise ValueError("格式：liuren 年 月 日 时 分，例：liuren 2026 12 7 9 30")
    try:
        datetime.datetime(*map(int, pos))
    except ValueError:
        raise ValueError(f"日期时间不存在：{' '.join(pos)}") from None
    return args


def _check_xuankong(args):
    import datetime as _dt
    for x in args:
        if x.startswith("时="):
            v = x[2:]
            try:
                _dt.datetime.fromisoformat(v if "T" in v else v + "T12:00")
            except ValueError:
                raise ValueError(f"时= 后面要写日期，例 时=2027-03-01 或 时=2027-03-01T10:00，不是「{v}」") from None
    rest = [x for x in args if not x.startswith("时=")]
    _check_xuankong_core(rest)
    return args


def _check_xuankong_core(args):
    if len(args) < 2 or not args[0].isdigit() or not 1 <= int(args[0]) <= 9:
        raise ValueError("格式：xuankong 运(1-9) 向=度数，或 xuankong 运 坐山 [替]；例：xuankong 9 向=184")
    if args[1].startswith("向="):
        try:
            d = float(args[1][2:])
        except ValueError:
            raise ValueError(f"向= 后面要写度数数字，例 向=184，不是「{args[1][2:]}」") from None
        if not 0 <= d < 360:
            raise ValueError("向的度数要在 0 到 360 之间")
    elif args[1] not in SHAN24:
        raise ValueError(f"「{args[1]}」不是二十四山（{SHAN24}）")
    if len(args) > 2 and args[2] != "替":
        raise ValueError("坐山后面只能加「替」")
    return args


def _check_bazhai(args):
    if not args or args[0] not in SHAN24:
        raise ValueError(f"格式：bazhai 坐山 [出生年 性别]，坐山要是二十四山之一（{SHAN24}）")
    if len(args) == 2:
        raise ValueError("出生年后面要写性别：bazhai 子 1987 男")
    if len(args) >= 3 and (not args[1].isdigit() or args[2] not in ("男", "女")):
        raise ValueError("出生年要写数字，性别写 男 或 女：bazhai 子 1987 男")
    return args


def main(argv=None):
    try:
        _main(argv)
    except (ValueError, TypeError) as e:
        sys.exit(f"输入有误：{e}")
    except Exception as e:                          # 底层历法库的错误（例如月份不对），不要显示一大串
        sys.exit(f"输入有误或程序出错：{e}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\n已取消。")


def _main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows 终端显示中文
    ap = argparse.ArgumentParser(prog="python -m mingli", description="八字／紫微／梅花／奇门排盘（马来西亚、台湾历史时区）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    _birth_args(sub.add_parser("bazi", help="八字 + 生命灵数"))
    _birth_args(sub.add_parser("ziwei", help="紫微斗数（需要 Node.js）"))
    ln = sub.add_parser("liunian", help="紫微流年简盘（詹惟中开运农民历：桃花、人脉、血光、功名、破财、贵人、财运、疾厄）")
    _birth_args(ln)
    ln.add_argument("--nian", type=int, default=None, help="看哪一年（公历），默认明年，例如 --nian 2027")
    mh = sub.add_parser("meihua", help="梅花易数起卦")
    mh.add_argument("mode", choices=["time", "num"])
    mh.add_argument("nums", type=int, nargs="+")
    qm = sub.add_parser("qimen", help="时家奇门")
    qm.add_argument("args", nargs="+")
    for name, hp in (("liuren", "大六壬起课（年 月 日 时 分，或 ke 日干支 月将 占时）"),
                     ("xuankong", "玄空飞星宅盘（运 向=度数，或 运 坐山 [替]）"),
                     ("bazhai", "八宅：坐山 [出生年 性别]"),
                     ("xingming", "姓名学：姓名 [字=笔画] [坊间] [喜=金水]（复姓写 欧阳/娜娜）"),
                     ("name", "英文名字的生命灵数：\"名字\" [生日 YYYY-MM-DD]（菲利普斯）")):
        x = sub.add_parser(name, help=hp + ("（出生年以立春为界：1–2 月初出生要用前一年）" if name == "bazhai" else ""))
        x.add_argument("args", nargs="+")
    ck = sub.add_parser("check", help="检查四柱是否自相矛盾（五虎遁、五鼠遁）")
    ck.add_argument("pillars", nargs=4)
    sub.add_parser("version", help="显示程序版本")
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
    elif a.cmd == "liunian":
        import datetime as _dt
        from . import liunian
        from .mytime import true_solar
        lon, tz = resolve_place(a.place)
        ts = true_solar(_dt.datetime(a.year, a.month, a.day, a.hour, a.minute), lon, a.tz or tz)[0]
        print(liunian.render(ts, a.nian or _dt.date.today().year + 1))
    elif a.cmd == "ask":
        interactive()
    elif a.cmd == "desk":
        desk(a.code, a.clock, a.out)
    elif a.cmd == "code":
        y, m, d, h, mi, sex, lon, tz = parse_code(a.code)
        if a.clock:                       # 不校正太阳时，但仍保留时区，节气才比得准
            tz = tz or (default_tz(lon) if lon is not None else None)
            lon = None
        print(bazi.run(y, m, d, h, mi, sex, lon, tz, past=a.past))
        if a.ziwei:
            print()
            print(_ziwei(y, m, d, h, mi, sex, lon, tz if lon is not None else None, capture=True))
    elif a.cmd == "meihua":
        print(meihua.by_time(*a.nums) if a.mode == "time" else meihua.by_numbers(*a.nums[:2]))
    elif a.cmd == "qimen":
        if a.args[0] == "ju":
            print(qimen.by_ju(*a.args[1:5]))
        else:
            print(qimen.by_time(*map(int, a.args)))
    elif a.cmd == "liuren":
        liuren.main(_check_liuren(a.args))
    elif a.cmd == "xuankong":
        xuankong.main(_check_xuankong(a.args))
    elif a.cmd == "bazhai":
        bazhai.main(_check_bazhai(a.args))
    elif a.cmd == "name":
        from . import numerology as nm
        if not a.args:
            raise SystemExit('用法：python -m mingli name "Kok Yee Liew" 1987-03-05')
        b = None
        if len(a.args) > 1 and re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", a.args[-1]):
            b = tuple(int(x) for x in a.args[-1].split("-"))
            a.args = a.args[:-1]
        print(nm.render_name(" ".join(a.args), b))
        if b:
            import datetime as _dt
            print(nm.render_gabrielle(*b, name=" ".join(a.args), year=_dt.date.today().year + 1))
    elif a.cmd == "xingming":
        from . import xingming
        try:
            xingming.main(a.args)
        except (KeyError, ValueError) as e:
            raise SystemExit(f"错误：{e}")
    elif a.cmd == "check":
        errs = bazi.check_pillars(*a.pillars)
        print("、".join(a.pillars) + "：" + ("没有发现矛盾" if not errs else "有问题 → " + "；".join(errs)))
    elif a.cmd == "version":
        from . import __date__
        print(f"mingli-my {__version__}（{__date__}）")
    elif a.cmd == "cities":
        for st in PLACES:
            print(f"【{st['state']} {st['state_en']}】")
            for c in st["cities"]:
                print(f"  {c['zh']}（{c['en']}）\t{c['lon']}")


if __name__ == "__main__":
    main()
