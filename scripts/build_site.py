# -*- coding: utf-8 -*-
"""
AI用例库 · 静态站点生成器
=========================
读取 data/ 下的 JSON 数据，生成纯静态站点到 dist/。
仅依赖 Python 标准库，运行方式：

    python build_site.py

生成的页面：
    index.html          首页（分类导航、热门标签、精选工具、新上架、用例、资讯、赞助位）
    categories.html     分类总览
    category/<slug>.html  各分类工具列表
    tools/<id>.html     工具详情
    cases.html          用例总览
    cases/<id>.html     用例详情
    tags.html           标签总览
    tag/<标签>.html     标签聚合页（SEO 长尾）
    news.html           资讯总览
    submit.html         提交工具页
    sponsor.html        赞助合作页
    sitemap.xml / robots.txt / llms.txt

域名通过环境变量 AIHUB_SITE_URL 配置（用于 sitemap、llms.txt、OG 标签和结构化数据）。
"""

import datetime
import html
import json
import os
import re
from urllib.parse import quote

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DIST_DIR = os.path.join(BASE_DIR, "dist")

SITE_URL = os.environ.get("AIHUB_SITE_URL", "https://aihub.example.com").rstrip("/")

# 站点部署在子路径时（如 GitHub Pages 的 /ai-usecases/），静态资源与站内链接用相对路径。
BASE_PATH = os.environ.get("AIHUB_BASE_PATH", "/").strip("/")
if BASE_PATH:
    BASE_PATH = "/" + BASE_PATH
SITE_NAME = "AI用例库"
SITE_SLOGAN = "什么场景，用什么工具，怎么用 —— 每天更新的 AI 工具与实战用例导航"


def load_json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def load_json_optional(name):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def esc(text):
    return html.escape(str(text), quote=True)


def cat_url(slug):
    return "/category/{}.html".format(slug)


def tool_url(tool_id):
    return "/tools/{}.html".format(tool_id)


def case_url(case_id):
    return "/cases/{}.html".format(case_id)


def tag_url(tag):
    return "/tag/{}.html".format(tag)


# ---------------------------------------------------------------------------
# 样式与脚本
# ---------------------------------------------------------------------------

CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
:root {
  --accent: #6366f1;
  --accent-dark: #4f46e5;
  --bg: #f6f7fb;
  --card: #ffffff;
  --text: #1f2430;
  --muted: #6b7280;
  --border: #e6e8f0;
  --radius: 14px;
}
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.7;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.container { max-width: 1100px; margin: 0 auto; padding: 0 20px; }

.site-header {
  position: sticky; top: 0; z-index: 10;
  background: rgba(255,255,255,0.88);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}
.header-inner { display: flex; align-items: center; height: 60px; gap: 28px; }
.logo { font-size: 20px; font-weight: 800; color: var(--text); white-space: nowrap; }
.logo:hover { text-decoration: none; }
.nav { display: flex; gap: 22px; margin-left: auto; flex-wrap: wrap; }
.nav a { color: var(--muted); font-size: 15px; font-weight: 600; }
.nav a:hover { color: var(--accent); text-decoration: none; }

main.container { padding-top: 32px; padding-bottom: 56px; }

/* 首页 hero */
.hero {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 55%, #9333ea 100%);
  color: #fff; border-radius: 20px; padding: 48px 40px; margin-bottom: 36px;
}
.hero h1 { font-size: 34px; line-height: 1.35; margin-bottom: 12px; }
.hero p { font-size: 16px; opacity: 0.92; max-width: 620px; margin-bottom: 24px; }
.hero-search { display: flex; gap: 10px; max-width: 560px; }
.hero-search input {
  flex: 1; border: none; border-radius: 10px; padding: 12px 16px;
  font-size: 15px; outline: none;
}
.hero-search button {
  border: none; border-radius: 10px; padding: 0 22px; font-size: 15px;
  font-weight: 700; background: #fff; color: var(--accent-dark); cursor: pointer;
}
.hero-stats { display: flex; gap: 26px; margin-top: 22px; font-size: 14px; opacity: 0.95; }
.hero-stats b { font-size: 20px; display: block; }

section { margin-bottom: 44px; }
.section-title { font-size: 22px; font-weight: 800; margin-bottom: 6px; }
.section-sub { color: var(--muted); font-size: 14px; margin-bottom: 18px; }
.search-empty {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 26px; text-align: center; color: var(--muted); font-size: 14px;
}

/* 分类卡片 */
.cat-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 16px; }
.cat-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 20px; color: var(--text); transition: transform .15s, box-shadow .15s;
}
.cat-card:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(99,102,241,.12); text-decoration: none; }
.cat-card .cat-icon { font-size: 26px; }
.cat-card h3 { font-size: 16px; margin: 8px 0 4px; }
.cat-card p { font-size: 13px; color: var(--muted); }
.cat-count { display: inline-block; font-size: 12px; color: var(--accent); font-weight: 700; margin-top: 8px; }

