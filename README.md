# mingli-my 命理排盘工具（马来西亚版）

八字、紫微斗数、梅花易数、奇门遁甲、大六壬、玄空飞星、八宅七合一的命令行排盘工具（版本 0.2.11，2026-12-19），**内建马来西亚、新加坡、台湾的历史时区和真太阳时校正**。

> English summary at the bottom.

## 为什么做这个

市面上大部分排盘网站和程序默认用中国时间（UTC+8、东经 120°），也不管出生那一年当地用的是什么时区。马来西亚出生的人用这些工具，常常排错时柱：

| 出生地与年份 | 当时钟表用的时区 | 吉隆坡真太阳时比钟表慢 |
|---|---|---|
| 西马，1982 年以后 | UTC+8 | 约 1 小时 13 分 |
| 西马、新加坡，1941-09 至 1981 年（日据除外） | UTC+7:30 | 约 43 分 |
| 日据时期 1942-02 至 1945-09 | UTC+9 | 约 2 小时 13 分 |
| 东马（沙巴、砂拉越），1933 年后（日据除外） | UTC+8 | 古晋约 39 分，亚庇约 16 分 |

（表中数字未计均时差，全年还会再差 ±16 分钟以内，程序会自动算进去。）

**台湾**也已内建 20 个县市。台湾 1937–45 年用东京时间（UTC+9），1945–61、1974–75、1979 年夏天实施"日光节约时间"，钟表拨快一小时。这些年份夏天出生的人，很多排盘软件会忘了扣回这一小时，本工具会按出生当天自动处理。例：1975-07-01 12:00 台北出生，当时是夏令时间，真太阳时约 11:02。

举例：1985-1-15 13:20 在槟城出生，照钟表是**未时**，校正后真太阳时 11:52，其实是**午时**，紫微命宫和八字时柱都会不同。

本工具用 IANA 时区数据库按出生**当天**的时区校正，再按出生地经度换成真太阳时，然后才排盘。东经 109° 以东自动当东马处理。

## 功能

| 子命令 | 内容 |
|---|---|
| `bazi` | 八字四柱、十神、藏干、五行个数、日主同方／异方点数、量化五行力（简化版）、寒暖燥湿分、**取用方法提示**（李洪成旺衰三档、有根不从、徐乐吾取用五法：扶抑／调候／通关／病药／专旺、全局最弱五行）、神煞（贵人、文昌、驿马、桃花、华盖）、**方位增运**（正财偏财升职名誉文昌贵人桃花红鸾的 24 山方位）、起运与大运；附生命灵数（九宫格、主宰数、力量／弱点之箭、四个高峰、个人流年） |
| `ziwei` | 紫微斗数 12 宫、主星亮度、生年四化、辅星、大限、当前大限与流年四化、华山派自化、流年禄存／擎羊／陀罗落宫 |
| `liunian` | 紫微流年简盘：流年命宫在太岁地支，看今年桃花、人脉、血光、功名、破财、贵人、财运、疾厄星落在哪一宫（詹惟中开运农民历的看法），例 `python -m mingli liunian 1987 3 5 1 0 --nian 2027` |
| `meihua` | 梅花易数：时间起卦或数字起卦，本卦、互卦、变卦、体用生克 |
| `qimen` | 时家奇门（转盘、拆补法定局）：九宫神星门干、值符值使，自动标出吉凶格、门迫、伏吟反吟、五不遇时、天地人三遁 |
| `liuren` | 大六壬：月将按中气、天地盘、四课、三传（九宗门；涉害默认孟仲法，另列袁树珊深浅法）、十二天将（寅酉时两套）、旬空、遁干、本命行年；断法提示（《大六壬说约》生克衰旺、转煞四废、空亡，《毕法赋》约 20 法） |
| `xuankong` | 玄空飞星宅盘：下卦＋替卦，可直接输入大门朝向的罗盘度数（偏 3° 以上自动用替卦、提示空亡线）；城门诀；格局（到山到向、反伏吟、合十、三般卦、入囚年数）；加 `时=日期` 显示流年月日时飞星 |
| `bazhai` | 八宅大游年：宅卦八方吉凶、命卦、东西四命、个人四吉方 |
| `name` | 英文名字的生命灵数（灵魂内驱数、外在表达数、完整姓名数、姓名九宫格，可对照生日） |
| `xingming` | 姓名学：康熙笔画（简体自动转繁体、部首按原部首算）、天人地外总五格＋内格、三才、81 数吉凶（白鹤鸣派加 0，可选坊间加 1）、对照八字喜用 |
| `check` | 检查别人给的四柱有没有写错（五虎遁、五鼠遁、干支阴阳） |

