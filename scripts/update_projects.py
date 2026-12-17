#!/usr/bin/env python3
"""Regenerate the public repository catalogue in the bobbyzu profile README."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = 'bobbyzu'
README = Path(__file__).resolve().parents[1] / 'README.md'
START = '<!-- ARCHE_PROJECTS_START -->'
END = '<!-- ARCHE_PROJECTS_END -->'
DESCRIPTIONS = {
    'TALC-O-MATIC': 'Experimental lightweight static-site generator with retro BBS styling.',
    'sentinelle-arche': 'Linux UDP socket-loss monitoring with a KDE Plasma 6 status widget; observation, not protection.',
    'nanuk-open-kitchen': 'Open culinary notes and recipes-in-progress (CC BY-SA 4.0).',
    'arche-battery-modes': 'Auditable laptop battery modes for compatible Linux hardware.',
    'chatgpt-desktop-atelier-debian-kde': 'Reversible Debian KDE configuration for supervised Codex shell workflows.',
    'claude-sandbox-workshop': 'Experimental Claude Code workshop setup, verification and rollback.',
    'retour-vers-le-bbs': 'Dial-up nostalgia, modem recordings, Hayes commands and Telnet.',
    'le-projet-qui-n-existe-pas': 'Geometric synthesizer concept; not yet implemented.',
    'la-nef-alpha01': 'La Nef alpha01 — experimental KDE/Linux project.',
    'rotation-philips-plasma6': 'Plasma 6 screen-rotation widget; tested on Gibus-7B and X270.',
}

def tidy(value):
    return ' '.join((value or '').replace('|', '&#124;').replace('\n', ' ').split())

def get_public_repositories():
    headers = {'Accept':'application/vnd.github+json', 'User-Agent':'arche-project-catalogue'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = f'Bearer {token}'
    items = []
    for page in range(1,21):
        url=f'https://api.github.com/users/{OWNER}/repos?type=public&per_page=100&page={page}'
        with urlopen(Request(url,headers=headers),timeout=30) as resp:
            batch=json.load(resp)
        if not isinstance(batch,list):
            raise RuntimeError('Unexpected GitHub response')
        items.extend(batch)
        if len(batch)<100:
            break
    else:
        raise RuntimeError('Too many pages, not publishing incomplete inventory')
    return sorted((r for r in items if not r.get('private') and not r.get('archived') and r.get('name') != OWNER and not r.get('fork')),key=lambda r:r['name'].casefold())

def main():
    original=README.read_text(encoding='utf-8')
    if original.count(START)!=1 or original.count(END)!=1 or original.index(START)>original.index(END):
        raise RuntimeError('Profile README markers missing/invalid; no change made')
    repos=get_public_repositories()
    rows=['| Project | What you\'ll find |','| :-- | :-- |']
    for r in repos:
        name=r['name']
        label=tidy(name)
        description=tidy(DESCRIPTIONS.get(name) or r.get('description') or 'Public repository — see its README for details.')
        rows.append(f"| **[{label}]({r['html_url']})** | {description} |")
    begin=original.index(START)+len(START)
    end=original.index(END)
    updated=original[:begin]+'\n\n'+'\n'.join(rows)+'\n\n'+original[end:]
    if original!=updated:
        README.write_text(updated,encoding='utf-8')
        print(f'Catalogue updated: {len(repos)} public repositories')
    else:
        print(f'Catalogue unchanged: {len(repos)} public repositories')
if __name__=='__main__':
    main()
