# Changelog

이 프로젝트의 모든 주목할 만한 변경 사항을 이 파일에 기록합니다.

형식은 [Keep a Changelog 1.1.0](https://keepachangelog.com/ko/1.1.0/)을 따르며,
서버 버전은 [Semantic Versioning 2.0.0](https://semver.org/lang/ko/)을 따릅니다.

## [Unreleased]

### Added

- 새 미디어부스터 심볼과 JW SOFT 로고를 반영한 밝은 테마의 README 인트로 이미지를 추가했습니다.
- Keep a Changelog와 Semantic Versioning 릴리스 정책 및 자동 검증 게이트를 도입했습니다.
- 제어 API와 분리된 서명형 공개 썸네일 listener와 Nginx 경로 제한 설정을 추가했습니다.

### Changed

- 자동 push·PR·예약 Actions를 제거하고 로컬 pre-commit·pre-push 검증과 명시적 태그 입력 기반 수동 릴리스로 전환했습니다.
- 서버 관리자의 libvips·FFmpeg 사전 설치를 권장하는 안내와 G7 모듈의 별도 설치·연결·해제 절차를 정리했습니다. Rust 이미지 폴백은 미구현으로 명시했습니다.
- 인프라 하네스의 주 구현을 Python으로 옮기고 빌드·coverage 산출물 정리를 자동화했습니다.
- 기능별 구현·검증·공개 상태를 단일 manifest로 정본화하고 릴리스에서 동일하게 검증합니다.
- G7 어댑터 0.5.0을 공식 7.1.0 공개 확장 계약으로 재설계해 코어·게시판·기본 템플릿 패치 의존성을 제거했습니다. 정식 배포 판정은 별도 종단 게이트로 유지합니다.

### Fixed

- 실제 Git 훅 안에서도 임시 Git 회귀 fixture가 호출 저장소의 `GIT_*` 환경을 상속하지 않도록 격리하고 검사 종료 시 훅 연결을 재확인합니다.
- macOS 27에서 Rust 1.96의 host proc-macro post-strip이 LINKEDIT 정렬을 깨뜨리던 로컬 검증 오류를 수정하고 native 로더 회귀를 추가했습니다.
- 공개 registry 접근이 막힌 MinIO 검증 fixture를 공식 소스 commit·체크섬·Go image digest 기반 빌드로 교체했습니다.
- 서버 설치 안내에 남아 있던 과거 G7 core patch 필수 지시를 제거했습니다.
- coverage가 측정하지 않던 공개 썸네일 router·서명·redirect 분기를 lib 단위 회귀로 추가했습니다.
- Miri·fuzz가 구체적인 Cargo 실행 경로에 `+nightly`를 잘못 전달하던 문제와 Miri isolation에서
  proptest failure persistence가 현재 디렉터리를 읽어 실패하던 문제를 수정했습니다.
- 서버 번들의 payload manifest와 설치 파일 수 불일치, `event-listener` RustSec 경고 의존성을
  수정했습니다. AWS SDK 내부 S3 Express cache의 non-panicking String key에 한정된 `lru`
  informational advisory는 근거를 기록해 임시 예외 처리했습니다.
- setup smoke가 API의 선택형 공개 listener secret-file 환경을 worker와 같은 개수로 가정하던
  회귀를 수정했습니다.
- GitHub Actions checkout 런타임을 Node 24 기반 버전으로 올리고 일시적인 Composer 5xx 응답을
  제한적으로 재시도해 CI 공급망 검증의 안정성을 높였습니다.
- G7 어댑터 0.5.1의 native 첨부 URL 검증·업로드 실패 시 저장 차단·원본 응답 필드를 수정했습니다.
- 적용/해제 하네스가 실제 활성 템플릿을 검사하고, 해제된 uploader 부재를 오류로 보고하지 않도록 했습니다.

### Security

- `h2` 0.4.16, `rustls` 0.23.45 및 `chacha20` 0.10.2로 lockfile을 갱신하여 E2E 후 검출된 advisory와 yanked 경고를 해소했습니다.
- 공개 썸네일의 immutable preset HMAC 검증과 R2·AWS S3·Lightsail redirect authority 고정을 추가했습니다.
- Cloudflare R2 실계정 검증 결과와 AWS S3·Lightsail 미검증 상태를 분리해 과도한 지원 표기를 막습니다.
- G7 모듈 프런트엔드 lockfile의 Nano ID·PostCSS advisory를 제거했습니다.
- G7 모듈의 Vitest mocker·source-map-js 개발 의존성 advisory를 제거했습니다.

## [0.1.1] - 2026-07-17

### Fixed

- Ubuntu 서버 Release workflow에 누락된 libvips·FFmpeg·archive 전제 패키지를 추가했습니다.
- 서버 `0.1.1`과 일치하도록 생성 OpenAPI 계약을 갱신했습니다.

## [0.1.0] - 2026-07-17

### Added

- Rust API·worker·sandbox와 SQLite lease queue를 포함한 최초 서버 후보 버전을 배포했습니다.
- S3 호환 single/multipart 직접 업로드, libvips 이미지 처리, FFmpeg 및 Rust MP4 썸네일 폴백을 추가했습니다.
- G5·G7 HMAC 제어 연동, 재현 가능한 Linux 설치 번들, 보안·자원 하네스를 제공했습니다.

[Unreleased]: https://github.com/jiwonpapa/g7mediabooster/compare/server-v0.1.1...HEAD
[0.1.1]: https://github.com/jiwonpapa/g7mediabooster/compare/server-v0.1.0...server-v0.1.1
[0.1.0]: https://github.com/jiwonpapa/g7mediabooster/releases/tag/server-v0.1.0
