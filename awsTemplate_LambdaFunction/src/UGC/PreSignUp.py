def lambda_handler(event, _context):
	userName = event['userName']
	triggerSource = event['triggerSource']

	print(f'presign: {event}')

	if userName.startswith('Steam_') and triggerSource == 'PreSignUp_SignUp':
		raise Exception('Invalid username: Prefix "Steam_" is reserved for Steam authentication')

	return event