# HA Secure Space

🇰🇷 **한국어 (이 페이지)** · 🇺🇸 [English README](README.en.md)

[![HACS Validate](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hacs.yml)
[![Hassfest](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/hassfest.yml)
[![Tests](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml/badge.svg)](https://github.com/redchupa/ha_secure_space/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/redchupa/ha_secure_space?label=release)](https://github.com/redchupa/ha_secure_space/releases)
[![License](https://img.shields.io/github/license/redchupa/ha_secure_space)](LICENSE)

직접 만든 **비공개(Private) GitHub 저장소**의 Home Assistant 커스텀 통합을 HACS처럼 편하게 설치하고 업데이트하는 도구입니다.

표준 HACS는 공개(Public) 저장소만 등록할 수 있어서, 우리 집 전용이나 개인 작업용 비공개 통합을 쓸 때마다 SSH로 파일을 복사하거나 수동으로 덮어써야 하는 번거로움이 있었습니다. **HA Secure Space**는 GitHub 개인 토큰(PAT)으로 내 비공개 저장소에 직접 접근해, 사이드바 화면에서 클릭 몇 번으로 설치·업데이트·버전 롤백까지 해결합니다.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=ha_secure_space&category=integration)

---

## 기존 HACS랑 뭐가 다른가요?

기존 HACS를 대체하는 앱이 아니라, **기존 HACS가 다루지 못하는 비공개 저장소만 따로 챙겨주는 보조 공간**이라고 생각하시면 됩니다. 둘 다 함께 설치해서 써도 충돌하지 않습니다.

| 비교 항목 | 기존 HACS | HA Secure Space |
|---|---|---|
| **지원 저장소** | 공개(Public) 저장소만 가능 | **비공개(Private)** + 공개 저장소 모두 가능 |
| **어떨 때 쓰나요?** | 전 세계 사람들이 공개한 통합·카드 설치 | 나 혼자, 가족, 팀만 쓰는 비공개 통합 관리 |
| **인증 방식** | GitHub OAuth (공개 조회) | GitHub PAT (`Contents: Read-only` 또는 `repo`) |
| **릴리즈 없는 저장소** | 릴리즈·태그 중심 | 브랜치 커밋 SHA와 `manifest.json` 변경까지 감지 |

---

## 어떤 기능이 들어있나요?

- **내 비공개 저장소 자동 검색**: GitHub PAT만 넣어두면 `custom_components/` 폴더가 있는 내 비공개 저장소를 자동으로 찾아 목록으로 보여줍니다. 주소를 일일이 치지 않아도 클릭 한 번으로 등록할 수 있습니다.
- **릴리즈 노트 미리보기 & 버전 롤백**: 업데이트 버튼을 누르기 전에 변경 사항을 바로 읽어볼 수 있고, 새 버전에 문제가 생기면 이전 릴리즈나 태그로 바로 되돌릴 수 있습니다.
- **한 번에 모두 업데이트 & 재시작 배너**: 업데이트가 여러 개 떴을 때 한 번에 처리하고, 변경된 컴포넌트가 있으면 상단에 Home Assistant 재시작 버튼이 바로 뜹니다.
- **사이드바 안내 카드 (접기/펼치기)**: 처음 열면 앱 소개와 3단계 사용법이 보이고, 한 번 읽고 접어두면 다음부터는 깔끔하게 접힌 상태로 유지됩니다.
- **패널 안 구성 설정**: HA 통합 옵션 화면까지 가지 않아도 우측 상단 설정 버튼에서 토큰 연결 상태, GitHub API 남은 한도, 자동 확인 주기(수동 / 1·6·12·24시간), 베타(Pre-release) 포함 여부, 테마(HA 자동 연동 포함 5종), 레이아웃을 바로 바꿀 수 있습니다.
- **10개국 언어 지원**: 한국어, 영어, 일본어, 중국어, 독일어, 프랑스어, 스페인어, 포르투갈어, 이탈리아어, 네덜란드어를 지원합니다.
- **저장소 목록 백업/복원**: 등록해 둔 저장소 목록을 JSON 파일로 저장해 두었다가 나중에 그대로 불러올 수 있습니다.
- **HA 기본 업데이트 연동**: 등록한 저장소마다 `update.*` 엔티티가 생겨 Home Assistant 기본 업데이트 알림과 자동화에 그대로 연결됩니다.

---

## 설치 및 시작 방법

### 1. HACS에서 설치
1. 위 **MY HACS** 버튼을 누르거나, HACS → 우측 상단 ⋮ → **사용자 정의 저장소**에서 `https://github.com/redchupa/ha_secure_space` (Category: `Integration`)를 추가합니다.
2. **HA Secure Space**를 다운로드한 뒤 **Home Assistant를 재시작**합니다.

### 2. GitHub 토큰(PAT) 발급
비공개 저장소를 읽으려면 GitHub 토큰이 하나 필요합니다. 권한을 최소화할 수 있는 Fine-grained 토큰을 권장합니다.

1. GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens** → **Generate new token**
2. **Repository access**: 관리할 비공개 저장소만 선택 (또는 All repositories)
3. **Repository permissions**: `Contents`를 **Read-only**로 설정 (`Metadata`는 자동 포함)
4. *(Classic 토큰을 쓰실 경우 `repo` 항목 체크)*

### 3. 통합 추가 및 저장소 등록
1. Home Assistant **설정 → 기기 및 서비스 → + 통합 추가**에서 **`HA Secure Space`**를 찾아 발급한 토큰을 입력합니다.
2. 좌측 사이드바에 생긴 **HA Secure Space** 메뉴를 엽니다.
3. 우측 상단 **＋ 저장소 추가** → **내 비공개 저장소 자동 검색**에서 원하는 저장소를 추가하고 설치합니다.
4. 설치가 끝나면 상단 배너의 **Home Assistant 재시작**을 눌러 적용합니다.

---

## 비공개 저장소 폴더 구조

HACS 통합과 똑같은 구조면 바로 인식됩니다.

```text
my-private-integration/
└── custom_components/
    └── my_integration/
        ├── __init__.py
        ├── manifest.json
        └── ...
```

---

## 자주 묻는 질문

<details>
<summary><b>GitHub 토큰을 입력해도 안전한가요?</b></summary>

토큰은 외부 서버로 전송되지 않고 내 Home Assistant 내부 설정에만 저장됩니다. 입력창은 비밀번호처럼 가려지며, 옵션 화면을 다시 열어도 기존 토큰이 평문으로 표시되지 않습니다. 읽기 전용(`Contents: Read-only`) Fine-grained 토큰을 쓰시면 더욱 안전합니다.
</details>

<details>
<summary><b>GitHub Release를 따로 안 만들고 main 브랜치에 커밋만 올려도 업데이트가 뜨나요?</b></summary>

네. Release → Tag → Branch 순으로 확인하며, 릴리즈나 태그가 없는 저장소는 브랜치의 `manifest.json` 버전이나 최신 커밋 SHA가 바뀔 때마다 업데이트 알림이 뜹니다.
</details>

<details>
<summary><b>예전에 쓰던 Private HACS에서 업데이트하면 설정이 초기화되나요?</b></summary>

아니요. 표시 이름과 GitHub 주소만 `HA Secure Space`로 바뀌었고 내부 도메인(`private_hacs`)과 저장소 키는 그대로 유지되므로, 기존에 등록해 둔 저장소와 토큰이 그대로 이어집니다.
</details>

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

---

## 💬 지원 / 문의

- **버그 제보 · 기능 제안**: <https://github.com/redchupa/ha_secure_space/issues>
- **다른 Home Assistant 통합**: [kr_component_kit](https://github.com/redchupa/kr_component_kit) · [kr_finance_kit](https://github.com/redchupa/kr_finance_kit) · [kr_ledger_kit](https://github.com/redchupa/kr_ledger_kit) · [kr_baby_kit](https://github.com/redchupa/kr_baby_kit) · [kr_survival_kit](https://github.com/redchupa/kr_survival_kit) · [kakao-noti](https://github.com/redchupa/kakao-noti)

---

## ⭐ 별 한 번 부탁드려요

HA Secure Space가 도움이 되셨다면 저장소 오른쪽 위 **⭐ Star**를 한 번 눌러 주세요.
비공개 통합 관리 방법을 찾고 있는 다른 Home Assistant 사용자분들도 더 쉽게 발견할 수 있습니다.

---

## 라이선스

MIT License — [LICENSE](LICENSE)
