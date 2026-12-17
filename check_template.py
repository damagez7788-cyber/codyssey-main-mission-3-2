"""로컬 템플릿 구조 검사. AWS의 실제 생성·접속 검증을 대신하지 않는다."""
import ipaddress,json
from pathlib import Path
def check():
    t=json.loads((Path(__file__).parent/'stack.json').read_text())
    r=t['Resources'];instance=r['Instance']['Properties'];rules=r['WebSecurityGroup']['Properties']['SecurityGroupIngress']
    assert instance['InstanceType']=='t3.micro'
    assert instance['BlockDeviceMappings'][0]['Ebs']['VolumeSize']==8
    assert len(rules)==2
    assert rules[0]['FromPort']==22 and rules[0]['CidrIp']=={'Ref':'MyIpCidr'}
    assert rules[1]['FromPort']==80 and rules[1]['CidrIp']=='0.0.0.0/0'
    assert r['DefaultRoute']['Properties']['DestinationCidrBlock']=='0.0.0.0/0'
    assert not any('Password' in k or 'ApiKey' in k for k in t['Parameters'])
    ipaddress.ip_network(r['Vpc']['Properties']['CidrBlock']);print('LOCAL_TEMPLATE_CHECK_PASSED (not deployed)')
if __name__=='__main__':check()
