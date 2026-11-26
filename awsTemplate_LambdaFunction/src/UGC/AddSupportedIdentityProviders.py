# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Nov 2026
import secrets
import json
from typing import TYPE_CHECKING

import boto3
import cfnresponse

if TYPE_CHECKING:
	from mypy_boto3_cognito_idp.client import CognitoIdentityProviderClient
	from mypy_boto3_cognito_idp.type_defs import DescribeUserPoolClientResponseTypeDef, UpdateUserPoolClientRequestTypeDef


def lambda_handler(event, context):
	print(f"Received event: {json.dumps(event)}")
	request_type = event.get('RequestType')
	physical_id = event.get('PhysicalResourceId', secrets.token_hex(16))
	props = event['ResourceProperties']

	cognito_idp: CognitoIdentityProviderClient = boto3.client('cognito-idp')

	if request_type == 'Create':
		try:
			if any(key not in props for key in ['ProviderNames', 'UserPoolId', 'ClientId']):
				raise Exception(f"ProviderNames, UserPoolId or ClientId is missing in the request: {props}")

			provider_names: list[str] = props.get('ProviderNames', [])
			user_pool_id: str = props.get('UserPoolId', '')
			client_id: str = props.get('ClientId', '')

			response: DescribeUserPoolClientResponseTypeDef = cognito_idp.describe_user_pool_client(UserPoolId=user_pool_id,
			                                                                                        ClientId=client_id)

			provider_names += response['UserPoolClient'].get('SupportedIdentityProviders', [])
			request: UpdateUserPoolClientRequestTypeDef = {
				'UserPoolId': user_pool_id,
				'ClientId': client_id,
				'SupportedIdentityProviders': provider_names,
			}

			for key in response['UserPoolClient']:
				if key in (
						"UserPoolId",
						"ClientId",
						"ClientName",
						"ClientSecret",
						"ClientSecretArn",
						"LastModifiedDate",
						"CreationDate",
						"ClientType",
						"SupportedIdentityProviders",
				):
					continue
				request[key] = response['UserPoolClient'][key]

			cognito_idp.update_user_pool_client(**request)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
		except Exception as e:
			print(f"Error: {e}")
			cfnresponse.send(event, context, cfnresponse.FAILED, responseData={"Error": str(e)}, reason=str(e))

	elif request_type == 'Update':
		cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
	elif request_type == 'Delete':
		try:
			if any(key not in props for key in ['ProviderNames', 'UserPoolId', 'ClientId']):
				raise Exception(f"ProviderNames, UserPoolId or ClientId is missing in the request: {props}")

			user_pool_id: str = props.get('UserPoolId', '')
			client_id: str = props.get('ClientId', '')

			response: DescribeUserPoolClientResponseTypeDef = cognito_idp.describe_user_pool_client(UserPoolId=user_pool_id,
			                                                                                        ClientId=client_id)
			provider_names: list[str] = response['UserPoolClient'].get('SupportedIdentityProviders', [])
			provider_names = [provider_name for provider_name in provider_names if
			                  provider_name not in props.get('ProviderNames', [])]

			request: UpdateUserPoolClientRequestTypeDef = {
				'UserPoolId': user_pool_id,
				'ClientId': client_id,
				'SupportedIdentityProviders': provider_names,
			}

			for key in response['UserPoolClient']:
				if key in (
						"UserPoolId",
						"ClientId",
						"ClientName",
						"ClientSecret",
						"ClientSecretArn",
						"LastModifiedDate",
						"CreationDate",
						"ClientType",
						"SupportedIdentityProviders",
				):
					continue
				request[key] = response['UserPoolClient'][key]

			cognito_idp.update_user_pool_client(**request)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
		except Exception as e:
			print(f"Error: {e}")
			cfnresponse.send(event, context, cfnresponse.FAILED, responseData={"Error": str(e)}, reason=str(e))
