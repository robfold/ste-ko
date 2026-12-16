# 변경 이력

## 0.6.0 (2026-12-16)

첫 GitHub 릴리스입니다. 작성 규격은 0.5.0에서, Claude Code 플러그인은 0.5.1에서 0.6.0으로 올렸습니다. 규칙 73개의 번호와 어휘표 0.1.0은 유지합니다.

### 문체 선택

이제 플러그인을 설치해도 STE-KO 문체를 강제하지 않습니다. Claude Code와 Codex에서 스킬은 직접 호출한 요청에만 적용합니다.

- 한 번만 쓰려면 Claude Code에서 `/ste-ko:ste-ko`, Codex에서 `$ste-ko` 뒤에 요청을 적으세요.
- 이전처럼 계속 쓰려면 Claude Code에서 `/output-style ste-ko:STE-KO`를 실행하세요.
- 기본 문체로 돌아가려면 `/output-style default`를 실행하세요. 직접 추가한 프로젝트 지침은 그대로 남습니다.

### 검사기와 문서

- 파일이나 사전을 읽지 못하면 검사기가 종료 코드 `2`를 반환합니다. 위반은 `1`, 통과는 `0`입니다. CI에서는 입력 오류도 실패로 처리하세요.
- 규칙 9.4에 다시 설명하는 순서를 보탰습니다. 이해에 필요한 맥락을 먼저 주고 쉬운 말로 풀어 씁니다.
- 문서 검사 범위를 넓히고 규칙 번호의 누락과 중복을 검사합니다. 기여 안내와 보안 신고 절차, 오류 제보와 기능 제안, PR 양식을 추가했습니다.

### 업데이트와 복구

Claude Code에서 아래 명령을 실행한 뒤 다시 시작하세요.

```sh
claude plugin marketplace update ste-ko
claude plugin update ste-ko@ste-ko
```

플러그인을 끄려면 `claude plugin disable ste-ko@ste-ko`를 실행하세요. 이전 코드가 필요하면 [변경 전 소스](https://github.com/robfold/ste-ko/tree/83ab93d3b8fb51b1e7a0a9bb542911fa5eb99abc)를 별도 폴더에서 확인할 수 있습니다. 이전 플러그인에는 출력 스타일을 강제하는 설정이 있습니다.

검사기에는 Python 3이 필요합니다. 스킬 폴더만 설치하면 검사기가 포함되지 않습니다. 설치 방법은 [README](README.md)에 있습니다.

첫 릴리스까지 기여한 사람은 Git 커밋 기준으로 Rob과 Junwon Kim입니다.
