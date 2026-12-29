"""번역문(work/ko_*.json), 글꼴, 아이콘을 work/payload.bin 하나로 묶는다. 게임 파일은 필요 없다.
글꼴 원본: fonts/NotoSansKR-VF.ttf, fonts/NotoSerifKR-VF.ttf (없으면 Windows 글꼴 폴더에서 찾음)"""
import glob,io,json,math,os,struct,unicodedata,zlib
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
T={}
for f in sorted(glob.glob('work/ko_*.json')):T.update(json.load(open(f,encoding='utf-8')))
# 한글 글꼴에 없는 악센트 문자는 기본 글자로 (š -> s)
fold=lambda v:''.join(c if ord(c)<256 or ord(c)>=0x2000 else ''.join(x for x in unicodedata.normalize('NFD',c) if ord(x)<256) for c in v)
T={k:fold(v) for k,v in T.items()}
# 엔진의 확장 문자 목록: 라틴 문자 + 번역문에 쓰인 문자 + 흔한 음절(같은 엔진 게임의 번역에 쓰인 것).
# 이 게임은 글꼴 항목이 44개라 글자를 많이 넣으면 글꼴 텍스처가 한도를 넘을 수 있어 KS 2350자를 다 넣지 않는다.
chars=set(range(0x180))|{0x1a0,0x1a1,0x1af,0x1b0,0x1e6,0x1e7,0x218,0x219,0x21a,0x21b,0x2bb,0x2be,0x2bf,0x303,0x1e24,0x1e25,0x1e2a,0x1e2b,0x1e62,0x1e63,0x1e6c,0x1e6d,0x200b,0x2013,0x2014,0x2018,0x2019,0x201c,0x201d,0x2026}
chars|={ord(c) for c in open('work/common.txt',encoding='utf-8').read().strip()}
chars|={ord(c) for v in T.values() for c in v}
files={'Core/EXTENDED.DAT':b''.join(struct.pack('<H',c) for c in sorted(chars))}
def src(n):
    for d in('fonts','C:/Windows/Fonts'):
        if os.path.exists(f'{d}/{n}'):return f'{d}/{n}'
    raise SystemExit('글꼴이 없습니다: '+n)
for name,vf,w in(('KRSans','NotoSansKR-VF.ttf',450),('KRSansBold','NotoSansKR-VF.ttf',700),('KRSerif','NotoSerifKR-VF.ttf',700)):
    t=TTFont(src(vf),recalcTimestamp=False)
    o=subset.Options();o.layout_features=[];o.hinting=False;o.name_IDs=['*']
    s=subset.Subsetter(o);s.populate(unicodes=chars);s.subset(t)
    t=instancer.instantiateVariableFont(t,{'wght':w})
    u=t['head'].unitsPerEm;a,d=round(u*.93),round(u*.24) # 원래 글꼴(Droid Sans)과 비슷한 줄 높이
    h=t['hhea'];h.ascent,h.descent,h.lineGap=a,-d,0
    q=t['OS/2'];q.sTypoAscender,q.sTypoDescender,q.sTypoLineGap,q.usWinAscent,q.usWinDescent=a,-d,0,a,d
    b=io.BytesIO();t.save(b);files[f'Core/{name}.ttf']=b.getvalue()
def button(k,alpha=1.0):
    """둥근 금속 테 안의 태극기 (128x128 칸)"""
    K=8;N=128*K;i=Image.new('RGBA',(N,N));d=ImageDraw.Draw(i);cx,cy=66*K,65*K
    disc=lambda r,f:d.ellipse([cx-r*K,cy-r*K,cx+r*K,cy+r*K],fill=f)
    for r,f in((54,(28,27,25)),(52.5,(98,95,88)),(50,(74,72,67)),(45,(92,89,82)),(41,(30,29,27)),(38.5,(255,255,255))):disc(r,f+(255,))
    r=19*K;a=math.degrees(math.atan2(2,3));red,blue='#CD2E3A','#0047A0'
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=blue);d.pieslice([cx-r,cy-r,cx+r,cy+r],180+a,360+a,fill=red)
    c,s=math.cos(math.radians(a))*r/2,math.sin(math.radians(a))*r/2
    for x,y,f in((cx-c,cy-s,red),(cx+c,cy+s,blue)):d.ellipse([x-r/2,y-r/2,x+r/2,y+r/2],fill=f)
    for sx,sy,bits in((-1,-1,'111'),(1,1,'000'),(1,-1,'010'),(-1,1,'101')):
        ux,uy=sx*3/math.sqrt(13),sy*2/math.sqrt(13);px,py=-uy,ux
        for n,bit in enumerate(bits):
            m=r*(1.28+n*.23);x,y=cx+ux*m,cy+uy*m
            for lo,hi in([(-.42,.42)] if bit=='1' else[(-.42,-.05),(.05,.42)]):
                d.line([x+px*r*lo,y+py*r*lo,x+px*r*hi,y+py*r*hi],fill='black',width=int(r*.14))
    i=i.resize((128,128),Image.LANCZOS);al=i.getchannel('A').point(lambda v:int(v*alpha))
    i=i.convert('RGB').point(lambda v:min(255,int(v*k))).convert('RGBA');i.putalpha(al);return i
def dds(i):b=io.BytesIO();i.save(b,'DDS',pixel_format='DXT5');return b.getvalue()
files['Data/UI/Textures/langicon_kor.dds']=dds(button(1).crop((11,10,121,120)).resize((60,60),Image.LANCZOS).crop((-2,-1,61,63)))
m=Image.new('RGBA',(256,256))
for x,y,k,al in((0,0,.85,1),(128,0,1.05,1),(0,128,.65,1),(128,128,.45,.5)):m.paste(button(k,al),(x,y))
files['Data/UI/Textures/lang_kor.dds']=dds(m)
o=io.BytesIO();S=lambda b:o.write(struct.pack('<i',len(b))+b)
o.write(struct.pack('<i',len(files)))
for p in sorted(files):S(p.encode());S(files[p])
o.write(struct.pack('<i',len(T)))
for h in sorted(T):S(h.encode());S(T[h].encode('utf-8'))
z=zlib.compressobj(9,zlib.DEFLATED,-15);d=z.compress(o.getvalue())+z.flush()
open('work/payload.bin','wb').write(d);print('번역',len(T),'문자',len(chars),'payload',len(d))
