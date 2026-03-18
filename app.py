#!/usr/bin/env python3
import os
import urllib.parse
import markdown
from flask import Flask, render_template_string, abort

app = Flask(__name__)
PUBLIC_HTML = os.path.dirname(os.path.abspath(__file__))

def get_dir_info(subpath=''):
    full_path = os.path.normpath(os.path.join(PUBLIC_HTML, subpath))
    if not full_path.startswith(PUBLIC_HTML):
        abort(404)

    rel_path = os.path.relpath(full_path, PUBLIC_HTML).replace(os.sep, '/').rstrip('/')
    if rel_path == '.':
        rel_path = ''
    return full_path, rel_path


def build_breadcrumbs(rel_path, is_file=False):
    """
    统一面包屑数据：
    - 首页也返回一个可渲染的导航栏起点
    - 文件页最后一个元素不可点击
    - 目录页最后一个元素也不可点击，形成统一视觉
    """
    breadcrumbs = [{
        'label': '首页',
        'url': '/' if rel_path else None,
        'is_current': rel_path == ''
    }]

    if not rel_path:
        return breadcrumbs

    parts = [p for p in rel_path.split('/') if p]
    current_parts = []

    for i, part in enumerate(parts):
        current_parts.append(part)
        is_last = i == len(parts) - 1

        label = part
        if is_last and is_file and label.lower().endswith('.md'):
            label = label[:-3]

        # 最后一个面包屑统一设为当前项，不可点击
        if is_last:
            url = None
        else:
            url = '/' + '/'.join(urllib.parse.quote(p) for p in current_parts) + '/'

        breadcrumbs.append({
            'label': label,
            'url': url,
            'is_current': is_last
        })

    return breadcrumbs


def render_markdown(md_content: str) -> str:
    md = markdown.Markdown(
        extensions=[
            'extra',
            'fenced_code',
            'tables',
            'toc',
            'attr_list',
            'nl2br',
            'pymdownx.arithmatex',
        ],
        extension_configs={
            'pymdownx.arithmatex': {
                'generic': True,
                'block_tag': 'div',
                'inline_tag': 'span',
                'smart_dollar': True,
            }
        }
    )
    return md.convert(md_content)


@app.route('/', defaults={'subpath': ''})
@app.route('/<path:subpath>')
def browse(subpath):
    full_path, rel_path = get_dir_info(subpath)

    # Markdown 阅读页
    if os.path.isfile(full_path) and full_path.lower().endswith('.md'):
        with open(full_path, 'r', encoding='utf-8') as f:
            md_content = f.read()

        html_content = render_markdown(md_content)

        title = os.path.splitext(os.path.basename(rel_path))[0] if rel_path else '首页'
        breadcrumbs = build_breadcrumbs(rel_path, is_file=True)

        template = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ryan Cabeen - {{ title }}</title>

    <script src="https://cdn.tailwindcss.com"></script>

    <!-- highlight.js -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>

    <!-- particles -->
    <script src="https://cdn.jsdelivr.net/npm/particles.js@2.0.0/particles.min.js"></script>

    <!-- MathJax 配置 -->
    <script>
        window.MathJax = {
            tex: {
                inlineMath: [['$', '$'], ['\\(', '\\)']],
                displayMath: [['$$', '$$'], ['\\[', '\\]']],
                processEscapes: true,
                processEnvironments: true,
                packages: {'[+]': ['noerrors', 'noundefined']}
            },
            options: {
                skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
            },
            svg: {
                fontCache: 'global'
            }
        };
    </script>

    <!-- MathJax v3 -->
    <script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>

    <style>
        @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');

        body {
            background: #050505;
            color: #e0f7ff;
            font-family: 'Share Tech Mono', monospace;
            margin: 0;
            overflow-x: hidden;
        }

        #particles-js {
            position: fixed;
            width: 100%;
            height: 100%;
            z-index: -1;
            background: radial-gradient(circle at center, #0a0a1a 0%, #000 70%);
        }

        .page-shell {
            max-width: 72rem;
            margin: 0 auto;
            padding: 2.5rem 1.5rem 5rem;
        }

        .path-bar {
            width: 100%;
            display: flex;
            align-items: center;
            gap: 0.75rem;
            flex-wrap: wrap;
            margin-bottom: 2rem;
            padding: 0.95rem 1.25rem;
            border-radius: 1rem;
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255,255,255,0.1);
            box-sizing: border-box;
        }

        .crumb-link {
            color: #e0f7ff;
            text-decoration: none;
            transition: color 0.2s ease;
        }

        .crumb-link:hover {
            color: #22d3ee;
        }

        .crumb-current {
            color: rgba(255,255,255,0.82);
        }

        .glass-content {
            background: rgba(255,255,255,0.06);
            backdrop-filter: blur(24px);
            border: 1px solid rgba(0,255,234,0.25);
            border-radius: 24px;
            padding: 3rem;
        }

        .prose h1 {
            font-size: 3rem;
            color: #00ffea;
            margin: 2rem 0 1rem;
            text-shadow: 0 0 10px #eab308;
        }

        .prose h2 {
            font-size: 2.4rem;
            color: #00ffea;
            margin: 2.5rem 0 1rem;
        }

        .prose h3 {
            font-size: 1.9rem;
            color: #00ffea;
            margin: 2rem 0 0.8rem;
        }

        .prose h4 {
            font-size: 1.6rem;
            color: #eab308;
        }

        .prose p,
        .prose li {
            font-size: 1.15rem;
            margin-bottom: 1rem;
        }

        .prose ul {
            list-style-type: disc;
            padding-left: 2rem;
        }

        .prose ul ul {
            list-style-type: circle;
            padding-left: 2rem;
        }

        .prose ol {
            list-style-type: decimal;
            padding-left: 2rem;
        }

        .prose li {
            margin-bottom: 0.5rem;
        }

        .prose pre {
            background: #0d1117;
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid #00ffea33;
            overflow-x: auto;
            margin: 1.5rem 0;
        }

        .prose code {
            background: #1a1a2e;
            padding: 0.2em 0.4em;
            border-radius: 4px;
            color: #eab308;
        }

        .prose pre code {
            background: transparent;
            padding: 0;
            color: inherit;
            border-radius: 0;
        }

        .prose blockquote {
            border-left: 4px solid #ff00aa;
            padding-left: 1.5rem;
            color: #ff00aaaa;
        }

        .prose table {
            border-collapse: collapse;
            width: 100%;
            margin: 1.5rem 0;
        }

        .prose th,
        .prose td {
            border: 1px solid #00ffea44;
            padding: 0.8rem;
        }

        .prose th {
            background: #1a1a2e;
        }

        .arithmatex {
            overflow-x: auto;
            overflow-y: hidden;
        }

        mjx-container[jax="SVG"] {
            margin: 1rem 0;
            max-width: 100%;
            overflow-x: auto;
            overflow-y: hidden;
        }

        mjx-container[display="true"] {
            display: block;
            margin: 1.2rem 0 !important;
            padding: 0.2rem 0;
        }

        mjx-container {
            color: #e8faff !important;
        }

        @media (max-width: 768px) {
            .glass-content {
                padding: 1.5rem;
                border-radius: 18px;
            }

            .prose h1 {
                font-size: 2.2rem;
            }

            .prose h2 {
                font-size: 1.8rem;
            }

            .prose h3 {
                font-size: 1.45rem;
            }
        }
    </style>
