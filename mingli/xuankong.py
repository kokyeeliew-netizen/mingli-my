"""玄空飞星宅盘
  下卦（正向）：python -m mingli xuankong 运 坐山        例：python -m mingli xuankong 9 子
  替卦（兼向）：python -m mingli xuankong 运 坐山 替     例：python -m mingli xuankong 6 壬 替
  用罗盘度数：  python -m mingli xuankong 运 向=度数     例：python -m mingli xuankong 9 向=183.5
    （向＝大门／屋前朝向的度数，0°＝正北；偏离山中线 3° 以上自动用替卦，
      离两山交界 1.5° 以内提示空亡线）
  加流年月日时飞星：后面加 时=2027-03-01T10:00（只看年月日可写 时=2027-03-01）
                    例：python -m mingli xuankong 9 子 时=2027-03-01T10:00
    （规则见 mingli/liuxing.py，依白鹤鸣《飞星改运显锋芒》下册，书中三个实例全部吻合）
替卦依《沈氏玄空学》：山星／向星原本是 n 的，到 n 宫找与坐（向）同元龙的那一山，
用它的"替星"入中，顺逆仍按那一山的阴阳；n＝5 不替。
替星口诀：子癸甲申贪狼(1)，壬卯乙未坤巨门(2)，乾亥辰巽巳戌武曲(6)，
酉辛丑艮丙破军(7)，寅午庚丁右弼(9)。
"""
import sys
MT="壬子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥"
PAL=[1,1,1,8,8,8,3,3,3,4,4,4,9,9,9,2,2,2,7,7,7,6,6,6]   # 每山所属宫（洛书数）
SEQ=[5,6,7,8,9,1,2,3,4]   # 飞行路线：中→乾→兑→艮→离→坎→坤→震→巽（以宫位洛书数表示，5=中宫）
def sign(pal,k):  # k: 0地元 1天元 2人元
    return (+1,-1,-1)[k] if pal in (1,3,7,9) else (-1,+1,+1)[k]
def fly(c,d):
    return {p:((c-1+d*i)%9)+1 for i,p in enumerate(SEQ)}
TI={}
for ms,v in (("子癸甲申",1),("壬卯乙未坤",2),("乾亥辰巽巳戌",6),("酉辛丑艮丙",7),("寅午庚丁",9)):
    for m in ms: TI[m]=v
def ti_star(s,k):
    """s 宫中第 k 元龙那一山的替星"""
    m=[x for x in range(24) if PAL[x]==s and x%3==k][0]
    return TI[MT[m]]
def chart(yun,zuo,ti=False):
    i=MT.index(zuo); j=(i+12)%24
    yp=fly(yun,1)
    def star(m):
        s=yp[PAL[m]]; k=m%3
        sg=sign(PAL[m],k) if s==5 else sign(s,k)   # 5 入中用本山阴阳
        if ti and s!=5: s=ti_star(s,k)              # 替卦：换星入中，顺逆不变
        return s, fly(s,sg)
    s_s,sp=star(i); x_s,xp=star(j)
    return yp,sp,xp,PAL[i],PAL[j]
