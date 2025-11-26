#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ZKP-ready fingerprint enrollment script.
Stores one-time stable hash of each enrolled template in finger_records.json.
"""

import time
import sys
import subprocess
import json
import hashlib
from pyfingerprint.pyfingerprint import PyFingerprint

FINGER_DB = 'finger_records.json'

if len(sys.argv) > 1:
    username = sys.argv[1]
else:
    username = "unknown"


def save_record(position, template_hash):
    try:
        data = {}
        try:
            with open(FINGER_DB, 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            pass

        data[str(position)] = template_hash

        with open(FINGER_DB, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f'Error saving record: {e}')

try:
    f = PyFingerprint('/dev/ttyAMA0', 57600, 0xFFFFFFFF, 0x00000000)
    if not f.verifyPassword():
        raise ValueError('The given fingerprint sensor password is wrong!')
except Exception as e:
    print('The fingerprint sensor could not be initialized!')
    print(f'Exception message: {e}')
    sys.exit(1)

print(f'Currently used templates: {f.getTemplateCount()}/{f.getStorageCapacity()}')

try:
    print('Waiting for finger...')
    while not f.readImage():
        pass

    f.convertImage(0x01)
    result = f.searchTemplate()
    positionNumber = result[0]

    if positionNumber >= 0:
        print(f'Template already exists at position #{positionNumber}')
        sys.exit(0)

    print('Remove finger...')
    time.sleep(2)
    print('Waiting for same finger again...')

    while not f.readImage():
        pass

    f.convertImage(0x02)

    if f.compareCharacteristics() == 0:
        raise Exception('Fingers do not match')

    f.createTemplate()
    positionNumber = f.storeTemplate()
    print('Finger enrolled successfully!')
    print(f'New template position #{positionNumber}')

    ## ✅ Generate stable hash once at enrollment
    f.loadTemplate(positionNumber, 0x01)
    template_data = str(f.downloadCharacteristics(0x01)).encode('utf-8')
    template_hash = hashlib.sha256(template_data).hexdigest()

    print('SHA-2 hash of stored template:', template_hash)

    ## ✅ Save record for ZKP
    save_record(positionNumber, template_hash)
    print(f'Fingerprint hash linked to position #{positionNumber} stored in {FINGER_DB}')
    
    cmd = ["./zkp_auth", "register", "-u", username, "-x", template_hash]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Error:", result.stderr)
    except Exception as e:
        print(f"Failed to execute ZKP registration: {e}")

except Exception as e:
    print('Operation failed!')
    print(f'Exception message: {e}')
    sys.exit(1)

