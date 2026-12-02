# VISION Ping · 你到世界有多远

打开网页就会从访客自己的浏览器测到全球 38 个云机房的延迟，并在地球上画成动画。

在线访问：https://hornetchan-art.github.io/VISION-Ping/

## 怎么测的

浏览器发不了 ICMP ping，页面改为向各地云服务的区域地址（AWS DynamoDB、阿里云 OSS，都是固定机房，不是任播）发 HTTPS 请求：每个地点先连一次，再在同一条连接上测 4 次取中位数，约等于一次网络往返。

访客的大致位置通过 ip.sb 或 geojs.io 按 IP 查询，只用于画图；测量结果不上传、不保存。

## 构建

`index.html` 是构建产物，可以直接部署到任何静态托管。修改 `index.template.html`（例如增删 `NODES` 列表里的地点）后重新生成：

```bash
python3 build.py
```

海岸线数据来自 [Natural Earth](https://www.naturalearthdata.com/) 110m（公有领域），由 [world-atlas](https://github.com/topojson/world-atlas) 转成 TopoJSON。
