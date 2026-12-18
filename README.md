# 새 VPC에 웹서버 공개하기

강준권 · 본과정 3-2.
2026-12-17 서울 CloudFormation에서 실습 스택을 배포했습니다. 서버 외부에서 /health HTTP 200과 healthy 본문을 확인하고 모든 실습 자원을 정리했습니다. stack.json은 기본 템플릿이며 실습에는 임시 키와 Bedrock 전용 역할을 추가했습니다. [실제 구성과 실행 결과](evidence/seoul-live.md) · [오류·해결 기록](troubleshooting.md) · [정리 확인](cleanup-checklist.md)

## 과제 목표와 확인 위치

실습 PC에서 서울 EC2 웹 서버로 보낸 요청을 기준으로 네트워크 경로, 접근 권한, 오류 진단과 자원 정리를 설명합니다. 실습 서버는 종료되어 당시 접속 결과를 기록으로 확인합니다.

### 1. 외부 요청과 응답이 오가는 네트워크 경로

**VPC**는 실습용으로 분리한 네트워크이고 **서브넷**은 그 안에서 서버가 사용할 주소 구역입니다. **인터넷 게이트웨이**는 VPC와 인터넷을 잇는 출입구입니다. **라우팅 테이블**은 목적지별로 데이터를 어디로 보낼지 정하는 표입니다.

**구현 내용 및 확인 방법**

구성도에서 VPC 안의 공용 서브넷과 EC2를 찾습니다. 서버가 외부 PC로 답을 보낼 때 서브넷에 연결된 경로표가 인터넷 방향의 기본 경로 `0.0.0.0/0`을 게이트웨이로 보냅니다. 게이트웨이 연결과 경로표 연결이 모두 필요합니다.

**관련 소스코드**