## 安装

需要 Python 3.9 以上。紫微斗数另外需要 Node.js 18 以上。

```bash
git clone <这个 repo 的网址>
cd mingli-my
pip install -r requirements.txt
npm install            # 只有用紫微斗数才需要
```

### Windows 一键安装

已经装好 Python 和 Node.js 的话，打开 `setup` 文件夹：
1. 双击 `1_check.bat`：检查电脑装了什么，结果存在 `setup/setup_log.txt`。
2. 双击 `2_install.bat`：安装所需套件、跑测试，结果存在 `setup/install_log.txt`，看到 `passed` 就是装好了。

日常排盘：`python -m mingli desk`，贴上资料码，八字和紫微会存成 `客户资料/资料码.txt` 并自动打开（`客户资料/` 已列入 `.gitignore`，不会被公开）。

## 用法

```bash
# 八字（默认出生地吉隆坡）
python -m mingli bazi 1990 5 17 14 30 男

# 指定出生地：城市名或东经度数
python -m mingli bazi 1975 6 1 12 0 女 --place 古晋
python -m mingli bazi 1975 6 1 12 0 女 --place 116.07
python -m mingli bazi 1975 7 1 12 0 男 --place 台北      # 台湾城市自动用台湾时区（含夏令时间）

# 不做真太阳时校正（照钟表时间）
python -m mingli bazi 1990 5 17 14 30 男 --place 0

# 马来西亚以外的地方：给经度和时区
python -m mingli bazi 1990 5 17 14 30 男 --place 114.17 --tz Asia/Hong_Kong

# 紫微斗数
python -m mingli ziwei 1985 1 15 13 20 女 --place 槟城

# 梅花易数
python -m mingli meihua time 2026 11 25 20 30
python -m mingli meihua num 7 5

# 奇门遁甲（按钟表时间起盘）
python -m mingli qimen 2027 3 15 10 30
python -m mingli qimen ju 阳 3 庚午        # 直接指定局，用来对书

# 大六壬（按问事的钟表时间起课；可加问事人出生年支、性别、虚岁）
python -m mingli liuren 2026 12 7 9 30 命=卯 性别=男 岁=40
python -m mingli liuren ke 庚辰 寅 辰          # 直接指定 日干支 月将 占时，用来对书

# 玄空飞星：九运，大门朝向 184°（自动判断兼向、替卦）
python -m mingli xuankong 9 向=184
python -m mingli xuankong 9 子 替
python -m mingli xuankong 9 向=184 时=2027-03-01T10:00

# 八宅：坐子（坐北向南）的屋，1987 年生男
python -m mingli bazhai 子 1987 男

# 英文名字生命灵数（菲利普斯），加生日对照出生图
python -m mingli name "Kok Yee Liew" 1987-03-05

# 姓名学：白鹤鸣派六格、三才、81 数；喜用金水；字库不对可用 字=笔画 改
python -m mingli xingming 陈大文 喜=金水
python -m mingli xingming 欧阳/娜娜 坊间

# 检查书上的四柱有没有写错
python -m mingli check 甲午 戊辰 丙午 己卯

# 看版本
python -m mingli version

# 列出内建城市（马来西亚按州分组 55 个、台湾 20 个）
python -m mingli cities

# 问答模式：一步一步问，州属和城市从编号列表里选，不用打字
python -m mingli ask
```

出生地可以写中文名、英文名或别名（`古晋`、`Kuching`、`槟城`、`Penang` 都可以），不分大小写和空格。**打错字不会被自动接受**，程序会停下来并按读音提示最接近的城市：

```
输入有误：认不出出生地「古今」。是不是：古晋、古达？或改用问答模式 python -m mingli ask 从列表里选
```

### 客户资料表（网页）

`web/intake.html` 是给客户填的网页：出生地用"州属 → 城市"两层下拉选单，日期和时间用手机自带的选择器，漏填会用红字提示。填好后按"用 WhatsApp 发送"，资料连同排盘指令一起传给你。网页不上传、不保存任何资料。

- 想让讯息直接发到你的号码：运行 `python tools/build_web.py --whatsapp 0123456789`，会生成 `web/intake.personal.html`（本地号码会自动转成 60 开头）。这个文件已列入 `.gitignore`，不会被公开。
- 城市表只有一份：`mingli/places.json`。改了之后运行 `python tools/build_web.py`，网页就会同步。

输出示例（八字开头部分）：

