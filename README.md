# HACS Secure Space

Private GitHub 저장소를 Home Assistant에서 HACS처럼 관리하는 custom integration.

HACS에 등록할 수 없는 **비공개(Private) 저장소**를 설치·업데이트·삭제할 수 있습니다.

---

## 기능 (v2.0.0)

| 기능 | 설명 |
|---|---|
| 🔒 Private 저장소 지원 | GitHub PAT 토큰으로 비공개 저장소 접근 (`PASSWORD` 마스킹, 토큰 상태 및 API Rate Limit 실시간 확인) |
| 🧭 접이식 온보딩 안내 카드 | 이 앱의 목적, 일반 HACS 마켓플레이스와의 차이점, 3단계 사용법을 한눈에 안내 (읽은 후 접어두기 가능) |
| ⚙️ 통합 옵션 + 패널 설정 | 자동 업데이트 확인 주기(수동 / 1·6·12·24시간), Pre-release 포함 여부, 테마(HA 자동 연동·다크·라이트·미드나잇·포레스트), 레이아웃, 한/EN 전환 |
| 🔍 내 비공개 저장소 자동 검색 | PAT로 접근 가능한 비공개 저장소 중 `custom_components/`가 포함된 저장소를 스캔해 클릭 한 번으로 추가 |
| 📦 설치 / 업데이트 / 버전 롤백 | Release → Tag → Branch 순 자동 감지, 이전 릴리즈·태그 선택 설치 및 릴리즈 노트 미리보기, 일괄 업데이트(`모두 업데이트`) |
| 🔁 재시작 안내 배너 | 설치·업데이트·삭제 후 재시작이 필요한 컴포넌트가 있으면 상단에 원클릭 Home Assistant 재시작 배너 표시 |
| 💾 JSON 백업 / 복원 | 등록한 저장소 목록을 JSON 파일로 내보내기 및 가져오기 |
| 🔔 `update.*` 엔티티 | HA 기본 Updates 대시보드 연동 (외부 CDN 의존성 없음, 오프라인 안전) |

---

## 시작하기 전에 (처음 사용하는 분 필독)

이 통합은 **2개의 서로 다른 인증**이 등장합니다. 헷갈리기 쉬우니 먼저 정리합니다.

| 구분 | 누가 사용? | 언제? | 어디서? |
|---|---|---|---|
| ① 이 저장소 자체의 공개 여부 | 표준 **HACS** | HACS Secure Space *통합*을 설치할 때 | GitHub 저장소 설정 |
| ② **GitHub PAT 토큰** | HACS Secure Space 통합 | 통합 설치 *후*, 다른 private 저장소를 관리할 때 | HA 통합 설정 화면 |

### ⚠️ 자주 발생하는 오류
> `GitHub returned 404 for https://api.github.com/repos/<user>/private_hacs`

이는 **이 저장소가 private 상태**이기 때문에 발생합니다. 표준 HACS는 **공개(public) 저장소만** Custom Repository로 추가할 수 있습니다. PAT 토큰은 이 단계에서 도움이 되지 않습니다 — PAT는 설치 *완료 후* 사용하는 것입니다.

### 해결 순서

1. **이 저장소를 public으로 전환** (또는 fork한 본인 저장소를 public으로)
   - GitHub 저장소 → **Settings** → **General** → 하단 **Danger Zone** → **Change visibility** → **Make public**
   - 또는 gh CLI: `gh repo edit <user>/private_hacs --visibility public`
   - 통합 코드 자체에는 민감 정보가 없으므로 공개해도 안전합니다.
2. HACS에서 Custom Repository로 추가 → 설치 → HA 재시작
3. 통합 설정 화면에서 **PAT 토큰 입력** → 이때부터 *다른* private 저장소를 관리할 수 있습니다.

---

## 설치 (HACS Custom Repository)

> **선행 조건**: 이 저장소가 public이어야 합니다. (위 "시작하기 전에" 참고)

