![G7MediaBooster — Rust-powered media server, by JW SOFT](docs/assets/readme-intro.png)

# G7MediaBooster

Gnuboard 5/7용 고성능 미디어 업로드·가공 서버입니다. Rust가 제어 계층을 맡고,
이미지는 libvips, MP4/MOV 썸네일은 FFmpeg가 별도 샌드박스 프로세스에서 처리합니다. FFmpeg를
시작할 수 없는 MP4/H.264만 Rust `mp4` + OpenH264 첫 프레임 폴백을 사용합니다.
S3와 Cloudflare R2는 같은 S3 호환 포트로 구현합니다. R2의 object·multipart·CORS·미디어·
삭제 경로는 실계정 검증을 통과했습니다. Lightsail은 object·multipart CLI 검증까지
통과했지만 브라우저 CORS·전체 미디어 E2E는 남아 있으며, AWS S3는 실계정 검증 전입니다.

현재 저장소는 **v0.1 구현 진행 단계**입니다. batch 생성, S3/R2 single·multipart 제어,
HMAC 인증, SQLite lease queue, 검증된 master+thumbnail/poster 원자적 발행,
4MiB/60초 bounded manifest cache·singleflight, digest-pinned 이미지 워터마크,
sandbox runtime capability, 삭제·보존 cleanup과 G7 0.5.1
core-free form/Ready attachment bridge까지 연결됐습니다. G7 어댑터는 공식 7.1.0 / 번들
`sirsoft-board` 1.2.0의 공개 확장 경로를 사용하며 코어·게시판·기본 템플릿을 수정하지 않습니다.
원본 호스트 회귀와 [g7devops.com의 ZIP 업데이트·브라우저·실 R2 검증](docs/evidence/G7DEVOPS_CORE_FREE_R2_E2E_20261012.md)은
통과했습니다. 새 stock 사이트 첫 설치와 전체 인수 게이트는 남아 있어 정식 모듈 배포는 preview입니다.
MP4/MOV H.264, 로컬 5GiB 재개, 기존 R2 실계정 종단은 통과했습니다. 현재 공개
판정은 [기능 상태 정본](deploy/official-features-v1.json)만 따릅니다.

## 확정 기술 스택

- Rust 2024 Edition / Rust 1.96.0 고정
- Axum + Tokio
- libvips 네이티브 바인딩(격리 프로세스 내부)
- FFmpeg CLI(쉘 미사용, 고정 인자, timeout/kill)
- 경량화한 공식 AWS S3 작업 client 기반 S3/R2 (`aws-config`/STS chain 제외)
- SQLite WAL 단일 노드 durable queue
- OpenAPI, HMAC-SHA256, Prometheus 형식 메트릭

## Linux 서버 설치

사용자가 API·worker·cleanup·inventory·backup unit을 각각 등록하지 않습니다. 서버 Release
번들을 풀고 서버 관리자가 libvips·FFmpeg를 먼저 설치한 뒤 실행합니다.

```bash
sudo ./bin/g7mbctl install --skip-dependency-install
```

설치기는 Linux/native runtime과 번들을 먼저 검사하고 service user·경로·hardened systemd
unit을 설치한 뒤 기존 `g7mbctl setup` CUI, `g7mediabooster.target` 기동, API ready 확인까지
연속 수행합니다. 상시 프로세스는 API와 worker 두 개지만 사용자에게는 target 하나로
노출합니다. sandbox는 작업별 자식 프로세스이고 나머지는 timer입니다. 공식 서버 번들 기준
환경은 Ubuntu 24.04입니다. 런타임 설치를 위임하려면 `--skip-dependency-install` 없이 실행하고
설치 질문에 동의합니다. TTY 없는 자동화에서는 `--install-dependencies`를 명시해야 합니다.

**현재 이미지 처리에는 libvips가 필수입니다.** “libvips 우선·미설치 시 Rust 이미지 폴백”은
예정 정책이며 아직 구현되지 않았습니다. 영상의 MP4/H.264 폴백과는 다른 기능입니다.

G7 연동부는 **모듈**이며 관리자 **모듈 관리 → 파일에서 설치**로 전용 ZIP을 설치합니다.
ZIP만 설치해도 Rust 서버나 OS 라이브러리가 설치되는 것은 아닙니다. 서버 번들이 모듈 ZIP을
함께 배치하고, 관리자 **미디어 부스터**에서 endpoint·HMAC을 연결합니다. 현재 G7 7.1 연동에는
코어·게시판·기본 템플릿 patch가 필요 없습니다.