def from_deg(xiang):
    """由向的度数求坐山、偏离中线度数、是否用替、空亡提示"""
    zuo=(xiang+180)%360
    i=int(((zuo-345+7.5)%360)//15)          # MT[0]=壬，中线 345°
    centre=(345+15*i)%360
    off=((zuo-centre+180)%360)-180           # 正＝顺时针偏
    note=""
    if abs(off)>7.5-1.5:
        nb=(i+(1 if off>0 else -1))%24
        note=("大空亡（出卦，八卦交界）" if PAL[nb]!=PAL[i] else "小空亡（两山交界）")+"：差错之线，宜调整，不宜立向"
    return MT[i], off, abs(off)>=3, note
RING=[1,8,3,4,9,2,7,6]   # 八宫一圈：坎艮震巽离坤兑乾
def chengmen(yun,zuo):
    """城门诀（沈氏玄空学）：向首左右两宫，取该宫运盘星，按与向首同元龙的阴阳，
    阴则逆飞，当运之星必到此宫 → 城门可用。"""
    i=MT.index(zuo); j=(i+12)%24; xpal=PAL[j]; k=j%3
    yp=fly(yun,1); out=[]
    r=RING.index(xpal)
    for p in (RING[(r-1)%8],RING[(r+1)%8]):
        s=yp[p]
        sg=sign(p,k) if s==5 else sign(s,k)
        out.append((p,s,sg<0))
    return out

LUOSHU={p:p for p in range(1,10)}
NAME={4:"巽东南",9:"离南",2:"坤西南",3:"震东",5:"中",7:"兑西",8:"艮东北",1:"坎北",6:"乾西北"}
def geju(yun,yp,sp,xp,zp,xpal):
    """格局（白鹤鸣《风水高手飞星秘笈》、《沈氏玄空学》）：到山到向四局、反伏吟、合十、三般卦、入囚"""
    out=[]
    a,b=sp[zp]==yun, xp[xpal]==yun
    if a and b: out.append("旺山旺向（到山到向）：丁财两旺")
    elif sp[xpal]==yun and xp[zp]==yun: out.append("上山下水：旺星颠倒，损丁破财，要靠峦头（向有山、坐有水）补救")
    elif sp[xpal]==yun and xp[xpal]==yun: out.append("双星到向：向方宜见水又宜有山（如水外有楼）")
    elif sp[zp]==yun and xp[zp]==yun: out.append("双星到坐：坐方宜有山又宜见水（屋后有水再有山）")
    for nm,pl in (("山星",sp),("向星",xp)):
        if pl[5]==5:
            out.append(f"{nm}五入中{'顺飞＝伏吟' if pl[6]==6 else '逆飞＝反吟'}（与洛书元旦盘{'字字相同' if pl[6]==6 else '字字相反'}）：反伏吟祸害比上山下水更重，不宜立此线")
    if all(sp[p]+yp[p]==10 for p in range(1,10)): out.append("山星与运盘合十（玄空合十卦，吉，尤宜一、九运）")
    if all(xp[p]+yp[p]==10 for p in range(1,10)): out.append("向星与运盘合十（玄空合十卦，吉，尤宜一、九运）")
    if all(sp[p]+xp[p]==10 for p in range(1,10)): out.append("山星向星全盘合十")
    grp=lambda p:{sp[p]%3,xp[p]%3,yp[p]%3}
    if all(grp(p)=={sp[p]%3} for p in range(1,10)): out.append("父母三般卦（每宫一四七／二五八／三六九），配合峦头比旺山旺向更好")
    def lian(p):
        v=sorted({sp[p],xp[p],yp[p]})
        return len(v)==3 and any(sorted({(x-1)%9+1 for x in (s,s+1,s+2)})==v for s in range(1,10))
    if all(lian(p) for p in range(1,10)): out.append("连珠三般卦（每宫三星相连，如一二三、八九一）")
    if any("吟" in x for x in out) and any("三般卦" in x for x in out):
        out.append("反伏吟但全局合成三般卦：《沈氏玄空学》说可化凶为吉，不一概论凶，要配合峦头")
    n=xp[5]
    if n==5: out.append("入囚：中宫向星五黄，五黄入中不囚，宅运长")
    else:
        out.append(f"入囚：中宫向星{n} → 交{n}运时令星入囚，宅运约 {20*((n-yun)%9)} 年"
                   "（与《沈氏玄空学》地运长短表相同；单数进的屋易入囚，双数进、中间有天井，或向首有门路、水，就囚不住）")
    return out

def main(argv):
    when=None
    for a in list(argv):
        if a.startswith("时="):
            import datetime as _dt
            v=a[2:]; when=_dt.datetime.fromisoformat(v if "T" in v else v+"T12:00"); argv.remove(a)
    yun=int(argv[0]); zuo=argv[1]; ti=len(argv)>2 and argv[2]=="替"
    if zuo.startswith("向="):
        zuo,off,ti,note=from_deg(float(zuo[2:]))
        i=MT.index(zuo); nb=(i+(1 if off>0 else -1))%24
        jian=f"兼{MT[nb]}{MT[(nb+12)%24]}" if abs(off)>=1 else "正向"
        print(f"坐{zuo}向{MT[(i+12)%24]}（{jian}），偏离中线 {abs(off):.1f}°，" + ("用替卦" if ti else "用下卦") + (f"　⚠ {note}" if note else ""))
    yp,sp,xp,zp,xpal=chart(yun,zuo,ti)
    if ti:
        a,b,c,_,_=chart(yun,zuo)
        same=(b==sp and c==xp)
        print("替卦" + ("（此山向用替后与下卦相同＝不能替，照下卦）" if same else "") )
    name={4:"巽东南",9:"离南",2:"坤西南",3:"震东",5:"中",7:"兑西",8:"艮东北",1:"坎北",6:"乾西北"}
    for row in ((4,9,2),(3,5,7),(8,1,6)):
        print("  ".join(f"{name[p]}:山{sp[p]}向{xp[p]}运{yp[p]}" for p in row))
    if when:
        from .liuxing import stars, board
        ys,ms,ds,hs=stars(when); bs=[board(x) for x in (ys,ms,ds,hs)]
        print(f"{when:%Y-%m-%d %H:%M}：流年{ys}、流月{ms}、流日{ds}、流时{hs}入中（各宫：年/月/日/时）")
        for row in ((4,9,2),(3,5,7),(8,1,6)):
            print("  ".join(f"{name[p]}:{'/'.join(str(b[p]) for b in bs)}" for p in row))
        bad=[f"{name[p]}（{'年五黄' if bs[0][p]==5 else ''}{'年二黑' if bs[0][p]==2 else ''}{'月五黄' if bs[1][p]==5 else ''}{'月二黑' if bs[1][p]==2 else ''}）"
             for p in (1,8,3,4,9,2,7,6,5) if 5 in (bs[0][p],bs[1][p]) or 2 in (bs[0][p],bs[1][p])]
        print("五黄、二黑到（宜静、可用金器化）：" + "、".join(bad))
    print("格局：" + "；".join(geju(yun,yp,sp,xp,zp,xpal)))
    cm=chengmen(yun,zuo)
    print("城门：" + "；".join(f"{name[p]}（运盘{s}）{'可用，旺星到城门' if ok else '不可用'}" for p,s,ok in cm))


if __name__ == "__main__":
    main(sys.argv[1:])