```
钟表时间 1990-05-17 14:30（当时 UTC+8:00，经度 100.33°E） → 真太阳时 1990-05-17 13:15（校正 -75 分钟）
农历 庚午年 四月廿三  生肖马（以立春为界）
四柱：庚午  辛巳  壬午  丁未
  年柱 庚午  天干庚(金)=偏印  地支午(火) 藏干:丁正财 己正官
  ...
```

在 Python 里直接调用：

```python
from mingli import bazi, qimen
print(bazi.run(1990, 5, 17, 14, 30, "男", lon=100.33))
r = qimen.build(True, 3, "庚午")   # 阳遁 3 局庚午时
```

## 排盘规则

- **换日**：23:00 起算次日（早子时换日柱）。
- **月柱**：以节气为界，年柱以立春为界（底层历法用 lunar-python）。节气是全球同一瞬间，0.2.7 起先把出生时间换成北京时间再比节气；日柱、时柱仍按出生地真太阳时。离节气不到两小时会提醒。
- **生肖**：跟年柱走，以立春为界；跟农历新年算法不同时两个都列出来（0.2.7 修正，旧版误用农历新年）。
- **奇门定局**：拆补法。置闰法在超神、接气的那几天局数可能不同。
- **紫微**：底层用 iztro；本工具负责真太阳时校正，另外加了自化和流年禄羊陀。
- 量化五行力是简化版，没计透干增值与刑冲合会；总分接近 0 时请人工复核。

## 更新记录

- **0.2.11（2026-12-19）**：新增 `liunian 年 月 日 时 分 [--nian 2027]` 紫微流年简盘（詹惟中《2027 开运农民历》看法）：流年命宫定在太岁地支，按农历出生月排天姚、左辅右弼、天刑，按时辰排文昌文曲、地空地劫，按年干排魁钺、禄存、擎羊陀罗。安星与 iztro 对照 7956 颗星全部相同；书中两个时辰同页时有一个时辰星名对调，程序会提示。
- **0.2.10（2026-12-18）**：`name 名字 生日` 加"主流算法对照"（Tania Gabrielle《The Ultimate Guide to Numerology》）：Day of Birth、Life Purpose、Destiny 的复合数写法（例 38/11/2），网上常见的月日年分开化简 Life Path，个人流年从生日月起；书中 6 个名人例子 18 个数全部相同。
- 0.2.9（2026-12-18）：`name` 灵魂内驱数母音合计 22 改化成 4（书中范围 1–11）；生命灵数加菲利普斯"个人流年过渡期"（各流年从前一年某月 1 日起作用，10 或 13 个月）。
- 0.2.8（2026-12-18）：新增 `name` 英文名字生命灵数（菲利普斯《生命灵数全书》第 13 章）：每个名字的灵魂内驱数（母音）、外在表达数（子音）、完整姓名数、姓名九宫格；加生日就对照出生图（补弱点、重复的力量之箭、与主宰数同不同层面）。书中 79 个举例名字有 78 个相同；Jonathan 书中列在外在表达数 11，实际子音 J N T H N = 21 → 3，是书本错误。
- 0.2.7（2026-12-18）：节气改用全球同一瞬间（先换成北京时间再比节气）；生肖跟年柱以立春为界。
- 0.2.6（2026-12-17）：`xuankong` 加"格局"一行：旺山旺向／上山下水／双星到向／双星到坐、伏吟反吟（山星或向星五入中顺逆）、玄空合十、父母三般卦、连珠三般卦、令星入囚与宅运年数（依白鹤鸣《风水高手飞星秘笈》；入囚年数与《沈氏玄空学》地运长短表逐条相同）。
- 0.2.5（2026-12-17）：八字报告加"方位增运"（白鹤鸣《八字摆阵抢旺运》）：正财、偏财、升职、权力、名誉、文昌、健康、贵人、桃花、红鸾、天喜各在哪个 24 山方位、摆什么；正财位、偏财位与原书速查表 10 个日元逐一相同。
- 0.2.4（2026-12-17）：新增 `xingming` 姓名学：康熙笔画字库（Unihan kRSKangXi，2 万多字）、白鹤鸣《教你帮人改好名》六格（单姓天格、单名地格加 0；单姓单名外格零画当十属水）、三才、81 数吉凶（逐数对照原书第 52–93 页）；书中「李義」例子吻合（书中李作 8 画，康熙为 7）。
- 0.2.3（2026-12-16）：修正流日紫白——改为从冬至、夏至前最近的甲子日连续数（与白鹤鸣《择日通胜万年历》逐日紫白相同）；0.2.2 按中气查表，一个中气段出现第二个甲子时会错。
- 0.2.2（2026-12-16）：玄空飞星加流年、流月、流日、流时紫白（`xuankong 9 子 时=2027-03-01T10:00`），并提示五黄、二黑所到之宫；规则依白鹤鸣《飞星改运显锋芒》下册，书中三个实例及《择日通胜万年历》逐日紫白抽样全部吻合。
- 0.2.1（2026-12-09）：紫微加"宫干飞化"表（每宫天干的禄权科忌飞到哪宫）、生年干与哪宫同干、华山派"入门一诀"提醒（各宫之官禄宫化忌入冲本宫或其田宅）。依据《华山钦天四化紫微斗数飞星秘仪》。
- 0.2.0（2026-12-07）：新增 `liuren`、`xuankong`、`bazhai`、`check`、`version`；八字报告加"取用方法提示"；输入打错时给中文提示。大六壬用《壬占汇选》约 500 个古课核对，三传 488/493 相同（其余为书中抄错或另一派取法）。
- 0.1.0：八字、紫微、梅花、奇门，马来西亚／台湾历史时区，过去印证。

