# 麦田精选往期归档站点

这是从 3 期 `麦田精选` HTML/PNG 产物自动整理出的静态网站。

## 本地预览

直接双击 `index.html` 通常即可打开。若浏览器限制本地资源，可在当前目录运行：

```bash
python3 -m http.server 8080
```

然后访问本地地址。

## 部署

把整个文件夹上传到 GitHub Pages、Vercel、Netlify 或任意静态托管即可。

## 后续追加新一期

建议继续保留 WxGroupReport 生成的 HTML 和 PNG。下一步可以把解析脚本接入构建流程，让每次新增 `麦田精选第N期.html/png` 后自动更新站点数据。

## 内容概览

- 期数：3
- 精选条目：276
- 原创心得：98


## 文件结构

```text
index.html              # 可直接部署的静态页面，已内嵌当前 3 期数据
assets/                 # 原始长图与原始 HTML
assets/issue-*.png
assets/issue-*-source.html
data/issues.json        # 结构化数据副本，便于后续迁移到动态站点
scripts/generate_site.py # 后续从新一期 HTML 再生成 JSON 的辅助脚本
```

## 小提示

第 2 期源 HTML 里页面统计写的是「精彩内容 81」，但 DOM 中可解析的看点条目为 71 条。站点保留了源 HTML 的统计卡片，同时列表区按实际可解析条目渲染。
