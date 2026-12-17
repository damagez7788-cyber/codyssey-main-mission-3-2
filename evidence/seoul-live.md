# 서울 AWS 웹서버 실제 검증

강준권 · 2026-12-17 KST · AWS 서울 `ap-northeast-2`

## 실제 구성

```mermaid
flowchart LR
  Outside[외부 HTTP 확인] -->|TCP 80| Gateway[인터넷 게이트웨이]
  subgraph Region[서울 ap-northeast-2]
    subgraph VPC[실습 VPC 10.77.0.0/16]
      Gateway --> Route[기본 인터넷 경로 0.0.0.0/0]
      Route --> Subnet[공용 서브넷 10.77.1.0/24]
      Subnet --> SG[보안 그룹 HTTP 80 및 SSH 승인 주소 한 개]
      SG --> EC2[t3.micro · Amazon Linux 2023 · Nginx]
      EC2 --- EBS[암호화 gp3 8GiB]
    end
  end
```

CloudFormation 스택 `codyssey-seoul-lab-b7fd1f9951`은 20:42:05에 생성을 시작했습니다. 새 VPC, 공용 서브넷, 인터넷 게이트웨이와 기본 경로를 생성했고, 서울 `ap-northeast-2b`에서 인스턴스 `i-0234c0225a2fa1970`를 확인했습니다. 3-1과 3-2 검증에 서버 한 대를 사용했습니다.

## 실제 접속 결과

| 접속 위치 | 확인 내용 | 결과 |
| --- | --- | --- |
| 실습 PC에서 서버 내부 | SSH 로그인 | `ec2-user`, Amazon Linux 2023 |
| 서버 내부 | Nginx 상태 | `active` |
| 서버 내부 | `http://127.0.0.1/health` | HTTP 200 |
| 서버 내부에서 외부로 | HTTPS 요청 | HTTP 200 |
| 실습 PC에서 공개 IPv4로 | Nginx `/health` | HTTP 200, 본문 `healthy` |

PowerShell HTTP 클라이언트로 외부 접속을 검증했습니다. 서버가 정리되어 당시 공개 주소는 종료됐습니다. 브라우저 캡처는 확보하지 못했습니다. [자원 삭제 확인](../cleanup-checklist.md)
