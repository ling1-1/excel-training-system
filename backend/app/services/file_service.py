#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件服务 - TOS上传管理
"""

import os
import uuid
import mimetypes
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.utils.exceptions import FileUploadError

try:
    import tos
    from tos import HttpMethodType
    TOS_AVAILABLE = True
except ImportError:
    TOS_AVAILABLE = False


class FileService:
    """文件上传服务"""
    
    def __init__(self, config):
        """初始化TOS客户端"""
        if not TOS_AVAILABLE:
            raise FileUploadError("TOS SDK未安装，请运行: pip install tos")
        
        self.client = tos.TosClientV2(
            config.TOS_ACCESS_KEY,
            config.TOS_SECRET_KEY,
            config.TOS_ENDPOINT,
            config.TOS_REGION
        )
        self.bucket = config.TOS_BUCKET
        self.url_expire_days = config.TOS_URL_EXPIRE_DAYS
        self.max_image_size = config.MAX_IMAGE_SIZE
        self.max_video_size = config.MAX_VIDEO_SIZE
        self.max_data_file_size = config.MAX_DATA_FILE_SIZE
    
    def upload_image(self, file_content: bytes, filename: str, 
                    folder: str = 'uploads') -> Dict:
        """上传图片到TOS"""
        # 验证大小
        if len(file_content) > self.max_image_size:
            raise FileUploadError(
                f"图片大小超过限制（最大{self.max_image_size/1024/1024:.1f}MB）"
            )
        
        # 验证类型
        content_type = self._get_content_type(filename)
        if not content_type.startswith('image/'):
            raise FileUploadError("只支持图片文件（PNG、JPG、JPEG、GIF）")
        
        return self._upload_file(file_content, filename, folder, content_type)
    
    def upload_video(self, file_content: bytes, filename: str) -> Dict:
        """上传视频到TOS"""
        if len(file_content) > self.max_video_size:
            raise FileUploadError(
                f"视频大小超过限制（最大{self.max_video_size/1024/1024:.1f}MB）"
            )
        
        content_type = self._get_content_type(filename)
        if not content_type.startswith('video/'):
            raise FileUploadError("只支持视频文件（MP4、AVI、MOV）")
        
        return self._upload_file(file_content, filename, 'videos', content_type)
    
    def upload_data_file(self, file_content: bytes, filename: str) -> Dict:
        """上传数据文件（Excel等）"""
        if len(file_content) > self.max_data_file_size:
            raise FileUploadError(
                f"文件大小超过限制（最大{self.max_data_file_size/1024/1024:.1f}MB）"
            )
        
        content_type = self._get_content_type(filename)
        allowed_types = [
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.ms-excel.sheet.macroEnabled.12'
        ]
        
        if content_type not in allowed_types:
            raise FileUploadError("只支持Excel文件（XLS、XLSX、XLSM）")
        
        return self._upload_file(file_content, filename, 'data_files', content_type)
    
    def _upload_file(self, file_content: bytes, filename: str, 
                    folder: str, content_type: str = None) -> Dict:
        """内部上传方法"""
        # 生成唯一文件名
        ext = os.path.splitext(filename)[1] or '.png'
        date_path = datetime.now().strftime('%Y%m%d')
        unique_name = f"{uuid.uuid4()}{ext}"
        tos_key = f"{folder}/{date_path}/{unique_name}"
        
        if content_type is None:
            content_type = self._get_content_type(filename)
        
        try:
            # 上传到TOS
            self.client.put_object(
                bucket=self.bucket,
                key=tos_key,
                content=file_content,
                content_type=content_type
            )
            
            # 生成预签名URL
            expires = self.url_expire_days * 86400
            pre_signed = self.client.pre_signed_url(
                HttpMethodType.Http_Method_Get,
                self.bucket,
                tos_key,
                expires=expires
            )
            
            expires_at = datetime.now() + timedelta(days=self.url_expire_days)
            
            return {
                'tos_key': tos_key,
                'url': pre_signed.signed_url,
                'size': len(file_content),
                'content_type': content_type,
                'expires_at': expires_at.isoformat(),
                'filename': filename
            }
            
        except Exception as e:
            raise FileUploadError(f"上传失败: {str(e)}")
    
    def get_download_url(self, tos_key: str, expires_days: Optional[int] = None) -> str:
        """获取文件下载URL"""
        try:
            expires = (expires_days or self.url_expire_days) * 86400
            pre_signed = self.client.pre_signed_url(
                HttpMethodType.Http_Method_Get,
                self.bucket,
                tos_key,
                expires=expires
            )
            return pre_signed.signed_url
        except Exception as e:
            raise FileUploadError(f"获取下载链接失败: {str(e)}")
    
    def delete_file(self, tos_key: str) -> bool:
        """删除文件"""
        try:
            self.client.delete_object(
                bucket=self.bucket,
                key=tos_key
            )
            return True
        except Exception as e:
            raise FileUploadError(f"删除文件失败: {str(e)}")
    
    @staticmethod
    def _get_content_type(filename: str) -> str:
        """获取文件MIME类型"""
        content_type, _ = mimetypes.guess_type(filename)
        return content_type or 'application/octet-stream'
