#!/usr/bin/env node
// 紫微斗数排盘（基于 iztro）
// 用法: node js/ziwei.js 1985-1-15 13:20 女 [经度=101.69，填 0 = 不校正] [时区，默认按经度判断西马/东马]
// 先做真太阳时校正（含马来西亚历史时区），再换成时辰序号（0早子 1丑 … 11亥 12晚子）
// 所有日期运算用 UTC 字段，避免受运行电脑本身时区（夏令时）影响。
const { astro } = require('iztro');

function tzOffsetMin(tz, utcMs) {
  const s = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'longOffset' })
    .formatToParts(new Date(utcMs)).find(p => p.type === 'timeZoneName').value;
  const m = s.match(/GMT([+-])(\d{2}):?(\d{2})?/);
  if (!m) return 0;
  return (m[1] === '-' ? -1 : 1) * (Number(m[2]) * 60 + Number(m[3] || 0));
}
// 某地钟表时间（以"当作 UTC 的毫秒数"表示）对应的 UTC 偏移（分钟）
function localOffsetMin(tz, localMs) {
  let off = tzOffsetMin(tz, localMs - 480 * 60000);
  off = tzOffsetMin(tz, localMs - off * 60000);
  return off;
}
// 均时差（分钟），与 Python 版同一近似公式
function eot(ms) {
  const n = Math.floor((ms - Date.UTC(new Date(ms).getUTCFullYear(), 0, 0)) / 864e5); // 一年中第几天
  const B = 2 * Math.PI * (n - 81) / 364;
  return 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B);
}
const pad = n => String(n).padStart(2, '0');

