# 심심네컷

사진 네 장으로 남기는 크리스마스 네컷 사진. 주소는 https://photo.simsimsimsim.com 입니다.

- 정적 사이트입니다. 빌드 과정과 서버 코드가 없고, 사진은 브라우저 안에서만 처리합니다.
- `public/frames.js`: 프레임 목록(`FRAMES`), 모양(`LAYOUTS`: 콜라주·격자·한 줄)과 사진 자리 좌표, 합성
- `public/fx.js`: 필터와 보정(WebGL). 세기는 `LOOKS`의 숫자로 조절합니다.
- `public/app.js`: 카메라, 타이머, 앨범, 저장
- `public/frames/`: 사진 자리가 뚫린 프레임 이미지와 배경
- `public/samples/`: 첫 화면 미리보기에 나오는 예시 사진 4장(560×600)
- `art/`: 프레임 이미지를 만든 스크립트(Blender `bpy`, Pillow, cairocffi). 사이트 실행에는 필요 없습니다. 경로는 `/home/claude/v2` 기준입니다.
- 카메라는 https 또는 localhost에서만 켜집니다.
- 글꼴 파일을 바꾸면 `style.css`와 `index.html`의 `?v=` 값도 바꿔야 합니다. 안 바꾸면 브라우저가 최대 30일 동안 예전 글꼴을 씁니다.
- 글꼴(Nanum Pen, Gowun Dodum)은 OFL 라이선스이며, 화면에 쓰는 글자만 남긴 파일입니다. 화면 문구에 새 글자를 넣으면 다시 만들어야 합니다. `display-full.woff2`는 사용자가 적는 사진 문구용 전체 글꼴이며 필요할 때만 불러옵니다.

## 로컬 실행

```bash
python3 -m http.server 8080 -d public
```

## 배포

Coolify, Dockerfile 빌드, 포트 80.
