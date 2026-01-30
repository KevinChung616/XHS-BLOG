#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动化杂志风长图生成器
Automated Magazine-Style Image Generator

使用 Python + Playwright + Jinja2 生成高质量的杂志风长图
适用于小红书、微信公众号等平台
"""

import os
import json
import requests
from pathlib import Path
from jinja2 import Template
from playwright.sync_api import sync_playwright
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class MagazineImageGenerator:
    """杂志风长图生成器主类"""
    
    def __init__(self, unsplash_access_key: Optional[str] = None):
        """
        初始化生成器
        
        Args:
            unsplash_access_key: Unsplash API 访问密钥
        """
        self.unsplash_access_key = unsplash_access_key or os.getenv('UNSPLASH_ACCESS_KEY')
        self.template_path = Path(__file__).parent / 'template.html'
        self.output_dir = Path(__file__).parent / 'output'
        self.output_dir.mkdir(exist_ok=True)
        
    def get_unsplash_url(self, keyword: str, width: int = 800, height: int = 600) -> str:
        """
        从 Unsplash API 获取图片 URL
        
        Args:
            keyword: 图片搜索关键词
            width: 图片宽度
            height: 图片高度
            
        Returns:
            图片 URL，失败时返回 picsum.photos 占位图
        """
        if not self.unsplash_access_key:
            print(f"⚠️  未配置 UNSPLASH_ACCESS_KEY，使用占位图: {keyword}")
            return f"https://picsum.photos/{width}/{height}?random={hash(keyword)}"
        
        try:
            headers = {
                'Authorization': f'Client-ID {self.unsplash_access_key}'
            }
            params = {
                'query': keyword,
                'per_page': 1,
                'orientation': 'landscape'
            }
            
            response = requests.get(
                'https://api.unsplash.com/search/photos',
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            if data['results']:
                image_url = data['results'][0]['urls']['regular']
                print(f"✅ 获取 Unsplash 图片成功: {keyword}")
                return image_url
            else:
                print(f"⚠️  未找到关键词 '{keyword}' 的图片，使用占位图")
                return f"https://picsum.photos/{width}/{height}?random={hash(keyword)}"
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Unsplash API 请求失败: {e}，使用占位图")
            return f"https://picsum.photos/{width}/{height}?random={hash(keyword)}"
    
    def process_images(self, content_blocks: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        处理内容块中的图片，获取 Unsplash 图片 URL
        
        Args:
            content_blocks: 原始内容块列表
            
        Returns:
            处理后的内容块列表（包含图片 URL）
        """
        processed_blocks = []
        
        for block in content_blocks:
            block_copy = block.copy()
            
            # 如果是图片类型且没有 URL（不是自定义图片），获取 URL
            if block['type'] in ['image', 'image_keyword']:
                if 'url' not in block or not block.get('_custom'):
                    # 没有自定义 URL，从 Unsplash 获取
                    keyword = block['value']
                    # 确保 keyword 是字符串
                    if isinstance(keyword, list):
                        keyword = ' '.join(str(k) for k in keyword)
                    elif not isinstance(keyword, str):
                        keyword = str(keyword)
                    
                    block_copy['url'] = self.get_unsplash_url(keyword)
                    print(f"📷 处理图片: {keyword}")
                else:
                    # 已有自定义 URL，直接使用
                    print(f"📷 使用自定义图片: {block.get('value', 'custom')}")
            
            processed_blocks.append(block_copy)
        
        return processed_blocks
    
    def render_html(self, data: Dict[str, Any]) -> str:
        """
        使用 Jinja2 渲染 HTML
        
        Args:
            data: 包含标题、内容块等的数据字典
            
        Returns:
            渲染后的 HTML 文件路径
        """
        # 读取模板
        with open(self.template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 处理图片
        data['content_blocks'] = self.process_images(data['content_blocks'])
        
        # 渲染模板
        template = Template(template_content)
        html_output = template.render(**data)
        
        # 保存临时 HTML 文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_html_path = self.output_dir / f'temp_{timestamp}.html'
        
        with open(temp_html_path, 'w', encoding='utf-8') as f:
            f.write(html_output)
        
        print(f"📄 HTML 渲染完成: {temp_html_path}")
        return str(temp_html_path)
    
    def capture_screenshot(self, html_path: str, title: str, output_folder_name: Optional[str] = None, 
                          max_retries: int = 3, aspect_ratio: str = "3:4") -> Dict[str, Any]:
        """
        使用 Playwright 截图生成高清长图，并按指定比例分段生成竖屏图片
        
        Args:
            html_path: HTML 文件路径
            title: 文章标题（用于创建文件夹）
            output_folder_name: 输出文件夹名（可选，默认使用标题）
            max_retries: 最大重试次数
            aspect_ratio: 截图比例，支持 "3:4" 或 "9:16"
            
        Returns:
            包含长图路径和分段图片路径列表的字典
        """
        # 根据比例设置页面尺寸（符合小红书官方规格）
        PAGE_WIDTH = 1080  # 小红书推荐宽度
        if aspect_ratio == "9:16":
            PAGE_HEIGHT = 1920  # 16:9 比例
        else:  # 默认 3:4
            PAGE_HEIGHT = 1440  # 小红书推荐高度 1080x1440
        
        print(f"📐 截图比例: {aspect_ratio}, 页面尺寸: {PAGE_WIDTH}x{PAGE_HEIGHT}px")
        
        # 创建以标题命名的输出文件夹
        if output_folder_name is None:
            # 清理标题中的特殊字符
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_', '，', '。')).strip()
            safe_title = safe_title.replace(' ', '_')
            if not safe_title:
                safe_title = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_folder_name = safe_title
        
        output_folder = self.output_dir / output_folder_name
        output_folder.mkdir(exist_ok=True)
        
        print(f"🚀 启动 Playwright 浏览器...")
        print(f"📁 输出文件夹: {output_folder}")
        
        result = {
            'folder': str(output_folder),
            'full_image': None,
            'pages': []
        }
        
        # 添加重试机制
        last_error = None
        for attempt in range(max_retries):
            try:
                print(f"🔄 尝试 {attempt + 1}/{max_retries}...")
                result = self._do_screenshot(html_path, output_folder, PAGE_WIDTH, PAGE_HEIGHT, aspect_ratio)
                break  # 成功则退出重试循环
            except Exception as e:
                last_error = e
                print(f"❌ 尝试 {attempt + 1} 失败: {str(e)[:200]}")
                if attempt < max_retries - 1:
                    print(f"⏳ 等待 2 秒后重试...")
                    import time
                    time.sleep(2)
                else:
                    print(f"❌ 已达到最大重试次数，放弃")
                    raise Exception(f"截图失败（已重试 {max_retries} 次）: {str(last_error)[:200]}")
        
        return result
    
    def _do_screenshot(self, html_path: str, output_folder: Path, PAGE_WIDTH: int, PAGE_HEIGHT: int, aspect_ratio: str = "3:4") -> Dict[str, Any]:
        """执行实际的截图操作（内部方法）"""
        result = {
            'folder': str(output_folder),
            'full_image': None,
            'pages': []
        }
        
        with sync_playwright() as p:
            # 优先尝试 webkit（在 macOS 上更稳定），失败则使用 chromium
            try:
                print("  📱 尝试使用 WebKit 浏览器...")
                browser = p.webkit.launch(
                    headless=True
                )
                browser_type = "WebKit"
            except Exception as webkit_error:
                print(f"  ⚠️  WebKit 启动失败: {str(webkit_error)[:100]}")
                print("  🌐 切换到 Chromium 浏览器...")
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        '--disable-dev-shm-usage',
                        '--disable-gpu',
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-software-rasterizer'
                    ]
                )
                browser_type = "Chromium"
            
            print(f"  ✅ {browser_type} 浏览器已启动")
            
            # 创建浏览器上下文，模拟高分屏手机
            context = browser.new_context(
                viewport={'width': PAGE_WIDTH, 'height': 800},
                device_scale_factor=3.0,  # 模拟 Retina 屏，确保文字清晰
            )
            
            # 创建新页面
            page = context.new_page()
            
            # 加载本地 HTML 文件
            file_url = f'file://{os.path.abspath(html_path)}'
            print(f"📖 加载页面: {file_url}")
            page.goto(file_url, wait_until='networkidle')
            
            # 等待图片加载完成
            page.wait_for_selector('img', state='visible', timeout=10000)
            page.wait_for_timeout(2000)  # 额外等待 2 秒确保所有内容渲染完成
            
            # 获取页面总高度
            total_height = page.evaluate('document.body.scrollHeight')
            print(f"📏 页面总高度: {total_height}px")
            
            # 1. 生成完整长图
            full_image_path = output_folder / 'full.png'
            print(f"📸 正在生成完整长图...")
            try:
                page.screenshot(path=str(full_image_path), full_page=True)
                if full_image_path.exists():
                    print(f"✅ 完整长图生成成功: {full_image_path.name}")
                    result['full_image'] = str(full_image_path)
                else:
                    print(f"⚠️ 完整长图文件未生成")
                    result['full_image'] = None
            except Exception as e:
                print(f"❌ 完整长图生成失败: {str(e)[:200]}")
                result['full_image'] = None
            
            # 2. 按 3:4 比例分段截图 - 智能分页，避免截断图片和文字
            print(f"\n📄 开始智能分页截图...")
            
            # 获取所有内容块的位置信息
            content_blocks_info = page.evaluate('''() => {
                const blocks = document.querySelectorAll('.content-block');
                return Array.from(blocks).map(block => {
                    const rect = block.getBoundingClientRect();
                    const scrollY = window.pageYOffset || document.documentElement.scrollTop;
                    return {
                        index: parseInt(block.getAttribute('data-block-index')),
                        type: block.getAttribute('data-block-type'),
                        top: rect.top + scrollY,
                        bottom: rect.bottom + scrollY,
                        height: rect.height
                    };
                });
            }''')
            
            print(f"  📦 检测到 {len(content_blocks_info)} 个内容块")
            
            # 智能计算分页点
            break_points = self._calculate_smart_breakpoints(
                content_blocks_info, 
                total_height, 
                PAGE_HEIGHT
            )
            
            print(f"  ✂️  计算出 {len(break_points)} 个分页点")
            
            # 定义重叠高度（大约2-3行文字的高度）
            OVERLAP_HEIGHT = 150  # 150px 重叠，约2行文字
            
            # 根据分页点截图
            for page_num, (start_y, end_y) in enumerate(break_points, 1):
                # 第一页（封面）不需要重叠
                if page_num == 1:
                    actual_start = start_y
                else:
                    # 从第二页开始，向上扩展重叠区域
                    actual_start = max(0, start_y - OVERLAP_HEIGHT)
                
                actual_height = end_y - actual_start
                
                # 确保高度有效且不超过最大高度
                if actual_height <= 0:
                    continue
                
                # 限制最大高度为页面高度的1.5倍
                max_height = int(PAGE_HEIGHT * 1.5)
                if actual_height > max_height:
                    actual_height = max_height
                
                page_image_path = output_folder / f'page-{page_num}.png'
                
                try:
                    # 先恢复默认viewport以确保页面完整渲染
                    page.set_viewport_size({'width': PAGE_WIDTH, 'height': 800})
                    
                    # 滚动到目标位置（使用实际起始位置）
                    page.evaluate(f'window.scrollTo(0, {actual_start})')
                    page.wait_for_timeout(500)  # 等待滚动和渲染完成
                    
                    # 调整viewport以匹配实际高度
                    page.set_viewport_size({'width': PAGE_WIDTH, 'height': actual_height})
                    page.wait_for_timeout(300)  # 等待viewport调整完成
                    
                    # 截图（此时viewport正好是我们需要的部分）
                    page.screenshot(path=str(page_image_path))
                    
                    overlap_info = f"(重叠: {start_y - actual_start}px)" if page_num > 1 else "(封面)"
                    print(f"  ✅ 第 {page_num} 页: {page_image_path.name} (起始: {actual_start}px, 高度: {actual_height}px) {overlap_info}")
                    result['pages'].append(str(page_image_path))
                    
                except Exception as e:
                    print(f"  ⚠️  第 {page_num} 页截图失败: {str(e)[:100]}")
                    continue
            
            # 恢复初始viewport
            page.set_viewport_size({'width': PAGE_WIDTH, 'height': 800})
            
            print(f"\n🎉 共生成 {len(result['pages'])} 页图片")
            
            # 关闭浏览器
            context.close()
            browser.close()
        
        return result
    
    def _calculate_smart_breakpoints(self, content_blocks: List[Dict], total_height: int, page_height: int) -> List[tuple]:
        """
        智能计算分页断点，避免截断图片和文字
        
        Args:
            content_blocks: 内容块位置信息列表
            total_height: 页面总高度
            page_height: 每页高度
            
        Returns:
            分页断点列表 [(start_y, end_y), ...]
        """
        breakpoints = []
        current_start = 0
        page_num = 0
        
        # 容差范围：更大的容差以确保不截断内容
        TOLERANCE = 150  # 150px 容差
        MIN_PAGE_HEIGHT = 300  # 最小页面高度
        
        print(f"  📊 总高度: {total_height}px, 每页高度: {page_height}px")
        print(f"  📦 内容块数量: {len(content_blocks)}")
        
        while current_start < total_height:
            page_num += 1
            remaining_height = total_height - current_start
            print(f"\n  🔍 处理第 {page_num} 页，起始位置: {current_start}px，剩余高度: {remaining_height}px")
            
            # 理想的结束位置
            ideal_end = current_start + page_height
            
            # 如果理想结束位置超过总高度，直接使用总高度
            if ideal_end >= total_height:
                breakpoints.append((current_start, total_height))
                print(f"  ✅ 第 {page_num} 页: {current_start}px → {total_height}px (剩余所有内容)")
                break
            
            # 查找在理想结束位置附近的最佳分页点
            best_break = ideal_end
            best_reason = "默认分页"
            
            # 收集可能的分页点
            candidates = []
            
            # 查找理想结束位置附近的内容块边界
            for block in content_blocks:
                block_top = block['top']
                block_bottom = block['bottom']
                block_height = block['height']
                
                # 如果块完全在当前页之前，跳过
                if block_bottom <= current_start:
                    continue
                
                # 如果块完全在搜索范围之后，停止搜索
                if block_top > ideal_end + TOLERANCE:
                    break
                
                # 情况1：图片块 - 绝对优先避免截断
                if block['type'] == 'image':
                    # 如果图片跨越理想分页线
                    if block_top < ideal_end < block_bottom:
                        # 选项A: 将分页点移到图片之前
                        if block_top - current_start >= MIN_PAGE_HEIGHT:
                            candidates.append((block_top, f"图片前分页 (避免截断图片)", 100))
                        
                        # 选项B: 将分页点移到图片之后
                        if block_bottom - current_start <= page_height * 1.3:  # 允许超出30%
                            candidates.append((block_bottom, f"图片后分页 (包含完整图片)", 90))
                    
                    # 图片紧邻理想分页点
                    elif abs(block_top - ideal_end) <= TOLERANCE:
                        candidates.append((block_top, f"图片前精确分页", 85))
                    elif abs(block_bottom - ideal_end) <= TOLERANCE:
                        candidates.append((block_bottom, f"图片后精确分页", 85))
                
                # 情况2：标题 - 次优先，避免在标题处截断
                elif block['type'] == 'header':
                    # 标题不应该出现在页面末尾
                    if block_top < ideal_end < block_bottom:
                        # 将分页点移到标题之前
                        if block_top - current_start >= MIN_PAGE_HEIGHT:
                            candidates.append((block_top, f"标题前分页 (避免孤立标题)", 80))
                    elif abs(block_top - ideal_end) <= TOLERANCE:
                        if block_top - current_start >= MIN_PAGE_HEIGHT:
                            candidates.append((block_top, f"标题前边界分页", 70))
                
                # 情况3：文本段落 - 在段落边界分页
                elif block['type'] == 'text':
                    # 段落被截断
                    if block_top < ideal_end < block_bottom:
                        # 如果段落很短，尝试在段落前分页
                        if block_height < 100 and block_top - current_start >= MIN_PAGE_HEIGHT:
                            candidates.append((block_top, f"短段落前分页", 60))
                        # 如果段落很长，尝试在段落后分页
                        elif block_bottom - ideal_end < TOLERANCE:
                            candidates.append((block_bottom, f"长段落后分页", 55))
                    # 段落边界接近理想分页点
                    elif abs(block_bottom - ideal_end) <= TOLERANCE:
                        candidates.append((block_bottom, f"段落后边界分页", 65))
                    elif abs(block_top - ideal_end) <= TOLERANCE:
                        if block_top - current_start >= MIN_PAGE_HEIGHT:
                            candidates.append((block_top, f"段落前边界分页", 60))
            
            # 从候选点中选择最佳分页点
            if candidates:
                # 按优先级排序
                candidates.sort(key=lambda x: x[2], reverse=True)
                best_break = candidates[0][0]
                best_reason = candidates[0][1]
                print(f"  ✂️  选择分页点: {best_reason}, 位置: {best_break}px")
            else:
                print(f"  ℹ️  无候选点，使用默认分页位置: {best_break}px")
            
            # 确保不会产生过小的页面
            if best_break - current_start < MIN_PAGE_HEIGHT:
                best_break = min(current_start + page_height, total_height)
                best_reason = "强制最小高度"
                print(f"  ⚠️  页面过小，{best_reason}, 调整为: {best_break}px")
            
            breakpoints.append((current_start, best_break))
            print(f"  ✅ 第 {page_num} 页确认: {current_start}px → {best_break}px (高度: {best_break - current_start}px, {best_reason})")
            current_start = best_break
            
            # 检查是否还有剩余内容未处理
            if current_start < total_height:
                remaining = total_height - current_start
                print(f"  📏 更新后剩余内容: {remaining}px")
                # 如果剩余内容非常少，合并到上一页
                if remaining < MIN_PAGE_HEIGHT and len(breakpoints) > 0:
                    # 移除最后一个分页点，重新创建包含所有剩余内容的分页
                    last_start, _ = breakpoints.pop()
                    breakpoints.append((last_start, total_height))
                    print(f"  🔄 剩余内容过少({remaining}px)，合并到最后一页: {last_start}px → {total_height}px")
                    break
        
        print(f"\n  ✅ 分页完成，共 {len(breakpoints)} 页")
        return breakpoints
    
    def generate(self, data: Dict[str, Any], output_folder_name: Optional[str] = None) -> Dict[str, Any]:
        """
        一键生成杂志风长图及分段图片
        
        Args:
            data: 包含标题、内容块等的数据字典
            output_folder_name: 输出文件夹名（可选，默认使用标题）
            
        Returns:
            包含输出文件夹、完整长图和分段图片路径的字典
        """
        print("=" * 50)
        print("🎨 杂志风长图生成器启动")
        print("=" * 50)
        
        # 1. 渲染 HTML
        html_path = self.render_html(data)
        
        # 2. 截图导出（包含长图和分段）
        result = self.capture_screenshot(html_path, data['title'], output_folder_name)
        
        # 3. 删除临时 HTML 文件
        try:
            os.remove(html_path)
            print(f"🗑️  已删除临时文件: {html_path}")
        except Exception as e:
            print(f"⚠️  删除临时文件失败: {e}")
        
        print("=" * 50)
        print("🎉 生成完成！")
        print("=" * 50)
        
        return result


