# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

import os
import time
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import boto3

if TYPE_CHECKING:
	from mypy_boto3_dynamodb import DynamoDBClient
	from mypy_boto3_dynamodb.type_defs import TransactWriteItemTypeDef, TransactWriteItemsOutputTypeDef, \
		TransactWriteItemsInputTypeDef


def lambda_handler(event, context):
	teamAssignmentTableName = os.environ['TEAM_ASSIGNMENT_TABLE_NAME']
	weaponTableIndex = os.environ['Weapon_Index']
	gameTableIndex = os.environ['Game_Index']
	dynamodb: DynamoDBClient = boto3.client('dynamodb')

	if any(key not in event for key in ['gameSessionId', 'team']):
		raise Exception(f"Error updating match result: missing key: {event}")

	if any(key not in event['team'] for key in ['red', 'blue']):
		raise Exception(f"Error updating match result: missing team info: {event['team']}")

	try:
		transact_updates: list[TransactWriteItemTypeDef] = []
		for team in ['red', 'blue']:
			for player in event['team'][team]:
				if 'username' not in player:
					print('username is missing in {player}')
					continue

				if 'weapon' not in player:
					print('weapon info is missing in {player}')
					continue

				transact_update_match: TransactWriteItemTypeDef = {
					'Update': {
						'TableName': teamAssignmentTableName,
						'Key': {
							'PlayerName_Weapon': {
								'S': player['username'] + ' ' + player['weapon']
							},
							'GameSessionId': {
								'S': event['gameSessionId']
							},
						},
						'UpdateExpression': 'SET CreateTime = :CreateTime, ExpireTime = :ExpireTime, Team = :Team',
						'ExpressionAttributeValues': {
							':CreateTime': {
								'N': str(int(time.mktime(datetime.now().timetuple()))),
							},
							':ExpireTime': {
								"N": str(int(time.mktime((datetime.now() + timedelta(days=360)).timetuple()))),
							},
							':Team': {
								"S": team
							}
						}
					}
				}
				transact_updates.append(transact_update_match)

		transact_request: TransactWriteItemsInputTypeDef = {
			'TransactItems': transact_updates
		}

		response: TransactWriteItemsOutputTypeDef = dynamodb.transact_write_items(**transact_request)
	except Exception as e:
		raise Exception(f"Error processing request: {str(e)}")
