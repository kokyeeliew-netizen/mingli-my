"""把 mingli/places.json 嵌进网页资料表：web/intake.template.html → web/intake.html

改了城市表之后运行：python tools/build_web.py
自己用的版本（填上 WhatsApp 号码，不放进 GitHub）：
    python tools/build_web.py --whatsapp 60123456789
    → 生成 web/intake.personal.html（已列入 .gitignore）
"""
import argparse
import json
import re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--whatsapp", default="", help="国际格式号码，例 60123456789（马来西亚 012-345 6789 → 60123456789）")
a = ap.parse_args()
num = re.sub(r"\D", "", a.whatsapp)
if num.startswith("0"):
    num = "6" + num  # 马来西亚本地号码 01x… → 601x…
if a.whatsapp and not re.fullmatch(r"\d{8,15}", num):
    raise SystemExit(f"号码格式不对：{a.whatsapp}")

root = Path(__file__).resolve().parent.parent
places = json.loads((root / "mingli" / "places.json").read_text(encoding="utf-8"))
tpl = (root / "web" / "intake.template.html").read_text(encoding="utf-8")
assert "/*PLACES*/[]" in tpl and 'const WHATSAPP = "";' in tpl
out = tpl.replace("/*PLACES*/[]", json.dumps(places, ensure_ascii=False, separators=(",", ":")))
if num:
    out = out.replace('const WHATSAPP = "";', f'const WHATSAPP = "{num}";')
name = "intake.personal.html" if num else "intake.html"
(root / "web" / name).write_text(out, encoding="utf-8")
print(f"已生成 web/{name}，城市数：", sum(len(s["cities"]) for s in places), "；WhatsApp：", num or "（未设定）")