아래 버튼을 누르면 내 Home Assistant의 HACS에서 이 저장소가 바로 열립니다. URL을 복사해 붙여넣을 필요가 없어요.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=private_hacs&category=integration)

버튼이 동작하지 않으면 아래 방법으로 직접 등록하세요.

1. HACS → 우측 상단 ⋮ → **Custom repositories**
2. **URL**: `https://github.com/redchupa/private_hacs`
3. **Category**: `Integration`
4. **ADD** 클릭 → 목록에서 HACS Secure Space 찾아 **Download**
5. Home Assistant 재시작
6. **Settings → Devices & Services → Add Integration** → `HACS Secure Space` 검색 → PAT 토큰 입력 (아래 "GitHub Personal Access Token 발급" 참고)

---

## GitHub Personal Access Token 발급

Private 저장소를 관리하려면 GitHub PAT가 필요합니다.

### 발급 경로

GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)** → **Generate new token (classic)**

또는 아래 링크로 바로 이동:
👉 https://github.com/settings/tokens/new

### 필요 권한(Scope)

| 사용 목적 | 필요 scope |
|---|---|
| **Private 저장소** 설치/업데이트 | `repo` (전체 체크) |

> **주의:** `repo` scope는 저장소 읽기/쓰기 권한을 모두 포함합니다.  
> 읽기 전용으로 제한하려면 Fine-grained token을 사용하고 **Contents: Read-only** 권한만 부여하세요.

### Fine-grained Token (더 안전한 방법)

GitHub → Settings → Developer settings → **Personal access tokens** → **Fine-grained tokens** → Generate new token

- **Repository access**: 관리할 저장소만 선택
- **Permissions → Repository permissions**:
  - `Contents`: Read-only
  - `Metadata`: Read-only (자동 포함)

---

## 설정 및 사용 방법 (전체 워크플로우)

> HACS Secure Space 설치까지 끝났다는 가정으로 진행합니다. 아직 설치 전이면 위 "설치" 섹션부터 보세요.

### STEP 1. 통합(Integration) 추가 및 PAT 입력

1. **Settings → Devices & Services → + Add Integration**
2. 검색창에 `HACS Secure Space` 입력 → 선택
3. 위에서 발급한 **PAT 토큰**(`ghp_...`)을 붙여넣기 → **제출**
4. 좌측 사이드바에 **HACS Secure Space** 패널이 생기면 성공

> 토큰은 HA 내부 스토리지에 암호화되어 저장됩니다.

### STEP 2. 관리할 Private 저장소 준비

HACS처럼 인식되려면 GitHub 저장소가 다음 구조여야 합니다.

```
my-repo/
├── custom_components/
│   └── my_integration/
│       ├── __init__.py
│       ├── manifest.json
│       └── ...
└── (README.md 등은 선택)
```

핵심:
- 최상위에 `custom_components/<도메인>/` 폴더가 있어야 합니다.
- `<도메인>` 이름은 `manifest.json`의 `"domain"` 값과 일치해야 합니다.
- 저장소 공개 여부는 **private이어도 OK** (PAT로 접근하므로).

### STEP 3. 패널에서 저장소 등록

좌측 사이드바 **HACS Secure Space** 패널에서:

1. **＋ 저장소 추가** 클릭
2. GitHub URL 또는 `owner/repo-name` 입력
   - 예: `https://github.com/redchupa/my-private-integration`
   - 예: `redchupa/my-private-integration`
3. 저장소 정보가 자동으로 조회됩니다 (PAT 토큰으로 GitHub API 호출)
4. **추가** 클릭

### STEP 4. 설치 및 적용

1. 등록된 저장소 항목에서 **설치** 버튼 클릭
2. GitHub에서 직접 코드를 받아 HA의 `custom_components/<도메인>/`에 복사됩니다.
3. **Home Assistant 재시작**
4. **Settings → Devices & Services → + Add Integration** → 방금 설치한 통합 검색 → 추가

### STEP 5. 이후 업데이트

