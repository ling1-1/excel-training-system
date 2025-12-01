#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据验证工具
提供常用的数据验证方法
"""

import re
from typing import Any, Dict, List, Optional
from app.utils.exceptions import ValidationError


class Validator:
    """数据验证器"""
    
    @staticmethod
    def require_fields(data: Dict, required_fields: List[str]):
        """
        验证必需字段
        
        Args:
            data: 待验证的数据字典
            required_fields: 必需字段列表
            
        Raises:
            ValidationError: 缺少必需字段时抛出
        """
        missing = [field for field in required_fields if field not in data or data[field] is None]
        if missing:
            raise ValidationError(
                f"缺少必需参数: {', '.join(missing)}",
                errors={'missing_fields': missing}
            )
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        验证邮箱格式
        
        Args:
            email: 邮箱地址
            
        Returns:
            bool: 是否有效
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        验证手机号格式（中国）
        
        Args:
            phone: 手机号
            
        Returns:
            bool: 是否有效
        """
        pattern = r'^1[3-9]\d{9}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """
        验证URL格式
        
        Args:
            url: URL地址
            
        Returns:
            bool: 是否有效
        """
        pattern = r'^https?://[^\s<>"]+$'
        return re.match(pattern, url) is not None
    
    @staticmethod
    def validate_enum(value: Any, allowed_values: List[Any], field_name: str = '字段'):
        """
        验证枚举值
        
        Args:
            value: 待验证的值
            allowed_values: 允许的值列表
            field_name: 字段名称（用于错误提示）
            
        Raises:
            ValidationError: 值不在允许范围时抛出
        """
        if value not in allowed_values:
            raise ValidationError(
                f"{field_name}的值必须是以下之一: {', '.join(map(str, allowed_values))}",
                errors={
                    'field': field_name,
                    'value': value,
                    'allowed_values': allowed_values
                }
            )
    
    @staticmethod
    def validate_range(value: int, min_value: Optional[int] = None, 
                      max_value: Optional[int] = None, field_name: str = '字段'):
        """
        验证数值范围
        
        Args:
            value: 待验证的值
            min_value: 最小值（可选）
            max_value: 最大值（可选）
            field_name: 字段名称
            
        Raises:
            ValidationError: 值超出范围时抛出
        """
        if min_value is not None and value < min_value:
            raise ValidationError(
                f"{field_name}不能小于{min_value}",
                errors={'field': field_name, 'min': min_value}
            )
        
        if max_value is not None and value > max_value:
            raise ValidationError(
                f"{field_name}不能大于{max_value}",
                errors={'field': field_name, 'max': max_value}
            )
    
    @staticmethod
    def validate_length(value: str, min_length: Optional[int] = None,
                       max_length: Optional[int] = None, field_name: str = '字段'):
        """
        验证字符串长度
        
        Args:
            value: 待验证的字符串
            min_length: 最小长度（可选）
            max_length: 最大长度（可选）
            field_name: 字段名称
            
        Raises:
            ValidationError: 长度不符合要求时抛出
        """
        length = len(value)
        
        if min_length is not None and length < min_length:
            raise ValidationError(
                f"{field_name}长度不能小于{min_length}个字符",
                errors={'field': field_name, 'min_length': min_length}
            )
        
        if max_length is not None and length > max_length:
            raise ValidationError(
                f"{field_name}长度不能超过{max_length}个字符",
                errors={'field': field_name, 'max_length': max_length}
            )
    
    @staticmethod
    def validate_file_size(size: int, max_size: int, file_type: str = '文件'):
        """
        验证文件大小
        
        Args:
            size: 文件大小（字节）
            max_size: 最大允许大小（字节）
            file_type: 文件类型描述
            
        Raises:
            ValidationError: 文件过大时抛出
        """
        if size > max_size:
            size_mb = size / 1024 / 1024
            max_mb = max_size / 1024 / 1024
            raise ValidationError(
                f"{file_type}大小超过限制: {size_mb:.2f}MB > {max_mb:.2f}MB",
                errors={
                    'file_type': file_type,
                    'size': size,
                    'max_size': max_size
                }
            )
    
    @staticmethod
    def validate_file_extension(filename: str, allowed_extensions: List[str]):
        """
        验证文件扩展名
        
        Args:
            filename: 文件名
            allowed_extensions: 允许的扩展名列表（不含点号）
            
        Raises:
            ValidationError: 扩展名不允许时抛出
        """
        import os
        ext = os.path.splitext(filename)[1].lower().lstrip('.')
        
        if ext not in allowed_extensions:
            raise ValidationError(
                f"不支持的文件类型: .{ext}，允许的类型: {', '.join([f'.{e}' for e in allowed_extensions])}",
                errors={
                    'extension': ext,
                    'allowed_extensions': allowed_extensions
                }
            )


class ExperimentValidator:
    """实验相关验证器"""
    
    @staticmethod
    def validate_experiment_data(data: Dict):
        """验证实验创建数据"""
        # 验证必需字段
        Validator.require_fields(data, ['experiment_name'])
        
        # 验证实验名称长度
        Validator.validate_length(
            data['experiment_name'],
            min_length=2,
            max_length=255,
            field_name='实验名称'
        )
        
        # 验证难度等级
        if 'difficulty' in data:
            Validator.validate_enum(
                data['difficulty'],
                ['初级', '中级', '高级'],
                field_name='难度等级'
            )
        
        # 验证预计时间
        if 'estimated_time' in data and data['estimated_time']:
            Validator.validate_range(
                data['estimated_time'],
                min_value=1,
                max_value=480,  # 最多8小时
                field_name='预计完成时间'
            )
    
    @staticmethod
    def validate_step_data(data: Dict):
        """验证步骤创建数据"""
        # 验证必需字段
        Validator.require_fields(data, ['step_type', 'step_title', 'requirements'])
        
        # 验证步骤标题长度
        Validator.validate_length(
            data['step_title'],
            min_length=2,
            max_length=255,
            field_name='步骤标题'
        )
        
        # 验证步骤类型
        allowed_types = [
            '数据录入', '格式设置', '公式计算', '数据筛选',
            '排序', '图表制作', '数据透视表', '其他'
        ]
        Validator.validate_enum(
            data['step_type'],
            allowed_types,
            field_name='步骤类型'
        )
        
        # 验证URL格式
        if 'standard_image_url' in data and data['standard_image_url']:
            if not Validator.validate_url(data['standard_image_url']):
                raise ValidationError("标准图片URL格式不正确")
        
        if 'video_url' in data and data['video_url']:
            if not Validator.validate_url(data['video_url']):
                raise ValidationError("视频URL格式不正确")


class SubmissionValidator:
    """提交相关验证器"""
    
    @staticmethod
    def validate_submission_data(data: Dict):
        """验证提交数据"""
        # 验证必需字段
        Validator.require_fields(data, ['experiment_id', 'step_id', 'image_url'])
        
        # 验证ID为正整数
        for field in ['experiment_id', 'step_id']:
            if not isinstance(data[field], int) or data[field] <= 0:
                raise ValidationError(f"{field}必须是正整数")
        
        # 验证图片URL
        if not Validator.validate_url(data['image_url']):
            raise ValidationError("图片URL格式不正确")


class UserValidator:
    """用户相关验证器"""
    
    @staticmethod
    def validate_user_data(data: Dict, is_update: bool = False):
        """验证用户数据"""
        # 创建时必需字段
        if not is_update:
            Validator.require_fields(data, ['username', 'role'])
        
        # 验证用户名
        if 'username' in data:
            Validator.validate_length(
                data['username'],
                min_length=3,
                max_length=100,
                field_name='用户名'
            )
            
            # 用户名格式：字母、数字、下划线
            if not re.match(r'^[a-zA-Z0-9_]+$', data['username']):
                raise ValidationError("用户名只能包含字母、数字和下划线")
        
        # 验证邮箱
        if 'email' in data and data['email']:
            if not Validator.validate_email(data['email']):
                raise ValidationError("邮箱格式不正确")
        
        # 验证手机号
        if 'phone' in data and data['phone']:
            if not Validator.validate_phone(data['phone']):
                raise ValidationError("手机号格式不正确")
        
        # 验证角色
        if 'role' in data:
            Validator.validate_enum(
                data['role'],
                ['student', 'teacher', 'admin'],
                field_name='角色'
            )
        
        # 验证密码强度（如果提供）
        if 'password' in data and data['password']:
            password = data['password']
            if len(password) < 6:
                raise ValidationError("密码长度不能少于6个字符")
            if len(password) > 50:
                raise ValidationError("密码长度不能超过50个字符")
