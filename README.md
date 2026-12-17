# 새 VPC에 웹서버 공개하기

강준권 · 본과정 3-2.
2026-12-17 서울 CloudFormation에서 실습 스택을 배포했습니다. 서버 외부에서 /health HTTP 200과 healthy 본문을 확인하고 모든 실습 자원을 정리했습니다. stack.json은 기본 템플릿이며 실습에는 임시 키와 Bedrock 전용 역할을 추가했습니다. [실제 구성과 실행 결과](evidence/seoul-live.md) · [오류·해결 기록](troubleshooting.md) · [정리 확인](cleanup-checklist.md)

## 과제 목표와 확인 위치

아래 내용은 준비한 코드와 실습 계획에 근거합니다. 실제 AWS 실행 결과가 확인되어야 시연 결과로 설명할 수 있습니다.

### 1. 인터넷에서 웹서버로 오는 길 구성하기

VPC는 실습용 네트워크이고 공용 서브넷은 그 안에서 서버를 두는 구역입니다. 인터넷 게이트웨이와 라우팅 테이블을 연결해 외부 요청이 서버에 갈 경로를 설계했습니다.

**평가자에게 보여줄 곳**

README의 구성도와 템플릿에서 외부 브라우저부터 EC2까지의 경로를 보여줍니다. [네트워크 템플릿](stack.json)

### 2. 공개 웹 접속과 관리 접속 구분하기

웹 브라우저의 HTTP 요청은 80번 포트로 받고, 서버 관리용 SSH는 지정한 실습자 IP만 허용하도록 템플릿을 구성했습니다.

**평가자에게 보여줄 곳**

로컬 검사 기록을 보여줍니다. AWS 배포와 외부 HTTP 200을 확인했습니다. 본문은 healthy입니다. [템플릿 검사 코드](check_template.py) · [로컬 검사 결과](evidence/local-template.txt)

### 3. 배포 검증과 자원 정리 계획

실제 배포 시에는 외부에서 `/health`에 접속해 응답을 확인하고, 실습을 마치면 이번에 만든 스택과 연결 자원의 정리 상태를 확인합니다.

**평가자에게 보여줄 곳**

정리 점검표와 실습 문제 기록 양식을 보여줍니다. [정리 점검표](cleanup-checklist.md) · [문제 기록 양식](troubleshooting.md)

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
