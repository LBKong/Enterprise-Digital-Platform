from flask import Flask, request, jsonify, send_file
import pandas as pd
import os
from datetime import datetime, timedelta
import io
from flask_cors import CORS
import traceback
import logging

# 配置日志
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
# 配置CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:8080", "http://127.0.0.1:8080"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Accept"]
    }
})

# 配置上传文件大小限制
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

@app.route('/api/data/download-template', methods=['GET', 'OPTIONS'])
def download_template():
    if request.method == 'OPTIONS':
        return '', 200
        
    try:
        logger.debug("开始生成模板文件...")
        
        # 创建示例数据
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(7)]
        data = {
            '日期': dates,
            '接收订单数': [150, 180, 200, 220, 190, 210, 230],
            '完成订单数': [120, 150, 180, 200, 170, 190, 210]
        }
        
        logger.debug("创建DataFrame...")
        # 创建DataFrame
        df = pd.DataFrame(data)
        
        logger.debug("创建Excel文件...")
        # 创建Excel文件在内存中
        output = io.BytesIO()
        try:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='生产数据')
                
                # 获取工作表
                worksheet = writer.sheets['生产数据']
                
                # 设置列宽
                worksheet.column_dimensions['A'].width = 15
                worksheet.column_dimensions['B'].width = 15
                worksheet.column_dimensions['C'].width = 15
                
                # 设置标题行格式
                for cell in worksheet[1]:
                    cell.font = cell.font.copy(bold=True)
        except Exception as e:
            logger.error(f"创建Excel文件时出错: {str(e)}")
            logger.error(traceback.format_exc())
            raise
        
        logger.debug("准备发送文件...")
        # 将文件指针移到开始
        output.seek(0)
        
        # 创建响应
        response = send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='生产数据模板.xlsx'
        )
        
        # 添加CORS头
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Accept'
        response.headers['Access-Control-Allow-Methods'] = 'GET,OPTIONS'
        
        logger.debug("文件发送成功")
        return response
        
    except Exception as e:
        logger.error(f"生成模板文件时出错: {str(e)}")
        logger.error("错误详情:")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': f'生成模板文件失败: {str(e)}'
        }), 500

@app.route('/api/data/upload-excel', methods=['POST', 'OPTIONS'])
def upload_excel():
    if request.method == 'OPTIONS':
        return '', 200
        
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有上传文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': '未选择文件'})
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({'success': False, 'message': '请上传Excel文件'})
    
    try:
        # 读取Excel文件
        df = pd.read_excel(file)
        
        # 确保Excel文件包含必要的列
        required_columns = ['日期', '接收订单数', '完成订单数']
        if not all(col in df.columns for col in required_columns):
            return jsonify({
                'success': False,
                'message': 'Excel文件格式不正确，请确保包含：日期、接收订单数、完成订单数'
            })
        
        # 处理数据
        dates = df['日期'].dt.strftime('%m-%d').tolist()
        received_orders = df['接收订单数'].tolist()
        completed_orders = df['完成订单数'].tolist()
        
        return jsonify({
            'success': True,
            'data': {
                'dates': dates,
                'receivedOrders': received_orders,
                'completedOrders': completed_orders
            }
        })
        
    except Exception as e:
        logger.error(f"处理Excel文件时出错: {str(e)}")
        logger.error("错误详情:")
        logger.error(traceback.format_exc())
        return jsonify({'success': False, 'message': f'处理Excel文件时出错: {str(e)}'})

if __name__ == '__main__':
    app.run(debug=True, port=5000) 