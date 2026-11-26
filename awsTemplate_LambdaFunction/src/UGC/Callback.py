import logging

logger = logging.getLogger()
logger.setLevel(logging.WARNING)

def lambda_handler(event, _context):
	logger.warning(f"callback: {event}")
	request_args = event.get("queryStringParameters") or {}

	if "error" in request_args:
		if "error_description" in request_args:
			return request_args["error_description"], 500
		return request_args["error"], 500

	if "code" in request_args:
		return request_args["code"]

	logger.warning(f"missing code or error in callback: {request_args}")
	return f"missing code or error in callback: {request_args}", 500
