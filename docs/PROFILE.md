# 组织首页维护与验收

## 范围与设计

- 首页入口为 `profile/README.md`，按用户确认作为 docs 目录规则的唯一例外。其他新增文件全部位于 `docs/`。
- 青白主题，原 Logo、简短中英介绍、三个标签、两个项目与参与入口。不使用 Emoji、统计卡片或第三方动态图片服务。
- 布局采用常见开源组织首页的信息层级，不复制其他组织的品牌素材。
- `assets/source/logo.png` 是用户指定的原始青色 Logo；同目录的 `logo-outline.svg` 来自用户 Logo 文件夹中的同款线稿。
- SVG 逐字描边后淡入原图，约 3.75 秒结束，只播放一次。PNG 以 data URL 内嵌，避免 SVG 图片模式禁止外部资源的问题。
- 默认显示静态原图，仅在 `prefers-reduced-motion: no-preference` 时启用动画。不执行 JavaScript，不加载外部字体。

## 事实来源

核对日期：2026-11-14。

- [现有组织首页](https://github.com/CyanBukkit)：中国开源社区，Minecraft 插件、服务端和开发工具方向。
- [公开仓库列表](https://github.com/orgs/CyanBukkit/repositories?type=all&sort=stargazers)及 GitHub REST API：`qianniu-cli-macos` 为 5 stars，`AVMWandMod` 为 4 stars，与 `CyanPriceTemplete` 并列第二。选择前者展示工具方向，后者展示 Minecraft 方向，不宣称二者是唯一前二。
- [QianNiu CLI](https://github.com/CyanBukkit/qianniu-cli-macos)：macOS 千牛终端工作台、AI 回复与人工确认。当前已归档，首页明确标注，按 stars 展示而非宣称活跃维护。
- [AVM Wand Mod](https://github.com/CyanBukkit/AVMWandMod)：Alan Becker 动画权杖主题 Minecraft 模组。
- Bing 抓取受到 robots 限制，官网抓取连接失败，未以二者作为内容证据。
- [GitHub 官方组织首页规范](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/customizing-your-organizations-profile)
- [GitHub 官方 Markdown API](https://docs.github.com/en/rest/markdown/markdown)
- [MDN SVG 图片限制](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image)
- [MDN 减少动态效果](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion)

## 可复现检查

生成与静态验证仅依赖 Python 3.10+ 标准库，不新增项目依赖。当前无适用构建 MCP，因此使用 Shell 执行，浏览器验证使用 MCP。

```sh
python docs/tools/build_assets.py
python docs/tools/verify_profile.py
git diff --check
```

## 本地验收记录

- GitHub 官方 `POST /markdown`，`mode=gfm`，`context=CyanBukkit/.github`：HTTP 200；图片、链接、表格和居中属性保留。
- 将 API 返回的 HTML 与 GitHub 官方页面 CSS 组合成本地预览，使用浏览器 MCP 检查浅色和暗色。四张图片均成功加载，文字清晰，无重叠。
- 375 px 视口：页面宽 360 px，表格和 Logo 宽 328 px，无横向溢出。三个标签可换行。
- SVG 在真实 `img` 图片上下文采样像素，200 ms 与 1800 ms 不同；4200 ms 与 5200 ms 相同，且与静态原图版本相同，确认动画发生、结束及不循环。
- 减少动态效果分支采用反转媒体条件的隔离测试夹具验证，四个采样点均与静态版本一致。没有修改操作系统偏好；未声称实测其他浏览器或系统设置。
- 两个项目链接、组织仓库列表与 Gitee 主页均返回 HTTP 200。
- SVG 内嵌 PNG 与用户原图逐字节一致。所有新增或修改文本为 UTF-8 无 BOM、LF；静态验证脚本检查资源引用、安全属性及可重现生成。

## 线上验收

首页内容已在真实组织主页展示。线上 SVG 返回 HTTP 200、`image/svg+xml`，与本地验收资源逐字节一致。

- 真实 GitHub 页面四张图片均加载成功，中英介绍、两个项目和已归档提示均可见。
- 真实页面 375 px 视口：页面宽 360 px，简介区域宽 262 px、滚动宽 262 px，无横向溢出，两个项目链接正确。
- 浏览器截图观察到线上描边阶段及结束后的原 Logo，未出现破图。
- [正式首页验收截图](profile-preview.jpg)，保留 GitHub 组织标题和完整简介区域。截图为静态记录，动画以线上 SVG 为准。
- `verify_profile.py` 所有检查通过，`git diff --check` 通过。初次提交的生成脚本文件尾额外空行已补正并重新检查。
