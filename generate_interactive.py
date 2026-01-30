#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交互式杂志风长图生成器
使用 Gemini API 生成文章内容
"""

import os
import webbrowser
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv
from tqdm import tqdm
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
import google.generativeai as genai
from main import MagazineImageGenerator

# 加载环境变量
load_dotenv()

console = Console()


class InteractiveMagazineGenerator:
    """交互式杂志生成器"""
    
    def __init__(self):
        self.console = console
        self.generator = None
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.unsplash_api_key = os.getenv('UNSPLASH_ACCESS_KEY')
        
    def setup_gemini(self):
        """设置 Gemini API"""
        if not self.gemini_api_key:
            self.console.print("\n[yellow]⚠️  未找到 GEMINI_API_KEY 环境变量[/yellow]")
            self.gemini_api_key = Prompt.ask("请输入您的 Gemini API Key")
            
            # 保存到 .env 文件
            env_path = Path(__file__).parent / '.env'
            with open(env_path, 'a', encoding='utf-8') as f:
                f.write(f"\n\nGEMINI_API_KEY={self.gemini_api_key}\n")
            
        genai.configure(api_key=self.gemini_api_key)
        self.console.print("[green]✅ Gemini API 配置成功[/green]")
    
    def get_user_input(self) -> Dict[str, str]:
        """获取用户输入"""
        self.console.print("\n" + "="*60)
        self.console.print(Panel.fit(
            "[bold cyan]🎨 杂志风长图生成器 - 交互模式[/bold cyan]",
            border_style="cyan"
        ))
        self.console.print("="*60 + "\n")
        
        # 文章标题
        title = Prompt.ask("[bold]📝 请输入文章标题[/bold]")
        
        # 文风选择
        self.console.print("\n[bold]✨ 请选择文风:[/bold]")
        styles = {
            "1": "温暖治愈 - 温柔细腻，充满人文关怀",
            "2": "极简主义 - 简洁有力，留白美学",
            "3": "文艺清新 - 诗意浪漫，充满想象",
            "4": "理性思考 - 逻辑清晰，深度分析",
            "5": "自定义 - 自己输入文风描述"
        }
        
        for key, value in styles.items():
            self.console.print(f"  {key}. {value}")
        
        style_choice = Prompt.ask("\n选择文风", choices=["1", "2", "3", "4", "5"], default="1")
        
        if style_choice == "1":
            writing_style = "温暖治愈，语言温柔细腻，充满人文关怀，像和朋友聊天一样娓娓道来"
        elif style_choice == "2":
            writing_style = "极简主义，语言简洁有力，善用留白，每句话都恰到好处"
        elif style_choice == "3":
            writing_style = "文艺清新，富有诗意和想象力，用比喻和意象营造美感"
        elif style_choice == "4":
            writing_style = "理性思考，逻辑清晰，善于分析，深入浅出"
        else:
            writing_style = Prompt.ask("请描述您想要的文风")
        
        # 内容关键词
        keywords = Prompt.ask("\n[bold]🔑 请输入内容关键词[/bold] (用逗号分隔)")
        
        # 小红书ID
        rednote_id = Prompt.ask("\n[bold]📱 请输入小红书ID[/bold]", default="aesthetic_life")
        
        # 是否需要图片
        need_images = Confirm.ask("\n[bold]🖼️  是否为每个段落生成配图？[/bold]", default=False)
        
        return {
            "title": title,
            "writing_style": writing_style,
            "keywords": keywords,
            "rednote_id": rednote_id,
            "need_images": need_images
        }
    
    def generate_article_with_gemini(self, user_input: Dict[str, str]) -> Dict[str, Any]:
        """使用 Gemini 生成文章"""
        self.console.print("\n[cyan]🤖 正在使用 Gemini 生成文章...[/cyan]")
        
        # 构建提示词
        image_instruction = """
每个段落后可以添加一个图片关键词（使用英文，描述图片场景）。
格式为：[IMAGE: keyword description]
例如：[IMAGE: minimalist coffee workspace with morning light]
"""
        
        prompt = f"""# Role
你是一位精通中外文学风格的**深度文学模仿大师**。你不仅能捕捉作家的遣词造句，更能洞察其背后的哲学思考、情感基调和观察世界的独特视角。

# Task
请以指定文风，围绕关键词"{user_input['keywords']}"，创作一篇标题为《{user_input['title']}》的文章。

# 目标文风
{user_input['writing_style']}

