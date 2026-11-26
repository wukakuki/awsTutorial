import os
import boto3


def lambda_handler(event, context):
	friendListTableName = os.environ['TABLE_NAME']
	dynamodb = boto3.client('dynamodb')
	try:
		statement = 'select * from {0} where (toUser = ? and fromUser = ?)'.format(friendListTableName)
		request_parameters = {
			'Statement': statement,
			'Parameters': [{
				"S": event['toUser'],
			}, {
				"S": event['fromUser'],
			}],
			'Limit': 1
		}
		response = dynamodb.execute_statement(**request_parameters)
		if response['Items']:
			output = {
				'toUser': response['Items'][0]['toUser']['S'],
				'fromUser': response['Items'][0]['fromUser']['S'],
				'friendStatus': response['Items'][0]['friendStatus'].get('S', 'none or rejected'),
				'createdAt': int(response['Items'][0]['createdAt'].get('N', 0)),
				'updatedAt': int(response['Items'][0]['updatedAt'].get('N', 0)),
			}
			return output
		output = {
			'toUser': event['toUser'],
			'fromUser': event['fromUser'],
			'friendStatus': 'none or rejected',
		}
		return output
	except Exception as e:
		raise Exception(f"Error processing request: {str(e)}")
