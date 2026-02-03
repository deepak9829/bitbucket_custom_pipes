from bitbucket_pipes_toolkit import Pipe
import re
import requests

variables = {
  'API_TOKEN': {'type': 'string', 'required': True},
  'WORKSPACE': {'type': 'string', 'required': False},
  'REPO_SLUG': {'type': 'string', 'required': True},
  'BRANCH': {'type': 'string', 'required': True},
  'FILE_PATH': {'type': 'string', 'required': True},
  'NEW_TAG': {'type': 'string', 'required': False},
  'COMMIT_MESSAGE': {'type': 'string', 'required': False},
  'BASE_URL': {'type': 'string', 'required': False, 'default': 'https://api.bitbucket.org'},
  'PROJECT_KEY': {'type': 'string', 'required': True},
  'IMAGE_NAME': {'type': 'list', 'required': True},
}

pipe = Pipe(schema=variables)

api_token = pipe.get_variable('API_TOKEN')
workspace = pipe.get_variable('WORKSPACE')
commit_msg = pipe.get_variable('COMMIT_MESSAGE')
baseurl = pipe.get_variable('BASE_URL')
projectKey = pipe.get_variable('PROJECT_KEY')
repoSlug = pipe.get_variable('REPO_SLUG')
filepath = pipe.get_variable('FILE_PATH')
image_name = pipe.get_variable('IMAGE_NAME')
new_tag = pipe.get_variable('NEW_TAG')
branch = pipe.get_variable('BRANCH')

headers = {
    "Authorization": f"Bearer {api_token}"
}

pipe.log_info("Executing the pipe...")

# =========================
# GET FILE FROM BITBUCKET
# =========================

get_url = f'{baseurl}/2.0/repositories/{workspace}/{repoSlug}/src/{branch}/{filepath}'
response = requests.get(get_url, headers=headers)

if response.status_code != 200:
    pipe.fail(f"Failed to fetch file. Status: {response.status_code} Response: {response.text}")

file_contents = response.content.decode()
pipe.log_info("File content fetched successfully.")

# =========================
# UPDATE IMAGE TAG
# =========================

updated_file = file_contents

for img in image_name:
    pattern = re.compile(rf"({img}:\s*)([\w.-]+)")
    updated_file = pattern.sub(rf"\g<1>{new_tag}", updated_file)

pipe.log_info("Updated file content with new tag.")

# =========================
# COMMIT UPDATED FILE
# =========================

files = {
    filepath: updated_file
}

data = {
    'message': commit_msg,
    'branch': branch
}

post_url = f'{baseurl}/2.0/repositories/{workspace}/{repoSlug}/src/'
response = requests.post(post_url, headers=headers, files=files, data=data)

if response.status_code not in [200, 201]:
    pipe.fail(f"Commit failed. Status: {response.status_code} Response: {response.text}")

pipe.log_info("File committed successfully.")
pipe.success(message="Success!")
