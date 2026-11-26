# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026
import secrets
from typing import TYPE_CHECKING

import boto3
import cfnresponse
import json

if TYPE_CHECKING:
	from mypy_boto3_sts import STSClient
	from mypy_boto3_sts.type_defs import (
		AssumeRoleResponseTypeDef)


## get and export auth token to cloudformation output
def lambda_handler(event, context):
	print(f"Received event: {json.dumps(event)}")
	request_type = event.get('RequestType')
	physical_id = event.get('PhysicalResourceId', secrets.token_hex(16))
	props = event['ResourceProperties']

	sts: STSClient = boto3.client('sts')
	try:
		if request_type == 'Create':
			print(f"Registering credentials {physical_id}")
			assume_role_response: AssumeRoleResponseTypeDef = sts.assume_role(
				RoleArn=props['RoleArn'],
				RoleSessionName=physical_id,
			)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {
				'RoleSessionName': physical_id,
				'AccessKeyId': assume_role_response['Credentials']['AccessKeyId'],
				'SecretAccessKey': assume_role_response['Credentials']['SecretAccessKey'],
				'SessionToken': assume_role_response['Credentials']['SessionToken'],
				'ExpirationTimestamp': str(assume_role_response['Credentials']['Expiration']),
			}, physicalResourceId=physical_id)
		if request_type == 'Update':
			physical_id = secrets.token_hex(16)
			print(f"Registering credentials {physical_id}")

			assume_role_response: AssumeRoleResponseTypeDef = sts.assume_role(
				RoleArn=props['RoleArn'],
				RoleSessionName=physical_id,
			)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {
				'RoleSessionName': physical_id,
				'AccessKeyId': assume_role_response['Credentials']['AccessKeyId'],
				'SecretAccessKey': assume_role_response['Credentials']['SecretAccessKey'],
				'SessionToken': assume_role_response['Credentials']['SessionToken'],
				'ExpirationTimestamp': str(assume_role_response['Credentials']['Expiration']),
			}, physicalResourceId=physical_id)
		elif request_type == 'Delete':
			print(f"Deregistering credentials {physical_id}")

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)

	except Exception as e:
		print(f"Error: {e}")
		cfnresponse.send(event, context, cfnresponse.FAILED, responseData={"Error": str(e)}, reason=str(e))