function chart(date, hm, sex, lonArg, tzArg, now = new Date()) {
  const [Y, M, D] = date.split('-').map(Number);
  const [h, mi] = (hm || '12:00').split(':').map(Number);
  const local = Date.UTC(Y, M - 1, D, h, mi);
  const lon = lonArg === undefined ? 101.69 : Number(lonArg);
  let corr = 0, offTxt = '';
  if (lon !== 0) {
    const tz = tzArg || (lon >= 109 ? 'Asia/Kuching' : 'Asia/Kuala_Lumpur');
    const off = localOffsetMin(tz, local);
    corr = (lon - off / 4) * 4 + eot(local);
    offTxt = `当时 UTC+${Math.floor(off / 60)}:${pad(off % 60)}，经度 ${lon}°E`;
  }
  const t = new Date(local + corr * 60000);
  const hh = t.getUTCHours();
  const idx = hh === 23 ? 12 : Math.floor((hh + 1) / 2);
  const ds = `${t.getUTCFullYear()}-${t.getUTCMonth() + 1}-${t.getUTCDate()}`;
  const a = astro.bySolar(ds, idx, sex === '男' ? '男' : '女', true, 'zh-CN');
  const out = [];
  out.push(`钟表时间 ${date} ${hm}（${lon === 0 ? '未做真太阳时校正' : offTxt}）→ 真太阳时 ${ds} ${pad(hh)}:${pad(t.getUTCMinutes())}（校正 ${corr >= 0 ? '+' : ''}${corr.toFixed(0)} 分钟）→ ${a.time}`);
  out.push(`农历 ${a.lunarDate}  五行局:${a.fiveElementsClass}  命主:${a.soul}  身主:${a.body}  命宫在${a.earthlyBranchOfSoulPalace}  身宫在${a.earthlyBranchOfBodyPalace}`);
  out.push('（八字四柱请以 python -m mingli bazi 为准：iztro 按农历月起月柱）');
  for (const p of a.palaces) {
    const ms = p.majorStars.map(s => s.name + (s.brightness ? `(${s.brightness})` : '') + (s.mutagen ? `化${s.mutagen}` : '')).join(' ') || '（空宫，借对宫）';
    const mn = p.minorStars.map(s => s.name + (s.mutagen ? `化${s.mutagen}` : '')).join(' ');
    out.push(`${p.isBodyPalace ? '★身' : '  '} ${p.name.padEnd(3, '　')} ${p.heavenlyStem}${p.earthlyBranch}  主星:${ms}  辅星:${mn}  大限:${p.decadal.range.join('-')}岁`);
  }
  const hz = a.horoscope(now);
  out.push(`今年流年 ${hz.yearly.heavenlyStem}${hz.yearly.earthlyBranch}：流年命宫在本命${a.palaces[hz.yearly.index].name}位置；流年四化 ${hz.yearly.mutagen.join(' ')}（禄权科忌）`);
  out.push(`当前大限：${a.palaces[hz.decadal.index].name}（${hz.decadal.heavenlyStem}${hz.decadal.earthlyBranch}），大限四化 ${hz.decadal.mutagen.join(' ')}`);
  // 华山派"自化"：宫干所化四化星落在本宫 = 离心力自化；落在对宫 = 向心力自化
  const SIHUA = { 甲: ['廉贞', '破军', '武曲', '太阳'], 乙: ['天机', '天梁', '紫微', '太阴'], 丙: ['天同', '天机', '文昌', '廉贞'], 丁: ['太阴', '天同', '天机', '巨门'], 戊: ['贪狼', '太阴', '右弼', '天机'], 己: ['武曲', '贪狼', '天梁', '文曲'], 庚: ['太阳', '武曲', '太阴', '天同'], 辛: ['巨门', '太阳', '文曲', '文昌'], 壬: ['天梁', '紫微', '左辅', '武曲'], 癸: ['破军', '巨门', '太阴', '贪狼'] };
  const HN = ['禄', '权', '科', '忌'];
  const starsIn = p => [...p.majorStars, ...p.minorStars].map(s => s.name);
  const zh = [];
  a.palaces.forEach((p, i) => {
    const opp = a.palaces[(i + 6) % 12];
    SIHUA[p.heavenlyStem].forEach((star, k) => {
      if (starsIn(p).includes(star)) zh.push(`${p.name}：离心力自化${HN[k]}（${star}）`);
      if (starsIn(opp).includes(star)) zh.push(`${p.name}：向心力自化${HN[k]}（${star}在对宫${opp.name}）`);
    });
  });
  out.push('自化：' + (zh.join('；') || '无'));
  // 宫干飞化（《华山钦天四化紫微斗数飞星秘仪》"宫位四化主运势"）：每宫天干的禄权科忌落在哪一宫
  const Z12 = '子丑寅卯辰巳午未申酉戌亥';
  const byBr = {}; a.palaces.forEach(p => { byBr[p.earthlyBranch] = p; });
  const shift = (p, n) => byBr[Z12[(Z12.indexOf(p.earthlyBranch) + n + 12) % 12]];
  const whereStar = star => a.palaces.find(q => starsIn(q).includes(star));
  const nm = p => p.name.replace(/宫$/, '');
  const fly = [];
  const ORDER = ['命宫', '兄弟', '夫妻', '子女', '财帛', '疾厄', '迁移', '仆役', '官禄', '田宅', '福德', '父母'];
  [...a.palaces].sort((x, y) => ORDER.indexOf(x.name) - ORDER.indexOf(y.name)).forEach(p => {
    fly.push(`  ${nm(p)}(${p.heavenlyStem})：` + SIHUA[p.heavenlyStem].map((star, k) => {
      const q = whereStar(star);
      return `${HN[k]}→${q ? nm(q) : '（盘中无此星）'}`;
    }).join(' '));
  });
  out.push('宫干飞化（每宫天干的禄权科忌飞入哪宫）：\n' + fly.join('\n'));
  // 生年干与哪一宫同干：先天格局（生年四化）的来源
  const yg = a.chineseDate.split(' ')[0][0];
  const src = a.palaces.filter(p => p.heavenlyStem === yg).map(nm);
  out.push(`生年干${yg}：与本命${src.join('、')}宫同干 → 生年四化（先天格局）的来源在${src.join('、')}（华山派：同命宫、财帛等自身宫＝靠自己；同兄弟、仆役等他人宫＝要借助别人）`);
  // 华山"入门一诀"：以某宫为命，看它的官禄宫（三合后四位）宫干化忌，不可入／冲该宫及该宫的田宅宫
  const warn = [];
  a.palaces.forEach(p => {
    const gl = shift(p, 4), tz = shift(p, 3);
    const q = whereStar(SIHUA[gl.heavenlyStem][3]);
    if (!q) return;
    if (q === p) warn.push(`${nm(p)}（忌入本宫）`);
    else if (q === shift(p, 6)) warn.push(`${nm(p)}（忌冲本宫）`);
    else if (q === tz) warn.push(`${nm(p)}（忌入其田宅）`);
    else if (q === shift(tz, 6)) warn.push(`${nm(p)}（忌冲其田宅）`);
  });
  out.push('华山入门一诀（各宫之官禄宫化忌入冲本宫或其田宅＝该事较不顺，需人工复核）：' + (warn.join('、') || '无'));
  // 流年禄存/擎羊/陀罗落宫：机会、风险、功课
  const LU = { 甲: '寅', 乙: '卯', 丙: '巳', 丁: '午', 戊: '巳', 己: '午', 庚: '申', 辛: '酉', 壬: '亥', 癸: '子' };
  const ZHI = '子丑寅卯辰巳午未申酉戌亥';
  const ys = hz.yearly.heavenlyStem, lz = LU[ys], li = ZHI.indexOf(lz);
  const byZ = z => a.palaces.find(p => p.earthlyBranch === z).name.replace(/宫$/, '');
  out.push(`流年(${ys}${hz.yearly.earthlyBranch})：禄存在本命${byZ(lz)}宫(${lz})=机会；擎羊在本命${byZ(ZHI[(li + 1) % 12])}宫=风险；陀罗在本命${byZ(ZHI[(li + 11) % 12])}宫=功课；流年命宫叠在本命${byZ(hz.yearly.earthlyBranch)}宫`);
  return { text: out.join('\n'), corr, astrolabe: a };
}

module.exports = { chart, localOffsetMin };

if (require.main === module) {
  const [date, hm, sex, lon, tz] = process.argv.slice(2);
  if (!date) {
    console.log('用法: node js/ziwei.js 1985-1-15 13:20 女 [经度] [时区]');
    process.exit(1);
  }
  console.log(chart(date, hm, sex, lon, tz).text);
}
