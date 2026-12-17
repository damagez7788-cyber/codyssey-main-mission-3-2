# 미션 3-2 외부 접속 증빙

검증일은 2026-12-17 한국 시간입니다. AWS 서울 `ap-northeast-2`의 EC2 `i-0234c0225a2fa1970`에서 Nginx를 실행했습니다.

| 확인 위치 | 요청 또는 확인 | 실제 결과 |
| --- | --- | --- |
| 실습 PC | PowerShell HTTP 클라이언트로 공개 IPv4의 `/health` 요청 | HTTP 200, 본문 `healthy` |
| EC2 내부 | `http://127.0.0.1/health` 요청 | HTTP 200 |
| EC2 내부 | Nginx 서비스 상태 확인 | `active` |

외부 접속은 PowerShell로 확인했습니다. 브라우저 캡처 증빙은 확보하지 못했습니다. 검증 후 임시 서버를 종료해 당시 공개 주소는 해제됐습니다. [실제 구성과 결과](seoul-live.md) · [AWS 자원 정리](../cleanup-checklist.md) · [초기 접속 오류와 조치](../troubleshooting.md)