- [실습 구성도 · `evidence/seoul-live.md` 5~21줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/evidence/seoul-live.md?plain=1#L5-L21)
- [네트워크와 게이트웨이 · `stack.json` 19~55줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L19-L55)
- [기본 경로와 서브넷 연결 · `stack.json` 57~88줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L57-L88)
- [배포 전 로컬 검사 · `evidence/local-template.txt` 1줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/evidence/local-template.txt#L1)

### 2. 보안 그룹과 IAM의 역할, 최소 권한을 적용한 이유

**보안 그룹**은 어떤 주소에서 어느 포트로 접속할 수 있는지 정합니다. **IAM**은 어떤 사용자나 서비스가 AWS에서 어떤 작업을 할 수 있는지 정합니다. 웹페이지를 읽는 방문자에게 서버 설정을 바꾸는 권한은 필요하지 않습니다.

**구현 내용 및 확인 방법**

웹 접속용 TCP 80은 공개하고 관리용 SSH 22는 승인한 PC 주소 하나로 제한했습니다. 설정 파일에서 두 규칙의 출발 주소를 비교합니다. 이 규칙으로 AWS 관리 권한이 생기지는 않으므로 관리 작업은 별도의 IAM 권한으로 확인합니다.

**관련 소스코드**

- [접속 주소와 포트 규칙 · `stack.json` 89~112줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L89-L112)
- [실제 접속 구성 · `evidence/seoul-live.md` 10~21줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/evidence/seoul-live.md?plain=1#L10-L21)

### 3. 외부에서 웹 서버에 접속하려면 필요한 조건

외부 PC는 서버의 공인 IP로 요청합니다. 공용 서브넷의 인터넷 경로가 연결되어 있고, 보안 그룹이 웹 포트를 허용하고, 그 포트에서 Nginx가 요청을 기다려야 응답이 돌아옵니다. 공인 주소만으로는 이 조건을 모두 만족했는지 알 수 없습니다.

**구현 내용 및 확인 방법**

서버 내부에서 자기 자신에게 보낸 요청과 실습 PC에서 공개 주소로 보낸 요청을 구분합니다. 외부 PC가 `/health`에서 HTTP 200과 `healthy`를 함께 받은 줄이 외부에서 접근할 수 있었다는 증거입니다.

**관련 소스코드**

- [서버와 네트워크 연결 · `stack.json` 114~135줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L114-L135)
- [내부·외부 접속 결과 · `evidence/seoul-live.md` 23~31줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/evidence/seoul-live.md?plain=1#L23-L31)

### 4. 연결 거부 원인을 찾아 확인한 과정

서버 생성 직후 SSH 접속은 됐지만 웹 요청은 거부됐습니다. 관리 접속과 웹 서비스는 서로 다른 포트를 사용합니다. 초기 프로그램 설치가 끝나지 않았을 가능성을 먼저 확인했습니다.

**구현 내용 및 확인 방법**

`systemctl is-active nginx`의 첫 결과는 `inactive`였습니다. 초기 설치 도구인 `cloud-init`이 실행 중인 것을 확인한 뒤 Nginx가 `active`로 바뀌자 내부와 외부에서 다시 요청했습니다. 두 곳 모두 200을 반환한 시점까지 기록했습니다.

**관련 소스코드**

- [증상·가설·검증·조치 · `troubleshooting.md` 5~8줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/troubleshooting.md?plain=1#L5-L8)
- [초기 설치 설정 · `stack.json` 156~159줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L156-L159)

### 5. 요금이 발생하는 자원과 안전하게 정리하는 순서

서버 실행 시간, 디스크를 보유한 기간과 용량, 공인 IPv4 할당 시간은 각각 비용에 영향을 줍니다. 저는 실습용으로 함께 만든 자원 묶음인 **스택**과 그 안의 자원 번호를 기준으로 정리 대상을 구분했습니다.

**구현 내용 및 확인 방법**

서버 종료 뒤 부팅 디스크와 공인 주소가 남았는지 확인하고, 연결된 네트워크와 임시 키가 삭제됐는지 확인합니다. 마지막으로 스택 삭제 완료 표시와 별도로 올린 S3 파일·버킷까지 대조합니다. 사용하지 않는 디스크만 따로 남는 경우를 놓치지 않기 위해서입니다.

**관련 소스코드**

- [종료 시 디스크 삭제 설정 · `stack.json` 140~153줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/stack.json#L140-L153)
- [실제 삭제와 재확인 · `cleanup-checklist.md` 5~13줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-2/blob/main/cleanup-checklist.md?plain=1#L5-L13)

## 구성

```mermaid
flowchart LR
 Browser[외부 브라우저] -->|HTTP 80| IGW[Internet Gateway]
 subgraph VPC[새 학습용 VPC 10.77.0.0/16]
   IGW --> RT[0.0.0.0/0 인터넷 경로]
   RT --> Subnet[공용 Subnet 10.77.1.0/24]
   Subnet --> SG[80 공개 / 22 내 IP만]
   SG --> EC2[t3.micro + Nginx /health]
 end
```

VPC·공용 서브넷·IGW·라우팅 테이블과 연결·보안 그룹·EC2를 새로 만듭니다. SSH는 MyIpCidr 파라미터의 내 IPv4 /32만, HTTP 80은 외부 접속 검증용입니다. KeyName은 본인 실습용 키페어 이름입니다. SSM 공개 AMI 파라미터에서 Amazon Linux 2023 x86_64를 선택하고 EBS 8GiB gp3 암호화·종료 시 삭제, IMDSv2를 요구합니다. 실제 리전·AMI 지원 여부는 배포 전에 AWS에서 확인해야 합니다.

## 준비와 실제 실행 단계

```sh
python3 check_template.py
aws cloudformation validate-template --template-body file://stack.json --region ap-northeast-2
```

첫 명령은 로컬 JSON 구조·포트·인스턴스 설정 검사를 합니다. 통과 표시는 로컬 검사일 뿐 생성·연결 성공은 아닙니다. 둘째는 AWS 로그인 후 서버 측 템플릿 검증이며 자원 생성 명령은 아닙니다.

배포 전에 사용할 계정·비용·사용 시간·새 실습 자원 범위를 확정합니다. 실제 생성은 승인 후 별도 단계로 수행합니다. 내 IP는 유효한 IPv4 /32인지 ipaddress 등으로 확인하고 SSH를 0.0.0.0/0으로 열지 않습니다. SSH로 서버에 접속해 `curl -i http://127.0.0.1/health`와 외부 인터넷 `curl -I https://example.com`을 확인하고, 외부 브라우저의 http://공인IP/health HTTP 200을 기록합니다. Nginx 부팅·설치가 끝나기 전이면 user-data 로그와 서비스 상태를 확인합니다.

## 정리와 증거

이 템플릿은 DeleteOnTermination=true로 만든 부팅 EBS를 포함합니다. 삭제 전 새 실습 자원인지와 보존할 자료가 없는지 확인하고, CloudFormation 스택 삭제 후 EC2·EBS·공인 IP·SG·서브넷·라우팅 테이블·IGW·VPC가 실제로 없어졌는지 별도로 확인합니다. 기존 키페어는 자동 삭제하지 않으며 이번 실습 전용으로 새로 만들었다면 3-1 체크리스트에서 정리합니다. 다른 프로젝트 자원은 삭제하지 않습니다.

실제 서울 배포에 사용한 구성은 [구성도 PNG](architecture.png)와 [인쇄용 구성도 PDF](architecture.pdf)에 있습니다. [실제 실행 기록](evidence/seoul-live.md)에 접속 결과를, [오류 해결 기록](troubleshooting.md)과 [정리 점검표](cleanup-checklist.md)에 검증과 삭제 결과를 남겼습니다.

Cloudflare 등 기존 서버는 웹 공개의 참고 사례지만 이 미션의 AWS VPC/IGW/라우팅 실습을 대신하지 않습니다. 외부 접속 검증 후 실습 배포를 종료했습니다. GitHub 업로드와 코디세이 평가 요청은 별도입니다.


## 공개 웹서비스 구성과 점검 기준

### 인터넷에서 /health까지의 경로

외부 브라우저나 HTTP 클라이언트가 EC2에 연결된 공인 IPv4의 TCP 80으로 요청을 보냅니다. VPC에 연결한 인터넷 게이트웨이(IGW)가 공인 주소로 들어온 트래픽을 연결된 EC2 네트워크 인터페이스의 사설 주소로 전달합니다. 공용 서브넷에는 IGW를 대상으로 하는 기본 경로 `0.0.0.0/0`를 둡니다. 이 경로는 VPC 내부 주소와 일치하지 않는 목적지로 응답을 돌려보낼 때 사용합니다. 예를 들어 외부 사용자에게 돌아가는 응답의 목적지는 VPC CIDR 밖이라 기본 경로를 따릅니다. EC2에 연결한 보안 그룹의 인바운드 허용 규칙을 통과하면 Nginx가 `/health`를 처리합니다. 인스턴스 공인 주소, IGW 연결, 서브넷 경로, 보안 그룹, 실행 중인 Nginx가 모두 맞아야 합니다.

### 보안 그룹과 IAM의 책임 및 최소 권한

| 설정 | 검사 대상 | 이번 실습의 적용 |
| --- | --- | --- |
| 보안 그룹(SG) | 인스턴스 네트워크에 어떤 출처가 어느 포트로 연결할 수 있는지 | TCP 80 공개, TCP 22는 검증 PC의 IPv4 한 개(`/32`)만 허용 |
| IAM | 어떤 사용자나 역할이 어떤 AWS API 작업을 할 수 있는지 | AWS 콘솔은 프로젝트 역할 세션을 사용했습니다. 실습 EC2에는 3-1 검증에 필요한 Bedrock 호출을 해당 Titan 모델 하나로 제한한 역할을 별도로 연결했습니다. 3-2의 HTTP 응답 자체에는 Bedrock 권한이 필요하지 않습니다. |

운영용 배포 권한을 설계할 때는 실제 배포 단계에 필요한 생성·조회·태그·연결·정리 작업을 적고, 가능한 작업부터 해당 실습 리소스 ARN 또는 실습 태그로 제한합니다. Describe처럼 리소스 단위 제한이 불가능한 작업은 조회만 허용합니다. AccessDenied가 발생하면 CloudTrail의 실패 API와 대상 리소스를 먼저 확인한 뒤 해당 동작만 보완합니다. 관리자 정책을 일괄 추가하면 네트워크 실습에 필요 없는 리소스 변경까지 가능해지므로 권한은 필요한 범위에서만 부여합니다.

| 인바운드 | 허용 여부 | 이유 |
| --- | --- | --- |
| TCP 80 | 공개 IPv4에서 허용 | 외부 웹서비스의 `/health` 확인 |
| TCP 22 | 한 개의 검증 PC IPv4(`/32`)만 허용 | SSH 관리 접속 |
| TCP 22의 그 밖의 출처, TCP 443, DB 포트, 그 밖의 포트 | 이 보안 그룹의 해당 허용 규칙 없음 | 보안 그룹에 허용 규칙이 없는 신규 인바운드 연결은 차단됩니다. |

SSH를 모든 주소에 열면 자동 스캔과 반복 로그인 시도가 서버의 관리 포트까지 도달합니다. `/32`로 제한하면 승인한 PC 한 대의 공인 IPv4만 접속할 수 있습니다. 주소가 바뀌면 새 주소 한 개로 갱신하며 SSH 키 인증을 함께 사용합니다.

### 실습 선택과 운영 확장

외부 접속 검증은 공식 요구사항의 B안인 상태 확인 주소 `/health`를 선택했습니다. 외부 테스트에서 상태 `HTTP 200`과 본문 `healthy`를 확인했습니다. 실습 리소스의 이름은 프로젝트와 용도를 알 수 있는 `codyssey-individual-lab` 접두사를 쓰고 스택 ID와 연결해 종료 대상을 추적합니다. [외부 응답 기록](evidence/web-verification.md) · [장애 점검 순서](troubleshooting.md#외부-접속-장애-점검-순서)

한 대에서 높은 CPU나 동시 연결로 응답 지연이 지속되거나 장애 시 전체 서비스가 중단되는 문제가 생기면, 두 가용 영역에 EC2를 한 대씩 두고 Application Load Balancer(ALB)의 대상 그룹에 등록하는 구성을 검토합니다. ALB는 `/health`를 점검하고 정상 대상에만 요청을 분산합니다. 이 구성에서는 외부 HTTP/HTTPS를 ALB로 받고, EC2의 서비스 포트는 ALB 보안 그룹에서 오는 트래픽으로 제한할 수 있습니다. 이번에는 단일 인스턴스 실습이므로 ALB와 두 번째 EC2를 생성하지 않았습니다.
