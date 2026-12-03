---
inclusion: always
---

# 技术与约定

## 文件结构

| 文件 | 作用 |
|------|------|
| `index.template.html` | **唯一要手改的源文件**：HTML、CSS、JS 全在里面，含 `NODES` 机房列表和 `__LAND_DATA__` 占位符 |
| `build.py` | 把 `land-110m.json`（TopoJSON）解码成海岸线折线和陆地点阵，替换占位符，写出 `index.html` |
| `land-110m.json` | Natural Earth 110m 陆地数据（公有领域，来自 world-atlas） |
| `index.html` | 构建产物，部署到 GitHub Pages；**不要手改**，改完模板后重新构建并一起提交 |

## 技术选择

- 纯原生 HTML/CSS/JS，Canvas 2D 自己做正射投影，不引入框架、打包工具或第三方库。
- `build.py` 只用 Python 3 标准库。
- 动画尊重 `prefers-reduced-motion`：开启时不自转、弧线不飞行。
- 画布按 `devicePixelRatio`（上限 2）缩放。

## 增删机房

在 `NODES` 里加一行 `[城市, 大区, 纬度, 经度, 服务商, 区域代码, URL, 英文城市名]`：

- 大区必须是 `CONTS` 里的一个。
- AWS 用 `AWS("区域代码")`（DynamoDB `/ping` 端点）；阿里云用 `ALI("区域代码")`（OSS 区域端点）。
- 坐标取机房所在城市。
- 新服务商要在 `I18N.en.provs` 里加英文名（AWS 不用）。
- 数量变了要同步改 `README.md`、`steering/product.md`、`specs/live-latency-globe/` 里的“38”。

## 怎么测（每次改动都要跑）

项目没有单元测试框架，验证分两层。

**自动检查**（`.kiro/hooks/vision-ping.json` 在保存相关文件时自动跑，也可以手动跑）：

```bash
python3 build.py
python3 -c "import re,sys;h=open('index.html',encoding='utf-8').read();sys.stdout.write(re.search(r'<script>(.*)</script>',h,re.S).group(1))" > /tmp/vp.js
node --check /tmp/vp.js
```

- `build.py` 成功并打印 `coast segments=… land dots=…`，说明数据解码和占位符替换正常。
- `node --check` 通过，说明内联脚本没有语法错误。
- 没改模板和数据时，重新构建后 `git diff index.html` 应为空（构建是确定性的）。

**浏览器手测**（`python3 -m http.server` 后打开 `http://localhost:8000/`）：

1. 左下角出现“从 某地 出发”，地球转到访客所在经度。
2. 进度条走满，状态变成“测完了，HH:MM 测量”，38 个地点都有数值或“连不上”。
3. 近处的机房先出结果，延迟颜色和图例一致；每个数值都不低于光速下限刻度。
4. 悬停地点或列表行：提示框显示 4 次测量值、第一次连接耗时、距离、光速下限、服务商和区域代码。
5. 拖动能转地球，“海岸线”“自转”按钮能切换，“重新测量”会清空结果后重测。
6. 开发者工具 Network 里只有 ip.sb/geojs.io 和各机房地址，没有其他请求。
7. 系统开启“减少动态效果”后再刷新，地球不自转。
8. 用 `?lang=en` 和 `?lang=zh` 各打开一次（或把浏览器首选语言分别设成英文、中文），所有文字都切换，城市名、大区名、提示框也一样。
9. 窄屏（<1060px、<640px）下布局变成单列且不溢出。