/* 热门标签 */
.tag-cloud { display: flex; flex-wrap: wrap; gap: 10px; }
.tag-chip {
  display: inline-block; background: var(--card); border: 1px solid var(--border);
  border-radius: 999px; padding: 7px 16px; font-size: 14px; color: var(--text);
  transition: all .15s;
}
.tag-chip:hover { border-color: var(--accent); color: var(--accent); background: #eef0fe; text-decoration: none; }
.tag-chip .tc-count { color: var(--muted); font-size: 12px; margin-left: 4px; }

/* 工具卡片 */
.tool-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.tool-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 20px; display: flex; flex-direction: column; gap: 10px;
}
.tool-card-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.tool-card h3 { font-size: 16px; }
.tool-card h3 a { color: var(--text); }
.tool-card p { font-size: 14px; color: var(--muted); flex: 1; }
.tool-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.tag {
  font-size: 12px; background: #eef0fe; color: var(--accent-dark);
  border-radius: 999px; padding: 3px 10px;
}
.tag-link { cursor: pointer; }
.badge {
  font-size: 11px; font-weight: 700; border-radius: 6px; padding: 2px 8px; white-space: nowrap;
}
.badge-new { background: #dcfce7; color: #16a34a; }
.badge-feat { background: #fef3c7; color: #d97706; }
.btn {
  display: inline-block; border-radius: 9px; padding: 9px 18px; font-size: 14px;
  font-weight: 700; border: 1px solid var(--accent); color: var(--accent);
  align-self: flex-start;
}
.btn:hover { background: var(--accent); color: #fff; text-decoration: none; }
.btn-primary { background: var(--accent); color: #fff; }
.btn-primary:hover { background: var(--accent-dark); color: #fff; }
.btn-lg { padding: 13px 28px; font-size: 15px; }

/* 用例卡片 */
.case-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.case-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 20px; color: var(--text); display: flex; flex-direction: column; gap: 10px;
}
.case-card:hover { box-shadow: 0 8px 24px rgba(99,102,241,.12); text-decoration: none; }
.case-card h3 { font-size: 16px; }
.case-card .scenario { font-size: 13.5px; color: var(--muted); flex: 1; }
.case-card .case-tools { font-size: 12.5px; color: var(--accent-dark); font-weight: 600; }

/* 资讯 */
.news-list { display: grid; gap: 10px; }
.news-item {
  background: var(--card); border: 1px solid var(--border); border-radius: 10px;
  padding: 14px 18px; display: flex; align-items: center; gap: 14px;
}
.news-item a { color: var(--text); font-size: 14.5px; font-weight: 600; flex: 1; }
.news-item a:hover { color: var(--accent); }
.news-source {
  font-size: 12px; font-weight: 700; color: var(--accent);
  background: #eef0fe; border-radius: 6px; padding: 3px 10px; white-space: nowrap;
}
.news-date { font-size: 12px; color: var(--muted); white-space: nowrap; }

/* 页面头部与面包屑 */
.page-head { margin-bottom: 26px; }
.page-head h1 { font-size: 28px; }
.page-head p { color: var(--muted); margin-top: 6px; }
.crumbs { font-size: 13px; color: var(--muted); margin-bottom: 18px; }

/* 详情页 */
.detail-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 28px; margin-bottom: 24px;
}
.detail-card h1 { font-size: 26px; margin-bottom: 12px; }
.detail-meta { color: var(--muted); font-size: 14px; margin-bottom: 14px; }
.detail-block { margin-top: 18px; }
.detail-block h2 { font-size: 17px; margin-bottom: 8px; }
.detail-block p, .detail-block li { font-size: 14.5px; color: #374151; }
.detail-block ol { padding-left: 20px; }
.detail-block li { margin-bottom: 6px; }
.takeaway {
  background: #eef0fe; border-radius: 10px; padding: 14px 18px; margin-top: 20px;
  font-size: 14.5px; color: var(--accent-dark);
}
.takeaway b { display: block; margin-bottom: 4px; }
.case-tools-list { display: flex; flex-wrap: wrap; gap: 10px; }

/* 提交表单 */
.submit-form { max-width: 640px; }
.form-row { margin-bottom: 18px; }
.form-row label { display: block; font-size: 14px; font-weight: 700; margin-bottom: 6px; }
.form-row label .req { color: #dc2626; }
.form-row input, .form-row select, .form-row textarea {
  width: 100%; border: 1px solid var(--border); border-radius: 9px;
  padding: 11px 14px; font-size: 14px; font-family: inherit; outline: none; background: #fff;
}
.form-row input:focus, .form-row select:focus, .form-row textarea:focus { border-color: var(--accent); }
.form-row textarea { resize: vertical; min-height: 90px; }
.form-tip { font-size: 13px; color: var(--muted); margin-top: 10px; }

/* 订阅区 */
.newsletter {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 30px; text-align: center;
}
.newsletter h2 { font-size: 20px; margin-bottom: 8px; }
.newsletter p { color: var(--muted); font-size: 14px; margin-bottom: 16px; }
.newsletter form { display: flex; gap: 10px; justify-content: center; max-width: 480px; margin: 0 auto; }
.newsletter input {
  flex: 1; border: 1px solid var(--border); border-radius: 9px; padding: 11px 14px;
  font-size: 14px; outline: none;
}
.newsletter input:focus { border-color: var(--accent); }
.newsletter button {
  border: none; border-radius: 9px; padding: 0 22px; font-size: 14px; font-weight: 700;
  background: var(--accent); color: #fff; cursor: pointer;
}
.form-msg { font-size: 13px; margin-top: 10px; min-height: 18px; }
.form-msg.ok { color: #16a34a; }

/* 赞助区 */
.sponsor-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
.sponsor-card {
  background: var(--card); border: 1px dashed var(--accent); border-radius: var(--radius);
  padding: 20px;
}
.sponsor-card h3 { font-size: 15px; }
.sponsor-price { font-size: 20px; font-weight: 800; color: var(--accent); margin: 6px 0; }
.sponsor-card p { font-size: 13.5px; color: var(--muted); }
.sponsor-status { font-size: 12px; font-weight: 700; color: #d97706; }

table.price-table { width: 100%; border-collapse: collapse; background: var(--card); border-radius: var(--radius); overflow: hidden; }
table.price-table th, table.price-table td { padding: 12px 14px; border-bottom: 1px solid var(--border); text-align: left; font-size: 14px; }
table.price-table th { background: #f0f1fb; }

/* 收款方式 */
.pay-card { border-style: solid; }
.pay-contact {
  margin-top: 10px; padding: 8px 10px; border-radius: 8px;
  background: #f6f7ff; color: var(--text); font-size: 13.5px; word-break: break-all;
}
.pay-steps { margin: 0; padding-left: 0; list-style: none; }
.pay-steps li {
  background: var(--card); border: 1px solid var(--border); border-radius: 10px;
  padding: 12px 16px; margin-bottom: 10px; font-size: 14px;
}
.pay-refund { margin-top: 12px; font-size: 13px; color: var(--muted); }

/* 1 元支持区 */
.tip-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 20px 22px; display: flex; flex-wrap: wrap; gap: 16px; align-items: center;
  justify-content: space-between;
}
.tip-card .tip-text h3 { font-size: 16px; margin: 0 0 4px; }
.tip-card .tip-text p { font-size: 13.5px; color: var(--muted); margin: 0; }
.tip-amount { font-size: 22px; font-weight: 800; color: var(--accent); }

/* 页脚 */
.site-footer {
  border-top: 1px solid var(--border); background: #fff; padding: 26px 0;
  color: var(--muted); font-size: 13.5px;
}
.site-footer .footer-links { margin-top: 6px; }

/* 响应式 */
@media (max-width: 720px) {
  .hero { padding: 32px 22px; }
  .hero h1 { font-size: 26px; }
  .header-inner { gap: 14px; }
  .nav { gap: 14px; }
  .nav a { font-size: 14px; }
  .hero-search { flex-direction: column; }
  .hero-search button { padding: 12px; }
  .newsletter form { flex-direction: column; }
}
"""

JS = """
// 首页搜索：按关键词过滤工具卡片和用例卡片，无结果时给出提示
(function () {
  var input = document.getElementById("hero-search-input");
  if (!input) return;
  var cards = document.querySelectorAll(".filterable");
  var empty = document.getElementById("search-empty");
  input.addEventListener("input", function () {
    var q = input.value.trim().toLowerCase();
    var visible = 0;
    cards.forEach(function (card) {
      var kw = (card.getAttribute("data-keywords") || "").toLowerCase();
      var show = q === "" || kw.indexOf(q) !== -1;
      card.style.display = show ? "" : "none";
      if (show) visible++;
    });
    if (empty) empty.hidden = q === "" || visible > 0;
  });
})();

// 订阅表单（演示模式：存到 localStorage，上线前接邮件服务）
(function () {
  var form = document.getElementById("newsletter-form");
  if (!form) return;
  var msg = document.getElementById("newsletter-msg");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var email = form.querySelector("input").value.trim();
    if (!email) return;
    var list = JSON.parse(localStorage.getItem("aihub_subscribers") || "[]");
    if (list.indexOf(email) === -1) list.push(email);
    localStorage.setItem("aihub_subscribers", JSON.stringify(list));
    msg.textContent = "订阅成功！上线后我们会第一时间通知你。";
    msg.className = "form-msg ok";
    form.reset();
  });
})();

// 提交工具表单：拼装邮件内容，唤起邮件客户端发送
(function () {
  var form = document.getElementById("submit-tool-form");
  if (!form) return;
  var msg = document.getElementById("submit-msg");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var data = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (el.name) data[el.name] = el.value.trim();
    });
    if (!data.name || !data.url || !data.contact) {
      msg.textContent = "请填写工具名称、官网链接和联系方式。";
      msg.className = "form-msg";
      return;
    }
    var body = "工具名称：" + data.name + "\\n"
      + "官网链接：" + data.url + "\\n"
      + "分类：" + (data.category || "未指定") + "\\n"
      + "一句话简介：" + data.summary + "\\n"
      + "联系方式：" + data.contact + "\\n\\n"
      + "（提交即同意本站收录，本站保留审核权）";
    var subject = "AI用例库 工具提交：" + data.name;
    msg.textContent = "正在唤起邮件客户端，发送后即完成提交……";
    msg.className = "form-msg ok";
    window.location = "mailto:" + window.__AIHUB_SUBMIT_EMAIL
      + "?subject=" + encodeURIComponent(subject)
      + "&body=" + encodeURIComponent(body);
  });
})();
"""


# ---------------------------------------------------------------------------
# HTML 片段
# ---------------------------------------------------------------------------

def tool_card(tool, keywords=None):
    badges = ""
    if tool.get("isNew"):
        badges += '<span class="badge badge-new">新</span>'
    if tool.get("featured"):
        badges += '<span class="badge badge-feat">精选</span>'
    if keywords is None:
        keywords = tool["name"] + " " + tool["category"] + " " + " ".join(tool["tags"]) + " " + tool["summary"]
    kw = keywords
    tags = "".join('<a class="tag tag-link" href="{}">{}</a>'.format(tag_url(t), esc(t))
                   for t in tool["tags"])
    return """
<div class="tool-card filterable" data-keywords="{kw}">
  <div class="tool-card-top"><h3><a href="{url}">{name}</a></h3>{badges}</div>
  <p>{summary}</p>
  <div class="tool-tags">{tags}</div>
  <a class="btn" href="{href}" target="_blank" rel="noopener">前往使用 →</a>
</div>""".format(
        kw=esc(kw), url=tool_url(tool["id"]), name=esc(tool["name"]),
        badges=badges, summary=esc(tool["summary"]), tags=tags,
        href=esc(tool["url"]),
    )


def case_card(case):
    tools_txt = " · ".join(case["tools"])
    return """
<div class="case-card filterable" data-keywords="{kw}">
  <h3><a href="{url}">{title}</a></h3>
  <p class="scenario">{scenario}</p>
  <span class="case-tools">用到：{tools}</span>
</div>""".format(
        kw=esc(case["title"] + " " + case["scenario"] + " " + " ".join(case["tools"])),
        url=case_url(case["id"]), title=esc(case["title"]),
        scenario=esc(case["scenario"]), tools=esc(tools_txt),
    )


def news_item(item):
    date_txt = (item.get("date") or "").replace("-", "/")
    return """
<div class="news-item">
  <span class="news-source">{source}</span>
  <a href="{href}" target="_blank" rel="noopener">{title}</a>
  <span class="news-date">{date}</span>
</div>""".format(source=esc(item.get("source", "资讯")), href=esc(item["link"]),
                 title=esc(item["title"]), date=esc(date_txt))


def page_shell(title, desc, content, path="/index.html", breadcrumb=None):
    og_url = SITE_URL + path
    if breadcrumb:
        crumbs = [{"position": i + 1, "name": name, "url": SITE_URL + url}
                  for i, (name, url) in enumerate(breadcrumb)]
        breadcrumb_ld = """<script type="application/ld+json">
{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": %s}
</script>""" % json.dumps(crumbs, ensure_ascii=False)
    else:
        breadcrumb_ld = ""
    base_ld = """<script type="application/ld+json">
{"@context": "https://schema.org", "@type": "Organization", "name": %s, "url": %s, "description": %s}
</script>
<script type="application/ld+json">
{"@context": "https://schema.org", "@type": "WebSite", "name": %s, "url": %s}
</script>""" % (json.dumps(SITE_NAME, ensure_ascii=False), json.dumps(SITE_URL),
                json.dumps(SITE_SLOGAN, ensure_ascii=False),
                json.dumps(SITE_NAME, ensure_ascii=False), json.dumps(SITE_URL))
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {site}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title} · {site}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{og_url}">
<link rel="canonical" href="{og_url}">
<link rel="stylesheet" href="/style.css">
{base_ld}{breadcrumb_ld}
</head>
<body>
<header class="site-header">
  <div class="container header-inner">
    <a href="/index.html" class="logo">🧭 {site}</a>
    <nav class="nav">
      <a href="/index.html">首页</a>
      <a href="/categories.html">分类</a>
      <a href="/cases.html">用例</a>
      <a href="/news.html">资讯</a>
      <a href="/submit.html">提交工具</a>
      <a href="/sponsor.html">合作</a>
    </nav>
  </div>
</header>
<main class="container">
{content}
</main>
<footer class="site-footer">
  <div class="container">
    <p>{site} · {slogan}</p>
    <p class="footer-links"><a href="/submit.html">提交工具</a> · <a href="/sponsor.html">赞助合作</a> · <a href="/llms.txt">llms.txt</a></p>
  </div>
</footer>
<script src="/app.js"></script>
</body>
</html>
""".format(title=esc(title), desc=esc(desc), site=SITE_NAME,
           slogan=esc(SITE_SLOGAN), og_url=esc(og_url), content=content,
           base_ld=base_ld, breadcrumb_ld=breadcrumb_ld)


# ---------------------------------------------------------------------------
# 页面生成
# ---------------------------------------------------------------------------

def collect_tags(tools):
    counts = {}
    for t in tools:
        for tag in t["tags"]:
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def build_index(tools, cats, cases, sponsors, news):
    featured = [t for t in tools if t.get("featured")][:6]
    new_tools = [t for t in tools if t.get("isNew")][:6]
    case_preview = cases[:6]
    tags = collect_tags(tools)[:14]
    news_preview = news[:6]

    cat_cards = []
    for c in cats:
        count = sum(1 for t in tools if t["category"] == c["name"])
        cat_cards.append("""
<a class="cat-card" href="{url}">
  <div class="cat-icon">{icon}</div>
  <h3>{name}</h3>
  <p>{desc}</p>
  <span class="cat-count">{count} 款工具</span>
</a>""".format(url=cat_url(c["slug"]), icon=c["icon"], name=esc(c["name"]),
              desc=esc(c["desc"]), count=count))

    tag_chips = "".join(
        '<a class="tag-chip" href="{url}">{name}<span class="tc-count">{n}</span></a>'.format(
            url=tag_url(tag), name=esc(tag), n=n) for tag, n in tags)

    sponsor_cards = "".join("""
<div class="sponsor-card">
  <span class="sponsor-status">{status}</span>
  <h3>{name}</h3>
  <div class="sponsor-price">{price}</div>
  <p>{desc}</p>
</div>""".format(status=esc(s["status"]), name=esc(s["name"]),
                 price=esc(s["price"]), desc=esc(s["desc"]))
                for s in sponsors["slots"][:3])

    tip_section = ""
    tip = sponsors.get("tip") or {}
    if tip.get("enabled"):
        tip_section = """
<section>
  <h2 class="section-title">支持一下</h2>
  <div class="tip-card">
    <div class="tip-text">
      <h3>{title} · <span class="tip-amount">{amount}</span></h3>
      <p>{desc}</p>
    </div>
    <a class="btn btn-primary" href="/pay.html">{cta} →</a>
  </div>
</section>""".format(title=esc(tip.get("title", "请我喝杯咖啡")),
                      amount=esc(tip.get("amount", "¥1 起")),
                      desc=esc(tip.get("desc", "")),
                      cta=esc(tip.get("cta", "去支持")))

    news_section = ""
    if news_preview:
        news_section = """
<section>
  <h2 class="section-title">AI 与科技资讯</h2>
  <p class="section-sub">每天自动采集的 AI 圈动态，点击查看原文。</p>
  <div class="news-list">{items}</div>
  <p style="margin-top:14px"><a class="btn" href="/news.html">查看全部资讯 →</a></p>
</section>""".format(items="".join(news_item(n) for n in news_preview))

    content = """
<div class="hero">
  <h1>{slogan}</h1>
  <p>不知道 AI 能干什么？来这里查。收录真实好用的 AI 工具和经过验证的实战用例，
     按场景分类，看完就能上手。</p>
  <div class="hero-search">
    <input id="hero-search-input" type="text" placeholder="搜索工具或用例，如：PPT、写代码、周报……">
    <button type="button" onclick="document.getElementById('hero-search-input').focus()">搜索</button>
  </div>
  <div class="hero-stats">
    <div><b>{nt}</b>收录工具</div>
    <div><b>{nc}</b>个分类</div>
    <div><b>{nk}</b>个实战用例</div>
  </div>
</div>

<section>
  <h2 class="section-title">按场景找工具</h2>
  <p class="section-sub">先想清楚你要解决什么问题，再按分类挑工具。</p>
  <div class="cat-grid">{cat_cards}</div>
</section>

<section>
  <h2 class="section-title">热门标签</h2>
  <p class="section-sub">按标签快速定位同类工具。</p>
  <div class="tag-cloud">{tag_chips}</div>
</section>

<section>
  <h2 class="section-title">精选工具</h2>
  <p class="section-sub">每个分类里最值得先用的那一档。</p>
  <div class="tool-grid">{featured}</div>
</section>

<section>
  <h2 class="section-title">新上架</h2>
  <p class="section-sub">近期收录的新工具，保持新鲜度。</p>
  <div class="tool-grid">{new_tools}</div>
</section>

<section>
  <h2 class="section-title">实战用例</h2>
  <p class="section-sub">别人已经跑通的 AI 用法，照着做就行。</p>
  <div class="case-grid">{case_preview}</div>
</section>

{news_section}

<section>
  <h2 class="section-title">赞助合作</h2>
  <p class="section-sub">面向 AI 工具与效率产品的赞助位，按月付费，先到先得。</p>
  <div class="sponsor-grid">{sponsor_cards}</div>
  <p style="margin-top:14px"><a class="btn btn-primary" href="/pay.html">立即付款 →</a> <a class="btn" href="/sponsor.html" style="margin-left:8px">查看全部赞助方案 →</a></p>
</section>

{tip_section}

<section class="newsletter">
  <h2>订阅更新</h2>
  <p>每周一封，收录本周最值得用的 AI 工具和新用例。不发广告，随时退订。</p>
  <form id="newsletter-form">
    <input type="email" placeholder="你的邮箱" required>
    <button type="submit">订阅</button>
  </form>
  <p class="form-msg" id="newsletter-msg"></p>
</section>

<p class="search-empty" id="search-empty" hidden>没有找到相关内容，试试换个关键词，或去「分类」页按场景浏览。</p>
""".format(
        slogan=esc(SITE_SLOGAN), nt=len(tools), nc=len(cats), nk=len(cases),
        cat_cards="".join(cat_cards), tag_chips=tag_chips,
        featured="".join(tool_card(t) for t in featured),
        new_tools="".join(tool_card(t) for t in new_tools),
        case_preview="".join(case_card(c) for c in case_preview),
        news_section=news_section,
        sponsor_cards=sponsor_cards,
        tip_section=tip_section,
    )
    return page_shell(SITE_NAME, SITE_SLOGAN, content)


def build_categories_index(tools, cats):
    cards = []
    for c in cats:
        items = [t for t in tools if t["category"] == c["name"]]
        preview = "".join('<a class="tag" href="{}">{}</a>'.format(tool_url(t["id"]), esc(t["name"]))
                          for t in items[:6])
        cards.append("""
<a class="cat-card" href="{url}">
  <div class="cat-icon">{icon}</div>
  <h3>{name}</h3>
  <p>{desc}</p>
  <span class="cat-count">{count} 款工具</span>
  <div class="tool-tags" style="margin-top:10px">{preview}</div>
</a>""".format(url=cat_url(c["slug"]), icon=c["icon"], name=esc(c["name"]),
              desc=esc(c["desc"]), count=len(items), preview=preview))
    content = """
<div class="page-head">
  <h1>全部分类</h1>
  <p>按使用场景划分，共 {n} 个分类。点击进入对应分类，查看该场景下的工具。</p>
</div>
<div class="cat-grid">{cards}</div>
""".format(n=len(cats), cards="".join(cards))
    return page_shell("全部分类", "AI用例库分类总览，按场景浏览全部 AI 工具。", content)


def build_category_page(tools, cats, cases, cat):
    items = [t for t in tools if t["category"] == cat["name"]]
    cat_cases = [c for c in cases
                 if set(c["tools"]) & {t["name"] for t in items}]
    content = """
<nav class="crumbs"><a href="/index.html">首页</a> / <a href="/categories.html">分类</a> / {name}</nav>
<div class="page-head">
  <h1>{icon} {name}</h1>
  <p>{desc}，共收录 {n} 款工具。</p>
</div>
<div class="tool-grid">{cards}</div>
{related}
""".format(
        name=esc(cat["name"]), icon=cat["icon"], desc=esc(cat["desc"]),
        n=len(items), cards="".join(tool_card(t) for t in items),
        related=("" if not cat_cases else """
<section style="margin-top:36px">
  <h2 class="section-title">相关用例</h2>
  <div class="case-grid">{}</div>
</section>""".format("".join(case_card(c) for c in cat_cases[:3]))),
    )
    breadcrumb = [("首页", "/index.html"), ("分类", "/categories.html"), (cat["name"], cat_url(cat["slug"]))]
    return page_shell(cat["name"], cat["desc"] + "，共收录 {} 款工具。".format(len(items)),
                      content, path=cat_url(cat["slug"]), breadcrumb=breadcrumb)


def build_tool_page(tools, cats, cases, tool):
    cat = next(c for c in cats if c["name"] == tool["category"])
    related_cases = [c for c in cases if tool["name"] in c["tools"]][:3]
    tags = "".join('<a class="tag tag-link" href="{}">{}</a>'.format(tag_url(t), esc(t))
                   for t in tool["tags"])
    related = ""
    if related_cases:
        related = """
<section style="margin-top:32px">
  <h2 class="section-title">相关用例</h2>
  <p class="section-sub">这个工具在实际场景里怎么用。</p>
  <div class="case-grid">{}</div>
</section>""".format("".join(case_card(c) for c in related_cases))
    content = """
<nav class="crumbs"><a href="/index.html">首页</a> / <a href="{curl}">{cname}</a> / {name}</nav>
<div class="detail-card">
  <h1>{name}</h1>
  <p class="detail-meta">分类：{cname}</p>
  <p>{summary}</p>
  <div class="tool-tags" style="margin-top:12px">{tags}</div>
  <div class="detail-block">
    <h2>适合什么场景</h2>
    <p>{best_for}</p>
  </div>
  <div class="detail-block">
    <a class="btn btn-primary btn-lg" href="{href}" target="_blank" rel="noopener">前往官网使用 →</a>
  </div>
</div>
{related}
""".format(curl=cat_url(cat["slug"]), cname=esc(cat["name"]), name=esc(tool["name"]),
           summary=esc(tool["summary"]), tags=tags, best_for=esc(tool["bestFor"]),
           href=esc(tool["url"]), related=related)
    breadcrumb = [("首页", "/index.html"), (cat["name"], cat_url(cat["slug"])), (tool["name"], tool_url(tool["id"]))]
    return page_shell(tool["name"], tool["summary"], content,
                      path=tool_url(tool["id"]), breadcrumb=breadcrumb)


def build_cases_index(cases):
    content = """
<div class="page-head">
  <h1>实战用例</h1>
  <p>这些用例都是真实可操作的 AI 用法：遇到什么问题、用什么工具、怎么操作、能拿到什么结果。</p>
</div>
<div class="case-grid">{}</div>
""".format("".join(case_card(c) for c in cases))
    return page_shell("实战用例", "经过验证的 AI 实战用例合集，照着做就能上手。", content)


def build_case_page(tools, cases, case):
    tool_links = []
    for tname in case["tools"]:
        t = next((x for x in tools if x["name"] == tname), None)
        if t:
            tool_links.append('<a class="tag" href="{}">{}</a>'.format(tool_url(t["id"]), esc(tname)))
        else:
            tool_links.append('<span class="tag">{}</span>'.format(esc(tname)))
    steps = "".join("<li>{}</li>".format(esc(s)) for s in case["steps"])
    content = """
<nav class="crumbs"><a href="/index.html">首页</a> / <a href="/cases.html">用例</a> / {title}</nav>
<div class="detail-card">
  <h1>{title}</h1>
  <p class="detail-meta">相关工具：{tools}</p>
  <div class="detail-block">
    <h2>你遇到的场景</h2>
    <p>{scenario}</p>
  </div>
  <div class="detail-block">
    <h2>操作步骤</h2>
    <ol>{steps}</ol>
  </div>
  <div class="detail-block">
    <h2>用到的工具</h2>
    <div class="case-tools-list">{tool_links}</div>
  </div>
  <div class="takeaway"><b>关键收获</b>{takeaway}</div>
</div>
""".format(title=esc(case["title"]), tools=" · ".join(case["tools"]),
           scenario=esc(case["scenario"]), steps=steps,
           tool_links="".join(tool_links), takeaway=esc(case["takeaway"]))
    breadcrumb = [("首页", "/index.html"), ("用例", "/cases.html"), (case["title"], case_url(case["id"]))]
    return page_shell(case["title"], case["scenario"], content,
                      path=case_url(case["id"]), breadcrumb=breadcrumb)


def build_tags_index(tools):
    tags = collect_tags(tools)
    chips = "".join(
        '<a class="tag-chip" href="{url}">{name}<span class="tc-count">{n} 款</span></a>'.format(
            url=tag_url(tag), name=esc(tag), n=n) for tag, n in tags)
    content = """
<div class="page-head">
  <h1>全部标签</h1>
  <p>共 {n} 个标签，点击标签查看同类工具。</p>
</div>
<div class="tag-cloud">{chips}</div>
""".format(n=len(tags), chips=chips)
    return page_shell("全部标签", "AI用例库标签总览，按标签浏览同类 AI 工具。", content)


def build_tag_page(tools, cases, tag):
    items = [t for t in tools if tag in t["tags"]]
    tag_cases = [c for c in cases
                 if set(c["tools"]) & {t["name"] for t in items}]
    content = """
<nav class="crumbs"><a href="/index.html">首页</a> / <a href="/tags.html">标签</a> / {tag}</nav>
<div class="page-head">
  <h1>标签：{tag}</h1>
  <p>共收录 {n} 款带有「{tag}」标签的工具。</p>
</div>
<div class="tool-grid">{cards}</div>
{related}
""".format(
        tag=esc(tag), n=len(items),
        cards="".join(tool_card(t) for t in items),
        related=("" if not tag_cases else """
<section style="margin-top:36px">
  <h2 class="section-title">相关用例</h2>
  <div class="case-grid">{}</div>
</section>""".format("".join(case_card(c) for c in tag_cases[:3]))),
    )
    breadcrumb = [("首页", "/index.html"), ("标签", "/tags.html"), (tag, tag_url(tag))]
    return page_shell("标签：" + tag, "带有「{}」标签的 AI 工具集合。".format(tag),
                      content, path=tag_url(tag), breadcrumb=breadcrumb)


def build_news_index(news):
    if not news:
        items_html = '<p class="section-sub">暂无资讯，运行每日更新脚本后自动采集。</p>'
    else:
        items_html = '<div class="news-list">{}</div>'.format("".join(news_item(n) for n in news))
    content = """
<div class="page-head">
  <h1>AI 与科技资讯</h1>
  <p>每天自动采集的 AI 圈动态与科技新闻，点击查看原文。</p>
</div>
{items}
""".format(items=items_html)
    return page_shell("AI资讯", "AI用例库资讯页，每天自动采集的 AI 与科技动态。", content)


def build_submit_page(sponsors, cats):
    m = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", sponsors.get("contact", ""))
    email = m.group(0) if m else "biz@aihub.example.com"
    options = "".join('<option value="{}">{}</option>'.format(esc(c["name"]), esc(c["name"]))
                      for c in cats)
    content = """
<nav class="crumbs"><a href="/index.html">首页</a> / 提交工具</nav>
<div class="page-head">
  <h1>提交你的 AI 工具</h1>
  <p>有好用的 AI 工具想推荐给大家？填写下面的表单，我们会收录并帮你曝光。</p>
</div>
<div class="detail-card">
  <form id="submit-tool-form" class="submit-form">
    <div class="form-row">
      <label>工具名称 <span class="req">*</span></label>
      <input name="name" type="text" placeholder="例如：Kimi" required>
    </div>
    <div class="form-row">
      <label>官网链接 <span class="req">*</span></label>
      <input name="url" type="text" placeholder="例如：https://kimi.moonshot.cn" required>
    </div>
    <div class="form-row">
      <label>分类</label>
      <select name="category">
        <option value="">未指定</option>
        {options}
      </select>
    </div>
    <div class="form-row">
      <label>一句话简介</label>
      <textarea name="summary" placeholder="用一句话说清楚这个工具是干什么的"></textarea>
    </div>
    <div class="form-row">
      <label>联系方式 <span class="req">*</span></label>
      <input name="contact" type="text" placeholder="邮箱或微信，方便我们联系你" required>
    </div>
    <button class="btn btn-primary btn-lg" type="submit">提交工具</button>
    <p class="form-tip">提交即同意本站收录，本站保留审核权。提交后会唤起邮件客户端，
       按提示发送即可，无需其他操作。</p>
    <p class="form-msg" id="submit-msg"></p>
  </form>
</div>
<script>window.__AIHUB_SUBMIT_EMAIL = "{email}";</script>
""".format(options=options, email=esc(email))
    return page_shell("提交工具", "向 AI用例库提交你的 AI 工具，审核通过后免费收录曝光。", content)


def build_sponsor_page(sponsors):
    rows = "".join(
        "<tr><td>{}</td><td>{}</td><td><b>{}</b></td><td>{}</td></tr>".format(
            esc(s["name"]), esc(s["position"]), esc(s["price"]), esc(s["status"]))
        for s in sponsors["slots"])
    content = """
<div class="page-head">
  <h1>赞助合作</h1>
  <p>{note}</p>
</div>
<section>
  <h2 class="section-title">赞助位与价格</h2>
  <table class="price-table">
    <tr><th>赞助位</th><th>位置</th><th>价格</th><th>状态</th></tr>
    {rows}
  </table>
  <p style="margin-top:14px"><a class="btn btn-primary" href="/pay.html">立即付款 / 查看收款方式 →</a></p>
</section>
<section>
  <h2 class="section-title">为什么赞助这里</h2>
  <div class="detail-card">
    <p>本站用户带着明确的场景需求来：找工具、找用法，是 AI 工具的精准目标用户。
       赞助位直接展示在工具列表和用例内容中，转化路径短。</p>
    <div class="detail-block">
      <h2>合作方式</h2>
      <p>按月付费、先到先得；支持按分类精准投放（如仅在「编程开发」分类页展示）。
         赞助内容需与 AI 工具、效率提升主题相关，本站保留审核权。</p>
    </div>
    <div class="detail-block">
      <h2>联系方式</h2>
      <p>{contact}</p>
      <p style="margin-top:10px"><a class="btn btn-primary" href="mailto:{email}">发邮件洽谈 →</a></p>
    </div>
  </div>
</section>
""".format(note=esc(sponsors["note"]), rows=rows,
           contact=esc(sponsors["contact"]),
           email=sponsors["contact"].split("：")[-1].split("（")[0])
    return page_shell("赞助合作", "AI用例库赞助位说明与价格，面向 AI 工具与效率产品的精准投放。", content)


def build_pay_page(sponsors):
    pay = sponsors.get("payment") or {}
    method_cards = "".join("""
<div class="sponsor-card pay-card">
  <h3>{name}</h3>
  <p>{desc}</p>
  <p class="pay-contact">{contact}</p>
</div>""".format(name=esc(m.get("name", "")), desc=esc(m.get("desc", "")),
                 contact=esc(m.get("contact", "")))
        for m in pay.get("methods", []))
    steps = "".join("<li>{}</li>".format(esc(s)) for s in pay.get("steps", []))
    email = sponsors["contact"].split("：")[-1].split("（")[0]
    tip = sponsors.get("tip") or {}
    tip_block = ""
    if tip.get("enabled"):
        tip_block = """
<section>
  <h2 class="section-title">支持一下 · {amount}</h2>
  <div class="tip-card">
    <div class="tip-text">
      <h3>{title}</h3>
      <p>{desc}</p>
    </div>
    <div class="pay-contact" style="margin-top:0">{contact}</div>
  </div>
</section>""".format(title=esc(tip.get("title", "请我喝杯咖啡")),
                      amount=esc(tip.get("amount", "¥1 起")),
                      desc=esc(tip.get("desc", "")),
                      contact=esc(tip.get("contact", "")))
    content = """
<div class="page-head">
  <h1>付款与收款方式</h1>
  <p>选好赞助位后，按下面任意一种方式付款；到账后 10 分钟内上线。</p>
</div>
{tip_block}
<section>
  <h2 class="section-title">收款方式</h2>
  <div class="sponsor-grid">{methods}</div>
</section>
<section>
  <h2 class="section-title">付款流程</h2>
  <ol class="pay-steps">{steps}</ol>
  <p class="pay-refund">{refund}</p>
</section>
<section>
  <h2 class="section-title">还有问题？</h2>
  <div class="detail-card">
    <p>{contact}</p>
    <p style="margin-top:10px"><a class="btn btn-primary" href="mailto:{email}">发邮件咨询 →</a></p>
  </div>
</section>
""".format(tip_block=tip_block, methods=method_cards, steps=steps,
           refund=esc(pay.get("refund", "")),
           contact=esc(sponsors["contact"]), email=esc(email))
    return page_shell("付款方式", "AI用例库赞助位收款方式与付款流程。", content)


def build_seo(pages):
    """sitemap.xml + llms.txt + robots.txt"""
    today = datetime.date.today().isoformat()
    sitemap = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
""" + "\n".join(
        "  <url><loc>{}</loc><lastmod>{}</lastmod></url>".format(
            SITE_URL + quote(path, safe="/"), today)
        for _, path in pages) + "\n</urlset>\n"

    llms = "# {}\n\n> {}\n\n## 页面\n".format(SITE_NAME, SITE_SLOGAN)
    llms += "\n".join("- [{}]({}{})".format(title, SITE_URL, quote(path, safe="/"))
                      for title, path in pages)
    llms += "\n"

    robots = """User-agent: *
Allow: /

Sitemap: {}/sitemap.xml
""".format(SITE_URL)

    return {"sitemap.xml": sitemap, "llms.txt": llms, "robots.txt": robots}


def clean_dist():
    """清理上次生成的 HTML（保留 css/js/seo 等静态文件，由本次构建覆盖）。
    逐文件删除，避免整目录删除在某些环境（如占用句柄）下失败。"""
    if not os.path.isdir(DIST_DIR):
        os.makedirs(DIST_DIR)
        return
    for root, _dirs, files in os.walk(DIST_DIR):
        for fn in files:
            if fn.endswith(".html"):
                os.remove(os.path.join(root, fn))


def main():
    tools = load_json("tools.json")
    cats = load_json("categories.json")
    cases = load_json("cases.json")
    sponsors = load_json("sponsors.json")
    news = load_json_optional("news.json")

    # 清理旧的生成页面
    clean_dist()

    pages = {}

    pages["index.html"] = build_index(tools, cats, cases, sponsors, news)
    pages["categories.html"] = build_categories_index(tools, cats)
    pages["cases.html"] = build_cases_index(cases)
    pages["tags.html"] = build_tags_index(tools)
    pages["news.html"] = build_news_index(news)
    pages["submit.html"] = build_submit_page(sponsors, cats)
    pages["sponsor.html"] = build_sponsor_page(sponsors)
    pages["pay.html"] = build_pay_page(sponsors)

    for cat in cats:
        path = os.path.join("category", "{}.html".format(cat["slug"]))
        pages[path] = build_category_page(tools, cats, cases, cat)

    for tool in tools:
        path = os.path.join("tools", "{}.html".format(tool["id"]))
        pages[path] = build_tool_page(tools, cats, cases, tool)

    for case in cases:
        path = os.path.join("cases", "{}.html".format(case["id"]))
        pages[path] = build_case_page(tools, cases, case)

    for tag, _n in collect_tags(tools):
        path = os.path.join("tag", "{}.html".format(tag))
        pages[path] = build_tag_page(tools, cases, tag)

    for path, content in pages.items():
        full = os.path.join(DIST_DIR, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        depth = path.count("/")
        prefix = "../" * depth
        base = BASE_PATH + "/" + prefix
        if base != "/":
            # 站内绝对路径统一改成「站点前缀 + 相对路径」：子路径部署（GitHub Pages）和子目录页面都不会 404
            content = re.sub(r'(href|src)="/(?!/)', lambda m: m.group(1) + '="' + base, content)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)

    # 静态资源
    with open(os.path.join(DIST_DIR, "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    with open(os.path.join(DIST_DIR, "app.js"), "w", encoding="utf-8") as f:
        f.write(JS)

    # SEO 文件
    page_list = [("首页", "/index.html"), ("分类总览", "/categories.html"),
                 ("实战用例", "/cases.html"), ("标签总览", "/tags.html"),
                 ("AI资讯", "/news.html"), ("提交工具", "/submit.html"),
                 ("赞助合作", "/sponsor.html"), ("付款方式", "/pay.html")]
    for cat in cats:
        page_list.append((cat["name"], cat_url(cat["slug"])))
    for tool in tools:
        page_list.append((tool["name"], tool_url(tool["id"])))
    for case in cases:
        page_list.append((case["title"], case_url(case["id"])))
    for tag, _n in collect_tags(tools):
        page_list.append((tag, tag_url(tag)))

    seo = build_seo(page_list)
    for name, content in seo.items():
        with open(os.path.join(DIST_DIR, name), "w", encoding="utf-8") as f:
            f.write(content)

    print("[aihub] 构建完成，共生成 {} 个页面 + 3 个 SEO 文件，输出到 dist/".format(len(pages)))


if __name__ == "__main__":
    main()