</head>
<body>
    <div id="particles-js"></div>

    <div class="page-shell">
        <nav class="path-bar">
            {% for crumb in breadcrumbs %}
                {% if not loop.first %}
                    <span class="text-white/40">›</span>
                {% endif %}

                {% if crumb.url %}
                    <a href="{{ crumb.url }}" class="crumb-link">
                        {% if loop.first %}🏠 {% endif %}{{ crumb.label }}
                    </a>
                {% else %}
                    <span class="crumb-current">
                        {% if loop.first %}🏠 {% endif %}{{ crumb.label }}
                    </span>
                {% endif %}
            {% endfor %}
        </nav>

        <div class="glass-content prose prose-invert max-w-none text-lg leading-relaxed">
            {{ html_content | safe }}
        </div>
    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function () {
            if (window.hljs) {
                hljs.highlightAll();
            }
        });

        particlesJS("particles-js", {
            particles: {
                number: { value: 85 },
                color: { value: ["#00f5ff", "#a855f7", "#67e8f9"] },
                shape: { type: "circle" },
                opacity: { value: 0.65, random: true },
                size: { value: 2.8, random: true },
                line_linked: {
                    enable: true,
                    distance: 140,
                    color: "#00f5ff",
                    opacity: 0.18,
                    width: 1.2
                },
                move: {
                    enable: true,
                    speed: 1.1
                }
            },
            interactivity: {
                events: {
                    onhover: { enable: true, mode: "repulse" },
                    onclick: { enable: true, mode: "push" }
                }
            }
        });
    </script>
