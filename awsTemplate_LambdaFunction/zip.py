# Copyright (C) Siqi.Wu 2026 - All Rights Reserved
# Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026

import os
import zipfile

# Define source and destination root directories
source_dir = 'src'
output_dir = 'zipped'
site_packages_dir = '.venv/lib/python3.14/site-packages'

# Loop through all folders and subfolders
for root, dirs, files in os.walk(source_dir):
	# Calculate the relative path from the source directory
	rel_path = os.path.relpath(root, source_dir)

	# Determine the target directory path and recreate it if it doesn't exist
	target_subdir = os.path.join(output_dir, rel_path)
	os.makedirs(target_subdir, exist_ok=True)

	for file in files:
		if file == '.DS_Store':
			continue

		# Full path to the original file
		file_path = os.path.join(root, file)

		# Output zip filename (e.g., example.txt -> example.txt.zip)
		zip_name = f'{file}.zip'
		zip_path = os.path.join(target_subdir, zip_name)

		cfnresponse_dir = os.path.join(site_packages_dir, "cfnresponse")
		# Create individual zip file
		with zipfile.ZipFile(
						zip_path, 'w', compression=zipfile.ZIP_DEFLATED
		) as zipf:
			# arcname=file places just the file inside the zip without nesting paths
			zipf.write(file_path, arcname=file)
			for cfnresponse_root, _, cfnresponse_files in os.walk(cfnresponse_dir):
				for cfnresponse_file in cfnresponse_files:
					cfnresponse_file_path = os.path.join(cfnresponse_root, cfnresponse_file)
					cfnresponse_rel_path = os.path.relpath(cfnresponse_file_path, start=site_packages_dir)
					zipf.write(cfnresponse_file_path, arcname=cfnresponse_rel_path)
					print(f'added: {cfnresponse_file_path} -> {zip_path}.{cfnresponse_rel_path}')

		print(f'Zipped: {file_path} -> {zip_path}')