# Process - 风格解构（内化于写作，不输出分析）
在正式写作前，请深度内化以下维度：
1. **词汇特征**：根据上述文风选择相应的词汇风格（古朴/方言化/华丽/极简冷峻）
2. **句式节奏**：把握该文风的句式特点（长句叠用/短促有力/舒缓从容）
3. **感官偏好**：运用该文风的描写偏好（视觉/听觉/触觉/心理独白）
4. **核心母题**：贯穿该文风的精神内核（苦难/宿命/荒诞/温情/反思）
5. **标志性意象**：创造或运用符合该文风气质的意象和隐喻

# 写作要求
- 标题：《{user_input['title']}》
- 关键词：{user_input['keywords']}
- 字数：1000-1500字
- 结构：分3-4个小节，每个小节有一个小标题
- 开头：需要一句符合该文风气质的金句引用
- 适合：小红书平台阅读
{'- 图片：' + image_instruction if user_input['need_images'] else ''}

# Constraints - 关键约束
1. **沉浸式写作**：直接以该文风写作，不要出现"这就像某某作家说的"这种跳出戏外的评论
2. **拒绝刻板印象**：不要只堆砌表面辞藻，要抓住该文风的"神韵"和底层逻辑
3. **内容融合**：将主题完美融入该文风的世界观中，想象该作家会如何看待和表达这一主题
4. **细节真实**：用具体细节和场景替代空洞概念，让每个段落都有画面感和在场感
5. **语言统一**：从金句到正文，全文保持同一文风的语言质感和节奏

# Output Format
请按以下JSON格式输出：
{{
    "quote": "符合该文风气质的金句引用",
    "sections": [
        {{
            "header": "小标题一（体现该文风的表达方式）",
            "paragraphs": ["段落1", "段落2"],
            "image_keyword": "image description" // 可选，仅在有图片需求时
        }},
        ...
    ]
}}

