import os
import boto3


def lambda_handler(event, context):
	UserPool = os.environ['User_Pool']
	cognito_idp = boto3.client('cognito-idp')
	request_parameters = {
		'UserPoolId': UserPool,
		'Username': event['username']
	}
	try:
		response = cognito_idp.admin_get_user(**request_parameters)
		output = {
			'Username': response['Username'],
			'UserAttributes': response['UserAttributes'],
		}
		return output
	except Exception as e:
		raise Exception(f"Error processing request: {str(e)}")