```bash
sudo g7mbctl status
sudo g7mbctl doctor
```

서버 번들 생성은 Linux에서 `cargo xtask server-package`로 수행합니다. 상세 절차는
[Linux 서버 통합 설치](docs/SERVER_INSTALL.md)를 따릅니다.

## 공식 저장소 지원 범위

배포판이 보장하는 범위는 S3 전체 관리 API가 아니라 G7MediaBooster가 사용하는 object 작업입니다.

- presigned single PUT
- multipart create, part PUT, complete, abort
- HEAD, bounded worker GET, private derivative presigned GET, worker PutObject, idempotent DeleteObject

MinIO는 로컬 protocol gate, R2는 실계정 object·multipart·browser CORS·미디어·삭제 gate를
통과했습니다. Lightsail은 실제 CLI single object·multipart complete/abort 검증을 통과했으나
브라우저 CORS·전체 미디어 E2E 전에는 공식 지원으로 승격하지 않습니다. AWS S3는 실계정 검증
전입니다. [최신 검증 경계](docs/evidence/G7_E2E_FIXES_20261013.json)를 따릅니다.
Lightsail bucket 생성·CORS는 Lightsail API/콘솔 사전 설정만
허용하고 S3 bootstrap 시도는 거부합니다. 검증하지 않은
ACL, Object Lock, replication, inventory, IAM/STS, SSE-KMS는 공식 지원 기능으로 게시하지 않습니다.

## 빠른 확인

GitHub push·PR 자동 CI와 태그·예약 자동 실행을 사용하지 않습니다. 개발 checkout에서는
먼저 `python3 scripts/local_verify.py install`로 격리 개발 도구와 pre-commit·pre-push 훅을
등록합니다. `python3 scripts/local_verify.py`가 필수 로컬 게이트이며 검사 실패는 커밋·푸시에
전파됩니다. 기존 전역 용량 검사 훅도 유지합니다. 수동 릴리스·Linux 추가 인수 경로는
[로컬 검증 안내](docs/LOCAL_VERIFICATION.md)를 따릅니다.

실행 가능한 코드와 코드에서 생성한 계약이 최종 정본입니다. Rust 공개 API의 의미와 제한은
소스 안의 rustdoc에 두며, 수기 Markdown은 설명용 snapshot으로만 유지합니다.

```bash
cargo xtask quick
cargo xtask rustdoc
cargo xtask ci
cargo xtask harness-governance --require-tools
cargo xtask native-smoke
cargo xtask api-smoke
cargo xtask g7-adapter
cargo xtask server-package # Linux Release bundle
cargo xtask storage-conformance
cargo xtask full-stack-smoke
cargo xtask g7-policy-smoke
cargo xtask large-multipart-smoke
cargo xtask heavy-avif
# 실 AWS S3/Lightsail 환경값 설정 후 (R2는 재검증 시 사용)
cargo xtask live-storage-conformance
cargo xtask coverage
cargo xtask supply-chain
```

운영 설치의 설정과 비밀값은 직접 TOML에 입력하지 않고 CUI로 생성합니다.

```bash
sudo /usr/local/bin/g7mbctl setup
```

외부 계정 연결을 미룬 설치, R2/AWS S3/Lightsail/범용 S3 profile, 비대화형 자동화는
[설치·저장소 설정 문서](docs/SETUP_CUI.md)를 따릅니다.

공급망 도구가 없다면 먼저 다음을 실행합니다.

```bash
./scripts/install-dev-tools.sh
cargo xtask supply-chain
```

네이티브 스모크와 sandbox startup capability는 버전 문자열만 확인하지 않고 필수 이미지
6개 입력·4개 출력과 MP4/MOV H.264 썸네일 추출을 실제로 수행합니다.

## 문서

