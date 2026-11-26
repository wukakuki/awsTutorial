# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

import os
import time
from typing import TYPE_CHECKING, TypedDict

import boto3

if TYPE_CHECKING:
	from mypy_boto3_gamelift import GameLiftClient
	from mypy_boto3_gamelift.type_defs import (
		ListLocationsInputTypeDef,
		ListLocationsOutputTypeDef,
		LocationModelTypeDef,
	)
	from mypy_boto3_dynamodb.service_resource import (
		DynamoDBServiceResource,
		Table,
	)
	from mypy_boto3_dynamodb.type_defs import (
		GetItemOutputTableTypeDef
	)


class Location(TypedDict):
	region: str
	domain: str
	port: int


CACHED_LOCATIONS: list[Location] = []
LAST_FETCH_TIME = 0

ONE_DAY_SECONDS = 86400
THIRTY_DAYS_SECONDS = 30 * 86400


## list available location with dynamodb table cache
def lambda_handler(_event, _context):
	global CACHED_LOCATIONS, LAST_FETCH_TIME

	current_time: int = int(time.time())

	gamelift: GameLiftClient = boto3.client('gamelift')

	try:
		if len(CACHED_LOCATIONS) > 0 and (current_time - LAST_FETCH_TIME) < THIRTY_DAYS_SECONDS:
			return CACHED_LOCATIONS

		if len(CACHED_LOCATIONS) == 0 and (current_time - LAST_FETCH_TIME) < THIRTY_DAYS_SECONDS:
			refresh_locations, last_fetch_time = fetch_dynamodb_cached_locations()

			if len(refresh_locations) > 0 and (current_time - last_fetch_time) < THIRTY_DAYS_SECONDS:
				CACHED_LOCATIONS = refresh_locations
				LAST_FETCH_TIME = last_fetch_time

				return CACHED_LOCATIONS

		next_token: str = ""
		refresh_locations: list[LocationModelTypeDef] = []

		while True:
			request_parameters: ListLocationsInputTypeDef = {}

			if next_token != "":
				request_parameters["NextToken"] = next_token

			response: ListLocationsOutputTypeDef = gamelift.list_locations(**request_parameters)

			next_token = response.get("NextToken", "")
			refresh_locations.extend(response.get("Locations", []))

			if next_token == "":
				break

		CACHED_LOCATIONS = [
			Location(
				region=location.get("LocationName", "unknown"),
				domain=location.get("PingBeacon", {}).get("UDPEndpoint", {}).get('Domain', ""),
				port=location.get("PingBeacon", {}).get("UDPEndpoint", {}).get('Port', 0)
			)
			for location in refresh_locations
		]
		LAST_FETCH_TIME = current_time

		store_dynamodb_cached_locations(CACHED_LOCATIONS, LAST_FETCH_TIME)

		return CACHED_LOCATIONS
	except Exception as e:
		raise Exception(f"Error processing list locations request: {str(e)}")


def fetch_dynamodb_cached_locations() -> tuple[list[Location], int]:
	cache_table_name = os.environ['CACHE_TABLE_NAME']

	dynamodb: DynamoDBServiceResource = boto3.resource('dynamodb')
	table: Table = dynamodb.Table(cache_table_name)

	current_time: int = int(time.time())

	try:
		response: GetItemOutputTableTypeDef = table.get_item(
			Key={
				'name': 'gamelift_locations'
			}
		)

		item = response["Item"]
		if not item:
			return [], 0

		last_fetch_time_var = item.get("last_fetch_time", 0)
		locations_var = item.get("locations", {})

		try:
			last_fetch_time = int(last_fetch_time_var)
		except (ValueError, TypeError):
			return [], 0

		if not isinstance(locations_var, dict):
			return [], 0

		if current_time - last_fetch_time < THIRTY_DAYS_SECONDS:
			locations: list[Location] = []

			for region, location in locations_var.items():
				if isinstance(location, dict) and "domain" in location and "port" in location:
					locations.append({
						"region": region,
						"domain": str(location["domain"]),
						"port": int(location["port"]),
					})

			return locations, last_fetch_time
		return [], 0
	except Exception as e:
		raise Exception(f"Error processing fetch dynamodb cached locations request: {str(e)}")


def store_dynamodb_cached_locations(locations: list[Location], last_fetch_time: int):
	cache_table_name = os.environ['CACHE_TABLE_NAME']

	dynamodb: DynamoDBServiceResource = boto3.resource('dynamodb')
	table: Table = dynamodb.Table(cache_table_name)

	try:
		table.put_item(
			Item={
				'name': 'gamelift_locations',
				'last_fetch_time': last_fetch_time,
				'locations': locations
			}
		)
	except Exception as e:
		raise Exception(f"Error processing store dynamodb cached locations request: {str(e)}")
