#!/usr/bin/env python3
"""
Regenerate data/*.json from WxGroupReport-style HTML files.

Usage:
  python3 scripts/generate_site.py ./source ./data

Expected filenames:
  麦田精选第1期.html
  麦田精选第1期.png

Dependency:
  pip install beautifulsoup4

Output:
  data/index.json   — [{id, number}, ...]
  data/issue-N.json  — one file per issue
"""
from pathlib import Path
from bs4 import BeautifulSoup
import json, re, sys

def parse(src: Path):
    issues = []
    files = sorted(src.glob('*.html'), key=lambda x: int(re.search(r'第(\d+)期', x.name).group(1)) if re.search(r'第(\d+)期', x.name) else 9999)
    for p in files:
        m = re.search(r'第(\d+)期', p.name)
        if not m:
            continue
        n = int(m.group(1))
        soup = BeautifulSoup(p.read_text('utf-8', errors='ignore'), 'html.parser')
        stats = []
        for stat in soup.select('.stat'):
            label = stat.select_one('.stat-label')
            value = stat.select_one('.stat-value')
            stats.append({'label': label.get_text(' ', strip=True) if label else '', 'value': value.get_text(' ', strip=True) if value else ''})
        ranks = []
        for i, row in enumerate(soup.select('.rank-row'), 1):
            ranks.append({
                'rank': i,
                'medal': row.select_one('.rank-medal').get_text(' ', strip=True) if row.select_one('.rank-medal') else str(i),
                'name': row.select_one('.rank-name').get_text(' ', strip=True) if row.select_one('.rank-name') else '',
                'score': row.select_one('.rank-score').get_text(' ', strip=True) if row.select_one('.rank-score') else ''
            })
        topics = []
        look_card = next((card for card in soup.select('.card') if card.select_one('.card-title') and '看点' in card.select_one('.card-title').get_text()), None)
        if look_card:
            current = None
            for child in look_card.children:
                if not getattr(child, 'get', None):
                    continue
                classes = child.get('class', [])
                if 'topic-head' in classes:
                    bar = child.select_one('.topic-bar')
                    color = '#d97706'
                    if bar and bar.get('style'):
                        mm = re.search(r'background\s*:\s*([^;]+)', bar.get('style'))
                        if mm: color = mm.group(1).strip()
                    current = {'name': child.select_one('.topic-title').get_text(' ', strip=True), 'color': color, 'items': []}
                    topics.append(current)
                elif current and 'group' in classes:
                    for item in child.select(':scope > .item'):
                        link = item.select_one('a')
                        current['items'].append({
                            'type': 'link' if link and link.get('href') else 'text',
                            'title': item.select_one('.title-inline').get_text(' ', strip=True) if item.select_one('.title-inline') else item.get_text(' ', strip=True),
                            'author': item.select_one('.author-inline').get_text(' ', strip=True) if item.select_one('.author-inline') else '',
                            'url': link.get('href') if link and link.get('href') else ''
                        })
                elif current and 'insight-list' in classes:
                    for item in child.select(':scope > .insight-item'):
                        current['items'].append({
                            'type': 'insight',
                            'title': item.select_one('.item-title').get_text(' ', strip=True) if item.select_one('.item-title') else item.get_text(' ', strip=True),
                            'author': item.select_one('.item-author').get_text(' ', strip=True) if item.select_one('.item-author') else '',
                            'url': ''
                        })
        issues.append({
            'id': f'issue-{n}',
            'number': n,
            'issueText': soup.select_one('.issue').get_text(' ', strip=True) if soup.select_one('.issue') else f'第 {n} 期',
            'title': '麦田精选',
            'period': soup.select_one('.period').get_text(' ', strip=True) if soup.select_one('.period') else '',
            'stats': stats,
            'ranks': ranks,
            'topics': topics,
            'image': f'assets/issue-{n}.png',
            'sourceHtml': f'assets/issue-{n}-source.html',
            'itemCount': sum(len(t['items']) for t in topics),
            'topicCount': len(topics)
        })
    return issues

if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('./source')
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('./data')
    out_dir.mkdir(parents=True, exist_ok=True)
    issues = parse(src)
    index = []
    for issue in issues:
        issue_file = out_dir / f"{issue['id']}.json"
        issue_file.write_text(json.dumps(issue, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Wrote {issue_file}')
        index.append({'id': issue['id'], 'number': issue['number']})
    index_file = out_dir / 'index.json'
    index_file.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Wrote {index_file}')
