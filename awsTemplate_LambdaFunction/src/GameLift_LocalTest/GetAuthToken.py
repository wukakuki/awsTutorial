# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026
import secrets
from typing import TYPE_CHECKING

import boto3
import cfnresponse
import json

if TYPE_CHECKING:
	from mypy_boto3_gamelift import GameLiftClient
	from mypy_boto3_gamelift.type_defs import (
		RegisterComputeOutputTypeDef,
		GetComputeAuthTokenOutputTypeDef,
		DescribeComputeOutputTypeDef,
	)


## get and export auth token to cloudformation output
def lambda_handler(event, context):
	print(f"Received event: {json.dumps(event)}")
	request_type = event.get('RequestType')
	physical_id = event.get('PhysicalResourceId', secrets.token_hex(16))
	props = event['ResourceProperties']

	fleet_id = props['FleetId']
	compute_name = physical_id
	ip_address = props.get('IpAddress')
	location = props.get('Location')

	gamelift: GameLiftClient = boto3.client('gamelift')
	try:
		if request_type == 'Create':
			print(f"Registering compute {compute_name} to fleet {fleet_id}")
			register_computer_response: RegisterComputeOutputTypeDef = gamelift.register_compute(
				FleetId=fleet_id,
				ComputeName=compute_name,
				IpAddress=ip_address,
				Location=location,
			)

			print(f"Getting Auth Token for {compute_name}")
			get_computer_auth_token_response: GetComputeAuthTokenOutputTypeDef = gamelift.get_compute_auth_token(
				FleetId=fleet_id,
				ComputeName=compute_name,
			)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {
				'ComputeName': compute_name,
				'GameLiftServiceSdkEndpoint': register_computer_response['Compute']['GameLiftServiceSdkEndpoint'],
				'AuthToken': get_computer_auth_token_response['AuthToken'],
				'ExpirationTimestamp': str(get_computer_auth_token_response['ExpirationTimestamp']),
			}, physicalResourceId=physical_id)
		if request_type == 'Update':
			old_resource_properties = event.get('OldResourceProperties', {})

			old_fleet_id = old_resource_properties.get('FleetId', fleet_id)

			endpoint = ""
			if old_fleet_id == fleet_id:
				print(f"Describing compute {compute_name} in fleet {fleet_id}")
				describe_computer_response: DescribeComputeOutputTypeDef = gamelift.describe_compute(
					FleetId=fleet_id,
					ComputeName=compute_name
				)
				endpoint = describe_computer_response['Compute']['GameLiftServiceSdkEndpoint']
			else:
				physical_id = secrets.token_hex(16)
				compute_name = physical_id
				print(f"Registering compute {compute_name} to fleet {fleet_id}")
				register_computer_response: RegisterComputeOutputTypeDef = gamelift.register_compute(
					FleetId=fleet_id,
					ComputeName=compute_name,
					IpAddress=ip_address,
					Location=location,
				)
				endpoint = register_computer_response['Compute']['GameLiftServiceSdkEndpoint']

			print(f"Getting Auth Token for {compute_name}")
			get_computer_auth_token_response: GetComputeAuthTokenOutputTypeDef = gamelift.get_compute_auth_token(
				FleetId=fleet_id,
				ComputeName=compute_name,
			)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {
				'ComputeName': compute_name,
				'GameLiftServiceSdkEndpoint': endpoint,
				'AuthToken': get_computer_auth_token_response['AuthToken'],
				'ExpirationTimestamp': str(get_computer_auth_token_response['ExpirationTimestamp']),
			}, physicalResourceId=physical_id)
		elif request_type == 'Delete':
			print(f"Deregistering compute {compute_name}")
			gamelift.deregister_compute(
				FleetId=fleet_id,
				ComputeName=compute_name
			)

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)

	except Exception as e:
		print(f"Error: {e}")
		cfnresponse.send(event, context, cfnresponse.FAILED, responseData={"Error": str(e)}, reason=str(e))
