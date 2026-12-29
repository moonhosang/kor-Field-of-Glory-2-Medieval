# 이 패치를 만든 방법

Claude Code(Claude Opus 5.6)로 만들었습니다.

## A. 번역문으로 다시 만들기
1. Python 3.12에서 `pip install -r requirements.txt`
2. `NotoSansKR-VF.ttf`, `NotoSerifKR-VF.ttf`를 `fonts/`에 넣습니다(Windows 글꼴 폴더에 있으면 생략).
3. `python -X utf8 tools/build.py` 로 `work/payload.bin`을 만듭니다.
4. `compile.bat` 으로 exe를 만듭니다.

번역을 고치려면 `work/ko_*.json`의 문장을 바꾸고 3번부터 다시 하세요.

## B. 처음부터 번역하기
1. 저장소를 게임 폴더 안에 두고 `tools/split.py`를 실행하면, 게임의 영어 텍스트에서 중복을 뺀 문장을 9개 묶음(`work/src/`)으로 나눕니다. 무작위 장군 이름은 빼고, 캠페인의 실존 지휘관 이름은 10번 묶음에 따로 모읍니다. 같은 엔진을 쓰는 [Field of Glory II](https://github.com/moonhosang/kor-Field-of-Glory-2)와 [Sengoku Jidai](https://github.com/moonhosang/kor-Sengoku-Jidai) 한국어 패치에 이미 있는 문장은 `--reuse <그 패치의 work 폴더>...`로 가져옵니다.
2. 묶음마다 작업자 하나씩, 9개를 동시에 번역합니다. 지시 내용:
   > GLOSSARY.md를 먼저 끝까지 읽고 반드시 따른다. 모든 줄을 직접, 빠짐없이 자연스러운 한국어로 번역한다. 요약, 문장 누락, 기계 번역, 스크립트 치환은 금지. ID와 앞뒤 줄, 주석을 문맥으로 쓴다. 결과는 `번호<TAB>번역`으로 `work/raw/`에 쓰고, `tools/qa.py`가 누락 0, 오류 0이 될 때까지 고친다.
3. 묶음끼리 갈린 표기와 이어 붙는 문장을 `work/fix.json`에 적습니다.
4. `tools/qa.py`로 누락, 태그, 변수, 문단, 쓸 수 없는 글자를 검사하고 `tools/merge.py`로 `work/ko_*.json`을 만듭니다.

## 기술 메모
- `Core/LANG.TXT`에 `[KOR]`을 더하면 엔진이 `System/font_KOR.txt`와 `TEXTn_KOR.txt`를 읽습니다. 파일이 없으면 영어를 씁니다.
- `font_KOR.txt` 첫 줄의 `EXTENDED`는 `Core/EXTENDED.DAT`(2바이트 리틀엔디언 문자 코드 목록)에 있는 글자를 글꼴 텍스처에 올리게 합니다. 이 게임은 글꼴 항목이 44개라 글자를 많이 넣으면 텍스처 한도를 넘을 수 있습니다. 그래서 번역에 쓰인 음절과 흔한 음절(`work/common.txt`)만 넣었습니다.
- 방법은 Slitherine 포럼의 [글](https://forum.slitherine.com/viewtopic.php?p=794976)과 [글](https://forum.slitherine.com/viewtopic.php?p=795148)을 참고했습니다.
