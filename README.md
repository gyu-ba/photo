# 빤지네컷

빨간 벽돌집 창문 네 개에 담는 크리스마스 네컷 사진. 주소는 https://photo.simsimsimsim.com 입니다.

- 정적 사이트입니다. 빌드 과정과 서버 코드가 없고, 사진은 브라우저 안에서만 처리합니다.
- `public/frames.js`: 프레임 그림과 색감. 프레임은 `FRAMES`, 사진 위치는 `LAYOUTS`에 있습니다.
- `public/app.js`: 카메라, 타이머, 앨범, 저장
- 카메라는 https 또는 localhost에서만 켜집니다.
- 글꼴(Yeon Sung, Gowun Dodum)은 OFL 라이선스이며, 화면에 쓰는 글자만 남긴 파일입니다. 문구에 새 글자를 넣으면 글꼴 파일을 다시 만들어야 합니다.

## 로컬 실행

```bash
python3 -m http.server 8080 -d public
```

## 배포

Coolify, Dockerfile 빌드, 포트 80.
