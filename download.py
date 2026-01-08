#!/usr/bin/env python

import requests
import os
from datetime import datetime
import xml.etree.ElementTree as ET
import base64
from dotenv import load_dotenv

load_dotenv()

NC_URL = os.getenv('NC_URL')
NC_USER = os.getenv('NC_USER')
NC_PASS = os.getenv('NC_PASS')

DOWNLOAD_DIR = os.getenv('DOWNLOAD_DIR')

NC_HEADERS = {
    'Authorization': 'Basic ' + base64.b64encode(f'{NC_USER}:{NC_PASS}'.encode()).decode(),
    'Content-Type': 'application/xml',
    'Depth': 'infinity'
}

def favourites():
    body = '''<?xml version="1.0"?>
        <oc:filter-files xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns" xmlns:nc="http://nextcloud.org/ns">
        <d:prop>
            <d:getcontenttype />
            <d:getlastmodified />
            <d:getetag />
            <d:resourcetype />
            <oc:fileid />
            <oc:favorite />
        </d:prop>
        <oc:filter-rules>
            <oc:favorite>1</oc:favorite>
        </oc:filter-rules>
        </oc:filter-files>
    '''

    response = requests.request(
        'REPORT',
        f'{NC_URL}/remote.php/dav/files/{NC_USER}',
        headers = NC_HEADERS,
        data = body
    )

    if response.status_code != 207:
        raise Exception(response.text if response.text else f'Unexpected status: {response.status_code}')

    root = ET.fromstring(response.text)

    namespaces = {
        'd': 'DAV:',
        'oc': 'http://owncloud.org/ns',
        'nc': 'http://nextcloud.org/ns'
    }

    urls = []

    for resp in root.findall('.//d:response', namespaces):
        propstat = resp.find("{DAV:}propstat")

        if propstat is not None:
            props = propstat.find("{DAV:}prop")
            resourcetype = props.find("{DAV:}resourcetype")

            if (resourcetype is not None and ":collection" in str(ET.tostring(resourcetype))):
                continue

        urls.append(resp.find('d:href', namespaces).text)

    return urls

def download(files):
    if not os.path.isdir(DOWNLOAD_DIR):
        os.mkdir(DOWNLOAD_DIR)

    for i, url in zip(list(range(len(files))), files):
        filename = os.path.basename(url)

        local_path = os.path.join(DOWNLOAD_DIR, f'{(3 - len(str(i))) * '0'}{str(i)}-{filename}')

        print(f"Downloading {filename}...")

        response = requests.get(f'{NC_URL}{url}', headers = NC_HEADERS, stream = True)

        if response.status_code == 200:
            with open(local_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"Downloaded {filename}")
        else:
            print(f"Failed to download {filename}: {response.status_code}")

download(favourites())
