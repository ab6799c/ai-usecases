# -*- coding: utf-8 -*-
"""
AI用例库 · 每日自动更新脚本
===========================
纯标准库实现，配合 Windows 计划任务每天自动执行。

功能：
    1. 重建站点（读取 data/ 最新 JSON，重新生成 dist/）
    2. 写入日志到 logs/daily_update.log
    3. 提供命令行快速录入新内容：

        # 新增一款工具
        python daily_update.py add-tool --name "工具名" --url "https://..." \
            --category "编程开发" --tags "标签1,标签2" --summary "一句话介绍" \
            --best-for "适合场景" [--new]

        # 新增一个用例
        python daily_update.py add-case --title "用例标题" --scenario "场景描述" \
            --tools "Kimi,豆包" --steps "步骤1；步骤2；步骤3" --takeaway "关键收获"

    4. 把站点打包检查（可选）：python daily_update.py check

日常运行（计划任务调用）：
    python daily_update.py
"""

import argparse
import datetime
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def log(msg):
    os.makedirs(LOG_DIR, exist_ok=True)
    line = "[{}] {}".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line)
    with open(os.path.join(LOG_DIR, "daily_update.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def save_json(name, data):
    with open(os.path.join(DATA_DIR, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    log("已更新数据文件：{}".format(name))


def rebuild():
    import build_site
    build_site.main()


def fetch_news():
    """采集 RSS 资讯，失败不影响主流程"""
    try:
        import fetch_news
        fetch_news.run()
    except Exception as e:
        log("资讯采集跳过：{}".format(e))


def valid_categories():
    cats = load_json("categories.json")
    return {c["name"] for c in cats}


def cmd_add_tool(args):
    cats = valid_categories()
    if args.category not in cats:
        print("错误：分类不存在。可选分类：{}".format("、".join(sorted(cats))))
        sys.exit(1)

    tools = load_json("tools.json")
    if any(t["name"] == args.name for t in tools):
        print("错误：工具「{}」已收录，不要重复添加。".format(args.name))
        sys.exit(1)

    tool_id = args.id or args.name.lower().replace(" ", "-").replace("/", "-")
    if any(t["id"] == tool_id for t in tools):
        print("错误：工具 id「{}」已存在。".format(tool_id))
        sys.exit(1)

    tools.append({
        "id": tool_id,
        "name": args.name,
        "url": args.url,
        "category": args.category,
        "tags": [t.strip() for t in args.tags.split(",") if t.strip()],
        "summary": args.summary,
        "bestFor": args.best_for,
        "featured": False,
        "isNew": bool(args.new),
    })
    save_json("tools.json", tools)
    log("新增工具：{}（{}）".format(args.name, args.category))
    rebuild()


def cmd_add_case(args):
    tools = load_json("tools.json")
    tool_names = {t["name"] for t in tools}
    unknown = [t for t in args.tools.split(",") if t.strip() and t.strip() not in tool_names]
    if unknown:
        print("提示：以下工具尚未收录，将先自动收录：{}".format("、".join(unknown)))
        for name in unknown:
            tools.append({
                "id": name.lower().replace(" ", "-"),
                "name": name,
                "url": "https://www.baidu.com/s?wd=" + name,
                "category": "对话助手",
                "tags": ["待补充"],
                "summary": "（待补充简介）",
                "bestFor": "（待补充）",
                "featured": False,
                "isNew": True,
            })
        save_json("tools.json", tools)

    cases = load_json("cases.json")
    case_id = args.id or "case-{}".format(len(cases) + 1)
    if any(c["id"] == case_id for c in cases):
        case_id = "case-{}".format(datetime.datetime.now().strftime("%m%d%H%M%S"))

    cases.append({
        "id": case_id,
        "title": args.title,
        "scenario": args.scenario,
        "tools": [t.strip() for t in args.tools.split(",") if t.strip()],
        "steps": [s.strip() for s in args.steps.split("；") if s.strip()],
        "takeaway": args.takeaway,
    })
    save_json("cases.json", cases)
    log("新增用例：{}".format(args.title))
    rebuild()


def main():
    parser = argparse.ArgumentParser(description="AI用例库每日更新脚本")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("check", help="检查数据文件完整性并重建站点")

    p_tool = sub.add_parser("add-tool", help="新增一款工具")
    p_tool.add_argument("--name", required=True, help="工具名称")
    p_tool.add_argument("--url", required=True, help="官网链接")
    p_tool.add_argument("--category", required=True, help="分类名称（须在 categories.json 中）")
    p_tool.add_argument("--tags", required=True, help="标签，逗号分隔")
    p_tool.add_argument("--summary", required=True, help="一句话简介")
    p_tool.add_argument("--best-for", required=True, help="适合场景")
    p_tool.add_argument("--id", help="工具 id（默认按名称生成）")
    p_tool.add_argument("--new", action="store_true", help="标记为新上架")
    p_tool.set_defaults(func=cmd_add_tool)

    p_case = sub.add_parser("add-case", help="新增一个用例")
    p_case.add_argument("--title", required=True, help="用例标题")
    p_case.add_argument("--scenario", required=True, help="场景描述")
    p_case.add_argument("--tools", required=True, help="用到的工具，逗号分隔")
    p_case.add_argument("--steps", required=True, help="操作步骤，分号分隔")
    p_case.add_argument("--takeaway", required=True, help="关键收获")
    p_case.add_argument("--id", help="用例 id（默认自动生成）")
    p_case.set_defaults(func=cmd_add_case)

    args = parser.parse_args()

    if args.command in (None, "check"):
        log("===== 每日更新开始 =====")
        for name in ("tools.json", "categories.json", "cases.json", "sponsors.json"):
            path = os.path.join(DATA_DIR, name)
            if not os.path.exists(path):
                log("警告：缺少数据文件 {}".format(name))
                continue
            try:
                load_json(name)
            except Exception as e:
                log("错误：{} 解析失败：{}".format(name, e))
                sys.exit(1)
        fetch_news()
        rebuild()
        n_tools = len(load_json("tools.json"))
        n_cases = len(load_json("cases.json"))
        log("===== 每日更新完成：工具 {} 款，用例 {} 个 =====".format(n_tools, n_cases))
        return

    args.func(args)


if __name__ == "__main__":
    main()
