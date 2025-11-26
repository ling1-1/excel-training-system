#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件上传API
"""

from flask import Blueprint, request, current_app
from app.services import FileService
from app.utils import success_response, error_response, require_auth
from app.utils.exceptions import FileUploadError

bp = Blueprint('file', __name__, url_prefix='/api/v1/files')


@bp.route('/upload', methods=['POST'])
@require_auth()
def upload_file():
    """
    上传文件
    
    支持的文件类型:
    - 图片: PNG, JPG, JPEG, GIF
    - 视频: MP4, AVI, MOV
    - 数据文件: XLS, XLSX, XLSM
    """
    try:
        # 检查文件
        if 'file' not in request.files:
            return error_response("缺少文件", code=400)
        
        file = request.files['file']
        if file.filename == '':
            return error_response("文件名为空", code=400)
        
        # 获取文件夹参数
        folder = request.form.get('folder', 'uploads')
        
        # 读取文件内容
        file_content = file.read()
        
        # 初始化文件服务
        file_service = FileService(current_app.config)
        
        # 根据文件类型上传
        content_type = file.content_type or ''
        
        if content_type.startswith('image/'):
            result = file_service.upload_image(file_content, file.filename, folder)
        elif content_type.startswith('video/'):
            result = file_service.upload_video(file_content, file.filename)
        elif 'sheet' in content_type or 'excel' in content_type:
            result = file_service.upload_data_file(file_content, file.filename)
        else:
            # 默认作为图片处理
            result = file_service.upload_image(file_content, file.filename, folder)
        
        return success_response(
            data=result,
            message="文件上传成功"
        )
    
    except FileUploadError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"文件上传失败: {str(e)}")
        return error_response("文件上传失败", code=500)


@bp.route('/url/<path:tos_key>', methods=['GET'])
@require_auth()
def get_file_url(tos_key):
    """获取文件访问URL"""
    try:
        expires_days = request.args.get('expires_days', type=int)
        
        file_service = FileService(current_app.config)
        url = file_service.get_download_url(tos_key, expires_days)
        
        return success_response(
            data={'url': url},
            message="获取成功"
        )
    
    except FileUploadError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"获取文件URL失败: {str(e)}")
        return error_response("获取失败", code=500)


@bp.route('/<path:tos_key>', methods=['DELETE'])
@require_auth(required_role=['teacher', 'admin'])
def delete_file(tos_key):
    """删除文件（仅教师和管理员）"""
    try:
        file_service = FileService(current_app.config)
        file_service.delete_file(tos_key)
        
        return success_response(message="文件删除成功")
    
    except FileUploadError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"删除文件失败: {str(e)}")
        return error_response("删除失败", code=500)
