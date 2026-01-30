#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
杂志风长图生成器 - Streamlit Web UI
支持两种模式：AI生成 和 直接粘贴文章
"""

import os
import streamlit as st
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv
import google.generativeai as genai
from main import MagazineImageGenerator
from writing_styles import WRITING_STYLES, get_style_list, get_style_detail, get_style_prompt, format_style_preview
import base64
import json
import re

# 加载环境变量
load_dotenv()

# 页面配置
st.set_page_config(
    page_title="杂志风长图生成器",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 8px;
    }
    .success-box {
        padding: 1rem;
        background: #d4edda;
        border-left: 4px solid #28a745;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        background: #d1ecf1;
        border-left: 4px solid #0c5460;
        border-radius: 4px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


class WebMagazineGenerator:
    """Web版杂志生成器"""
    
    def __init__(self):
        self.generator = None
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.unsplash_api_key = os.getenv('UNSPLASH_ACCESS_KEY')
        self.temp_image_dir = Path(__file__).parent / 'output' / 'temp_uploads'
        self.temp_image_dir.mkdir(parents=True, exist_ok=True)
        
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
    
    def save_uploaded_images(self, uploaded_files) -> List[str]:
        """保存上传的图片，返回文件路径列表"""
        saved_paths = []
        
        for uploaded_file in uploaded_files:
            # 保存到临时目录
            file_path = self.temp_image_dir / uploaded_file.name
            with open(file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            saved_paths.append(str(file_path))
        
        return saved_paths
    
    def generate_with_ai(self, title: str, writing_style: str, keywords: str, 
                         rednote_id: str, need_images: bool, word_count_range: str = "1000-1500字",
                         custom_notes: str = "") -> Dict[str, Any]:
        """使用AI生成文章"""
        
        image_instruction = """
每个段落后可以添加一个图片关键词（使用英文，描述图片场景）。
格式为：[IMAGE: keyword description]
例如：[IMAGE: minimalist coffee workspace with morning light]
"""
        
        prompt = f"""# Role
你是一位精通中外文学风格的**深度文学模仿大师**。你不仅能捕捉作家的遣词造句，更能洞察其背后的哲学思考、情感基调和观察世界的独特视角。

# Task
请严格按照指定文风，以《{title}》为标题，围绕关键词"{keywords}"创作一篇文章。

# 目标文风分析
{writing_style}

# Process - 风格解构（内化于写作，不输出分析）
在正式写作前，请深度内化以下维度：
1. **词汇特征**：根据上述文风选择相应的词汇风格（古朴/方言化/华丽/极简冷峻）
2. **句式节奏**：把握该文风的句式特点（长句叠用/短促有力/舒缓从容）
3. **感官偏好**：运用该文风的描写偏好（视觉/听觉/触觉/心理独白）
4. **核心母题**：贯穿该文风的精神内核（苦难/宿命/荒诞/温情/反思）
5. **标志性意象**：创造或运用符合该文风气质的意象和隐喻

# 额外创作要求
{custom_notes if custom_notes else '无额外要求'}