- 패널에서 **새로고침** 버튼 → 최신 버전 확인
- 새 버전이 있으면 **업데이트** 버튼 표시 → 클릭 → HA 재시작
- 또는 HA 기본 **Updates** 대시보드에서도 업데이트 가능 (자동 생성된 `update.*` 엔티티 사용)

---

## 버전 감지 우선순위

GitHub Release (latest) → tag_name을 버전으로 사용
Git Tag (최신)          → tag_name을 버전으로 사용
Branch HEAD             → remote manifest.json 버전 비교
동일하면 commit SHA 비교


Release/Tag가 없는 저장소도 코드 변경(commit)이 있으면 업데이트 알림이 표시됩니다.

---

## 패널 기능

| 기능 | 설명 |
|---|---|
| 저장소 목록 | 전체 / 설치됨 / 업데이트 가능 / 미설치 필터 |
| 설치 / 업데이트 / 재설치 | 버튼 한 번으로 GitHub에서 직접 설치 |
| 컴포넌트 삭제 | 파일만 삭제, 저장소 등록은 유지 |
| 등록 해제 | 목록에서 제거, 파일과 버전 정보는 보존 |
| README 뷰어 | 저장소 이름 클릭 시 README 팝업 표시 |
| 새로고침 | GitHub API를 즉시 재조회하여 최신 버전 확인 |

---

## HA 서비스

자동화나 스크립트에서 직접 호출할 수 있습니다.

### `private_hacs.install`
```yaml
service: private_hacs.install
data:
  component_id: my_integration
```

### `private_hacs.uninstall`
```yaml
service: private_hacs.uninstall
data:
  component_id: my_integration
```

### `private_hacs.refresh`
```yaml
service: private_hacs.refresh
```

### `private_hacs.add_repo`
```yaml
service: private_hacs.add_repo
data:
  repo: "your-org/your-integration"
  name: "My Integration"
  component_id: "my_integration"
  branch: "main"
```

### `private_hacs.remove_repo`
```yaml
service: private_hacs.remove_repo
data:
  component_id: my_integration
```

---

## 생성되는 엔티티

저장소 등록 시 자동 생성:
update.my_integration_update
update.another_component_update

HA 기본 **Updates** 대시보드에서도 확인 및 업데이트 가능.

---

## 주의사항

- 설치/삭제 후 **HA 재시작** 필요 (HA 구조상 불가피)
- 저장소에 `custom_components/<component_id>/` 디렉토리가 존재해야 함
- GitHub API: 인증 토큰 사용 시 시간당 5,000 요청
- 폴링 주기: 기본 6시간 (즉시 갱신은 패널의 새로고침 버튼 사용)

---

## 부록: Private **Add-on**(에드온) 저장소 설치 방법

> HACS Secure Space는 **통합(Integration)** 전용입니다. **Add-on(에드온)** 은 HA의 Supervisor가 직접 `git clone`으로 가져오기 때문에, HACS Secure Space 같은 별도 도구 없이 **URL에 토큰을 포함**시키는 것으로 private 저장소를 그대로 사용할 수 있습니다.

### 사용 시나리오

다음과 같은 구조의 GitHub 저장소를 private으로 운영하고 싶을 때 사용하세요.

```
my-addon-repo/
├── repository.yaml
└── my_addon/
    ├── config.yaml          (또는 config.json)
    ├── Dockerfile
    ├── run.sh
    └── ...
```

### 1단계: GitHub Personal Access Token 발급

위 "GitHub Personal Access Token 발급" 섹션과 동일합니다.

- 권장: `Fine-grained token` → 해당 저장소만 선택 → `Contents: Read-only`
- 또는: `Classic token` → `repo` scope 전체 체크

### 2단계: 토큰을 포함한 URL로 저장소 등록

**Settings → Add-ons → Add-on Store → 우측 상단 ⋮ → Repositories**

URL 형식:
```
https://<TOKEN>@github.com/<user>/<repo>
```

