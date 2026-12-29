"""게임의 영어 텍스트에서 중복을 뺀 문장을 work/src/src_NN.tsv (번호, ID, 파일, 원문, 주석) 로 나눈다. 무작위 장군 이름(Data/Text의 text6, text7)은 빼고, 캠페인의 실존 지휘관 이름은 마지막 묶음에 따로 모은다.
--reuse 폴더...: 같은 엔진 게임의 번역(ko_*.json)에 이미 있는 문장은 work/reuse_src.tsv 로 뺀다. 앞에 적은 폴더가 우선."""
import os,re,glob,json,hashlib,sys
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));G=os.path.dirname(P);N=9
R=re.compile(r'^\s*([A-Za-z0-9_\-]+)\s*,\s*"(.*?)"\s*,?\s*(?://\s*(.*))?')
key=lambda s:hashlib.sha1(s.encode('utf-16-le')).hexdigest()[:16]
K={}
for d in reversed(sys.argv[sys.argv.index('--reuse')+1:] if '--reuse' in sys.argv else []):
    for f in sorted(glob.glob(d+'/ko_*.json')):K.update(json.load(open(f,encoding='utf-8')))
order=['Data/Text']+[f'{r}/{d}' for r in('Campaigns','Multiplayer') for d in sorted(os.listdir(f'{G}/{r}'))]
seen=set();rows=[];U=[];C=[];skip=0
for d in order:
    if not os.path.isdir(f'{G}/{d}'):continue
    for f in sorted(os.listdir(f'{G}/{d}'),key=lambda s:(len(s),s.lower())):
        if not re.fullmatch(r'text\d+\.txt',f,re.I):continue
        for l in open(f'{G}/{d}/{f}',encoding='utf-16'):
            m=R.match(l)
            if not m or not m[2] or m[2] in seen:continue
            seen.add(m[2])
            if key(m[2]) in K:U.append((m[2],K[key(m[2])],m[1]));continue
            if d!='Data/Text' and re.match(r'IDS_GENERAL\d',m[1]) and re.search('[A-Za-z]{2}',m[2]):C.append((m[1],f'{d}/{f}'.replace('Campaigns/','C/').replace('Multiplayer/','M/'),m[2],''));continue
            if (d=='Data/Text' and f.lower() in('text6.txt','text7.txt')) or not re.search('[A-Za-z]{2}',m[2]) or re.match(r'IDS_(GENERAL|LANG_KOR|EXTENTSTRING)\d*$',m[1]):skip+=1;continue
            rows.append((m[1],f'{d}/{f}'.replace('Campaigns/','C/').replace('Data/Text/','').replace('Multiplayer/','M/'),m[2],(m[3] or '').strip()))
os.makedirs(P+'/work/src',exist_ok=True)
open(P+'/work/reuse_src.tsv','w',encoding='utf-8',newline='\n').write(''.join('\t'.join(x)+'\n' for x in U))
w=lambda r:len(r[2])+14;tot=sum(map(w,rows));c=0;b=[[] for _ in range(N)]
for r in rows:b[min(N-1,c*N//tot)].append(r);c+=w(r)
for i,x in enumerate(b+[C],1):
    open(f'{P}/work/src/src_{i:02}.tsv','w',encoding='utf-8',newline='\n').write(''.join((f'{n}\t'+'\t'.join(r)).rstrip('\t')+'\n' for n,r in enumerate(x,1)))
    print(i,len(x),sum(len(r[2]) for r in x),x[0][:2],x[-1][:2])
print('재사용',len(U),'제외',skip)
