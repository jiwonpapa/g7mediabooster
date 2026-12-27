# 로컬 검증

개발 환경에서 `python3 scripts/local_verify.py install`로 격리 `.venv`에 고정 개발 도구를 설치하고 pre-commit·pre-push
훅을 등록합니다. 전역 `codex-push-hygiene` 훅은 유지하며 덮어쓰지 않습니다.
임시 Git 회귀 fixture는 `GIT_*` 환경을 제거하고 실제 저장소 설정 불변을 검사합니다.
`python3 scripts/local_verify.py`는 workflow 수동화·훅 연결 회귀, 기존 하네스 회귀,
릴리스 정책과 `cargo xtask ci`를 실행합니다. 필요한 개발 도구는
`tools/harness/pyproject.toml`의 dev 버전으로 설치하며 누락 시 검증·커밋·푸시를 차단합니다.

일반 CI는 Actions에서 제거했고 과거 작업 목록은 `.github/local-ci-reference.yml`에 보존합니다.
남은 네 workflow는 모두 `workflow_dispatch` 전용입니다. 정기 hardening과 성능 검증도 수동이며
일반 변경 검증은 로컬 명령이 정본입니다. 릴리스는 입력한 기존 annotated tag를 checkout하고
제품 버전·정책·publishable·`--verify-tag` 검사를 그대로 수행합니다. 태그 푸시만으로는 실행되지
않습니다. 훅은 우회하지 마십시오. 수동 원격 실행도 운영자의 별도 승인 후에만 허용합니다.

추가 로컬 인수 명령은 `cargo xtask coverage`, `supply-chain`, `sbom`, `native-smoke`,
`api-smoke`, `g5-adapter`, `g7-adapter`, `storage-conformance`, `full-stack-smoke`입니다.
원본 G7 테스트는 `scripts/g7-host-security-gate.sh /path/to/stock-g7`를 사용하며
기존 CI 참조 파일의 고정 upstream SHA와 별도 `_testing` DB 조건을 유지합니다.
Linux 설치·번들 검증은 `cargo xtask server-package`와 `scripts/server-install-smoke.sh`입니다.

macOS 27과 Rust 1.96의 host proc-macro 로딩 오류는
[Rust #157750](https://github.com/rust-lang/rust/issues/157750)의 post-strip 정렬 문제입니다.
개발/테스트 의존성의 `debug=false`는 유지하되 post-strip을 끄고, release host build override도
strip하지 않습니다. 배포용 release 바이너리의 `strip=debuginfo`는 유지합니다.
`scripts/test_macos_loader.py`가 profile 계약과 실제 proc-macro 생성·로드·실행을 검증합니다.
