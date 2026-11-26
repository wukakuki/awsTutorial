# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

from typing import TYPE_CHECKING

import boto3

if TYPE_CHECKING:
	from mypy_boto3_gamelift import GameLiftClient
	from mypy_boto3_gamelift.type_defs import (
		DescribeMatchmakingInputTypeDef,
		DescribeMatchmakingOutputTypeDef,
		StopMatchmakingInputTypeDef,
	)


## stop matchmaking
def lambda_handler(event, _context):
	gamelift: GameLiftClient = boto3.client('gamelift')
	try:
		if 'ticket' not in event:
			raise Exception(f"ticket is missing in the request. ")

		describe_request_parameters: DescribeMatchmakingInputTypeDef = {
			'TicketIds': [event['ticket']]
		}

		describe_response: DescribeMatchmakingOutputTypeDef = gamelift.describe_matchmaking(**describe_request_parameters)

		if 'TicketList' not in describe_response or len(describe_response['TicketList']) == 0:
			raise Exception(f"describe matchmaking failed while stopping matchmaking, ticket id is missing in the response.")

		if 'username' in event:
			if not any(player['PlayerId'] == event['username'] for player in describe_response['TicketList'][0]['Players']):
				raise Exception(f"ticket id is not belong to this user.")

		if describe_response['TicketList'][0]['Status'] not in ['QUEUED', 'SEARCHING']:
			raise Exception(f"ticket id is not currently in queued or searching status.")

		request_parameters: StopMatchmakingInputTypeDef = {
			'TicketId': event['ticket']
		}

		_response = gamelift.stop_matchmaking(**request_parameters)

		return True
	except Exception as e:
		raise Exception(f"Error processing stop matchmaking request: {str(e)}")
