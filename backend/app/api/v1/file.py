#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件上传API - 修复版
增强的错误处理和配置验证
"""

from flask import Blueprint, request, current_app
from werkzeug.utils import secure_filename
from app.services import FileService
from app.utils import success_response, error_response, require_auth, FileUploadError
import traceback

bp = Blueprint('file', __name__, url_prefix='/api/v1/files')


@bp.route('/upload', methods=['POST'])
@require_auth()
def upload_file():
    """通用文件上传接口"""
    try:
        current_app.logger.info("=" * 60)
        current_app.logger.info("[FILE] 收到文件上传请求")
        current_app.logger.info("=" * 60)

        # ⭐⭐⭐ 修复1: 验证请求中是否有文件 ⭐⭐⭐
        if 'file' not in request.files:
            current_app.logger.error("[ERROR] 请求中未找到文件字段")
            raise FileUploadError("未找到上传文件，请确保表单中包含 'file' 字段")

        file = request.files['file']

        if file.filename == '':
            current_app.logger.error("[ERROR] 文件名为空")
            raise FileUploadError("文件名为空")

        folder = request.form.get('folder', 'uploads')

        current_app.logger.info(
            f"[FILE] 文件信息: \n"
            f"  - 文件名: {file.filename}\n"
            f"  - Content-Type: {file.content_type}\n"
            f"  - 目标文件夹: {folder}"
        )

        # 获取文件大小
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        current_app.logger.info(
            f"[FILE] 文件大小: {file_size} bytes ({file_size / 1024 / 1024:.2f} MB)"
        )

        # ⭐⭐⭐ 修复2: 验证关键配置 ⭐⭐⭐
        current_app.logger.info("[CONFIG] 检查TOS配置...")

        required_configs = ['TOS_ACCESS_KEY', 'TOS_SECRET_KEY', 'TOS_BUCKET', 'TOS_ENDPOINT']
        missing_configs = []

        for config_key in required_configs:
            config_value = current_app.config.get(config_key)
            if not config_value or config_value == 'None':
                missing_configs.append(config_key)
                current_app.logger.error(f"[ERROR] 缺少配置: {config_key}")
            else:
                # 只显示配置的前几位（保护敏感信息）
                if 'KEY' in config_key or 'SECRET' in config_key:
                    display_value = f"{str(config_value)[:4]}...****"
                else:
                    display_value = config_value
                current_app.logger.info(f"[OK] {config_key}: {display_value}")

        if missing_configs:
            error_msg = (
                f"TOS配置不完整，缺少以下配置: {', '.join(missing_configs)}\n"
                f"请检查 .env 文件是否包含所有必需的环境变量：\n"
                f"  - VOLC_ACCESSKEY\n"
                f"  - VOLC_SECRETKEY\n"
                f"  - TOS_BUCKET\n"
                f"  - TOS_ENDPOINT"
            )
            current_app.logger.error(f"[ERROR] {error_msg}")
            raise FileUploadError("文件服务配置不完整，请联系管理员")

        # ⭐⭐⭐ 修复3: 初始化 FileService 并捕获详细错误 ⭐⭐⭐
        try:
            current_app.logger.info("[SERVICE] 初始化 FileService...")
            file_service = FileService(current_app.config)
            current_app.logger.info("[OK] FileService 初始化成功")
        except AttributeError as e:
            current_app.logger.error(f"[ERROR] FileService 初始化失败（属性错误）: {str(e)}")
            current_app.logger.error(f"[ERROR] 这通常是因为 FileService 使用了错误的配置访问方式")
            current_app.logger.error(f"[ERROR] 请确保 FileService 使用 config['KEY'] 而不是 config.KEY")
            traceback.print_exc()
            raise FileUploadError(f"文件服务初始化失败: 配置访问错误 - {str(e)}")
        except Exception as e:
            current_app.logger.error(f"[ERROR] FileService 初始化失败: {str(e)}")
            current_app.logger.error(f"[ERROR] 异常类型: {type(e).__name__}")
            traceback.print_exc()
            raise FileUploadError(f"文件服务初始化失败: {str(e)}")

        # 根据文件类型调用不同的上传方法
        content_type = file.content_type or ''
        current_app.logger.info(f"[FILE] 检测文件类型: {content_type}")

        try:
            if content_type.startswith('image/'):
                current_app.logger.info("[IMAGE] 识别为图片，调用 upload_image")
                result = file_service.upload_image(file, folder)

            elif content_type.startswith('video/'):
                current_app.logger.info("[VIDEO] 识别为视频，调用 upload_video")
                result = file_service.upload_video(file, folder)

            elif content_type in [
                'application/vnd.ms-excel',
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            ]:
                current_app.logger.info("[EXCEL] 识别为Excel，调用 upload_data_file")
                result = file_service.upload_data_file(file)

            else:
                current_app.logger.warning(f"[UNKNOWN] 未识别的文件类型: {content_type}")
                raise FileUploadError(
                    f"不支持的文件类型: {content_type}\n"
                    f"支持的类型: 图片(image/*), 视频(video/*), Excel文件"
                )

            current_app.logger.info(
                f"[OK] 文件上传成功!\n"
                f"  - TOS Key: {result.get('tos_key')}\n"
                f"  - URL: {result.get('url')}"
            )
            current_app.logger.info("=" * 60 + "\n")

            return success_response(
                data=result,
                message="文件上传成功"
            )

        except Exception as upload_error:
            current_app.logger.error(f"[ERROR] 文件上传过程中出错: {str(upload_error)}")
            traceback.print_exc()
            raise FileUploadError(f"文件上传失败: {str(upload_error)}")

    except FileUploadError as e:
        current_app.logger.error(f"[ERROR] 文件上传失败: {str(e)}")
        current_app.logger.error("=" * 60 + "\n")
        return error_response(str(e), code=400)

    except Exception as e:
        current_app.logger.error(f"[ERROR] 文件上传异常: {str(e)}")
        current_app.logger.error(f"[ERROR] 异常类型: {type(e).__name__}")
        traceback.print_exc()
        current_app.logger.error("=" * 60 + "\n")
        return error_response("文件上传失败，请稍后重试", code=500)


@bp.route('/test-config', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def test_config():
    """测试TOS配置是否正确（仅管理员可用）"""
    try:
        config_status = {
            'TOS_ACCESS_KEY': '已设置' if current_app.config.get('TOS_ACCESS_KEY') else '未设置',
            'TOS_SECRET_KEY': '已设置' if current_app.config.get('TOS_SECRET_KEY') else '未设置',
            'TOS_BUCKET': current_app.config.get('TOS_BUCKET', '未设置'),
            'TOS_ENDPOINT': current_app.config.get('TOS_ENDPOINT', '未设置'),
            'TOS_REGION': current_app.config.get('TOS_REGION', '未设置'),
        }

        all_configured = all(
            value != '未设置'
            for key, value in config_status.items()
        )

        return success_response(
            data={
                'configured': all_configured,
                'config_status': config_status,
                'message': '所有配置正常' if all_configured else '部分配置缺失'
            },
            message='配置检查完成'
        )

    except Exception as e:
        current_app.logger.error(f"[ERROR] 配置检查失败: {str(e)}")
        return error_response(f"配置检查失败: {str(e)}", code=500)