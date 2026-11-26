import os
import boto3


def lambda_handler(event, context):
	if not event['hint']:
		return {
			'users': []
		}
	UserPool = os.environ['User_Pool']
	cognito_idp = boto3.client('cognito-idp')
	request_parameters = {
		'UserPoolId': UserPool,
		'Limit': 20
	}
	try:
		if event['hint']:
			filter_expression = f"username = '{event['hint']}'"
			request_parameters['Filter'] = filter_expression
		response = cognito_idp.list_users(**request_parameters)
		users = [
			{
				'Username': user['Username'],
				'Attributes': user['Attributes']
			}
			for user in response['Users']
		]
		if len(users) > 0:
			output = {
				'users': users,
			}
			return output
		if event['hint']:
			filter_expression = f"email = '{event['hint']}'"
			request_parameters['Filter'] = filter_expression
		response = cognito_idp.list_users(**request_parameters)
		users = [
			{
				'Username': user['Username'],
				'Attributes': user['Attributes']
			}
			for user in response['Users']
		]
		if len(users) > 0:
			output = {
				'users': users,
			}
			return output
		if event['hint']:
			filter_expression = f"preferred_username = '{event['hint']}'"
			request_parameters['Filter'] = filter_expression
		response = cognito_idp.list_users(**request_parameters)
		users = [
			{
				'Username': user['Username'],
				'Attributes': user['Attributes']
			}
			for user in response['Users']
		]
		if len(users) > 0:
			output = {
				'users': users,
			}
			return output
		return {
			'users': []
		}
	except Exception as e:
		raise Exception(f"Error processing request: {str(e)}")
