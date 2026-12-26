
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
    var body = "工具名称：" + data.name + "\n"
      + "官网链接：" + data.url + "\n"
      + "分类：" + (data.category || "未指定") + "\n"
      + "一句话简介：" + data.summary + "\n"
      + "联系方式：" + data.contact + "\n\n"
      + "（提交即同意本站收录，本站保留审核权）";
    var subject = "AI用例库 工具提交：" + data.name;
    msg.textContent = "正在唤起邮件客户端，发送后即完成提交……";
    msg.className = "form-msg ok";
    window.location = "mailto:" + window.__AIHUB_SUBMIT_EMAIL
      + "?subject=" + encodeURIComponent(subject)
      + "&body=" + encodeURIComponent(body);
  });
})();
