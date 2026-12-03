# 设计：浏览器实时延迟地球

## 总览

```
land-110m.json ──► build.py ──► index.html（单文件，部署到 GitHub Pages）
                      ▲
index.template.html ──┘  （__LAND_DATA__ 占位符被替换为海岸线 + 陆地点阵）
```

运行时没有后端，所有逻辑都在访客浏览器里：

```
locate() ──► scan() ──► 4 个 worker ──► probe(节点) ──► hit(url) × (1 + 4)
                                              │
                                              ▼
                        items[] 状态 ──► draw()（每帧） + updatePanel()（状态变化时）
```

## 构建期：`build.py`

- `decode_land`：解 TopoJSON（delta 编码的 arcs + quantize transform），拼出陆地多边形的环。
- `split_dateline`：相邻两点经度差 >180° 时断开，避免投影后的折线横穿地球。
- `land_dots`：每 3° 一个格点，加确定性抖动，用奇偶规则判断是否在陆地内，生成约 2100 个陆地点。
- 输出前检查占位符是否存在；构建是确定性的，同样的输入总是生成同样的 `index.html`。

## 运行时

### 数据

- `NODES`：38 个 `{city, cont, lat, lng, prov, code, url}`，`city` 按界面语言取中文名或英文名。AWS 用 DynamoDB 的 `/ping`，阿里云用 OSS 区域端点，都是固定机房。
- `items`：每个节点的状态机 `idle → probing → flying → done`，或 `probing → fail`。另外保存 `ms`、`cold`、`samples` 和动画时间戳。

### 测量

- `hit(url)`：`fetch` 用 `no-cors`、`no-store`、`credentials: "omit"`、`no-referrer`，URL 加随机参数，`AbortController` 5 秒超时，返回 `performance.now()` 的差值。
- `probe`：第一次请求结果记为 `cold`，它包含握手，所以不计入中位数；成功后再串行请求 4 次，`ms = median(samples)`。浏览器会复用同一条 keep-alive 连接，因此这 4 次约等于纯往返时间。
- `scan`：`RUN` 计数器作为每一轮的令牌；重新测量时旧一轮的 promise 返回后发现令牌不一致，就直接丢弃结果。
- 队列按大圆距离排序，近处的先出结果，用户能更快看到反馈。

**为什么不用 WebSocket/WebRTC：** 这些都需要自己部署服务端，而 HTTPS 请求公共云的区域端点不需要。

### 位置

依次尝试 ip.sb 和 geojs.io（3 秒超时）。都失败就用 `lng = -timezoneOffset / 4` 估计经度。

### 绘制

- 正射投影 `proj(lat, lng)` 返回 `{x, y, z}`，`z ≤ 0` 表示在背面，背面的点画得更淡或不画。
- 弧线是二次贝塞尔曲线，控制点从球心向外推，所以弧线总在球面外侧拱起。飞行时长 = `clamp(400 + ms × 4, 500, 2200)` 毫秒。
- 标签按离观察者由近到远放置，每个标签尝试 10 个候选位置，都会和已放的标签重叠就跳过。
- `requestAnimationFrame` 循环，每帧 `dt` 上限 60 毫秒，防止切回标签页时动画跳一大段。

### 面板

- 延迟条用对数刻度，范围 5–1000 毫秒，所以 10 毫秒和 500 毫秒都看得清。
- 光速下限 = 大圆距离 ÷ 100；“慢几倍”只统计光速下限超过 5 毫秒的地点，避免除以很小的数。

### 语言

- `LANG`：先看 `?lang=`，再看 `navigator.languages[0]`；以 `zh` 开头用中文，其余都用英文。
- `I18N.zh` / `I18N.en`：所有界面文字；带数字的句子写成函数，因为中英文语序和标点不同。静态 HTML 保留中文作为默认，加 `data-i18n` 标记，脚本启动时替换。
- 访客位置的城市、运营商、IP 来自第三方接口，插入 HTML 前用 `esc()` 转义。

## 错误处理

| 情况 | 处理 |
|------|------|
| 定位服务都失败 | 按时区估计位置，界面明确写“按时区估计的位置” |
| 某机房超时或被拦截 | 标为“连不上”，地球上画叉，不影响其他地点 |
| 只有 1 个地点连上 | 总结句只写最快的地点 |
| 测量中途点了重新测量 | `RUN` 令牌让旧结果作废 |

## 测试策略

见 `.kiro/steering/tech.md` 的“怎么测”：自动检查包括构建、`node --check`、构建确定性（`git diff` 为空），再加 9 项浏览器手测清单。
