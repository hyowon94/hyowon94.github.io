# 개인 연구 사이트 — Hyowon An

jcy1102.github.io 를 벤치마킹한 단일 페이지 정적 사이트 + CV 페이지입니다.
**내용은 `content/` 의 md/bib 파일에만 있고**, `python build.py` 한 번으로 `index.html` 과 `cv.html` 이 다시 만들어집니다.
Python 3.9 이상만 있으면 되고 추가 설치는 없습니다.

## 1. 폴더 구조

```
site/
├─ content/                  ★ 여기만 수정하면 됩니다
│  ├─ profile.md             이름·소속·링크·소개문·진행 중 과제·연구 주제·학력/경력
│  ├─ publications.bib       논문 목록 (사이트 + CV + ORCID 가져오기의 단일 원본)
│  ├─ cv.en.md               영문 CV (일반 마크다운)
│  └─ cv.ko.md               국문 CV (일반 마크다운)
├─ build.py                  content → index.html, cv.html, qr.html, publications_orcid.bib
├─ make_qr.py                QR 코드(assets/qr*.png, qr.svg)와 홈 화면 아이콘(assets/icons/) 생성
├─ manifest.webmanifest      휴대폰 "홈 화면에 추가" 용 앱 정보(이름·아이콘·색)
├─ templates/                HTML 뼈대 (구조를 바꿀 때만 수정)
│  ├─ index.html
│  ├─ cv.html
│  └─ qr.html
├─ css/style.css             사이트 스타일. 맨 위 :root 토큰으로 색·글꼴 변경
├─ css/cv.css                CV 화면·인쇄 스타일
├─ js/site.js                한/영 전환, 이메일 복사, PDF 저장 버튼
├─ assets/
│  ├─ photos/profile.webp    프로필 사진
│  ├─ photos/hero.jpg        상단 풀블리드 사진 (make_photos.py 가 생성)
│  ├─ photos/footer.jpg      하단 사진 (make_photos.py 가 생성)
│  └─ photos/album/          사이드바 갤러리 썸네일 + full/ 원본 축소본 (make_photos.py 가 생성)
├─ index.html                (생성됨) 메인 페이지
├─ cv.html                   (생성됨) CV 페이지. "PDF로 저장" 버튼 → 브라우저 인쇄 → PDF
├─ qr.html                   (생성됨) QR 코드 + 휴대폰 홈 화면 추가 안내 페이지
└─ publications_orcid.bib    (생성됨) ORCID 에 올릴 BibTeX
```

사진 파일이 없으면 자리표시자가 보이고, 파일을 넣으면 자동으로 표시됩니다.

### 사진 넣기 / 바꾸기

1. 원본 사진을 `site/camera/` 에 넣습니다 (git 에는 올라가지 않음).
2. `content/profile.md` 의 `## Photos` 섹션에 어느 사진을 어디에 쓸지 적습니다.
   `hero:` / `footer:` 는 상단·하단 큰 사진, `- 파일 | 연월 | en: 설명 | ko: 설명 | focus: x,y` 는 갤러리 (적은 순서대로, 첫 장은 가로로 넓게).
   `focus` 는 자를 때 꼭 남길 지점(얼굴 등)의 위치 (가로 0~1, 세로 0~1).
3. `python make_photos.py` → `python build.py`. 사진은 크기가 줄고 EXIF(위치 정보 포함)가 제거되어 `assets/photos/` 에 저장됩니다.
4. 갤러리 사진을 클릭하면 큰 사진과 설명·연월이 뜹니다.

## 2. 내용 수정 → 반영

1. `content/` 안의 파일을 고칩니다.
2. 이 폴더에서 실행:

```powershell
python build.py
```

3. `index.html` / `cv.html` 을 브라우저로 열어 확인하고, GitHub 에 올립니다(4절).

### profile.md 규칙
- `키: 값` 한 줄 항목. `.en`/`.ko` 로 끝나는 키는 언어별.
- 링크(`github:`, `linkedin:`)를 비워 두면 아이콘이 빠집니다.
- `## Intro`, `## Now` 의 `### en` / `### ko` 아래가 본문. `**굵게**` 사용 가능.
- `## Research` 는 `### 영문 제목 | 국문 제목` 뒤에 `- en:` / `- ko:` 설명.
- `## Timeline` 은 `- 기간 | en: … | ko: …` 한 줄씩, 최신이 위.
- `author_match: An H|안효원` 은 논문 목록에서 굵게 표시할 본인 이름입니다.

