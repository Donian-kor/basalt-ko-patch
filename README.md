# Basalt 한국어 패치 (Basalt Korean Patch)

원본 프로젝트: **[Basalt](https://github.com/jesdga95/basalt)** (MIT) · 공식 사이트: <https://basalt.jgulfo.com>

내 컴퓨터에서 돌아가는 AI 서버 **Basalt**의 웹 화면과 로그를 **한국어**로 바꿔주는 패치입니다.

- 웹 UI(버튼·표 제목·차트 설명·요청 기록 페이지) → 한국어
- 웹 UI의 **로그 탭** → 한국어
- 엔진 로그 파일(`engine.log`)은 영어 그대로지만, `ko_log.bat`로 한국어로 볼 수 있음

 Basalt 원본은 전혀 망가뜨리지 않습니다. 아래에서 설명하는 **백업/복원**으로 언제든 원래 상태로 되돌릴 수 있습니다.

---

## 1. 이런 것이 필요합니다

| 필요한 것 | 설명 |
|---|---|
| Windows 10/11 | |
| Basalt 설치 | 기본 설치 위치 `C:\basalt` (다른 곳에 설치했다면 아래 FAQ 참고) |
| Python | 명령 프롬프트에 `python` 이라고 쳤을 때 실행돼야 함 ([python.org](https://www.python.org/downloads/)에서 설치) |
| 웹 브라우저 | Chrome/Edge 등 아무거나 |

Python 확인 방법: `시작 → cmd 입력 → Enter` 후 `python --version` 이라고 입력했을 때 버전이 나오면 됩니다.
(안 나오면 Python 설치 후 "Add python.exe to PATH"를 체크했는지 확인)

---

## 2. 설치하기 (따라하기)

### ① 저장소 내려받기
이 페이지 위쪽 초록색 **`<> Code`** 버튼 → **Download ZIP** 클릭 → 압축 풀기
(예: `C:\Users\내이름\Desktop\basalt-ko-patch`)

### ② 서버 켜기 = 패치도 같이 적용
압축 푼 폴더에서 **`serve_ko.bat` 더블클릭**

하면 아래 순서로 진행됩니다.

```
[1/2] Applying the Korean web UI patch...     ← 한국어 패치 자동 적용
[2/2] Starting Basalt...                      ← Basalt 서버 실행
```

> 재부팅 후 다시 켤 때도 `serve_ko.bat` 하나만 더블클릭하면 됩니다.
> 이미 패치가 적용돼 있으면 다시 적용하지 않아(중복 적용 없음) 속도가 느려지지 않습니다.

### ③ 웹 화면 열기
브라우저에서 **http://127.0.0.1:8080** 접속 → 키보드 **`Ctrl + F5`** (새로고침)

이제 메뉴·버튼·표·로그가 한국어로 보입니다.

---

## 3. 버튼(파일)별로 하는 일

압축 푼 폴더 안의 `.bat` 파일을 더블클릭하면 동작합니다.

| 파일 | 하는 일 |
|---|---|
| **`serve_ko.bat`** | ⭐ **이것만 기억하세요.** 한국어 패치 적용 + Basalt 서버 실행 |
| `apply_ko.bat` | 한국어 패치만 적용 (서버는 그대로 둠) |
| `check_ko.bat` | 현재 상태 점검: "사전 278개 · 미적용 0개" 처럼 보여줌 |
| `restore_ko.bat` | 원래 영어 화면으로 되돌리기 |
| `ko_log.bat` | 엔진 로그를 한국어로 보기 |

`ko_log.bat` 응용:

| 입력 | 결과 |
|---|---|
| `ko_log.bat` | 최근 200줄 |
| `ko_log.bat 100` | 최근 100줄 |
| `ko_log.bat follow` | 실시간으로 계속 보기 (끝내려면 `Ctrl + C`) |
| `ko_log.bat raw` | 번역 없이 원문 그대로 |

---

## 4. Basalt를 업데이트했을 때

Basalt가 새 버전으로 바뀌면 웹 파일이 원래 영어로 교체됩니다. 이때:

1. `serve_ko.bat` 더블클릭 → **패치가 새 원본에 자동으로 다시 적용**됩니다.
2. 혹시 일부 문구가 안 바뀌면 `check_ko.bat`을 실행해 `[미적중]`으로 뜨는 항목을 알려 주세요.
   (`build_dict.py` 파일에 그 영어 문구와 한국어 문구를 한 쌍으로 추가하면 됩니다.)

되돌리고 싶을 때는 `restore_ko.bat` → 바로 영어 원본.

---

## 5. 자주 묻는 질문 (FAQ)

**Q. 패치한다는 메시지 뒤에 영문 에러가 주르륵 나와요**
Python이 설치돼 있지 않거나 PATH에 없는 경우입니다. [python.org](https://www.python.org/downloads/) 에서 설치하세요.
서버는 그래도 켜지므로, 화면만 영어로 보입니다.

**Q. 화면이 안 바뀌었어요**
브라우저에서 `Ctrl + F5` (강력 새로고침)을 하세요. 그래도 안 되면 브라우저 창을 완전히 닫았다가 다시 여세요.

**Q. 글자가 깨져 보여요(??? 또는 鴒)**
`ko_log.bat`를 더블클릭해서 실행하면 한글이 정상 표시됩니다.
직접 `python` 명령을 칠 때는 `python -X utf8 ko_log.py`처럼 쓰세요.

**Q. Basalt가 `C:\basalt` 에 없어요**
`serve_ko.bat`를 마우스 오른쪽 → 편집 → `C:\basalt` 라고 적힌 두 곳을 실제 설치 경로로 바꾸면 됩니다.
(예: `D:\basalt`)

**Q. 서버가 이미 실행 중인 것 같아요**
창이 안 닫히면 `Ctrl + C` 를 누르거나, 작업 관리저에서 `basalt.exe`를 끝내세요.

**Q. 엔진 로그 파일도 한국어로 저장되고(indexed)**
아니요. 원본 파일은 영어 그대로이고, 한국어는 **보여줄 때만** 바꿉니다. 원본을 망가뜨리지 않으므로 안전합니다.

---

## 6. 원리가 궁금해요 (30초 설명)

이 패치는 Basalt의 프로그램을 고치지 않습니다. 화면에 글자를 **찍어주기 직전에** 사전으로 바꿔치기합니다.

```
Basalt 원본(영어) ──▶ [한국어 사전으로 치환] ──▶ 사용자 화면(한국어)
```

- 사전 파일: `ko_dict.json` (웹 UI 278항목), `ko_log_dict.json` (로그 67쌍)
- 두 파일은 같은 내용을 공유하므로, 로그 용어를 추가하면 웹 로그 탭과 `ko_log.bat`에 동시에 반영됩니다.
- 치환은 웹 파일에만 적용하며, 엔진·모델·설정 파일은 손대지 않습니다.

---

## 7. 파일 구성

| 파일 | 역할 |
|---|---|
| `serve_ko.bat` | 패치 + 서버 실행 (원클릭) |
| `apply_ko.bat` / `restore_ko.bat` / `check_ko.bat` | 적용 / 복원 / 점검 |
| `ko_log.bat` + `ko_log.py` + `ko_log_dict.json` | 로그 한국어 보기 |
| `apply.py` | 실제 치환 담당(백업·복원·진단) |
| `build_dict.py` + `ko_dict.json` | 웹 UI 사전(문구 추가는 이 파일) |
| `extract_strings.py`, `inspect_chars.py` | 번역 후보 추출 등 보조 도구 |
| `basalt-serve.bat.patch.txt` | (선택) Basalt 실행 파일에 패치 자동 적용을 거는 예시 |

---

## 8. 주의사항 / 저작권

- 이 패치는 **화면 표시만** 바꿉니다. 모델 생성 결과, 성능, 설정에는 영향이 없습니다.
- 패치를 적용하면 `C:\basalt\serve\web\*.js|html` 4개 파일만 바뀝니다. 원본은 `backup\`에 자동 보관되므로 복구가 가능합니다.
- Basalt 자체는 MIT 라이선스 프로젝트입니다. 이 저장소에는 Basalt 실행 파일·모델은 포함돼 있지 않습니다.

---

## 9. 누락된 번역을 알려주세요

Basalt 버전이 올라가면 새 영어 문구가 생길 수 있습니다.
`check_ko.bat` 실행 후 `[미적중]`으로 보이는 문구를 GitHub Issues에 올려 주시면 사전에 추가하겠습니다.