예시:
```
https://ghp_AbCdEf123456@github.com/redchupa/my-private-addon
```

추가 후 잠시 기다리면 Add-on Store에 해당 저장소의 에드온들이 표시됩니다. 평소처럼 **Install** 버튼으로 설치하면 됩니다.

### 3단계: 토큰 갱신 시

토큰이 만료되거나 재발급한 경우:
1. 설치된 에드온의 **설정값을 백업** (스크린샷 또는 메모)
2. **Repositories** 에서 기존 URL 삭제 → ⚠️ 이때 **설치된 에드온도 함께 제거**됩니다
3. 새 토큰 URL로 다시 추가
4. 에드온 **재설치** 후 설정 복구

> ⚠️ Supervisor는 저장소 URL을 삭제하면 그 저장소에서 설치한 에드온을 함께 제거합니다. (HACS Secure Space의 통합은 등록 해제해도 설치 정보가 보존되지만, 에드온은 다르게 동작합니다.)

### 4단계: 저장소를 다시 Public으로 전환할 때

토큰 없이 사용하고 싶어 GitHub에서 저장소를 public으로 되돌린 경우, 다음 두 가지 방식 중 선택할 수 있습니다.

**옵션 A — URL 그대로 두기 (재설치 불필요, 간편)**
- GitHub에서 저장소만 public으로 전환하면, 기존 토큰 URL은 그대로 작동합니다.
- 단, HA 백업 파일과 Supervisor 로그에 토큰이 그대로 남습니다.

**옵션 B — URL 교체 (재설치 필요, 보안상 권장)**
1. 설치된 에드온의 **설정값을 백업**
2. **Repositories** 에서 기존 토큰 URL 삭제 → 에드온도 함께 제거됨
3. 토큰 없는 일반 URL로 재등록:
   ```
   https://github.com/<user>/<repo>
   ```
4. 에드온 **재설치** 후 설정 복구
5. 사용하지 않는 PAT는 https://github.com/settings/tokens 에서 **Revoke**

### ⚠️ 보안 주의사항

| 항목 | 내용 |
|---|---|
| 🔒 백업 파일 | HA 백업에 토큰이 포함된 URL이 그대로 저장됩니다. 백업 파일 외부 공유 금지 (또는 비밀번호 보호 권장). |
| 📋 로그 마스킹 | Supervisor 로그에 토큰이 노출될 수 있습니다. 로그 공유 시 `ghp_...` 부분 가리고 공유하세요. |
| 🚫 토큰 공유 금지 | 토큰은 GitHub 비밀번호와 동일한 수준의 자격증명입니다. 어떤 경우에도 타인에게 공유하지 마세요. |
| ⏰ 유출 시 즉시 회수 | https://github.com/settings/tokens 에서 해당 토큰을 **Revoke** → 새로 발급 → 위 2단계로 URL 재등록 |
| 🔍 권한 최소화 | 가능하면 Fine-grained token으로 **해당 저장소 + Read-only**만 부여하여 사고 시 피해 최소화 |

### 정리: 통합 vs 에드온 Private 운영 방식

| 구분 | 통합 (Integration) | 에드온 (Add-on) |
|---|---|---|
| 도구 | **HACS Secure Space** 사용 | 별도 도구 불필요 |
| 인증 방식 | 통합 설정에서 PAT 입력 (저장소 URL에는 토큰 없음) | URL에 토큰 직접 삽입 |
| 설치 위치 | `/config/custom_components/<domain>/` | Supervisor가 관리하는 컨테이너 |
| 업데이트 | HACS Secure Space 패널에서 관리 | Add-on Store의 Update 버튼 |

---

## License

MIT

---

## 프로젝트 출처

본 프로젝트는 아래 원본 저장소를 기반으로 합니다.

- **원본 저장소**: [Murianwind/private_hacs](https://github.com/Murianwind/private_hacs)
- **원작자**: [@Murianwind](https://github.com/Murianwind)

원작자 및 모든 기여자분들께 감사드립니다.
