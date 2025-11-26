#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI批改服务
"""

import json
import re
import time
import requests
from typing import Dict, Optional
from app.models import AIPromptTemplate
from app.utils.exceptions import AIServiceError


class GradingService:
    """AI批改服务"""
    
    def __init__(self, config):
        """初始化AI服务"""
        self.api_key = config.ARK_API_KEY
        self.model_endpoint = config.ARK_MODEL_ENDPOINT
        self.base_url = config.AI_BASE_URL
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
    
    def grade_submission(self, student_image_url: str, standard_image_url: str,
                        step_info: Dict, prompt_template_id: Optional[int] = None) -> Dict:
        """
        批改学生提交
        
        Args:
            student_image_url: 学生提交的图片URL
            standard_image_url: 标准答案图片URL
            step_info: 步骤信息 (step_type, step_title, requirements, expected_result)
            prompt_template_id: 提示词模板ID（可选，使用默认模板）
        
        Returns:
            批改结果字典
        """
        start_time = time.time()
        
        try:
            # 1. 获取提示词模板
            prompt = self._build_prompt(step_info, prompt_template_id)
            
            # 2. 调用AI API
            ai_response = self._call_ai_api(
                prompt,
                student_image_url,
                standard_image_url
            )
            
            # 3. 解析AI返回
            result = self._parse_ai_response(ai_response)
            
            # 4. 验证和清理结果
            result = self._validate_result(result)
            
            # 5. 计算耗时
            duration = int((time.time() - start_time) * 1000)
            result['grading_duration'] = duration
            result['ai_raw_response'] = ai_response
            
            # 6. 更新模板使用统计
            if prompt_template_id:
                self._update_template_stats(prompt_template_id, success=True)
            
            return result
        
        except Exception as e:
            # 更新失败统计
            if prompt_template_id:
                self._update_template_stats(prompt_template_id, success=False)
            
            raise AIServiceError(f"AI批改失败: {str(e)}")
    
    def _build_prompt(self, step_info: Dict, template_id: Optional[int] = None) -> str:
        """构建提示词（从数据库获取并替换变量）"""
        # 获取模板
        if template_id:
            template = AIPromptTemplate.query.filter_by(
                template_id=template_id,
                status='active'
            ).first()
        else:
            # 使用默认模板
            template = AIPromptTemplate.query.filter_by(
                is_default=True,
                status='active'
            ).first()
        
        if not template:
            raise AIServiceError("未找到可用的提示词模板")
        
        # 变量替换
        prompt = template.prompt_content
        
        # 替换变量
        variables = {
            '{step_type}': step_info.get('step_type', ''),
            '{step_title}': step_info.get('step_title', ''),
            '{requirements}': step_info.get('requirements', ''),
            '{expected_result}': step_info.get('expected_result', '')
        }
        
        for var, value in variables.items():
            prompt = prompt.replace(var, value)
        
        return prompt
    
    def _call_ai_api(self, prompt: str, student_url: str, standard_url: str) -> str:
        """调用火山引擎AI API"""
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        # 构建消息（包含两张图片）
        data = {
            'model': self.model_endpoint,
            'messages': [
                {
                    'role': 'user',
                    'content': [
                        {
                            'type': 'text',
                            'text': prompt
                        },
                        {
                            'type': 'image_url',
                            'image_url': {
                                'url': standard_url
                            }
                        },
                        {
                            'type': 'image_url',
                            'image_url': {
                                'url': student_url
                            }
                        }
                    ]
                }
            ],
            'max_tokens': 2000,
            'temperature': 0.3
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # 提取AI返回的文本
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                raise AIServiceError("AI返回格式异常")
        
        except requests.RequestException as e:
            raise AIServiceError(f"AI API调用失败: {str(e)}")
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """
        解析AI返回（三层解析策略）
        
        1. 直接JSON解析
        2. 提取{}包裹的JSON
        3. 正则表达式提取
        """
        # 策略1: 直接JSON解析
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        # 策略2: 提取{}包裹的JSON
        try:
            # 移除markdown代码块标记
            cleaned = response_text.replace('```json', '').replace('```', '').strip()
            
            # 查找第一个{和最后一个}
            start = cleaned.find('{')
            end = cleaned.rfind('}')
            
            if start != -1 and end != -1:
                json_str = cleaned[start:end+1]
                return json.loads(json_str)
        except (json.JSONDecodeError, ValueError):
            pass
        
        # 策略3: 正则表达式提取关键字段
        try:
            result = {}
            
            # 提取is_correct
            is_correct_match = re.search(r'"is_correct"\s*:\s*(true|false|null)', response_text, re.IGNORECASE)
            if is_correct_match:
                value = is_correct_match.group(1).lower()
                result['is_correct'] = None if value == 'null' else (value == 'true')
            
            # 提取confidence
            confidence_match = re.search(r'"confidence"\s*:\s*([\d.]+)', response_text)
            if confidence_match:
                result['confidence'] = float(confidence_match.group(1))
            
            # 提取score
            score_match = re.search(r'"score"\s*:\s*(\d+)', response_text)
            if score_match:
                result['score'] = int(score_match.group(1))
            
            # 提取verification_points数组
            vp_match = re.search(r'"verification_points"\s*:\s*\[(.*?)\]', response_text, re.DOTALL)
            if vp_match:
                vp_str = vp_match.group(1)
                # 简单提取字符串
                points = re.findall(r'"([^"]+)"', vp_str)
                result['verification_points'] = points
            
            if result:
                return result
        except Exception:
            pass
        
        # 如果所有策略都失败，返回默认结果
        raise AIServiceError("无法解析AI返回结果")
    
    def _validate_result(self, result: Dict) -> Dict:
        """验证和清理结果"""
        # 确保必需字段存在
        validated = {
            'is_correct': result.get('is_correct'),
            'confidence': result.get('confidence', 0.0),
            'score': result.get('score', 0),
            'verification_points': result.get('verification_points', []),
            'error_type': result.get('error_type', ''),
            'error_details': result.get('error_details', ''),
            'suggestions': result.get('suggestions', [])
        }
        
        # 如果置信度低于阈值，标记为无法确定
        if validated['confidence'] < self.confidence_threshold:
            validated['is_correct'] = None
            validated['error_details'] = f"置信度过低({validated['confidence']:.2f} < {self.confidence_threshold})"
        
        # 确保score在0-100范围内
        validated['score'] = max(0, min(100, validated['score']))
        
        return validated
    
    @staticmethod
    def _update_template_stats(template_id: int, success: bool):
        """更新模板使用统计"""
        from app.extensions import db
        from datetime import datetime
        
        template = AIPromptTemplate.query.get(template_id)
        if template:
            template.usage_count += 1
            if success:
                template.success_count += 1
            template.last_used_at = datetime.now()
            db.session.commit()
