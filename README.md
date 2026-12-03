# VISION Ping · 你到世界有多远

Open the page and your own browser measures the latency to 38 cloud data centers around the world, then draws each result as an arc on a globe.

打开网页就会从访客自己的浏览器测到全球 38 个云机房的延迟，并在地球上画成动画。

**Live demo / 在线访问:** https://hornetchan-art.github.io/VISION-Ping/

The page follows your system language: Chinese for `zh-*`, English otherwise. Add `?lang=en` or `?lang=zh` to force one. 页面语言跟随系统：中文系统显示中文，其他显示英文；也可以加 `?lang=en` 或 `?lang=zh` 指定。

**Demo video / 演示视频 (< 3 min):** https://www.youtube.com/watch?v=JcrUkhAiQKY

**Kiroween 2026 category / 参赛组别:** Resurrection. A static ping map, whose numbers were measured once on one machine, brought back as a live globe that every visitor measures from their own network.

把一张静态的旧 ping 地图，用 Kiro 重做成每个访客都能实时自测的延迟地球。

## How it measures / 怎么测的

Browsers can't send ICMP pings. Instead, the page sends HTTPS requests to fixed regional endpoints of AWS (DynamoDB) and Alibaba Cloud (OSS). These are single data centers, not anycast or CDN addresses, so each number belongs to the city on the map. For every location the page makes one request to open the connection, then 4 more on the same connection and takes the median, which is close to one network round trip.

Each row also shows the speed-of-light floor: light in fibre covers about 200 km per millisecond, so a round trip can't be faster than distance ÷ 100 ms.

Your approximate location is looked up by IP through ip.sb or geojs.io and is only used to draw the globe. Results stay in your browser; nothing is uploaded or stored. If you use a proxy or VPN, you are measuring from its exit point.

浏览器发不了 ICMP ping，页面改为向各地云服务的区域地址（AWS DynamoDB、阿里云 OSS，都是固定机房，不是任播）发 HTTPS 请求：每个地点先连一次，再在同一条连接上测 4 次取中位数，约等于一次网络往返。访客的大致位置通过 ip.sb 或 geojs.io 按 IP 查询，只用于画图；测量结果不上传、不保存。

## How to test / 测试方法

1. Open https://hornetchan-art.github.io/VISION-Ping/. No login or install is needed; measuring starts automatically and takes about 20 seconds.
2. Watch arcs fly from "你" (you) to each data center. The list on the right fills in by region, with the fastest and slowest locations summarised at the top.
3. Hover a dot on the globe or a row in the list to see the 4 samples, the first-connection time, the distance and the speed-of-light floor.
4. Drag to rotate the globe. Use 重新测量 (measure again), 海岸线 (coastline) and 自转 (auto-rotate) to re-run the test or toggle the view.

To run locally / 本地运行:

```bash
python3 build.py
```

```bash
python3 -m http.server
```

Then open http://localhost:8000/. The full manual checklist is in [`.kiro/steering/tech.md`](.kiro/steering/tech.md).

## Build / 构建

`index.html` is a build output and can be deployed to any static host as a single file. Edit `index.template.html` (for example the `NODES` list of locations) and regenerate it with `python3 build.py`. The build only uses the Python 3 standard library and is deterministic. To check the inline script for syntax errors:

```bash
python3 -c "import re,sys;h=open('index.html',encoding='utf-8').read();sys.stdout.write(re.search(r'<script>(.*)</script>',h,re.S).group(1))" > /tmp/vp.js && node --check /tmp/vp.js
```

`index.html` 是构建产物。修改 `index.template.html` 后运行 `python3 build.py` 重新生成。

## How Kiro was used / 怎么用 Kiro 做的

The old version was a static ping map: numbers measured in advance from one machine, wrong for anyone else. VISION Ping was rebuilt with [Kiro](https://kiro.dev) in two stages, and everything is kept in [`.kiro/`](.kiro/).

- **Vibe coding the first version.** The working page was built in a Kiro chat session. Kiro worked out that browsers can't ping, probed which regional cloud endpoints are reachable, and settled on "connect once, then take the median of 4 requests". Colours, label collision handling, the log-scale latency bars and the "how many times slower than light" figure were tuned by looking at the page in the browser and iterating in chat.
- **Specs, written from the working code.** Once the first version worked, Kiro Agent wrote [`.kiro/specs/live-latency-globe/`](.kiro/specs/live-latency-globe/): requirements with EARS acceptance criteria, a design covering the build pipeline, the measurement state machine, projection and error handling, and a task list mapped to the requirements. They record the decisions behind the code and are the reference for future changes.
- **Steering.** [`.kiro/steering/product.md`](.kiro/steering/product.md) states what the product is, how latency is measured, and the rules that must not break: no uploads or analytics, coastlines only, no anycast endpoints, a single self-contained file. [`.kiro/steering/tech.md`](.kiro/steering/tech.md) covers which file to edit (the template, never `index.html`), the format for adding a data center, and the test checklist. Both are always included, so Kiro follows them in every session.
- **Hooks.** [`.kiro/hooks/vision-ping.json`](.kiro/hooks/vision-ping.json) uses the Kiro v1 hook schema. When the agent saves the template, `build.py` or the map data, one hook rebuilds `index.html` and runs `node --check` on the inline script. A second hook asks the agent to review template changes against the privacy and neutrality rules in steering.

旧版是一张静态 ping 地图，数字是事先在一台机器上测好的。这次用 Kiro 分两步重做，过程都留在 `.kiro/` 里：先在 Kiro 对话里把能用的第一版做出来（确定测固定区域云端点、先连一次再测 4 次取中位数，配色和细节边看边调）；做出来以后，再由 Kiro Agent 根据代码写出 specs（需求、设计、任务），并加上 steering 规则和 hooks，约束之后的每次修改。

## License / 许可

[MIT](LICENSE)

Coastline data: [Natural Earth](https://www.naturalearthdata.com/) 110m (public domain), converted to TopoJSON by [world-atlas](https://github.com/topojson/world-atlas).

海岸线数据来自 Natural Earth 110m（公有领域），由 world-atlas 转成 TopoJSON。
