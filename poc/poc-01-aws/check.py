import argparse
import json
import sys


def verify(session):
    try:
        identity = session.client('sts').get_caller_identity()
        if not identity.get('Account') or not identity.get('Arn'):
            return {'status': 'FAIL', 'reason': 'Incomplete STS response'}
        return {'status': 'PASS', 'region': session.region_name, 'check': 'STS GetCallerIdentity'}
    except Exception as exc:
        return {'status': 'BLOCKED', 'reason': type(exc).__name__}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile')
    parser.add_argument('--region', default='ap-south-1')
    args = parser.parse_args()
    try:
        import boto3
        result = verify(boto3.Session(profile_name=args.profile, region_name=args.region))
    except Exception as exc:
        result = {'status': 'BLOCKED', 'reason': type(exc).__name__}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
