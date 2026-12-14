"""Public verification only. The signing identity must stay outside the builder."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii') + b'\n'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def authenticated(folder):
    # A raw public key from independently controlled configuration, never the submitted package.
    raw = bytes.fromhex(os.environ['RELEASE_REVIEW_PUBLIC_KEY'])
    require(len(raw) == 32, 'invalid reviewer key')
    data = (folder/'approval.json').read_bytes()
    signature = base64.b64decode((folder/'approval.sig').read_bytes().strip(), validate=True)
    require(len(signature) == 64, 'invalid signature size')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/'key').write_bytes(bytes.fromhex('302a300506032b6570032100') + raw)
        (root/'sig').write_bytes(signature)
        (root/'input').write_bytes(data)
        proc = subprocess.run(['openssl','pkeyutl','-verify','-pubin','-keyform','DER',
                               '-inkey',root/'key','-rawin','-in',root/'input','-sigfile',root/'sig'],
                              capture_output=True)
        require(proc.returncode == 0, 'independent signature required')
    obj = json.loads(data)
    require(encode(obj) == data and obj['schema'] == 'release-review/v1', 'noncanonical approval')
    require(type(obj['issued']) is type(obj['expires']) is int
            and obj['issued'] <= time.time() < obj['expires'] <= obj['issued']+3600, 'approval expired or not yet valid')
    for field, length in [('source',40),('previous',40),('review',64),('evidence',64)]:
        require(re.fullmatch('[0-9a-f]{%d}' % length, obj[field]), 'invalid '+field)
    return obj