只输出JSON，不要有其他说明文字。请开始创作。"""

        with tqdm(total=1, desc="生成文章", bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt}') as pbar:
            model = genai.GenerativeModel('gemini-3-pro-preview')
            response = model.generate_content(prompt)
            pbar.update(1)
        
        # 解析响应
        import json
        import re
        
        response_text = response.text.strip()
        # 提取JSON部分（去除markdown代码块标记）
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            response_text = json_match.group(1)
        elif response_text.startswith('```') and response_text.endswith('```'):
            response_text = response_text.strip('`').strip()
            if response_text.startswith('json'):
                response_text = response_text[4:].strip()
        
        try:
            article_data = json.loads(response_text)
        except json.JSONDecodeError as e:
            self.console.print(f"[red]❌ JSON解析失败: {e}[/red]")
            self.console.print(f"[yellow]原始响应:\n{response_text}[/yellow]")
            raise
        
        # 转换为我们的数据格式
        content_blocks = []
        word_count = 0
        
        # 添加第一张图片（必须有）
        if user_input['need_images']:
            # 从标题提取关键词作为第一张图片
            first_image_keyword = f"{user_input['title']} aesthetic scene"
            content_blocks.append({
                "type": "image_keyword",
                "value": first_image_keyword
            })
        
        for section in article_data['sections']:
            # 小标题
            content_blocks.append({
                "type": "header",
                "value": section['header']
            })
            
            # 段落
            for paragraph in section['paragraphs']:
                word_count += len(paragraph)
                content_blocks.append({
                    "type": "text",
                    "value": paragraph
                })
            
            # 图片（如果有）
            if user_input['need_images'] and 'image_keyword' in section and section['image_keyword']:
                content_blocks.append({
                    "type": "image_keyword",
                    "value": section['image_keyword']
                })
        
        read_time = max(1, word_count // 300)  # 假设每分钟阅读300字
        
        result = {
            "title": user_input['title'],
            "word_count": word_count,
            "read_time": read_time,
            "rednote_id": user_input['rednote_id'],
            "quote": article_data.get('quote', ''),
            "content_blocks": content_blocks
        }
        
        self.console.print(f"[green]✅ 文章生成成功！共 {word_count} 字，预计阅读 {read_time} 分钟[/green]")
        
        return result
    
    def generate_images(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成图片（带进度条）"""
        self.console.print("\n[cyan]📸 开始生成图片...[/cyan]")
        
        # 创建生成器实例
        self.generator = MagazineImageGenerator(unsplash_access_key=self.unsplash_api_key)
        
        # 使用tqdm显示总体进度
        with tqdm(total=4, desc="总进度", position=0) as pbar:
            pbar.set_description("1/4 渲染HTML")
            html_path = self.generator.render_html(article_data)
            pbar.update(1)
            
            pbar.set_description("2/4 启动浏览器")
            # 在capture_screenshot内部完成
            pbar.update(1)
            
            pbar.set_description("3/4 生成图片")
            result = self.generator.capture_screenshot(html_path, article_data['title'])
            pbar.update(1)
            
            pbar.set_description("4/4 完成")
            pbar.update(1)
        
        return result
    
    def show_preview(self, result: Dict[str, Any]):
        """在浏览器中预览图片"""
        self.console.print("\n" + "="*60)
        self.console.print("[bold green]🎉 生成完成！[/bold green]")
        self.console.print("="*60 + "\n")
        
        # 显示文件列表
        table = Table(title="生成的文件", show_header=True, header_style="bold magenta")
        table.add_column("序号", style="dim", width=6)
        table.add_column("文件名", style="cyan")
        table.add_column("大小", justify="right", style="green")
        
        # 完整长图
        full_path = Path(result['full_image'])
        full_size = full_path.stat().st_size / 1024  # KB
        table.add_row("0", "full.png (完整长图)", f"{full_size:.1f} KB")
        
        # 分页图片
        for i, page_path in enumerate(result['pages'], 1):
            page_file = Path(page_path)
            page_size = page_file.stat().st_size / 1024
            table.add_row(str(i), f"page-{i}.png", f"{page_size:.1f} KB")
        
        self.console.print(table)
        
        # 创建HTML预览页面
        preview_html = self._create_preview_html(result)
        
        if Confirm.ask("\n[bold]🌐 是否在浏览器中预览图片？[/bold]", default=True):
            webbrowser.open(f'file://{preview_html}')
            self.console.print(f"\n[green]✅ 已在浏览器中打开预览[/green]")
        
        self.console.print(f"\n📁 输出文件夹: [cyan]{result['folder']}[/cyan]")
    
    def _create_preview_html(self, result: Dict[str, Any]) -> str:
        """创建预览HTML页面"""
        folder = Path(result['folder'])
        preview_path = folder / 'preview.html'
        
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>图片预览</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        h1 {{
            color: white;
            text-align: center;
            margin-bottom: 40px;
            font-size: 32px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        .gallery {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 30px;
        }}
        .image-card {{
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        .image-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.4);
        }}
        .image-card img {{
            width: 100%;
            height: auto;
            display: block;
        }}
        .image-info {{
            padding: 15px 20px;
            background: #f8f9fa;
        }}
        .image-name {{
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
        }}
        .image-size {{
            font-size: 14px;
            color: #666;
        }}
        .full-image {{
            grid-column: 1 / -1;
            max-width: 600px;
            margin: 0 auto;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎨 杂志风长图生成结果</h1>
        <div class="gallery">
"""
        
        # 添加完整长图
        full_img = Path(result['full_image'])
        full_size = full_img.stat().st_size / 1024
        html_content += f"""
            <div class="image-card full-image">
                <img src="{full_img.name}" alt="完整长图">
                <div class="image-info">
                    <div class="image-name">📄 完整长图</div>
                    <div class="image-size">{full_size:.1f} KB</div>
                </div>
            </div>
"""
        
        # 添加分页图片
        for i, page_path in enumerate(result['pages'], 1):
            page_file = Path(page_path)
            page_size = page_file.stat().st_size / 1024
            html_content += f"""
            <div class="image-card">
                <img src="{page_file.name}" alt="第{i}页">
                <div class="image-info">
                    <div class="image-name">📑 第 {i} 页</div>
                    <div class="image-size">{page_size:.1f} KB</div>
                </div>
            </div>
"""
        
        html_content += """
        </div>
    </div>
</body>
</html>
"""
        
        with open(preview_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(preview_path.absolute())
    
    def run(self):
        """运行交互式生成器"""
        try:
            # 1. 设置Gemini API
            self.setup_gemini()
            
            # 2. 获取用户输入
            user_input = self.get_user_input()
            
            # 3. 生成文章
            article_data = self.generate_article_with_gemini(user_input)
            
            # 4. 生成图片
            result = self.generate_images(article_data)
            
            # 5. 显示预览
            self.show_preview(result)
            
        except KeyboardInterrupt:
            self.console.print("\n\n[yellow]⚠️  用户取消操作[/yellow]")
        except Exception as e:
            self.console.print(f"\n[red]❌ 错误: {e}[/red]")
            import traceback
            traceback.print_exc()


def main():
    """主函数"""
    generator = InteractiveMagazineGenerator()
    generator.run()


if __name__ == '__main__':
    main()