- [변경 이력](CHANGELOG.md)
- [릴리스·Semantic Versioning 정책](docs/RELEASE_POLICY.md)
- [제품 스펙](SPEC.md)
- [개발 헌법](DEVELOPMENT_CONSTITUTION.md)
- [아키텍처](docs/ARCHITECTURE.md)
- [보안 모델](docs/SECURITY.md)
- [서명된 공개 썸네일 전달](docs/PUBLIC_THUMBNAIL_DELIVERY.md)
- [썸네일 서버·Thumbor 보안 검토](docs/THUMBNAIL_SERVER_SECURITY_REVIEW_20260724.md)
- [얼굴 중심 크롭 구현 전 보안 계약](docs/FACE_FOCAL_POINT_SECURITY_CONTRACT.md)
- [개발·검증 방법](docs/DEVELOPMENT.md)
- [Python-first 하네스 언어 거버넌스](docs/HARNESS_GOVERNANCE.md)
- [부트스트랩 완료 보고서](docs/BOOTSTRAP_STATUS.md)
- [요구사항 1~17 구현 계획](docs/IMPLEMENTATION_PLAN.md)
- [요구사항 1~17 현재 판정표](docs/REQUIREMENTS_STATUS.md)
- [멀티업로드와 lease queue 설명](docs/QUEUE_MODEL.md)
- [Gnuboard 7 연동 계약](docs/GNUBOARD7_INTEGRATION.md)
- [Gnuboard 7 모듈 배포·설치](docs/GNUBOARD7_RELEASE.md)
- [Gnuboard 7.1 core-free 구현·검증 경계](docs/evidence/G7_CORE_FREE_710_20261012.md)
- [과거 upstream 첨부 계약 제안 (현재 불필요)](adapters/gnuboard7/upstream-contract/README.md)
- [Gnuboard 7 실제 저장소 browser E2E](docs/evidence/G7_STORAGE_E2E_20260716.md)
- [Python 하네스 전환과 G7 실제 레이아웃 복구](docs/evidence/PYTHON_HARNESS_AND_G7_LAYOUT_20260717.md)
- [정확한 5GiB·G7 정책 종단 증거](docs/evidence/LARGE_MULTIPART_AND_G7_POLICY_20260716.md)
- [CUI 설정·storage bootstrap 구현 증거](docs/evidence/SETUP_CUI_AND_STORAGE_BOOTSTRAP_20260716.md)
- [MOV/H.264 runtime·worker 종단 증거](docs/evidence/MOV_H264_E2E_20260716.md)
- [G7 module 0.4.0 재현 배포 산출물](docs/evidence/G7_MODULE_PACKAGE_20260716.md)
- [G7 module 0.4.3 공개 upstream activation 계약](docs/evidence/G7_ACTIVATION_COMPATIBILITY_GATE_20260716.md)
- [Spec 1.1 요구사항 1~17 완료 감사](docs/COMPLETION_AUDIT_20260716.md)
- [Spec 1.1 내부 인수 게이트 재검증](docs/evidence/INTERNAL_REVALIDATION_20260716.md)
- [실 provider lifecycle 삭제 하네스](docs/evidence/LIVE_PROVIDER_LIFECYCLE_HARNESS_20260716.md)
- [워터마크 계약](docs/WATERMARK.md)
- [미디어 수명주기·삭제](docs/LIFECYCLE.md)
- [Provider orphan inventory](docs/ORPHAN_INVENTORY.md)
- [SQLite backup·restore](docs/BACKUP_RESTORE.md)
- [운영 관측·API 보호](docs/OPERATIONS.md)
- [`g7mbctl` 설치·저장소 설정](docs/SETUP_CUI.md)
- [R2/Lightsail 외부 검증 인계서](docs/EXTERNAL_VALIDATION_20260716.md)
- [핵심 기술 결정](docs/adr/0001-rust-libvips-ffmpeg.md)
- [멀티업로드와 단일 서버 queue 결정](docs/adr/0002-multi-upload-single-server-queue.md)
- [공식 S3 client 경량화 결정](docs/adr/0003-trimmed-official-s3-client.md)

## 저장소 경계

```text
apps/       API, worker, native sandbox 실행 파일
crates/     domain, application ports, contracts, adapters
adapters/   Gnuboard 5/7용 얇은 PHP 연동 계층
scripts/    OS 진입점과 Python 하네스 호환 래퍼
tools/      Python 배포·SSH·통합 하네스와 언어/크기 거버넌스
xtask/      Rust 품질 게이트와 저장소 명령 표면
```

라이선스는 Apache-2.0입니다. libvips, FFmpeg와 각 코덱의 배포 라이선스는 별도로
검토해야 합니다.
