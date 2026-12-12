#!/usr/bin/env python3
"""Check official Sable stable releases without changing templates or containers.

Exit codes: 0 = successful check, 1 = check failed, 10 = update available
when --fail-on-update is supplied. Requires only Python 3.9+ standard library.
"""
import argparse
import datetime
import html
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
API = 'https://git.sable.moe/api/v1/repos/SableClient/sable-next/releases'
IMAGE = 'git.sable.moe/sableclient/sable-next'
RELEASES_URL = 'https://git.sable.moe/SableClient/sable-next/releases'
VERSION = re.compile(r'v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)')


def fetch_releases(opener=urllib.request.urlopen, page_size=100, max_pages=20):
    releases = []
    for page in range(1, max_pages + 1):
        url = f'{API}?limit={page_size}&page={page}&pre-release=false&draft=false'
        request = urllib.request.Request(url, headers={
            'Accept': 'application/json',
            'User-Agent': 'imzenreally-unraid-sable-update-check/1.0',
        })
        with opener(request, timeout=20) as response:
            body = response.read(5 * 1024 * 1024 + 1)
        if len(body) > 5 * 1024 * 1024:
            raise ValueError('Release API response exceeded size limit')
        batch = json.loads(body)
        if not isinstance(batch, list):
            raise ValueError('Release API must return a list, not an error object')
        releases.extend(batch)
        if len(batch) < page_size:
            return releases
    raise ValueError('Release pagination limit reached; refusing an incomplete check')


def latest_stable(releases):
    candidates = []
    for release in releases:
        if not isinstance(release, dict):
            raise ValueError('Invalid release record')
        if release.get('draft') is not False or release.get('prerelease') is not False:
            continue
        tag = release.get('tag_name')
        match = VERSION.fullmatch(tag) if isinstance(tag, str) else None
        if match:
            candidates.append((tuple(map(int, match.groups())), release))
    if not candidates:
        raise ValueError('No stable versioned Sable releases found')
    return max(candidates, key=lambda item: item[0])[1]


def check_template(path, releases):
    image = (ET.parse(path).getroot().findtext('Repository') or '').strip()
    prefix = IMAGE + ':'
    if not image.startswith(prefix):
        raise ValueError('Sable template must use an explicit official image version tag')
    current = image[len(prefix):]
    match = VERSION.fullmatch(current)
    if not match or current.startswith('v'):
        raise ValueError('Sable image tag must be a numeric stable version, without v')
    release = latest_stable(releases)
    latest = VERSION.fullmatch(release['tag_name'])
    assert latest is not None
    a, b = tuple(map(int, match.groups())), tuple(map(int, latest.groups()))
    status = 'update_available' if a < b else 'template_ahead' if a > b else 'current'
    return {
        'status': status,
        'current_version': current,
        'latest_version': release['tag_name'].removeprefix('v'),
        'image': image,
        'release_url': RELEASES_URL + '/tag/' + release['tag_name'],
        'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope': 'Official stable release versus template; image publication and runtime compatibility need review before upgrading.',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=ROOT / 'templates/sable.xml')
    parser.add_argument('--output', type=Path, help='Write a machine-readable JSON report')
    parser.add_argument('--fail-on-update', action='store_true', help='Exit 10 when a newer stable release exists')
    args = parser.parse_args(argv)
    try:
        report = check_template(args.template, fetch_releases())
        encoded = json.dumps(report, indent=2) + '\n'
        if args.output:
            args.output.write_text(encoded, encoding='utf-8')
        print(encoded, end='')
        summary = os.environ.get('GITHUB_STEP_SUMMARY')
        if summary:
            with open(summary, 'a', encoding='utf-8') as stream:
                stream.write(
                    f"## Sable weekly update check\n\n"
                    f"- Status: **{report['status']}**\n"
                    f"- Template: `{report['current_version']}`\n"
                    f"- Latest stable: `{report['latest_version']}`\n"
                    f"- [Upstream release]({report['release_url']})\n\n"
                    f"Check-only: no template, image, container, or server configuration was changed.\n"
                    f"{report['scope']}\n\n"
                )
        if report['status'] == 'update_available' and args.fail_on_update:
            print('New stable Sable release available; review the report before upgrading.', file=sys.stderr)
            return 10
        return 0
    except (OSError, ValueError, ET.ParseError, urllib.error.URLError) as exc:
        print(f'Sable update check FAILED: {exc}', file=sys.stderr)
        summary = os.environ.get('GITHUB_STEP_SUMMARY')
        if summary:
            with open(summary, 'a', encoding='utf-8') as stream:
                stream.write(f'## Sable update check failed\n\nNo reliable update result. Error: <code>{html.escape(str(exc))}</code>\n')
        return 1


if __name__ == '__main__':
    sys.exit(main())