def create_sample_data() -> Dict[str, Any]:
    """
    创建示例数据
    
    Returns:
        符合数据结构规范的示例 JSON
    """
    return {
        "title": "慢下来，感受生活的纹理",
        "word_count": 1200,
        "read_time": 5,
        "rednote_id": "aesthetic_life_123",
        "quote": "真正的生活美学，不在于拥有多少，而在于感受多深。",
        "content_blocks": [
            {
                "type": "text",
                "value": "清晨的第一缕阳光透过窗帘洒进房间，空气中弥漫着咖啡的香气。这是我最喜欢的时刻，一切都还未开始，一切都充满可能。"
            },
            {
                "type": "image_keyword",
                "value": "minimalist coffee workspace"
            },
            {
                "type": "header",
                "value": "一、留白的艺术"
            },
            {
                "type": "text",
                "value": "我们总是害怕空白，害怕无所事事。于是日程表被填得满满当当，家里的每个角落都塞满物品。但真正的美，往往藏在留白之中。"
            },
            {
                "type": "text",
                "value": "就像传统的中国水墨画，大片的空白不是缺失，而是意境的延伸。生活也是如此，适当的留白，才能让我们有空间呼吸、思考、感受。"
            },
            {
                "type": "image_keyword",
                "value": "minimal interior design"
            },
            {
                "type": "header",
                "value": "二、仪式感的力量"
            },
            {
                "type": "text",
                "value": "有人说仪式感是矫情，但我认为，仪式感是对生活的尊重。每天早晨用心煮一杯咖啡，周末给自己插一束花，睡前点一支香薰蜡烛——这些小小的仪式，让平凡的日子变得值得期待。"
            },
            {
                "type": "text",
                "value": "仪式感不需要昂贵的代价，它只需要你愿意慢下来，用心对待每一个当下。"
            },
            {
                "type": "image_keyword",
                "value": "cozy reading corner"
            },
            {
                "type": "header",
                "value": "三、回归简单"
            },
            {
                "type": "text",
                "value": "在这个信息爆炸的时代，我们被无数声音裹挟着前进。社交媒体告诉我们要活得精彩，要不断打卡、分享、证明。但真正的生活，或许恰恰相反。"
            },
            {
                "type": "text",
                "value": "关掉手机，泡一壶茶，翻开一本实体书。让时间慢下来，让心静下来。这些看似无用的时刻，才是生活最珍贵的馈赠。"
            }
        ]
    }


def main():
    """主函数"""
    # 从环境变量读取 API Key（可选）
    # 如果没有配置，会自动使用占位图
    unsplash_key = os.getenv('UNSPLASH_ACCESS_KEY')
    
    # 创建生成器实例
    generator = MagazineImageGenerator(unsplash_access_key=unsplash_key)
    
    # 使用示例数据
    sample_data = create_sample_data()
    
    # 生成长图和分段图片
    result = generator.generate(data=sample_data)
    
    print(f"\n📁 输出文件夹: {result['folder']}")
    print(f"📄 完整长图: {os.path.basename(result['full_image'])}")
    print(f"📑 分段图片: 共 {len(result['pages'])} 页")
    for i, page_path in enumerate(result['pages'], 1):
        print(f"   - {os.path.basename(page_path)}")
    print(f"\n💡 提示: 可以设置环境变量 UNSPLASH_ACCESS_KEY 以使用真实图片")


if __name__ == '__main__':
    main()