## 测试

书中公开例子写成了自动测试（八字、寒暖燥湿、同方异方点数、生命灵数、梅花易数、奇门值符值使与三遁、历史时区；0.2.0 加大六壬九宗门与涉害、毕法例课、行年、玄空替卦与城门、八宅、四柱检查）：

```bash
pip install pytest
python -m pytest
```

## 参考书目

方法和计分表依据以下书籍，本 repo 不包含书的内容，请支持正版：

- 陆致极《八字命理学基础教程》（日主同方／异方点数、寒暖燥湿计分）
- 《八字算命，量化五行力》（量化五行力）
- 黄恒堉《大师教你学八字》（神煞、幸运数字）
- 大耕《紫微攻略·紫微斗数新手村》、《紫微学会看流年》（流年禄羊陀）
- 鄒穆德《学紫微斗数，这本才能算命》（华山派自化）
- 菲利普斯《生命灵数全书》（毕达哥拉斯生命灵数）
- 《图解易经中的数学·梅花易数》（梅花易数起卦）
- 唐颐《图解奇门遁甲大全》（时家奇门排盘与格局）
- 徐伟刚《袖里乾坤》、张鋐《大六壬说约》、凌福之《毕法赋》、邵彦和《大六壬断案》、程树勋《壬占汇选》、陈公献《大六壬指南》、袁树珊《大六壬探原》（大六壬）
- 《沈氏玄空学》（玄空飞星、替卦、城门诀）、《阳宅十书》《八宅明镜》（八宅）
- 李洪成讲义与《古今四柱 6000 例简析》、徐乐吾《子平粹言》（旺衰三档、取用五法）

## 免责声明

命理排盘仅供文化研究和娱乐参考，不构成医疗、法律、投资或任何专业建议。

## 授权

MIT License，见 [LICENSE](LICENSE)。依赖库 [lunar-python](https://github.com/6tail/lunar-python) 与 [iztro](https://github.com/SylarLong/iztro) 均为 MIT 授权。
`mingli/data/kangxi.json` 由 Unicode Unihan 数据库（kRSKangXi、kTraditionalVariant）整理而成，Unihan 依 [Unicode License v3](https://www.unicode.org/license.txt) 发布，© Unicode, Inc.

---

## English summary

**mingli-my** is a command-line toolkit for Chinese metaphysics charts: BaZi (Four Pillars), Zi Wei Dou Shu, Plum Blossom (Mei Hua Yi Shu), and Qi Men Dun Jia.

Most BaZi tools assume China Standard Time and ignore historical time zones. For people born in Malaysia or Singapore this often gives the wrong hour pillar, because:

- West Malaysia and Singapore used UTC+7:30 until 31 Dec 1981 (UTC+7:20 / +7 before Sep 1941).
- The Japanese occupation (1942–45) used UTC+9.
- East Malaysia (Sabah, Sarawak) has used UTC+8 since 1933.

Taiwan is built in too (UTC+9 in 1937–45 and summer time in 1945–61, 1974–75 and 1979).

This toolkit looks up the historical UTC offset for the birth date (IANA tz database), converts clock time to local apparent solar time using the birth longitude, and only then casts the chart. Worked examples from the reference books are included as automated tests.

```bash
pip install -r requirements.txt && npm install
python -m mingli bazi 1975 6 1 12 0 F --place 110.34   # sex: 男/女 or M/F
python -m mingli ziwei 1985 1 15 13 20 F --place 槟城
python -m mingli qimen 2027 3 15 10 30
```

Output is in Simplified Chinese. MIT licensed. For entertainment and cultural study only.
