# 실습 자원 정리 체크리스트

강준권 · 2026-12-17 KST · 서울 `ap-northeast-2` · 정리 확인

| 자원 | 대상 | 정리 확인 |
| --- | --- | --- |
| EC2 | `i-0234c0225a2fa1970` | CloudTrail `TerminateInstances` 20:49:11. 콘솔 종료됨. CloudFormation 리소스 `DELETE_COMPLETE` 20:49:43 |
| 부팅 EBS | `vol-05d64e9028c09d692`, gp3 8GiB | EC2 종료 시 삭제 설정. 서울 볼륨 목록에서 사라짐 |
| 공인 IPv4 | EC2에 자동 할당 | 종료된 인스턴스에 연결된 공개 IPv4 없음. Elastic IP는 생성하지 않음 |
| 네트워크 | `vpc-0faf60f3f9868e2af`, `subnet-01ca5a3864ba0bb44`, `igw-0e4481b97984e7698`, `rtb-06a5e052bd5134f82`, `sg-04ce8450f6f3a1e5a` | 스택의 VPC·서브넷·게이트웨이·라우팅·보안 그룹 `DELETE_COMPLETE` |
| 키페어 및 IAM | 실습 전용 EC2 키페어·Bedrock 역할·인스턴스 프로파일 | 스택 리소스 `DELETE_COMPLETE` |
| S3 | 실습 템플릿 파일과 `cf-templates-yy9g79pntkx1-ap-northeast-2` | 파일 한 개 삭제 후 버킷 삭제 성공, 버킷 목록 0개 |
| CloudFormation | `codyssey-seoul-lab-b7fd1f9951` | 스택 이벤트 `DELETE_COMPLETE` 20:50:04, 활성 스택 목록 0개 |

조직의 리전 정책과 콘솔 표시 목록에는 사용자가 요청한 서울 리전 추가가 반영되어 있습니다.
