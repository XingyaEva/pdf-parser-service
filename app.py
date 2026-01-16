"""
PDF Parser 微服务
使用 pdfplumber 快速解析数字 PDF
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pdfplumber
import io
import time

app = Flask(__name__)
CORS(app)  # 允许跨域

@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({'status': 'ok', 'service': 'pdf-parser'})

@app.route('/parse', methods=['POST'])
def parse_pdf():
    """
    解析 PDF 文件，提取文本
    
    接收：multipart/form-data，包含 file 字段
    返回：{ success: bool, text: str, pages: int, duration_ms: int }
    """
    start_time = time.time()
    
    try:
        # 检查文件
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': '缺少文件参数'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '文件名为空'
            }), 400
        
        # 读取文件内容
        file_bytes = file.read()
        file_stream = io.BytesIO(file_bytes)
        
        # 使用 pdfplumber 提取文本
        full_text = ''
        page_count = 0
        
        with pdfplumber.open(file_stream) as pdf:
            page_count = len(pdf.pages)
            
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text += text + '\n\n'
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        # 检查是否提取到内容
        if not full_text.strip():
            return jsonify({
                'success': False,
                'error': '未能提取到文本内容，可能是扫描件或图片PDF',
                'pages': page_count,
                'duration_ms': duration_ms
            })
        
        return jsonify({
            'success': True,
            'text': full_text.strip(),
            'pages': page_count,
            'duration_ms': duration_ms,
            'file_size': len(file_bytes),
            'method': 'pdfplumber'
        })
        
    except Exception as e:
        duration_ms = int((time.time() - start_time) * 1000)
        return jsonify({
            'success': False,
            'error': str(e),
            'duration_ms': duration_ms
        }), 500

@app.route('/analyze', methods=['POST'])
def analyze_pdf():
    """
    分析 PDF 类型（数字 PDF 还是扫描件）
    
    快速检测，不提取全部文本
    """
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '缺少文件参数'}), 400
        
        file = request.files['file']
        file_bytes = file.read()
        file_stream = io.BytesIO(file_bytes)
        
        with pdfplumber.open(file_stream) as pdf:
            page_count = len(pdf.pages)
            
            # 只检查第一页
            if page_count > 0:
                first_page = pdf.pages[0]
                sample_text = first_page.extract_text()
                
                # 判断是否为扫描件
                is_scanned = not sample_text or len(sample_text.strip()) < 50
                
                return jsonify({
                    'success': True,
                    'pages': page_count,
                    'is_scanned': is_scanned,
                    'sample_text_length': len(sample_text) if sample_text else 0,
                    'has_images': len(first_page.images) > 0,
                })
        
        return jsonify({'success': False, 'error': '无法打开PDF'}), 400
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # 生产环境使用 gunicorn
    # gunicorn -w 4 -b 0.0.0.0:8080 app:app
    app.run(host='0.0.0.0', port=8080, debug=False)
