# 🎨 小红书杂志风长图生成器

> 一键生成高质量杂志风格长图，专为小红书、微信公众号等平台设计

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## ✨ 核心功能

- 🤖 **AI 文章生成**：集成 Google Gemini API，支持 15 种文学风格（梁鸿、阿来、史铁生等）
- 📱 **小红书尺寸**：1080x1440px (3:4) / 1080x1920px (9:16) 官方标准尺寸
- 🎨 **杂志级排版**：Noto Serif SC 中文字体 + 精致留白 + 智能分页
- 🖼️ **智能配图**：Unsplash API 自动匹配高质量图片
- 📸 **高清截图**：Playwright WebKit 引擎，3x Retina 输出
- 🏷️ **自定义封面**：紫色渐变标签 + 大引号装饰 + 自定义标题
- 💡 **高亮标记**：支持 `[[文本]]` 语法标记重点内容
- 📤 **自定义插图**：上传本地图片作为封面或配图
- 🔄 **智能分页**：150px 重叠设计，确保阅读连贯性

## 🚀 快速开始

### 环境要求

- Python 3.10+
- macOS / Linux / Windows

### 安装步骤

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/XHS-BLOG.git
cd XHS-BLOG

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装浏览器驱动
playwright install webkit

# 5. 配置 API Keys（必需）
cp .env.example .env
# 编辑 .env 文件，填入你的 API Keys
```

### 配置说明

创建 `.env` 文件并填入以下内容：

```bash
# Google Gemini API (必需 - 用于 AI 文章生成)
GEMINI_API_KEY=your_gemini_api_key_here

# Unsplash Access Key (可选 - 不填将使用占位图)
UNSPLASH_ACCESS_KEY=your_unsplash_key_here
```

**获取 API Keys：**
- Gemini API: https://ai.google.dev/
- Unsplash API: https://unsplash.com/developers

### 启动应用

```bash
# 方式一：直接运行
streamlit run app.py --server.port 8502

# 方式二：使用脚本（推荐）
./run_web.sh
```

访问 http://localhost:8502 开始使用

## 📖 功能详解

### 1. AI 生成文章

**15 种文学风格可选：**
- 📖 经典风格：梁鸿田野纪实、阿来魔幻史诗、史铁生生命哲思
- 🎤 现代风格：柴静新闻纪实、卡波特冷血叙事、贾平凹世俗笔记
- ✍️ 创新风格：杨显惠极简白描、刘震云黑色幽默、毕飞宇心理现实

**创作流程：**
1. 输入标题和关键词
2. 选择文风和情感基调
3. 添加创作备注（可选）
4. 上传自定义封面图（可选）
5. 一键生成文章
6. 编辑预览
7. 确认生成图片

### 2. 粘贴现有文章

**支持格式：**
```
标题
====

"这是一段引用金句"

一、小标题

正文段落...

[IMAGE: keyword] 或 [图片: 关键词]

更多正文...
```

### 3. 自定义功能

- **封面标签**：自定义左下角标签文字（默认：生活美学）
- **高亮标记**：用 `[[重点内容]]` 标记黄色高亮
- **图片比例**：3:4（常规）或 9:16（超长竖屏）
- **自定义插图**：上传本地图片替换 AI 生成的配图

### 4. 高级特性

**智能分页算法：**
- 自动检测内容块边界
- 避免截断图片和文字
- 页面重叠 150px 保持阅读连贯性

**封面页设计：**
- 紫色渐变标签 (linear-gradient)
- 180px 装饰引号
- 封面图 + 标题 + 金句 + 出处

## 📁 项目结构

```
XHS-BLOG/
├── app.py                      # Streamlit Web UI
├── main.py                     # 核心图片生成逻辑
├── writing_styles.py           # 15 种文学风格定义
├── template.html               # Jinja2 HTML 模板
├── requirements.txt            # Python 依赖
├── .env.example                # 环境变量示例
├── .gitignore                  # Git 忽略规则
├── run_web.sh                  # 启动脚本
└── output/                     # 生成的图片输出目录
    ├── 文章标题/
    │   ├── full.png           # 完整长图
    │   ├── page-1.png         # 分页图片
    │   └── ...
    └── temp_uploads/          # 上传的自定义图片
```

## 🎨 自定义样式

编辑 `template.html` 修改视觉效果：

```css
/* 背景色 */
body {
    background-color: #f9f6f0;  /* 温暖米黄色 */
}

/* 标题字号 */
h1 {
    font-size: 64px;
}

/* 正文行距 */
p {
    line-height: 1.75;
}

/* 封面标签渐变 */
.cover-source-logo {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

## 🔧 技术栈

| 技术 | 用途 |
|------|------|
| **Streamlit** | Web UI 框架 |
| **Google Gemini 3-pro** | AI 文章生成 |
| **Playwright** | 浏览器自动化截图 |
| **Jinja2** | HTML 模板引擎 |
| **Unsplash API** | 高质量图片源 |
| **Noto Serif SC** | 中文思源宋体 |

## 💡 使用技巧

### 提示词优化

创作备注示例：
```
• 以第三人称视角叙述
• 整体基调偏悲观但结尾积极
• 加入 2-3 个真实案例
• 每段不超过 150 字
• 用词偏文艺，避免口语化
```

### 图片关键词

**推荐格式：**
- 英文描述：`minimalist coffee workspace with morning light`
- 具体场景：`person walking on quiet park path, back view`
- 氛围词：`foggy, aesthetic, warm lighting, soft focus`

### 高亮使用

```markdown
普通文字 [[这段话会被黄色高亮]] 继续普通文字
```

## 🐛 常见问题

**Q: Gemini API 调用失败？**  
A: 检查 `.env` 文件中的 `GEMINI_API_KEY` 是否正确，确保有足够的配额

**Q: 图片不显示？**  
A: 
1. 检查 Unsplash API Key 是否配置
2. 确认网络连接正常
3. 查看终端日志中的错误信息

**Q: 自定义图片没有显示在封面？**  
A: 
1. 确保上传的是第一张图片
2. 检查文章第一个内容块是否为图片类型
3. 查看终端调试输出

**Q: 完整长图生成失败？**  
A: 这是已知问题，可以使用分页图片，质量更高且更适合小红书发布

**Q: 如何更改字体？**  
A: 在 `template.html` 中修改 Google Fonts 链接和 `font-family`

## 📝 开发计划

- [ ] 支持更多文学风格
- [ ] 添加 Markdown 导入功能
- [ ] 自定义配色方案
- [ ] 批量生成功能
- [ ] 导出为 PDF

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交改动 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [Google Gemini](https://ai.google.dev/) - AI 文章生成
- [Unsplash](https://unsplash.com) - 高质量图片
- [Google Fonts](https://fonts.google.com) - Noto Serif SC
- [Playwright](https://playwright.dev) - 浏览器自动化
- [Streamlit](https://streamlit.io) - 快速 Web UI 开发

---

<p align="center">
  <b>Made with ❤️ for Content Creators</b><br>
  如果这个项目对你有帮助，请给个 ⭐️ Star
</p>
