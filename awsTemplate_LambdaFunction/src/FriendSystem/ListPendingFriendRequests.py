import os
import boto3


def lambda_handler(event, context):
	friendListTableName = os.environ['TABLE_NAME']
	fromUserTableIndex = os.environ['FromUser_Index']
	toUserTableIndex = os.environ['ToUser_Index']
	dynamodb = boto3.client('dynamodb')

	output = {
		'friends': [],
		'nextToken': ""
	}

	if not ('nextToken' in event and event['nextToken'] == 'end'):
		statement = 'select * from {0}.{1} where fromUser = ? and begins_with(friendStatus, \'PENDING#\')'.format(
			friendListTableName, fromUserTableIndex)
		request_parameters = {
			'Statement': statement,
			'Parameters': [{
				"S": event['username'],
			}],
			'Limit': 10
		}
		if 'nextToken' in event and event['nextToken']:
			request_parameters['NextToken'] = event['nextToken']
		try:
			response = dynamodb.execute_statement(**request_parameters)
			output['friends'].extend([{
				'toUser': user['toUser']['S'],
				'fromUser': user['fromUser']['S'],
				'friendStatus': user['friendStatus']['S'],
				'createdAt': int(user['createdAt'].get('N', 0)),
				'updatedAt': int(user['updatedAt'].get('N', 0)),
			} for user in response['Items']])
			output['nextToken'] = response.get('NextToken', 'end')
		except Exception as e:
			raise Exception(f"Error processing request: {str(e)}")

	return output
