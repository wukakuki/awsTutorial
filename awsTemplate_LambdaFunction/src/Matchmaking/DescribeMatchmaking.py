# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

from typing import TYPE_CHECKING

import boto3

if TYPE_CHECKING:
	from mypy_boto3_gamelift import GameLiftClient
	from mypy_boto3_gamelift.type_defs import (
		DescribeMatchmakingInputTypeDef,
		DescribeMatchmakingOutputTypeDef,
		MatchedPlayerSessionTypeDef,
	)


## describe matchmaking and filter out player session that belongs to caller
def lambda_handler(event, _context):
	gamelift: GameLiftClient = boto3.client('gamelift')
	try:
		if 'ticket' not in event:
			raise Exception(f"ticket is missing in the request. ")

		request_parameters: DescribeMatchmakingInputTypeDef = {
			'TicketIds': [event['ticket']]
		}

		response: DescribeMatchmakingOutputTypeDef = gamelift.describe_matchmaking(**request_parameters)

		if 'TicketList' not in response or len(response['TicketList']) == 0:
			raise Exception(f"describe matchmaking failed, ticket id is missing in the response.")

		connection_info = response['TicketList'][0].get('GameSessionConnectionInfo', None)
		matched_sessions: list[MatchedPlayerSessionTypeDef] = []
		if 'username' in event:
			if not any(player['PlayerId'] == event['username'] for player in response['TicketList'][0]['Players']):
				raise Exception(f"ticket id is not belong to this user.")

			if connection_info is not None:
				matched_sessions = connection_info.get("MatchedPlayerSessions", [])

				matched_sessions = [
					matched_session
					for matched_session in matched_sessions
					if matched_session["PlayerId"] == event['username']
				]

		output = {
			'Status': response['TicketList'][0]['Status'],
			'StatusReason': response['TicketList'][0].get('StatusReason', 'unknown reason'),
			'StatusMessage': response['TicketList'][0].get('StatusMessage', 'unknown'),
			'EstimatedWaitTime': response['TicketList'][0].get('EstimatedWaitTime', 0),
			'GameSessionConnectionInfo': {
				'IpAddress': connection_info.get('IpAddress', ''),
				'Port': connection_info.get('Port', 0),
				'MatchedPlayerSessions': matched_sessions
			} if connection_info else None,
		}

		return output
	except Exception as e:
		raise Exception(f"Error processing describe matchmaking request: {str(e)}")
