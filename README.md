# HA Secure Space

[한국어](README.md) | [English](README.en.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

비공개(Private) GitHub 저장소에 올려둔 Home Assistant 커스텀 통합을 HACS처럼 설치하고 업데이트하는 통합입니다.

표준 HACS는 공개 저장소만 추가할 수 있어서, 개인용이나 집에서만 쓰는 비공개 통합은 수정할 때마다 SSH로 파일을 덮어써야 했습니다. GitHub 개인 토큰(PAT)을 한 번 등록해 두면 사이드바에서 비공개 저장소를 바로 불러와 설치, 업데이트, 버전 되돌리기까지 처리할 수 있습니다.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

## 기존 HACS와의 차이

기존 HACS와 같이 써도 충돌하지 않습니다. 공개 저장소는 기존 HACS에서, 비공개 저장소는 여기서 관리하면 됩니다.

| 항목 | 기존 HACS | HA Secure Space |
|---|---|---|
| 지원 저장소 | 공개(Public) 저장소만 가능 | 비공개(Private), 공개 저장소 모두 가능 |
| 용도 | 커뮤니티 통합·카드 설치 | 개인·가족·사내 비공개 통합 관리 |
| 인증 | GitHub OAuth | GitHub PAT (`Contents: Read-only` 또는 `repo`) |
| 릴리즈 없는 저장소 | 릴리즈·태그 기준 | 브랜치 커밋 SHA와 `manifest.json` 버전 변경까지 감지 |

## 주요 기능

- PAT로 접근 가능한 비공개 저장소 중 `custom_components/` 폴더가 있는 저장소를 자동으로 찾아 목록에서 바로 추가할 수 있습니다.
- 업데이트 전에 릴리즈 노트를 미리 볼 수 있고, 문제가 생기면 이전 릴리즈나 태그로 되돌릴 수 있습니다.
- 업데이트가 여러 개일 때 한 번에 처리할 수 있으며, 설치나 삭제 후 재시작이 필요하면 상단에 Home Assistant 재시작 버튼이 표시됩니다.
- 상단 안내 카드는 한 번 읽고 접어두면 다음부터 접힌 상태로 유지됩니다.
- 패널 우측 상단 설정에서 토큰 연결 상태, GitHub API 남은 한도, 자동 확인 주기(수동 / 1·6·12·24시간), Pre-release 포함 여부, 테마, 레이아웃, 저장소 목록 JSON 백업·복원을 관리할 수 있습니다.
- 10개 언어(한국어, 영어, 일본어, 중국어, 독일어, 프랑스어, 스페인어, 포르투갈어, 이탈리아어, 네덜란드어)를 지원합니다.
- 등록한 저장소마다 Home Assistant 기본 `update.*` 엔티티가 생성됩니다.

## 설치 방법

### 1. HACS로 설치

1. 위 MY HACS 버튼을 누르거나 HACS → 우측 상단 메뉴 → 사용자 정의 저장소에 `https://github.com/redchupa/ha_secure_space` (Integration)를 추가합니다.
2. HA Secure Space를 다운로드한 뒤 Home Assistant를 재시작합니다.

### 2. GitHub 토큰(PAT) 발급

권한을 최소한으로 줄 수 있는 Fine-grained 토큰을 권장합니다.

1. GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token
2. Repository access에서 관리할 비공개 저장소 선택
3. Repository permissions에서 `Contents`를 `Read-only`로 설정 (`Metadata`는 자동 포함)
4. Classic 토큰을 쓸 경우에는 `repo` 권한 체크

### 3. 통합 추가 및 사용

1. Home Assistant 설정 → 기기 및 서비스 → 통합 추가에서 `HA Secure Space`를 선택하고 발급한 토큰을 입력합니다.
2. 좌측 사이드바의 HA Secure Space 패널을 엽니다.
3. 저장소 추가에서 내 비공개 저장소 자동 검색을 쓰거나 `owner/repo` 주소를 직접 입력해 등록합니다.
4. 설치 후 상단 배너의 Home Assistant 재시작을 누르면 적용됩니다.

## 저장소 폴더 구조

일반 HACS 통합과 같은 구조면 그대로 인식됩니다.

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

## 자주 묻는 질문

<details>
<summary>GitHub 토큰은 어디에 저장되나요?</summary>

내 Home Assistant 설정 내부에만 저장되며 외부로 전송되지 않습니다. 입력창은 비밀번호 형태로 가려지고, 옵션 화면을 다시 열어도 기존 토큰은 노출되지 않습니다.
</details>

<details>
<summary>GitHub Release를 만들지 않고 main 브랜치에 커밋만 올려도 업데이트가 뜨나요?</summary>

네. Release → Tag → Branch 순으로 확인하며, 릴리즈나 태그가 없으면 브랜치의 `manifest.json` 버전과 최신 커밋 SHA 변경을 기준으로 업데이트를 감지합니다.
</details>

<details>
<summary>v2.x에서 v3.0.0으로 업데이트할 때 기존 설정이 유지되나요?</summary>

v3.0.0부터 통합 도메인이 `ha_secure_space`로 변경되었습니다. v2.x를 사용 중이셨다면 업데이트 전에 패널 설정에서 저장소 목록을 JSON으로 백업해 두신 뒤, v3.0.0 설치 및 재시작 후 통합을 다시 추가하고 백업 JSON을 가져와 주세요.
</details>

## 문의 및 관련 프로젝트

- 버그 제보 및 문의: <https://github.com/redchupa/ha_secure_space/issues>
- 다른 Home Assistant 통합: [kr_component_kit](https://github.com/redchupa/kr_component_kit) · [kr_finance_kit](https://github.com/redchupa/kr_finance_kit) · [kr_ledger_kit](https://github.com/redchupa/kr_ledger_kit) · [kr_baby_kit](https://github.com/redchupa/kr_baby_kit) · [kr_survival_kit](https://github.com/redchupa/kr_survival_kit) · [kakao-noti](https://github.com/redchupa/kakao-noti)

## 라이선스

RSAL-1.0 — [LICENSE](LICENSE)

---

## ☕ 후원

유용하게 쓰고 계시다면 커피 한 잔으로 응원해 주세요 ☕
프로젝트를 꾸준히 유지하고 개선하는 데 큰 힘이 됩니다.

<table>
  <tr>
    <td align="center">
      <b>Toss (토스)</b><br/>
      <img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/toss-donation.png" alt="Toss 후원 QR" width="200"/>
    </td>
    <td align="center">
      <b>PayPal</b><br/>
      <img src="https://raw.githubusercontent.com/redchupa/ha_secure_space/main/images/paypal-donation.png" alt="PayPal 후원 QR" width="200"/>
    </td>
  </tr>
</table>

<p align="center">
  <a href="https://github.com/sponsors/redchupa"><img src="https://img.shields.io/badge/GitHub_Sponsors-❤️-pink?style=for-the-badge&logo=githubsponsors" alt="GitHub Sponsors"></a>
  <a href="https://www.paypal.com/redchupa"><img src="https://img.shields.io/badge/PayPal-후원-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal"></a>
</p>

도움이 되셨다면 저장소 우측 상단 ⭐ Star도 한 번 눌러 주세요.

<!-- ai-policy:start -->
## 🛡️ AI 사용 및 서버 보호 정책

이 저장소의 코드는 **GitHub** 서버에 부담을 주지 않도록 요청 간격·대기·쿨다운 같은 **서버 보호 로직**을 포함하고 있습니다.
코드를 일부만 가져가거나 AI 도구로 재작성하더라도 이 로직을 제거·우회·단축하는 것은 허용되지 않습니다.
AI 코딩 도구와 에이전트는 [AGENTS.md](AGENTS.md)의 규칙을 따라야 합니다. 재사용 조건은 [LICENSE](LICENSE)(RSAL-1.0: 비상업 사용, 서버 보호 로직 유지 의무, AI 학습 금지)를 확인하세요.
<!-- ai-policy:end -->
