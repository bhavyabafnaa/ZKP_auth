#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ZKP-ready fingerprint verification script.
Matches finger, retrieves stored hash for that template from finger_records.json,
and prints the hash for cryptographic use (without recomputation).
"""

import sys
import subprocess
import json
from pyfingerprint.pyfingerprint import PyFingerprint

FINGER_DB = 'finger_records.json'

if len(sys.argv) > 1:
    username = sys.argv[1]
else:
    username = "unknown"

def load_record(position):
    try:
        with open(FINGER_DB, 'r') as f:
            data = json.load(f)
        return data.get(str(position))
    except FileNotFoundError:
        print('No fingerprint record database found!')
        return None

try:
    f = PyFingerprint('/dev/ttyAMA0', 57600, 0xFFFFFFFF, 0x00000000)
    if f.verifyPassword() is False:
        raise ValueError('The given fingerprint sensor password is wrong!')
except Exception as e:
    print('The fingerprint sensor could not be initialized!')
    print('Exception message:', e)
    sys.exit(1)

print(f'Currently used templates: {f.getTemplateCount()}/{f.getStorageCapacity()}')

try:
    print('Waiting for finger...')
    while f.readImage() is False:
        pass

    f.convertImage(0x01)
    result = f.searchTemplate()

    positionNumber = result[0]
    accuracyScore = result[1]

    if positionNumber == -1:
        print('No match found!')
        sys.exit(0)
    else:
        print(f'Found template at position #{positionNumber}')
        print(f'Accuracy score: {accuracyScore}')

    ## ✅ Retrieve stored hash instead of recomputing
    stored_hash = load_record(positionNumber)
    if stored_hash:
        print('✅ Fingerprint verified.')
        print('Linked cryptographic identity (stored hash):', stored_hash)
        cmd = ["./zkp_auth", "login", "-u", username, "-x", stored_hash]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print("Error:", result.stderr)
        except Exception as e:
            print(f"Failed to execute ZKP registration: {e}")

        # This hash can now be used as input to your ZKP proof.
    else:
        print('⚠️ No stored hash found for this template position!')

except Exception as e:
    print('Operation failed!')
    print('Exception message:', e)
    sys.exit(1)
