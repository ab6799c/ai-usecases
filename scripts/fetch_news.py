# -*- coding: utf-8 -*-
"""
AI用例库 · 资讯采集脚本
========================
从 data/feeds.json 配置的 RSS 源采集资讯，去重后写入 data/news.json，
供站点生成器在首页和资讯页展示。纯标准库实现。

运行方式：
    python fetch_news.py            # 采集并保存
    python fetch_news.py --limit 30 # 保留的资讯条数（默认 30）

说明：
    - 单个源失败不影响其他源，失败信息会打印并记录
    - 按链接去重，同一篇只保留一条
    - 采集结果按日期倒序排列，只保留最新的 N 条
"""

import argparse
import email.utils
import json
import os
import sys
import xml.etree.ElementTree as ET
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AIHubBot/1.0"

ATOM_NS = "{http://www.w3.org/2005/Atom}"

# 每个源最多取的最新条数，避免单个大源挤占资讯位、保证多源多样性
PER_FEED_LIMIT = 10


def load_feeds():
    with open(os.path.join(DATA_DIR, "feeds.json"), encoding="utf-8") as f:
        return json.load(f)


def parse_date(raw):
    if not raw:
        return ""
    raw = raw.strip()
    # RSS pubDate（RFC 822）
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt:
            return dt.strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        pass
    # Atom（ISO 8601）
    try:
        dt = datetime_from_iso(raw)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return ""


def datetime_from_iso(raw):
    import datetime as _dt
    text = raw.replace("Z", "+00:00")
    return _dt.datetime.fromisoformat(text)


def fetch_feed(feed):
    """抓取并解析单个 RSS/Atom 源，返回 [{title, link, source, date}]"""
    req = urllib.request.Request(feed["url"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read()
    root = ET.fromstring(raw)

    items = []
    # RSS 2.0
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        date = parse_date(item.findtext("pubDate"))
        if title and link:
            items.append({"title": title, "link": link,
                          "source": feed["name"], "date": date})
    # Atom
    if not items:
        for entry in root.iter(ATOM_NS + "entry"):
            title = (entry.findtext(ATOM_NS + "title") or "").strip()
            link_el = entry.find(ATOM_NS + "link")
            link = link_el.get("href") if link_el is not None else ""
            date = parse_date(entry.findtext(ATOM_NS + "published")
                              or entry.findtext(ATOM_NS + "updated"))
            if title and link:
                items.append({"title": title, "link": link,
                              "source": feed["name"], "date": date})
    return items


def save_news(news):
    with open(os.path.join(DATA_DIR, "news.json"), "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)


def run(limit=30):
    feeds = [f for f in load_feeds() if f.get("enabled", True)]
    collected = []
    seen_links = set()
    failed = 0

    for feed in feeds:
        try:
            items = fetch_feed(feed)[:PER_FEED_LIMIT]
            new = 0
            for it in items:
                if it["link"] in seen_links:
                    continue
                seen_links.add(it["link"])
                collected.append(it)
                new += 1
            print("[fetch_news] {} ：{} 条（新增 {}）".format(feed["name"], len(items), new))
        except Exception as e:
            failed += 1
            print("[fetch_news] {} ：采集失败 - {}".format(feed["name"], e))

    # 日期倒序排序，保留最新 limit 条
    collected.sort(key=lambda it: it["date"], reverse=True)
    news = collected[:limit]
    save_news(news)
    print("[fetch_news] 采集完成：共 {} 条，失败源 {} 个，写入 data/news.json".format(
        len(news), failed))
    return news


def main():
    parser = argparse.ArgumentParser(description="AI用例库资讯采集")
    parser.add_argument("--limit", type=int, default=30, help="保留条数（默认 30）")
    args = parser.parse_args()
    run(args.limit)


if __name__ == "__main__":
    main()
