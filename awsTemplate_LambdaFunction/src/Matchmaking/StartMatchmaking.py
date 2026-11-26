# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

import os
import time
from typing import TYPE_CHECKING

import boto3
from datetime import datetime, timedelta
import uuid
import json

if TYPE_CHECKING:
	from mypy_boto3_gamelift.client import GameLiftClient
	from mypy_boto3_dynamodb.client import DynamoDBClient
	from mypy_boto3_dynamodb.type_defs import ExecuteStatementInputTypeDef, ExecuteStatementOutputTypeDef, \
	GetItemInputTypeDef, GetItemOutputTypeDef
	from mypy_boto3_gamelift.type_defs import StartMatchmakingOutputTypeDef, StartMatchmakingInputTypeDef


def lambda_handler(event, _context):
	teamAssignmentTableName = os.environ['TEAM_ASSIGNMENT_TABLE_NAME']
	weaponTableIndex = os.environ['Weapon_Index']
	gameTableIndex = os.environ['Game_Index']
	dynamodb: DynamoDBClient = boto3.client('dynamodb')

	matchmakingConfiguration = os.environ['MATCHMAKING_CONFIGURATION']
	gamelift: GameLiftClient = boto3.client('gamelift')
	try:
		uuid4 = str(uuid.uuid4())
		players = []

		if 'players' not in event:
			raise Exception(f"players is missing in the request. ")

		for player in event['players']:
			if any(key not in player for key in ['username', 'weapon', 'latency']):
				print('username or weapon info or latency is missing in {player}')
				continue

			rate = 0
			query_request_parameters: GetItemInputTypeDef = {
				'TableName': teamAssignmentTableName,
				'Key': {
					"PlayerName_Weapon": {"S": player['username'] + ' ' + player['weapon']},
					"GameSessionId": {"S": "Metadata"},
				},
			}
			response: GetItemOutputTypeDef = dynamodb.get_item(**query_request_parameters)
			if 'Item' not in response:
				rate = 0
			elif any(key not in response['Item'] for key in ['win', 'lose']):
				rate = 0
			else:
				win: int = int(response['Item']['win']['N'])
				lose: int = int(response['Item']['lose']['N'])

				rate = round(10 * (win / (win + lose)) ** 0.768, 2)

			players.append({
				'PlayerId': player['username'],
				'PlayerAttributes': {
					'rate': {
						'N': rate
					},
					'playerData': {
						'S': json.dumps({'weapon_id': player['weapon']})
					}
				},
				'LatencyInMs': {
					latency['regionIdentifier']: int(latency['latencyInMilliseconds']) if latency[
						                                                                      'latencyInMilliseconds'] > 1 else 1
					for latency in player['latency']}
			})

		if len(players) == 0:
			raise Exception(f"there is no enough player in the request to start matchmaking: {event}")

		request_parameters: StartMatchmakingInputTypeDef = {
			'TicketId': uuid4,
			'ConfigurationName': matchmakingConfiguration,
			'Players': players,
		}

		response: StartMatchmakingOutputTypeDef = gamelift.start_matchmaking(**request_parameters)

		if 'MatchmakingTicket' not in response or 'TicketId' not in response['MatchmakingTicket']:
			raise Exception(f"start matchmaking failed, ticket id is missing in the response.")

		output = {
			'ticketId': response['MatchmakingTicket']['TicketId']
		}

		return output
	except Exception as e:
		raise Exception(f"Error processing start matchmaking request: {str(e)}")
