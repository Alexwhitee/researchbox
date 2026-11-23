"""Search the local Zotero library through the Zotero 7 Local API (Zotero must be running
with "Allow other applications on this computer to communicate with Zotero" enabled).

Exit codes: 0 ok (possibly empty list), 1 Zotero unreachable / request failed, 2 bad usage.
"""
import argparse
import sys
import json
import os

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zotero_http import ZoteroHTTPError, get_json


def expand_keywords(query, also=None):
    """Query plus user-supplied alternative terms (synonyms, Chinese/English equivalents)."""
    terms = [query]
    for t in also or []:
        if t and t not in terms:
            terms.append(t)
    return terms


def _build_headers(api_key: str | None) -> dict:
    if not api_key:
        return {}
    # Zotero Local API commonly accepts Zotero-API-Key; some setups also accept Authorization: Bearer
    return {
        'Zotero-API-Key': api_key,
        'Authorization': f'Bearer {api_key}',
        # Required for requests that otherwise look like browser traffic (DNS rebinding protection)
        'zotero-allowed-request': '1',
    }


class ZoteroUnavailable(RuntimeError):
    pass


def search_zotero(query, base_url='http://localhost:23119/api/', user_id='0', api_key=None, also=None, limit=20):
    """执行Zotero本地库搜索（Zotero Local API）"""
    base_url = base_url.rstrip('/') + '/'
    headers = _build_headers(api_key)
    api_url = f'{base_url}users/{user_id}/items'

    queries = expand_keywords(query, also)
    failures = []
    all_results = []
    seen_ids = set()

    for q in queries:
        params = {'q': q, 'format': 'json', 'limit': limit}
        try:
            results = parse_results(get_json(api_url, headers=headers, params=params, timeout=10))

            for result in results:
                if result['key'] not in seen_ids:
                    seen_ids.add(result['key'])
                    all_results.append(result)
        except ZoteroHTTPError as e:
            print(f"搜索'{q}'时出错: {str(e)}", file=sys.stderr)
            failures.append(q)
            continue

    if len(failures) == len(queries):
        raise ZoteroUnavailable(
            "无法连接 Zotero 本地 API（" + base_url + "）。请确认：Zotero 7 正在运行；"
            "设置 > 高级 中已勾选“允许此计算机上的其他应用程序与 Zotero 通信”；"
            "必要时用 --api-key 或环境变量 ZOTERO_LOCAL_API_KEY。没有 Zotero 时请改用 search_bib.py 检索导出的 .bib。"
        )
    return all_results[:limit]


def _creator_name(c):
    if c.get('name'):
        return c['name']
    parts = [c.get('lastName', ''), c.get('firstName', '')]
    return ', '.join(x for x in parts if x) or 'Unknown Author'


def parse_results(results):
    """解析API响应，提取文献元数据"""
    parsed = []
    for item in results:
        data = item.get('data', {})
        parsed.append({
            'key': data.get('key') or data.get('id'),
            'title': data.get('title', '无标题'),
            'authors': [_creator_name(author) for author in data.get('creators', [])],
            'publication': data.get('publicationTitle', '未知期刊'),
            'year': data.get('date', '未知年份'),
            'abstract': data.get('abstractNote', ''),
            'doi': data.get('DOI', ''),
            'item_type': data.get('itemType', 'unknown')
        })
    return parsed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Zotero文献检索工具')
    parser.add_argument('-q', '--query', required=True, help='搜索关键词')
    parser.add_argument('--also', action='append', default=[], help='附加检索词（同义词/中英文对应），可重复')
    parser.add_argument('-l', '--limit', type=int, default=20, help='返回结果数量限制')
    parser.add_argument('--base-url', default='http://localhost:23119/api/', help='Zotero Local API地址')
    parser.add_argument('--user-id', default='0', help='用户库ID（Local API通常为0）')
    parser.add_argument('--api-key', default=None, help='Zotero Local API key（也可用环境变量ZOTERO_LOCAL_API_KEY/ZOTERO_API_KEY）')
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get('ZOTERO_LOCAL_API_KEY') or os.environ.get('ZOTERO_API_KEY')
    try:
        results = search_zotero(
            args.query,
            base_url=args.base_url,
            user_id=args.user_id,
            api_key=api_key,
            also=args.also,
            limit=args.limit,
        )
    except ZoteroUnavailable as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(results, ensure_ascii=False, indent=2))
