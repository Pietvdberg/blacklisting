#!/usr/bin/env python3
"""Refresh the Samsung-exempt hosts list from a single upstream commit."""
import ipaddress
import json
import re
import sys
import urllib.request
from pathlib import Path

API = 'https://api.github.com/repos/StevenBlack/hosts/commits/master'
RAW = 'https://raw.githubusercontent.com/StevenBlack/hosts/{}/hosts'
ROOT = Path(__file__).resolve().parent.parent


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'samsung-tv-hosts-refresh', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def build(data, sha):
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        raise ValueError('Invalid upstream commit SHA')
    text = data.decode('utf-8')
    lines = text.splitlines(keepends=True)
    if not lines or not lines[0].startswith('# Title: StevenBlack/hosts'):
        raise ValueError('Unexpected upstream hosts format')
    result = []
    total = excluded = 0
    for line in lines:
        content, sep, comment = line.partition('#')
        fields = content.split()
        if not fields:
            result.append(line)
            continue
        if len(fields) < 2:
            raise ValueError('Invalid hosts record')
        ipaddress.ip_address(fields[0].split('%', 1)[0])
        kept = [hostname for hostname in fields[1:] if 'samsung' not in hostname.lower()]
        total += len(fields) - 1
        excluded += len(fields) - 1 - len(kept)
        if len(kept) == len(fields) - 1:
            result.append(line)
        elif kept:
            result.append(' '.join([fields[0], *kept]) + ((' #' + comment.rstrip('\n')) if sep else '') + '\n')
    if total < 50000 or not 1 <= excluded <= 5000:
        raise ValueError(f'Unexpected record counts: total={total}, excluded={excluded}')
    result.insert(1, f'# Local Samsung TV exception: omitted {excluded} hostnames containing "samsung".\n# Upstream commit: {sha}\n')
    return ''.join(result)


def main():
    commit = json.loads(fetch(API))['sha']
    output = build(fetch(RAW.format(commit)), commit)
    path = ROOT / 'hosts'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(output, encoding='utf-8')
    temporary.replace(path)
    print(f'Refreshed hosts from {commit}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        print(f'Refresh failed: {exc}', file=sys.stderr)
        sys.exit(1)
