# HA Secure Space

🇰🇷 **한국어 (이 페이지)** · 🇺🇸 [English README](README.en.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

> **Home Assistant에서 나만의 비공개(Private) GitHub 커스텀 통합을 HACS처럼 안전하게 설치·업데이트·롤백·관리하는 전용 매니저.**

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

---

## 일반 HACS 마켓플레이스와의 차이점

| 비교 항목 | 일반 HACS 마켓플레이스 | HA Secure Space |
|---|---|---|
| **저장소 공개 여부** | 공개(Public) 저장소만 지원 | **비공개(Private)** + 공개 저장소 모두 지원 |
| **주요 목적** | 커뮤니티 공개 통합 검색·설치 | 개인·가족·사내 전용 비공개 통합 관리 |
| **인증 방식** | GitHub OAuth (공개 조회) | GitHub PAT (`repo` 또는 Fine-grained `Contents: Read-only`) |
| **릴리즈 없는 저장소** | Release / Tag 중심 | Branch Commit SHA 및 `manifest.json` 변경까지 자동 감지 |

---

## 주요 기능 (v2.2.0)

- **🧭 접이식 온보딩 안내 카드**: 앱의 목적, HACS 마켓플레이스와의 차이점, 3단계 사용 방법을 한눈에 확인하고 한 번 읽은 뒤 접어둘 수 있습니다.
- **🌐 10개 주요 국가 언어 지원**: 한국어, English, 日本語, 中文, Deutsch, Français, Español, Português, Italiano, Nederlands (HA 언어 자동 감지 + 상단 드롭다운 즉시 전환, 통합 설정 10개 언어 번역 완비).
- **⚙️ 통합 옵션 + 패널 내 구성 설정**:
  - GitHub PAT 비밀번호 마스킹(`PASSWORD` 셀렉터), 연결된 `@계정`·유효성·실시간 API Rate Limit 게이지 표시.
  - 자동 업데이트 확인 주기(수동 / 1·6·12·24시간) 및 Pre-release(베타) 포함 여부 설정.
  - 테마 5종(HA 시스템 자동 연동·Slate Dark·Clean Light·Midnight Indigo·Forest Teal), 카드/컴팩트 레이아웃 전환.
- **🔍 내 비공개 저장소 자동 검색**: PAT로 접근 가능한 비공개 저장소 중 `custom_components/`가 있는 저장소를 자동 스캔해 클릭 한 번으로 등록합니다.
- **📜 버전 선택·롤백 & 모두 업데이트**: 릴리즈 노트 미리보기, 이전 릴리즈·태그·브랜치 선택 설치/롤백, 원클릭 일괄 업데이트.
- **🔁 재시작 안내 배너 & JSON 백업**: 변경된 컴포넌트가 있으면 상단에 원클릭 Home Assistant 재시작 배너를 표시하며, 등록 목록을 JSON으로 백업·복원할 수 있습니다.
- **🛡️ 오프라인·보안 우선 설계**: 외부 CDN 의존성이 전혀 없으며 모든 토큰은 내 Home Assistant 내부에만 안전하게 저장됩니다.

---

## 3단계 빠른 시작

### 1. 설치 (HACS)
1. 위 **MY HACS 뱃지**를 클릭하거나, HACS → ⋮ → **사용자 정의 저장소**에 `https://github.com/redchupa/ha_secure_space` (Category: `Integration`)를 추가합니다.
2. **HA Secure Space** 다운로드 후 **Home Assistant 재시작**.

### 2. GitHub PAT 발급 및 통합 추가
1. GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens**에서 토큰을 생성합니다.
   - **Repository access**: 관리할 비공개 저장소 선택
   - **Repository permissions**: `Contents: Read-only` (`Metadata: Read-only` 자동 포함)
   - *(Classic 토큰 사용 시 `repo` scope 체크)*
2. Home Assistant **설정 → 기기 및 서비스 → + 통합 추가 → `HA Secure Space`** 검색 후 PAT를 입력합니다.

### 3. 비공개 저장소 등록 및 설치
1. 좌측 사이드바 **HA Secure Space** 패널을 엽니다.
2. **＋ 저장소 추가** → **내 비공개 저장소 자동 검색**에서 클릭 한 번으로 등록하거나 `owner/repo` 주소를 직접 입력합니다.
3. 카드의 **설치 / 업데이트**를 누른 뒤 상단 배너의 **Home Assistant 재시작**을 누르면 적용됩니다.

---

## 비공개 저장소 요구 구조

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

---

## 라이선스

[MIT License](LICENSE)

---

## 이슈 및 후원

버그 제보나 기능 제안은 [GitHub Issues](https://github.com/redchupa/ha_secure_space/issues)에 남겨 주세요. 번역 및 문서 기여(PR)도 환영합니다.

프로젝트 유지에 도움이 되셨다면 아래로 후원해 주실 수 있습니다.

<table>
  <tr>
    <td align="center">
      <b>토스</b><br/>
      <img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/toss-donation.png" alt="Toss QR" width="180"/>
    </td>
    <td align="center">
      <b>PayPal</b><br/>
      <img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/paypal-donation.png" alt="PayPal QR" width="180"/>
    </td>
  </tr>
</table>