### publications.bib 규칙
- 새 논문은 맨 위에 `@article{…}` 블록을 추가. 연도 내림차순은 자동.
- `category = {scie}` / `{kci}` / `{conference}` 로 묶입니다.
- 국문 논문은 `title_ko`, `author_ko`, `journal_ko` 를 넣으면 한국어 모드에서 국문으로 표시됩니다.
- 저자는 `성, 이름 and 성, 이름` 형식. 사이트에는 `An H, Ha K` 처럼 축약됩니다.

### cv.en.md / cv.ko.md 규칙
- 일반 마크다운(`#`, `##`, `-` 목록, `**굵게**`, `[링크](url)`).
- `{{publications}}` 자리에 bib 의 전체 목록이, `{{today}}` 자리에 빌드 날짜가 들어갑니다.
- 목록 항목의 다음 줄을 공백 두 칸으로 들여쓰면 같은 항목 안에서 줄바꿈됩니다.

### 디자인
- 색: `css/style.css` 맨 위 `--accent`, `--accent-ink`, `--tint`.
- 글꼴: 같은 곳의 `--serif`, `--sans` 와 `<head>` 의 Google Fonts 링크(`templates/*.html`).

## 3. CV PDF 만들기
`cv.html` 을 열고 → 오른쪽 위 언어 선택 → **PDF로 저장** 버튼 → 인쇄 대화상자에서 "PDF로 저장".
A4, 여백·페이지 나눔이 인쇄용으로 맞춰져 있습니다. (클로드 미리보기 창에서는 인쇄가 막혀 있고, 실제 사이트나 로컬 파일에서는 동작합니다.)

## 4. GitHub Pages 에 올리기

GitHub 아이디: **hyowon94** → 사이트 주소 **https://hyowon94.github.io**

1. https://github.com/new 에서 저장소를 만듭니다. 이름은 반드시 `hyowon94.github.io`, Public, 다른 옵션은 모두 비워 둡니다.
2. 이 폴더 전체를 저장소에 올립니다(아래 명령, 이 폴더에서 실행). `templates/`, `content/`, `build.py` 가 같이 올라가도 문제 없습니다.
3. 저장소 Settings → Pages → Source: `Deploy from a branch`, Branch: `main` / `/ (root)` → Save.
4. 1~2분 뒤 https://hyowon94.github.io 에서 확인.

```powershell
git init
git add .
git commit -m "Initial site"
git branch -M main
git remote add origin https://github.com/hyowon94/hyowon94.github.io.git
git push -u origin main
```

처음 push 할 때 GitHub 로그인 창이 뜹니다(브라우저 로그인). Git 이 설치되어 있지 않으면 https://git-scm.com 에서 설치하거나, GitHub Desktop 앱으로 이 폴더를 열어 Publish 해도 됩니다.

이후 수정할 때마다:

```powershell
python build.py; git add .; git commit -m "Update"; git push
```

## 5. QR 코드와 휴대폰 홈 화면 아이콘

- `assets/qr.png` (투명 배경), `assets/qr-print.png` (흰 배경 + 주소, 명함·포스터용), `assets/qr.svg` (벡터, 인쇄소용). 모두 https://hyowon94.github.io 를 가리킵니다.
- 사이트의 `qr.html` 페이지(푸터의 "QR · 홈 화면에 추가")에서 휴대폰으로 QR 이미지를 저장할 수 있고, iPhone/Android 에서 **홈 화면에 추가**하면 파란 물방울 아이콘으로 사이트가 앱처럼 열립니다.
- 주소나 색을 바꾸면 `make_qr.py` 의 `SITE_URL` / `ACCENT` 를 고치고 `python make_qr.py` 를 다시 실행합니다. (`pip install segno pillow` 필요)

## 6. ORCID 에 논문 등록하기

`build.py` 가 만드는 `publications_orcid.bib` 를 그대로 올리면 됩니다.

1. https://orcid.org 로그인 → 내 ORCID 레코드 → **Works** 섹션 → **+ Add** → **Import BibTeX**.
2. `publications_orcid.bib` 파일 선택 → 항목별로 미리보기가 뜨면 **Save all**.
3. DOI 가 있는 항목은 ORCID 가 Crossref 메타데이터와 자동으로 맞춥니다.

대안: Works → + Add → **Search & link** → *Crossref Metadata Search* 에서 이름으로 검색해 체크하는 방법도 있습니다. 이쪽은 DOI 있는 SCIE·KCI 논문만 찾히고, 학회 초록은 BibTeX 로 올려야 합니다.

한 번 ORCID 에 다 올라가면, 다음부터는 ORCID 에 새 논문을 추가한 뒤 그 레코드를 기준으로 bib 를 갱신해도 되고, 지금처럼 bib 를 먼저 고치고 ORCID 에 다시 가져와도 됩니다(ORCID 는 DOI 가 같은 항목을 중복으로 묶어 줍니다).