</body>
</html>
"""
        return render_template_string(
            template,
            title=title,
            breadcrumbs=breadcrumbs,
            html_content=html_content
        )

    # 目录列表页（包含首页）
    elif os.path.isdir(full_path):
        items = []
        base_prefix = '/' + (rel_path + '/' if rel_path else '')

        for name in sorted(os.listdir(full_path)):
            if name.startswith('.'):
                continue

            item_full = os.path.join(full_path, name)
            if os.path.isdir(item_full):
                items.append({
                    'type': 'dir',
                    'name': name,
                    'url': base_prefix + urllib.parse.quote(name) + '/',
                    'emoji': '📁'
                })
            elif name.lower().endswith('.md'):
                items.append({
                    'type': 'md',
                    'name': name[:-3],
                    'url': base_prefix + urllib.parse.quote(name),
                    'emoji': '📝'
                })

        title = rel_path.split('/')[-1] if rel_path else '首页'
        breadcrumbs = build_breadcrumbs(rel_path, is_file=False)

        template = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ryan Cabeen - {{ title }}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.1/lib/anime.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/particles.js@2.0.0/particles.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/vanilla-tilt@1.8.1/dist/vanilla-tilt.min.js"></script>

    <style>
        @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');

        body {
            background: #050505;
            color: #e0f7ff;
            font-family: 'Share Tech Mono', monospace;
            margin: 0;
            overflow-x: hidden;
        }

        #particles-js {
            position: fixed;
            width: 100%;
            height: 100%;
            z-index: -1;
            background: radial-gradient(circle at center, #0a0a1a 0%, #000 70%);
        }

        .page-shell {
            max-width: 72rem;
            margin: 0 auto;
            padding: 2.5rem 1.5rem 5rem;
        }

        .path-bar {
            width: 100%;
            display: flex;
            align-items: center;
            gap: 0.75rem;
            flex-wrap: wrap;
            margin-bottom: 2rem;
            padding: 0.95rem 1.25rem;
            border-radius: 1rem;
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255,255,255,0.1);
            box-sizing: border-box;
        }

        .crumb-link {
            color: #e0f7ff;
            text-decoration: none;
            transition: color 0.2s ease;
        }

        .crumb-link:hover {
            color: #22d3ee;
        }

        .crumb-current {
            color: rgba(255,255,255,0.82);
        }

        .page-title {
            font-size: 2.8rem;
            font-weight: 700;
            margin: 0 0 2rem 0;
            text-align: center;
        }

        .neon-text {
            text-shadow: 0 0 15px #00ffea, 0 0 30px #ff00aa, 0 0 40px #eab308;
            animation: neon-pulse 3s infinite alternate;
        }

        @keyframes neon-pulse {
            from {
                text-shadow: 0 0 15px #00ffea, 0 0 30px #ff00aa;
            }
            to {
                text-shadow: 0 0 30px #00ffea, 0 0 60px #ff00aa, 0 0 80px #eab308;
            }
        }

        .grid-wrap {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 2rem;
        }

        .glass-card {
            background: rgba(255,255,255,0.06);
            backdrop-filter: blur(24px);
            border: 1px solid rgba(255,255,255,0.12);
            transition: all 0.4s cubic-bezier(0.23,1,0.32,1);
        }

        .glass-card:hover {
            background: rgba(255,255,255,0.12);
            border-color: rgba(0,245,255,0.4);
            box-shadow: 0 25px 50px -12px rgb(0 0 0 / 0.5);
            transform: scale(1.03);
        }

        .emoji {
            font-size: 5.5rem;
            transition: transform 0.6s cubic-bezier(0.34,1.56,0.64,1);
        }

        .glass-card:hover .emoji {
            transform: scale(1.15) rotate(8deg);
        }

        @media (max-width: 768px) {
            .page-title {
                font-size: 2rem;
            }

            .emoji {
                font-size: 4rem;
            }
        }
    </style>
</head>
<body>
    <div id="particles-js"></div>

    <div class="page-shell">
        <nav class="path-bar">
            {% for crumb in breadcrumbs %}
                {% if not loop.first %}
                    <span class="text-white/40">›</span>
                {% endif %}

                {% if crumb.url %}
                    <a href="{{ crumb.url }}" class="crumb-link">
                        {% if loop.first %}🏠 {% endif %}{{ crumb.label }}
                    </a>
                {% else %}
                    <span class="crumb-current">
                        {% if loop.first %}🏠 {% endif %}{{ crumb.label }}
                    </span>
                {% endif %}
            {% endfor %}
        </nav>

        <h1 class="page-title neon-text">{{ title }}</h1>

        <div class="grid-wrap">
            {% for item in items %}
            <a href="{{ item.url }}" class="glass-card rounded-3xl p-10 text-center block" data-tilt data-tilt-glare data-tilt-max="14">
                <div class="emoji mb-8">{{ item.emoji }}</div>
                <div class="text-3xl font-bold neon-text mb-3">{{ item.name }}</div>
                <div class="text-sm text-yellow-400 mt-2">{{ item.type == 'dir' and '目录' or '文章' }}</div>
            </a>
            {% endfor %}
        </div>
    </div>

    <script>
        particlesJS("particles-js", {
            particles: {
                number: { value: 85 },
                color: { value: ["#00f5ff", "#a855f7", "#67e8f9"] },
                shape: { type: "circle" },
                opacity: { value: 0.65, random: true },
                size: { value: 2.8, random: true },
                line_linked: {
                    enable: true,
                    distance: 140,
                    color: "#00f5ff",
                    opacity: 0.18,
                    width: 1.2
                },
                move: {
                    enable: true,
                    speed: 1.1
                }
            },
            interactivity: {
                events: {
                    onhover: { enable: true, mode: "repulse" },
                    onclick: { enable: true, mode: "push" }
                }
            }
        });

        anime({
            targets: '.glass-card',
            translateY: [60, 0],
            opacity: [0, 1],
            duration: 1100,
            easing: 'easeOutExpo',
            delay: anime.stagger(80)
        });

        VanillaTilt.init(document.querySelectorAll(".glass-card"), {
            max: 14,
            speed: 500,
            glare: true,
            "max-glare": 0.35
        });
    </script>
</body>
</html>
"""
        return render_template_string(
            template,
            title=title,
            items=items,
            breadcrumbs=breadcrumbs
        )

    else:
        abort(404)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
