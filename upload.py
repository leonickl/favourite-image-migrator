#!/usr/bin/env python

import requests
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

IMMICH_KEY = os.getenv('IMMICH_KEY')
IMMICH_URL = os.getenv('IMMICH_URL')

DOWNLOAD_DIR = os.getenv('DOWNLOAD_DIR')

def upload(file):
    stats = os.stat(file)
    headers = {'Accept': 'application/json', 'x-api-key': IMMICH_KEY}

    data = {
        'deviceAssetId': f'{file}-{stats.st_mtime}',
        'deviceId': 'python',
        'fileCreatedAt': datetime.fromtimestamp(stats.st_mtime),
        'fileModifiedAt': datetime.fromtimestamp(stats.st_mtime),
        'isFavorite': 'true',
    }

    files = {'assetData': open(file, 'rb')}

    image_response = requests.post(
        f'{IMMICH_URL}/api/assets',
        headers = headers,
        data = data,
        files = files
    ).json()

    if image_response['status'] != 'duplicate':
        print(f'image "{file}" did not already exist')

    favourite_response = requests.put(
        f'{IMMICH_URL}/api/assets/{image_response['id']}',
        data = {'isFavorite': 'true'},
        headers = headers,
    ).json()

    if favourite_response['isFavorite']:
        print(f'image "{file}" is now a favourite')
    else:
        print(f'image "{file}" is NOT a favourite')

for entry in os.scandir(DOWNLOAD_DIR):  
    if entry.is_file():
        upload(entry.path)
