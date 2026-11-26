# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Nov 2026
import secrets
import json
from typing import TYPE_CHECKING

import boto3
import cfnresponse

if TYPE_CHECKING:
	from mypy_boto3_s3.service_resource import S3ServiceResource, Bucket
	from mypy_boto3_s3.client import S3Client
	from mypy_boto3_s3.paginator import ListMultipartUploadsPaginator

def lambda_handler(event, context):
	print(f"Received event: {json.dumps(event)}")
	request_type = event.get('RequestType')
	physical_id = event.get('PhysicalResourceId', secrets.token_hex(16))
	props = event['ResourceProperties']

	s3_client: S3Client = boto3.client('s3')
	s3: S3ServiceResource = boto3.resource('s3')

	if request_type == 'Create':
		cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
	elif request_type == 'Update':
		cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
	elif request_type == 'Delete':
		if 'BucketName' not in props:
			raise Exception(f"BucketName is missing in the request: {props}")

		bucket_name: str = props['BucketName']

		try:
			bucket: Bucket = s3.Bucket(bucket_name)

			for response in bucket.objects.all().delete():
				for error in response.get('Errors', []):
					print(f"delete objects Error: {error}")

			for response in bucket.object_versions.delete():
				for error in response.get('Errors', []):
					print(f"delete object versions Error: {error}")

			cfnresponse.send(event, context, cfnresponse.SUCCESS, {}, physicalResourceId=physical_id)
		except Exception as e:
			print(f"Error: {e}")
			cfnresponse.send(event, context, cfnresponse.FAILED, responseData={"Error": str(e)}, reason=str(e))