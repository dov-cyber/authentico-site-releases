"""Validate the detached release approval at the publishing boundary."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
from approval import authenticated, require, sha

KINDS = {'update.json':('site','v'), 'theme-update.json':('theme','theme-v'),
         'schema-update.json':('schema','schema-v')}


def version(value):
    require(re.fullmatch(r'(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}', value), 'invalid version')
    return tuple(map(int, value.split('.')))


def check(root, manifest, archive, tags):
    component, prefix = KINDS[manifest]
    dist = root/'dist'
    require(all(p.is_file() and not p.is_symlink() for p in dist.iterdir()), 'unexpected entry')
    names = {p.name for p in dist.iterdir()}
    expected = {manifest, archive, archive+'.sha256', 'approval.json', 'approval.sig'}
    require(names - {'NOTES.md'} == expected, 'unexpected release inventory')
    signed = authenticated(dist)
    require(os.environ['WP_SOURCE_LOCK'] == signed['source'], 'source lock missing or moved')
    old = (root/manifest).read_bytes()
    new = (dist/manifest).read_bytes()
    current, candidate = json.loads(old), json.loads(new)
    require(signed['phase']=='pre' and signed['component']==component, 'wrong approval target')
    require(signed['baseline']==sha(old) and signed['manifest']==sha(new)
            and signed['previous_digest']==current['sha256']
            and signed['digest']==candidate['sha256']==sha((dist/archive).read_bytes()), 'artifact binding')
    last = version(current['version'])
    require(version(candidate['version']) > last, 'version must increase')
    require(prefix+current['version'] in tags, 'missing baseline')
    for tag in tags:
        if tag.startswith(prefix):
            require(version(tag[len(prefix):]) <= last, 'stale baseline or existing tag')


if __name__ == '__main__':
    manifest, archive, source = sys.argv[1:]
    def remote(*args):
        return subprocess.check_output(['git','ls-remote','--exit-code','--refs','origin',*args],text=True)
    tags = {row.split('refs/tags/')[1] for row in remote('refs/tags/*').splitlines()}
    check(Path('.'), manifest, archive, tags)
    require(remote('refs/heads/main').split() == [source,'refs/heads/main'], 'release main moved')
