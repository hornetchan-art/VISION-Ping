# VISION Ping · 你到世界有多远

打开网页就会从访客自己的浏览器测到全球 38 个云机房的延迟，并在地球上画成动画。

在线访问：https://hornetchan-art.github.io/VISION-Ping/

演示视频（3 分钟内）：<!-- TODO: 填入公开的 YouTube 链接 -->

Kiroween 参赛组别：**Resurrection**。把一张静态的旧 ping 地图，用 Kiro 重做成每个访客都能实时自测的延迟地球。

## 怎么测的

浏览器发不了 ICMP ping，页面改为向各地云服务的区域地址（AWS DynamoDB、阿里云 OSS，都是固定机房，不是任播）发 HTTPS 请求：每个地点先连一次，再在同一条连接上测 4 次取中位数，约等于一次网络往返。

访客的大致位置通过 ip.sb 或 geojs.io 按 IP 查询，只用于画图；测量结果不上传、不保存。

## 构建

`index.html` 是构建产物，可以直接部署到任何静态托管。修改 `index.template.html`（例如增删 `NODES` 列表里的地点）后重新生成：

```bash
python3 build.py
```

## 怎么用 Kiro 做的

旧版只是一张静态的 ping 地图，数字是事先测好的，换个地方看就不准了。这次用 [Kiro](https://kiro.dev) 重做，所有过程都留在仓库的 [`.kiro/`](.kiro/) 目录里：

- **Spec 驱动开发**：先在 [`.kiro/specs/live-latency-globe/`](.kiro/specs/live-latency-globe/) 和 Kiro 一起写需求（`requirements.md`，EARS 格式的验收标准），再写设计（`design.md`：构建管线、测量状态机、投影和弧线、错误处理），最后拆成任务（`tasks.md`），逐条实现。比如“浏览器发不了 ping，那测什么”这个问题，就是在设计阶段定下的：请求固定区域的云端点，先测一次第一次连接，再测 4 次取中位数。
- **Steering**：[`.kiro/steering/product.md`](.kiro/steering/product.md) 写清楚产品是干嘛的、延迟怎么测，以及不能破坏的原则：不上传数据、只画海岸线、不用任播地址、保持单文件。[`.kiro/steering/tech.md`](.kiro/steering/tech.md) 写清楚文件分工（只改模板，`index.html` 是构建产物）、增删机房的格式和测试清单。每次和 Kiro 对话都会带上这些规则，所以它不会去引入框架，也不会手改 `index.html`。
- **Hooks**：[`.kiro/hooks/vision-ping.json`](.kiro/hooks/vision-ping.json) 定义了两个 hook。保存模板、`build.py` 或地图数据后，第一个 hook 自动运行 `python3 build.py`，再用 `node --check` 检查内联脚本的语法；第二个 hook 让 Agent 对照 steering 里的原则，检查改动有没有破坏隐私和中立性。
- **Vibe 迭代**：配色、标签防重叠、对数延迟条、“比光速慢几倍”这些细节，是在浏览器里边看边和 Kiro 对话调出来的。

## 测试

项目没有单元测试框架。每次改动后运行：

```bash
python3 build.py
python3 -c "import re,sys;h=open('index.html',encoding='utf-8').read();sys.stdout.write(re.search(r'<script>(.*)</script>',h,re.S).group(1))" > /tmp/vp.js
node --check /tmp/vp.js
```

然后用 `python3 -m http.server` 在浏览器里，按 [`.kiro/steering/tech.md`](.kiro/steering/tech.md) 的手测清单逐项检查。

## 许可

[MIT](LICENSE)

海岸线数据来自 [Natural Earth](https://www.naturalearthdata.com/) 110m（公有领域），由 [world-atlas](https://github.com/topojson/world-atlas) 转成 TopoJSON。
