# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

import os
import time
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import boto3

if TYPE_CHECKING:
	from mypy_boto3_dynamodb import DynamoDBClient
	from mypy_boto3_dynamodb.type_defs import ExecuteStatementInputTypeDef, ExecuteStatementOutputTypeDef, \
	TransactWriteItemsInputTypeDef, TransactWriteItemsOutputTypeDef, TransactWriteItemTypeDef


def lambda_handler(event, context):
	teamAssignmentTableName = os.environ['TEAM_ASSIGNMENT_TABLE_NAME']
	weaponTableIndex = os.environ['Weapon_Index']
	gameTableIndex = os.environ['Game_Index']
	dynamodb: DynamoDBClient = boto3.client('dynamodb')

	if any(key not in event for key in ['gameSessionId', 'winner']):
		raise Exception(f"Error updating match result: missing input: {event}")

	if event['winner'] not in ['red', 'blue', 'fair']:
		raise Exception(f"Error updating match result: invalid winner info: {event['winner']}")

	try:
		statement = 'select * from {0}.{1} where GameSessionId = ?'.format(teamAssignmentTableName, gameTableIndex)
		request_parameters: ExecuteStatementInputTypeDef = {
			'Statement': statement,
			'Parameters': [{
				"S": event['gameSessionId'],
			}],
			'Limit': 8
		}

		response: ExecuteStatementOutputTypeDef = dynamodb.execute_statement(**request_parameters)
		if 'Items' not in response or len(response['Items']) == 0:
			raise Exception(f"Error updating match result: matching is not inserted: {event['gameSessionId']}")

		transact_updates: list[TransactWriteItemTypeDef] = []
		for item in response['Items']:
			transact_update_match: TransactWriteItemTypeDef = {
						'Update': {
							'TableName': teamAssignmentTableName,
							'Key': {
								'PlayerName_Weapon': {
									'S': item['PlayerName_Weapon']['S']
								},
								'GameSessionId': {
									'S': event['gameSessionId']
								},
							},
							'UpdateExpression': 'SET WinnerTeam = :WinnerTeam, UpdateTime = :UpdateTime',
							'ExpressionAttributeValues': {
								':WinnerTeam': {
									'S': event['winner'],
								},
								':UpdateTime': {
									"N": str(int(time.mktime(datetime.now().timetuple()))),
								}
							}
						}
					}
			transact_update_metadata: TransactWriteItemTypeDef = {
						'Update': {
							'TableName': teamAssignmentTableName,
							'Key': {
								'PlayerName_Weapon': {
									'S': item['PlayerName_Weapon']['S']
								},
								'GameSessionId': {
									'S': 'Metadata'
								},
							},
							'UpdateExpression': 'ADD win :win, lose :lose, fair :fair',
							'ExpressionAttributeValues': {
								':win': {
									'N': "1" if item['Team']['S'] == event['winner'] else "0",
								},
								':lose': {
									'N': "0" if item['Team']['S'] == event['winner'] else "1",
								},
								':fair': {
									'N': "1" if event['winner'] == 'fair' else "0",
								}
							}
						}
					}
			transact_updates.append(transact_update_match)
			transact_updates.append(transact_update_metadata)

		transact_request: TransactWriteItemsInputTypeDef = {
			'TransactItems': transact_updates
		}

		response: TransactWriteItemsOutputTypeDef = dynamodb.transact_write_items(**transact_request)
	except Exception as e:
		raise Exception(f"Error processing request: {str(e)}")