# 写作要求
- 标题：《{title}》
- 关键词：{keywords}
- 字数：{word_count_range}
- 结构：分3-4个小节，每个小节有一个小标题
- 开头：需要一句符合该文风气质的金句引用
- 适合：小红书/公众号平台阅读
{'- 图片：' + image_instruction if need_images else ''}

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

        with st.spinner('🤖 AI正在生成文章...'):
            model = genai.GenerativeModel('gemini-3-pro-preview')
            response = model.generate_content(prompt)
        
        # 解析响应
        response_text = response.text.strip()
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            response_text = json_match.group(1)
        elif response_text.startswith('```') and response_text.endswith('```'):
            response_text = response_text.strip('`').strip()
            if response_text.startswith('json'):
                response_text = response_text[4:].strip()
        
        article_data = json.loads(response_text)
        
        # 转换为我们的数据格式
        content_blocks = []
        word_count = 0
        
        # 添加第一张图片（必须有）
        if need_images:
            first_image_keyword = f"{title} aesthetic scene"
            content_blocks.append({
                "type": "image_keyword",
                "value": first_image_keyword
            })
        
        for section in article_data['sections']:
            content_blocks.append({
                "type": "header",
                "value": section['header']
            })
            
            for paragraph in section['paragraphs']:
                word_count += len(paragraph)
                content_blocks.append({
                    "type": "text",
                    "value": paragraph
                })
            
            if need_images and 'image_keyword' in section and section['image_keyword']:
                content_blocks.append({
                    "type": "image_keyword",
                    "value": section['image_keyword']
                })
        
        read_time = max(1, word_count // 300)
        
        return {
            "title": title,
            "word_count": word_count,
            "read_time": read_time,
            "rednote_id": rednote_id,
            "quote": article_data.get('quote', ''),
            "content_blocks": content_blocks
        }
    
    def parse_article(self, title: str, article_text: str, rednote_id: str, 
                     add_first_image: bool, image_keyword: str = "") -> Dict[str, Any]:
        """解析用户粘贴的文章"""
        
        content_blocks = []
        word_count = 0
        quote = ""
        
        # 添加第一张图片
        if add_first_image:
            keyword = image_keyword if image_keyword else f"{title} aesthetic"
            content_blocks.append({
                "type": "image_keyword",
                "value": keyword
            })
        
        # 分段处理
        lines = article_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检测金句（引号包裹）
            if (line.startswith('"') and line.endswith('"')) or \
               (line.startswith('"') and line.endswith('"')):
                quote = line.strip('"').strip('"')
                continue
            
            # 检测小标题（一、二、三 或 数字开头）
            if re.match(r'^[一二三四五六七八九十\d]+[、\.]', line):
                content_blocks.append({
                    "type": "header",
                    "value": line
                })
            # 检测图片标记
            elif line.startswith('[IMAGE:') or line.startswith('[图片:'):
                img_keyword = re.sub(r'\[IMAGE:\s*|\[图片:\s*|\]', '', line, flags=re.IGNORECASE).strip()
                if img_keyword:
                    content_blocks.append({
                        "type": "image_keyword",
                        "value": img_keyword
                    })
            # 普通段落
            else:
                word_count += len(line)
                content_blocks.append({
                    "type": "text",
                    "value": line
                })
        
        read_time = max(1, word_count // 300)
        
        return {
            "title": title,
            "word_count": word_count,
            "read_time": read_time,
            "rednote_id": rednote_id,
            "quote": quote,
            "content_blocks": content_blocks
        }
    
    def generate_images(self, article_data: Dict[str, Any], custom_images: List[str] = None, aspect_ratio: str = "3:4") -> Dict[str, Any]:
        """生成图片
        
        Args:
            article_data: 文章数据
            custom_images: 自定义图片路径列表（可选）
            aspect_ratio: 截图比例 "3:4" 或 "9:16"
        """
        # 调试输出
        print(f"\n🔍 generate_images 调用:")
        print(f"  custom_images: {custom_images}")
        print(f"  content_blocks数量: {len(article_data.get('content_blocks', []))}")
        
        # 如果有自定义图片，预先标记并设置 URL
        if custom_images:
            print(f"  开始处理 {len(custom_images)} 张自定义图片...")
            image_index = 0
            for i, block in enumerate(article_data['content_blocks']):
                if block['type'] in ['image', 'image_keyword']:
                    if image_index < len(custom_images):
                        # 使用本地文件路径（Playwright支持file://协议）
                        block['url'] = f"file://{os.path.abspath(custom_images[image_index])}"
                        block['type'] = 'image'  # 标记为已处理的图片
                        block['_custom'] = True  # 标记为自定义图片
                        print(f"  ✅ Block[{i}]: 使用自定义图片 {image_index} - {os.path.basename(custom_images[image_index])}")
                        image_index += 1
                        st.info(f"✅ 使用自定义图片 {image_index}: {os.path.basename(custom_images[image_index-1])}")
        else:
            print(f"  ⚠️ 没有自定义图片")
        
        self.generator = MagazineImageGenerator(unsplash_access_key=self.unsplash_api_key)
        
        with st.spinner('📸 正在生成图片...'):
            html_path = self.generator.render_html(article_data)
            result = self.generator.capture_screenshot(html_path, article_data['title'], aspect_ratio=aspect_ratio)
        
        return result


def get_image_base64(image_path: str) -> str:
    """将图片转换为base64用于显示"""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def main():
    """主函数"""
    
    # 标题
    st.markdown('<h1 class="main-header">🎨 杂志风长图生成器</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">轻松创作小红书风格的精美长图</p>', unsafe_allow_html=True)
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 配置")
        
        # API状态
        gemini_key = os.getenv('GEMINI_API_KEY')
        unsplash_key = os.getenv('UNSPLASH_ACCESS_KEY')
        
        st.subheader("API 状态")
        if gemini_key:
            st.success("✅ Gemini API 已配置")
        else:
            st.warning("⚠️ Gemini API 未配置（AI生成功能不可用）")
            
        if unsplash_key:
            st.success("✅ Unsplash API 已配置")
        else:
            st.info("ℹ️ Unsplash API 未配置（将使用占位图）")
        
        st.divider()
        
        # 通用配置
        st.subheader("通用设置")
        rednote_id = st.text_input("小红书ID", value="北美码农选手", help="显示在图片底部的ID")
    
    # 主内容区域 - 两个Tab
    tab1, tab2 = st.tabs(["🤖 AI生成文章", "📝 粘贴现有文章"])
    
    generator = WebMagazineGenerator()
    
    # Tab 1: AI生成
    with tab1:
        st.header("AI 智能生成")
        st.markdown("通过简单的话题和关键点，让AI为您创作文章")
        
        # 文风选择区域
        st.subheader("✨ 选择文风")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # 文风列表
            style_names = get_style_list()
            selected_style = st.radio(
                "可用文风",
                options=style_names,
                label_visibility="collapsed"
            )
        
        with col2:
            # 文风详情展示
            if selected_style:
                style_detail = get_style_detail(selected_style)
                
                st.markdown(f"### {selected_style}")
                st.caption(f"*{style_detail['subtitle']}*")
                
                with st.expander("📖 查看文风详情", expanded=True):
                    st.markdown("**风格特点**")
                    st.info(style_detail['description'])
                    
                    st.markdown("**参考来源**")
                    st.text(style_detail['reference_source'])
                    
                    st.markdown("**参考示例**")
                    for example in style_detail['reference_examples']:
                        st.markdown(f"> {example}")
                    
                    st.markdown("**适合场景**")
                    for scene in style_detail['suitable_for']:
                        st.markdown(f"- {scene}")
        
        st.divider()
        
        # 内容输入区域
        col1, col2 = st.columns([2, 1])
        
        with col1:
            title = st.text_input("📝 文章标题", placeholder="例如：当AC的声音不再悦耳")
            
            keywords = st.text_area(
                "🔑 内容关键点",
                placeholder="输入文章要覆盖的关键点，用逗号分隔\n例如：信息学竞赛,压力,成长困惑",
                height=100
            )
        
        with col2:
            st.markdown("**📝 创作备注（可选）**")
            custom_notes = st.text_area(
                "额外要求",
                placeholder="输入任何额外创作要求，例如：\n• 以第三人称视角叙述\n• 整体基调偏积极/悲观\n• 加入更多具体案例\n• 观点中夹杂心灵按摩\n• 批判性更强一些",
                height=80,
                help="这里的备注会被AI作为额外指导，可以自由发挥",
                label_visibility="collapsed"
            )
            
            st.markdown("**🏷️ 封面标签**")
            magazine_label = st.text_input(
                "标签名称",
                value="生活美学",
                placeholder="例如：生活周刊、读书笔记、深度思考",
                help="显示在封面页左下角的标签",
                label_visibility="collapsed"
            )
            
            st.markdown("**🖼️ 图片配置**")
            need_images = st.checkbox("为段落添加配图", value=True, help="第一页始终有图")
            
            aspect_ratio = st.radio(
                "截图比例",
                options=["3:4 (小红书常规)", "9:16 (超长竖屏)"],
                index=0,
                help="选择图片的宽高比例"
            )
            # 提取实际比例值
            aspect_ratio_value = aspect_ratio.split()[0]
            
            st.markdown("**📊 文章长度**")
            word_count_range = st.selectbox(
                "字数范围",
                options=["1000-1500字", "1500-2000字", "2000-3000字"],
                index=0,
                label_visibility="collapsed"
            )
        
        # 图片上传区域
        st.divider()
        st.subheader("📤 自定义插图（可选）")
        st.markdown("上传图片替代AI生成的插图，未上传的位置将使用 Unsplash API 获取")
        
        uploaded_images = st.file_uploader(
            "选择图片文件",
            type=['png', 'jpg', 'jpeg', 'webp'],
            accept_multiple_files=True,
            help="支持多张图片，将按上传顺序插入文章"
        )
        
        if uploaded_images:
            st.info(f"✅ 已上传 {len(uploaded_images)} 张图片")
            cols = st.columns(min(len(uploaded_images), 3))
            for idx, img_file in enumerate(uploaded_images[:3]):
                with cols[idx]:
                    st.image(img_file, caption=img_file.name, use_container_width=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            generate_btn = st.button("✨ 开始生成", type="primary", use_container_width=True)
        
        if generate_btn:
            if not title or not keywords:
                st.error("❌ 请填写标题和关键点")
            elif not gemini_key:
                st.error("❌ 请先配置 Gemini API Key")
            else:
                try:
                    # 保存上传的图片
                    custom_image_paths = None
                    if uploaded_images:
                        custom_image_paths = generator.save_uploaded_images(uploaded_images)
                        st.info(f"📤 已保存 {len(custom_image_paths)} 张自定义图片")
                        for i, path in enumerate(custom_image_paths):
                            st.text(f"  [{i}] {path}")
                    
                    # 获取选中文风的prompt描述
                    style_prompt = get_style_prompt(selected_style)
                    
                    # 处理创作备注
                    notes_text = custom_notes.strip() if custom_notes else ""
                    
                    # 生成文章
                    article_data = generator.generate_with_ai(
                        title=title,
                        writing_style=style_prompt,
                        keywords=keywords,
                        rednote_id=rednote_id,
                        need_images=need_images,
                        word_count_range=word_count_range,
                        custom_notes=notes_text
                    )
                    
                    # 添加封面标签
                    article_data['magazine_label'] = magazine_label
                    
                    st.success(f"✅ 文章生成成功！共 {article_data['word_count']} 字，预计阅读 {article_data['read_time']} 分钟")
                    
                    # 保存到session state供编辑
                    st.session_state['draft_article'] = article_data
                    st.session_state['custom_images'] = custom_image_paths
                    st.session_state['rednote_id'] = rednote_id
                    st.session_state['aspect_ratio'] = aspect_ratio_value
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ 生成失败: {str(e)}")
        
        # 文章编辑和预览区域
        if 'draft_article' in st.session_state and 'result' not in st.session_state:
            st.divider()
            st.header("📝 编辑与确认")
            st.markdown("您可以对生成的文章进行修改，确认后再生成图片")
            
            draft = st.session_state['draft_article']
            
            # 编辑标题
            edited_title = st.text_input("📝 编辑标题", value=draft['title'], key="edit_title")
            
            # 编辑金句
            edited_quote = st.text_input("💬 编辑金句", value=draft.get('quote', ''), key="edit_quote")
            
            # 编辑内容块
            st.subheader("📄 编辑内容")
            edited_blocks = []
            
            for idx, block in enumerate(draft['content_blocks']):
                if block['type'] == 'header':
                    edited_value = st.text_input(
                        f"小标题 {idx+1}", 
                        value=block['value'], 
                        key=f"edit_header_{idx}"
                    )
                    edited_blocks.append({"type": "header", "value": edited_value})
                    
                elif block['type'] == 'text':
                    edited_value = st.text_area(
                        f"段落 {idx+1}", 
                        value=block['value'], 
                        height=100,
                        key=f"edit_text_{idx}"
                    )
                    edited_blocks.append({"type": "text", "value": edited_value})
                    
                elif block['type'] in ['image', 'image_keyword']:
                    # 图片块只显示，不编辑
                    st.caption(f"🖼️ 图片: {block['value']}")
                    edited_blocks.append(block)
            
            # HTML预览和生成按钮
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("👁️ HTML预览", use_container_width=True):
                    # 更新draft数据
                    preview_data = {
                        'title': edited_title,
                        'quote': edited_quote,
                        'content_blocks': edited_blocks,
                        'word_count': sum(len(b['value']) for b in edited_blocks if b['type'] == 'text'),
                        'read_time': max(1, sum(len(b['value']) for b in edited_blocks if b['type'] == 'text') // 300),
                        'rednote_id': st.session_state.get('rednote_id', '北美码农选手')
                    }
                    
                    # 生成预览HTML
                    temp_gen = MagazineImageGenerator()
                    html_path = temp_gen.render_html(preview_data)
                    
                    # 读取HTML内容
                    with open(html_path, 'r', encoding='utf-8') as f:
                        html_content = f.read()
                    
                    # 显示预览
                    st.components.v1.html(html_content, height=800, scrolling=True)
            
            with col2:
                if st.button("✅ 确认并生成图片", type="primary", use_container_width=True):
                    try:
                        # 更新文章数据
                        final_article = {
                            'title': edited_title,
                            'quote': edited_quote,
                            'content_blocks': edited_blocks,
                            'word_count': sum(len(b['value']) for b in edited_blocks if b['type'] == 'text'),
                            'read_time': max(1, sum(len(b['value']) for b in edited_blocks if b['type'] == 'text') // 300),
                            'rednote_id': st.session_state.get('rednote_id', '北美码农选手'),
                            'magazine_label': st.session_state['draft_article'].get('magazine_label', '生活美学')
                        }
                        
                        # 生成图片
                        custom_imgs = st.session_state.get('custom_images')
                        aspect_ratio = st.session_state.get('aspect_ratio', '3:4')
                        
                        # 调试输出
                        if custom_imgs:
                            st.info(f"🔍 检测到 {len(custom_imgs)} 张自定义图片:")
                            for i, img in enumerate(custom_imgs):
                                st.text(f"  [{i}] {img}")
                        else:
                            st.warning("⚠️ 未检测到自定义图片")
                        
                        result = generator.generate_images(final_article, custom_images=custom_imgs, aspect_ratio=aspect_ratio)
                        
                        # 保存结果
                        st.session_state['result'] = result
                        st.session_state['article_data'] = final_article
                        
                        # 清除草稿
                        del st.session_state['draft_article']
                        if 'custom_images' in st.session_state:
                            del st.session_state['custom_images']
                        
                        st.success(f"🎉 所有图片已生成！共 {len(result['pages'])} 页")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ 生成失败: {str(e)}")
            
            with col3:
                if st.button("🔄 重新生成文章", use_container_width=True):
                    del st.session_state['draft_article']
                    if 'custom_images' in st.session_state:
                        del st.session_state['custom_images']
                    st.rerun()
    
    # Tab 2: 粘贴文章
    with tab2:
        st.header("粘贴现有文章")
        st.markdown("直接粘贴您已经写好的文章内容")
        
        title2 = st.text_input("📝 文章标题", key="title2", placeholder="例如：一场名为信奥的残酷清洗")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            article_text = st.text_area(
                "📄 文章内容",
                placeholder="""粘贴您的文章内容...

支持的格式：
- 小标题：以"一、" "1." 等开头
- 金句：用引号""包裹
- 图片：[IMAGE: keyword] 或 [图片: 关键词]
- 段落：每行一段

示例：
"真正的生活美学，不在于拥有多少，而在于感受多深。"

一、留白的艺术

我们总是害怕空白...

[IMAGE: minimalist interior design]
""",
                height=400
            )
        
        with col2:
            st.markdown("**🖼️ 封面图配置**")
            add_first_image = st.checkbox("添加封面图", value=True, key="add_img")
            
            if add_first_image:
                image_keyword = st.text_input(
                    "图片关键词（英文）",
                    placeholder="aesthetic scene",
                    help="留空则使用标题生成",
                    key="img_keyword2"
                )
            
            st.markdown("**🏷️ 封面标签**")
            magazine_label2 = st.text_input(
                "标签名称",
                value="生活美学",
                placeholder="例如：生活周刊、读书笔记、深度思考",
                help="显示在封面页左下角的标签",
                key="mag_label2"
            )
            
            st.markdown("**📐 截图比例**")
            aspect_ratio2 = st.radio(
                "选择比例",
                options=["3:4 (小红书常规)", "9:16 (超长竖屏)"],
                index=0,
                help="选择图片的宽高比例",
                key="aspect_ratio2"
            )
            # 提取实际比例值
            aspect_ratio_value2 = aspect_ratio2.split()[0]
        
        # 图片上传区域
        st.divider()
        st.subheader("📤 自定义插图（可选）")
        st.markdown("上传图片替代文章中的 [IMAGE: ...] 标记，未上传的位置将使用 Unsplash API")
        
        uploaded_images2 = st.file_uploader(
            "选择图片文件",
            type=['png', 'jpg', 'jpeg', 'webp'],
            accept_multiple_files=True,
            help="支持多张图片，将按顺序替换文章中的图片标记",
            key="uploader2"
        )
        
        if uploaded_images2:
            st.info(f"✅ 已上传 {len(uploaded_images2)} 张图片")
            cols = st.columns(min(len(uploaded_images2), 3))
            for idx, img_file in enumerate(uploaded_images2[:3]):
                with cols[idx]:
                    st.image(img_file, caption=img_file.name, use_container_width=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            generate_btn2 = st.button("🎨 生成长图", type="primary", use_container_width=True, key="gen2")
        
        if generate_btn2:
            if not title2 or not article_text:
                st.error("❌ 请填写标题和文章内容")
            else:
                try:
                    # 保存上传的图片
                    custom_image_paths = None
                    if uploaded_images2:
                        custom_image_paths = generator.save_uploaded_images(uploaded_images2)
                    
                    # 解析文章
                    article_data = generator.parse_article(
                        title=title2,
                        article_text=article_text,
                        rednote_id=rednote_id,
                        add_first_image=add_first_image,
                        image_keyword=image_keyword
                    )
                    
                    # 添加封面标签
                    article_data['magazine_label'] = magazine_label2
                    
                    st.success(f"✅ 文章解析成功！共 {article_data['word_count']} 字，{len(article_data['content_blocks'])} 个内容块")
                    
                    # 生成图片
                    result = generator.generate_images(article_data, custom_images=custom_image_paths, aspect_ratio=aspect_ratio_value2)
                    
                    # 保存到session state
                    st.session_state['result'] = result
                    st.session_state['article_data'] = article_data
                    
                    st.success(f"🎉 所有图片已生成！共 {len(result['pages'])} 页")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ 生成失败: {str(e)}")
    
    # 显示结果
    if 'result' in st.session_state:
        st.divider()
        st.header("📊 生成结果")
        
        result = st.session_state['result']
        article_data = st.session_state['article_data']
        
        # 统计信息
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("文章字数", f"{article_data['word_count']} 字")
        with col2:
            st.metric("阅读时间", f"{article_data['read_time']} 分钟")
        with col3:
            st.metric("生成图片", f"{len(result['pages']) + 1} 张")
        with col4:
            # 从session_state获取比例，如果没有则默认显示3:4
            display_ratio = st.session_state.get('aspect_ratio', '3:4')
            st.metric("图片比例", display_ratio)
        
        # 图片展示
        st.subheader("🖼️ 生成的图片")
        
        tabs = st.tabs(["完整长图"] + [f"第 {i} 页" for i in range(1, len(result['pages']) + 1)])
        
        # 完整长图
        with tabs[0]:
            full_img_path = result.get('full_image')
            if full_img_path and Path(full_img_path).exists():
                full_size = Path(full_img_path).stat().st_size / 1024
                st.image(full_img_path, caption=f"完整长图 ({full_size:.1f} KB)", use_container_width=True)
                
                with open(full_img_path, "rb") as f:
                    st.download_button(
                        "⬇️ 下载完整长图",
                        f,
                        file_name=f"{article_data['title']}_full.png",
                        mime="image/png",
                        use_container_width=True
                    )
            else:
                st.warning("⚠️ 完整长图未生成，请查看分页图片")
                if full_img_path:
                    st.error(f"文件不存在: {full_img_path}")
        
        # 分页图片
        for i, page_path in enumerate(result['pages'], 1):
            with tabs[i]:
                page_size = Path(page_path).stat().st_size / 1024
                st.image(page_path, caption=f"第 {i} 页 ({page_size:.1f} KB)", use_container_width=True)
                
                with open(page_path, "rb") as f:
                    st.download_button(
                        f"⬇️ 下载第 {i} 页",
                        f,
                        file_name=f"{article_data['title']}_page_{i}.png",
                        mime="image/png",
                        use_container_width=True,
                        key=f"download_{i}"
                    )
        
        st.markdown(f"""
        <div class="info-box">
            📁 <b>输出文件夹：</b> <code>{result['folder']}</code><br>
            💡 <b>提示：</b> 所有图片已保存到上述文件夹，您可以直接在文件管理器中查看
        </div>
        """, unsafe_allow_html=True)


if __name__ == '__main__':
    main()
