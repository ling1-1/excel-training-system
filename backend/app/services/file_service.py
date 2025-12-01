#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件服务 - 修复版
关键：正确访问 Flask Config 对象
"""

import os
import uuid
from datetime import datetime, timedelta
from flask import current_app
import tos
from tos.enum import HttpMethodType  # ⭐ 添加这行

class FileService:
    """文件服务 - 使用火山引擎 TOS"""

    def __init__(self, config):
        """
        初始化文件服务

        Args:
            config: Flask config 对象（必须使用字典方式访问）
        """
        # ⭐⭐⭐ 关键修复：使用字典访问而不是属性访问 ⭐⭐⭐
        # 错误写法: config.TOS_ACCESS_KEY  ❌
        # 正确写法: config['TOS_ACCESS_KEY'] ✅

        try:
            # 使用 .get() 方法更安全，如果键不存在会返回 None
            self.access_key = config.get('TOS_ACCESS_KEY')
            self.secret_key = config.get('TOS_SECRET_KEY')
            self.endpoint = config.get('TOS_ENDPOINT')
            self.region = config.get('TOS_REGION')
            self.bucket = config.get('TOS_BUCKET')
            self.url_expire_days = config.get('TOS_URL_EXPIRE_DAYS', 7)

            # 验证必需的配置
            if not self.access_key or not self.secret_key:
                raise ValueError("TOS_ACCESS_KEY 和 TOS_SECRET_KEY 必须设置")

            if not self.bucket:
                raise ValueError("TOS_BUCKET 必须设置")

            if not self.endpoint:
                raise ValueError("TOS_ENDPOINT 必须设置")

            current_app.logger.info(f"[FileService] 初始化成功")
            current_app.logger.info(f"  Bucket: {self.bucket}")
            current_app.logger.info(f"  Endpoint: {self.endpoint}")
            current_app.logger.info(f"  Region: {self.region}")

        except Exception as e:
            current_app.logger.error(f"[FileService] 初始化失败: {str(e)}")
            raise

        # 初始化 TOS 客户端
        try:
            self.client = tos.TosClientV2(
                ak=self.access_key,
                sk=self.secret_key,
                endpoint=self.endpoint,
                region=self.region
            )
            current_app.logger.info("[FileService] TOS客户端初始化成功")
        except Exception as e:
            current_app.logger.error(f"[FileService] TOS客户端初始化失败: {str(e)}")
            raise

    def _generate_key(self, filename, folder='uploads'):
        """生成唯一的对象键"""
        ext = os.path.splitext(filename)[1]
        unique_name = f"{uuid.uuid4().hex}{ext}"
        return f"{folder}/{datetime.now().strftime('%Y%m%d')}/{unique_name}"

    def _get_presigned_url(self, key, expires_days=None):
        """生成预签名URL"""
        if expires_days is None:
            expires_days = self.url_expire_days

        try:
            # 调用 TOS SDK
            result = self.client.pre_signed_url(
                HttpMethodType.Http_Method_Get,
                bucket=self.bucket,
                key=key,
                expires=int(timedelta(days=expires_days).total_seconds())
            )

            return result.signed_url  # 不是 return result

        except Exception as e:
            current_app.logger.error(f"生成预签名URL失败: {str(e)}")
            raise

    def upload_image(self, file, folder='images'):
        """
        上传图片

        Args:
            file: FileStorage 对象
            folder: 存储文件夹

        Returns:
            dict: {
                'tos_key': str,
                'url': str,
                'filename': str,
                'size': int
            }
        """
        try:
            current_app.logger.info(f"[IMAGE] 开始上传图片: {file.filename}")

            # 验证文件类型
            allowed_types = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in allowed_types:
                raise ValueError(f"不支持的图片格式: {ext}")

            # 验证文件大小
            file.seek(0, 2)
            file_size = file.tell()
            file.seek(0)

            max_size = current_app.config.get('MAX_IMAGE_SIZE', 5 * 1024 * 1024)
            if file_size > max_size:
                raise ValueError(f"图片大小超过限制: {file_size / 1024 / 1024:.2f}MB")

            # 生成对象键
            tos_key = self._generate_key(file.filename, folder)

            # 上传到 TOS
            file_content = file.read()
            self.client.put_object(
                bucket=self.bucket,
                key=tos_key,
                content=file_content
            )

            # 生成访问URL
            url = self._get_presigned_url(tos_key)

            current_app.logger.info(f"[IMAGE] 上传成功: {tos_key}")

            return {
                'tos_key': tos_key,
                'url': url,
                'filename': file.filename,
                'size': file_size
            }

        except Exception as e:
            current_app.logger.error(f"[IMAGE] 上传失败: {str(e)}")
            raise

    def upload_video(self, file, folder='videos'):
        """
        上传视频

        Args:
            file: FileStorage 对象
            folder: 存储文件夹

        Returns:
            dict: 同 upload_image
        """
        try:
            current_app.logger.info(f"[VIDEO] 开始上传视频: {file.filename}")

            # 验证文件类型
            allowed_types = ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv']
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in allowed_types:
                raise ValueError(f"不支持的视频格式: {ext}")

            # 验证文件大小
            file.seek(0, 2)
            file_size = file.tell()
            file.seek(0)

            max_size = current_app.config.get('MAX_VIDEO_SIZE', 50 * 1024 * 1024)
            if file_size > max_size:
                raise ValueError(f"视频大小超过限制: {file_size / 1024 / 1024:.2f}MB")

            # 生成对象键
            tos_key = self._generate_key(file.filename, folder)

            # 上传到 TOS
            file_content = file.read()
            self.client.put_object(
                bucket=self.bucket,
                key=tos_key,
                content=file_content
            )

            # 生成访问URL
            url = self._get_presigned_url(tos_key)

            current_app.logger.info(f"[VIDEO] 上传成功: {tos_key}")

            return {
                'tos_key': tos_key,
                'url': url,
                'filename': file.filename,
                'size': file_size
            }

        except Exception as e:
            current_app.logger.error(f"[VIDEO] 上传失败: {str(e)}")
            raise

    def upload_data_file(self, file, folder='data'):
        """
        上传数据文件（Excel等）

        Args:
            file: FileStorage 对象
            folder: 存储文件夹

        Returns:
            dict: 同 upload_image
        """
        try:
            current_app.logger.info(f"[DATA] 开始上传数据文件: {file.filename}")

            # 验证文件类型
            allowed_types = ['.xls', '.xlsx', '.csv']
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in allowed_types:
                raise ValueError(f"不支持的文件格式: {ext}")

            # 验证文件大小
            file.seek(0, 2)
            file_size = file.tell()
            file.seek(0)

            max_size = current_app.config.get('MAX_DATA_FILE_SIZE', 10 * 1024 * 1024)
            if file_size > max_size:
                raise ValueError(f"文件大小超过限制: {file_size / 1024 / 1024:.2f}MB")

            # 生成对象键
            tos_key = self._generate_key(file.filename, folder)

            # 上传到 TOS
            file_content = file.read()
            self.client.put_object(
                bucket=self.bucket,
                key=tos_key,
                content=file_content
            )

            # 生成访问URL
            url = self._get_presigned_url(tos_key)

            current_app.logger.info(f"[DATA] 上传成功: {tos_key}")

            return {
                'tos_key': tos_key,
                'url': url,
                'filename': file.filename,
                'size': file_size
            }

        except Exception as e:
            current_app.logger.error(f"[DATA] 上传失败: {str(e)}")
            raise

    def delete_file(self, tos_key):
        """
        删除文件

        Args:
            tos_key: 对象键
        """
        try:
            self.client.delete_object(
                bucket=self.bucket,
                key=tos_key
            )
            current_app.logger.info(f"[DELETE] 文件删除成功: {tos_key}")
            return True
        except Exception as e:
            current_app.logger.error(f"[DELETE] 文件删除失败: {str(e)}")
            return False