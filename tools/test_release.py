import base64
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch
from approval import encode, sha
from release_check import check, KINDS, reserve


class Publisher(unittest.TestCase):
    def test_boundaries(self):
        for name,(component,prefix) in KINDS.items():
            with self.subTest(component=component), tempfile.TemporaryDirectory() as temp:
                root=Path(temp)
                dist=root/'dist'
                dist.mkdir()
                key=root/'fixture'
                subprocess.run(['openssl','genpkey','-algorithm','ED25519','-out',key],check=True)
                pub=subprocess.check_output(['openssl','pkey','-in',key,'-pubout','-outform','DER'])
                archive='synthetic.zip'
                (dist/archive).write_bytes(b'fixture')
                (dist/(archive+'.sha256')).write_bytes(b'synthetic')
                old=encode(dict(version='1.0.0',sha256='b'*64))
                new=encode(dict(version='1.0.1',sha256=sha(b'fixture')))
                (root/name).write_bytes(old)
                (dist/name).write_bytes(new)
                now=int(time.time())
                approval=dict(schema='release-review/v1',issued=now,expires=now+600,source='a'*40,
                    previous='b'*40,component=component,review='c'*64,evidence='d'*64,phase='pre',
                    baseline=sha(old),manifest=sha(new),previous_digest='b'*64,digest=sha(b'fixture'))
                f=dist/'approval.json'
                f.write_bytes(encode(approval))
                tags={prefix+'1.0.0'}
                def verify():
                    check(root,name,archive,tags)
                with patch.dict(os.environ,WP_SOURCE_LOCK="a"*40,RELEASE_REVIEW_PUBLIC_KEY=pub[-32:].hex()):
                    with self.assertRaisesRegex(ValueError,'inventory'):
                        verify()
                    sig=subprocess.check_output(['openssl','pkeyutl','-sign','-rawin','-inkey',key,'-in',f])
                    (dist/'approval.sig').write_bytes(base64.b64encode(sig))
                    verify()
                    with patch.dict(os.environ,WP_SOURCE_LOCK='e'*40):
                        with self.assertRaisesRegex(ValueError,'source lock'):
                            verify()
                    (dist/'extra.zip').write_bytes(b'wrong')
                    with self.assertRaisesRegex(ValueError,'inventory'):
                        verify()
                    (dist/'extra.zip').unlink()
                    tags.add(prefix+'1.0.1')
                    with self.assertRaisesRegex(ValueError,'stale baseline'):
                        verify()
                    tags.remove(prefix+'1.0.1')
                    (dist/archive).write_bytes(b'other')
                    with self.assertRaisesRegex(ValueError,'artifact binding'):
                        verify()
                    f.write_bytes(encode(dict(approval,digest=sha(b'other'))))
                    with self.assertRaisesRegex(ValueError,'signature'):
                        verify()

    def test_reserve_once(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Lock
        source = 'a'*40
        ref = 'refs/tags/v5.0.0'
        created = set()
        lock = Lock()

        def create(args, **kwargs):
            self.assertIn('POST', args)
            self.assertIn('ref='+ref, args)
            self.assertIn('sha='+source, args)
            with lock:
                if ref in created:
                    raise subprocess.CalledProcessError(1,args)
                created.add(ref)
            return encode(dict(ref=ref,object=dict(type='commit',sha=source)))

        def attempt(_):
            try:
                reserve('v5.0.0',source)
                return True
            except subprocess.CalledProcessError:
                return False

        with patch('release_check.subprocess.check_output',side_effect=create):
            with ThreadPoolExecutor(2) as pool:
                self.assertEqual(sum(pool.map(attempt,range(2))),1)
            self.assertFalse(attempt(3))
        with patch('release_check.subprocess.check_output',side_effect=TimeoutError) as api:
            with self.assertRaises(TimeoutError):
                reserve('v5.0.0',source)
            api.assert_called_once()
        with patch('release_check.subprocess.check_output',return_value=encode(
                dict(ref=ref,object=dict(type='commit',sha='b'*40)))):
            with self.assertRaisesRegex(ValueError,'unconfirmed'):
                reserve('v5.0.0',source)

    def test_order(self):
        workflow=(Path(__file__).resolve().parents[1]/'.github/workflows/publish.yml').read_text()
        self.assertEqual(workflow.count('gh release create'),1)
        self.assertLess(workflow.index('python3 -E -s tools/release_check.py'),workflow.index('gh release create'))
        self.assertIn('release_check.py --reserve',workflow)
        self.assertIn('--verify-tag',workflow)
        self.assertNotIn('continue-on-error',workflow)
