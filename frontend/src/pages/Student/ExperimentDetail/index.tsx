import React, { useState, useEffect } from 'react';
import {
  Card,
  Steps,
  Button,
  Space,
  message,
  Modal,
  Upload,
  Result,
  Tag,
  Descriptions,
  Alert,
  Progress,
  List,
  Spin,
  Empty,
  Divider,
} from 'antd';
import {
  UploadOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  PlayCircleOutlined,
} from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import type { UploadFile } from 'antd';
import { getExperimentDetail, submitWork } from '../../../api/student';
import { uploadImage } from '../../../api/file';
import { StudentExperimentDetail, ExperimentStep } from '../../../types';

const { Step } = Steps;

const StudentExperimentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [experiment, setExperiment] = useState<StudentExperimentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [uploadedImageUrl, setUploadedImageUrl] = useState('');
  const [submitModalVisible, setSubmitModalVisible] = useState(false);
  const [resultModalVisible, setResultModalVisible] = useState(false);
  const [gradingResult, setGradingResult] = useState<any>(null);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);

  // 🔑 关键：记录当前步骤是否已提交过（且答错了）
  const [showAnswerForCurrentStep, setShowAnswerForCurrentStep] = useState(false);

  useEffect(() => {
    if (id) {
      loadExperiment(Number(id));
    }
  }, [id]);

  const loadExperiment = async (expId: number) => {
    setLoading(true);
    try {
      const res = await getExperimentDetail(expId);
      console.log('实验数据:', res.data);

      setExperiment(res.data);

      // 设置当前步骤
      if (res.data.progress && res.data.progress.current_step_order) {
        setCurrentStepIndex(res.data.progress.current_step_order - 1);
      }

      // 重置答案显示状态（切换实验时）
      setShowAnswerForCurrentStep(false);
    } catch (error: any) {
      console.error('加载实验失败:', error);
      message.error(error.message || '加载实验信息失败');

      if (error.response?.status === 404) {
        setTimeout(() => navigate('/student/experiments'), 2000);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (file: File) => {
    try {
      const res = await uploadImage(file);
      setUploadedImageUrl(res.data.url);
      message.success('图片上传成功');
      return false;
    } catch (error) {
      message.error('图片上传失败');
      return false;
    }
  };

  const handleSubmit = async () => {
    if (!uploadedImageUrl) {
      message.error('请先上传截图');
      return;
    }

    if (!experiment || !experiment.steps[currentStepIndex]) {
      message.error('当前步骤不存在');
      return;
    }

    const currentStep = experiment.steps[currentStepIndex];

    setSubmitting(true);
    try {
      const res = await submitWork({
        experiment_id: Number(id),
        step_id: currentStep.step_id,
        image_url: uploadedImageUrl,
      });

      console.log('批改结果:', res.data);
      setGradingResult(res.data.grading_result);
      setSubmitModalVisible(false);
      setResultModalVisible(true);
      setUploadedImageUrl('');

      // 🔑 关键逻辑：只有答错时才显示答案
      if (res.data.grading_result.is_correct === false) {
        setShowAnswerForCurrentStep(true);
      } else {
        setShowAnswerForCurrentStep(false);
      }

      // 刷新实验数据（更新进度）
      if (id) {
        loadExperiment(Number(id));
      }
    } catch (error: any) {
      console.error('提交失败:', error);
      message.error(error.message || '提交失败');
    } finally {
      setSubmitting(false);
    }
  };

  const handleNextStep = () => {
    if (gradingResult && gradingResult.is_correct && experiment) {
      if (currentStepIndex < experiment.steps.length - 1) {
        setCurrentStepIndex(currentStepIndex + 1);
        setResultModalVisible(false);
        setShowAnswerForCurrentStep(false); // 切换到下一步时重置
      } else {
        message.success('🎉 恭喜你完成了所有步骤！');
        setResultModalVisible(false);
      }
    } else {
      setResultModalVisible(false);
    }
  };

  // 切换步骤时重置答案显示
  const handleStepChange = (index: number) => {
    setCurrentStepIndex(index);
    setShowAnswerForCurrentStep(false);
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" tip="加载中..." />
      </div>
    );
  }

  if (!experiment) {
    return (
      <Empty
        description="实验不存在或未发布"
        style={{ marginTop: 100 }}
      >
        <Button type="primary" onClick={() => navigate('/student/experiments')}>
          返回实验列表
        </Button>
      </Empty>
    );
  }

  const currentStep = experiment.steps[currentStepIndex];

  return (
    <div>
      <Card
        title={experiment.experiment_name}
        extra={
          <Space>
            <Tag color="blue">
              进度: {experiment.progress.completed_steps}/{experiment.progress.total_steps}
            </Tag>
            <Button onClick={() => navigate('/student/experiments')}>
              返回列表
            </Button>
          </Space>
        }
      >
        <Descriptions column={3} style={{ marginBottom: 24 }}>
          <Descriptions.Item label="难度">
            <Tag color={
              experiment.difficulty === '初级' ? 'green' :
              experiment.difficulty === '中级' ? 'orange' : 'red'
            }>
              {experiment.difficulty}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="预计时间">
            {experiment.estimated_time || 0}分钟
          </Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={experiment.progress.status === 'completed' ? 'success' : 'processing'}>
              {experiment.progress.status === 'completed' ? '已完成' : '进行中'}
            </Tag>
          </Descriptions.Item>
        </Descriptions>

        {experiment.description && (
          <Alert
            message="实验描述"
            description={experiment.description}
            type="info"
            showIcon
            style={{ marginBottom: 24 }}
          />
        )}

        <div style={{ marginBottom: 24 }}>
          <Progress
            percent={experiment.progress.completion_rate}
            status={experiment.progress.status === 'completed' ? 'success' : 'active'}
          />
        </div>

        {experiment.steps.length === 0 ? (
          <Empty description="该实验暂无步骤" />
        ) : (
          <>
            <Steps
              current={currentStepIndex}
              onChange={handleStepChange}
              style={{ marginBottom: 24 }}
            >
              {experiment.steps.map((step, index) => (
                <Step
                  key={step.step_id}
                  title={`步骤${index + 1}`}
                  description={step.step_title}
                />
              ))}
            </Steps>

            {currentStep && (
              <Card
                title={
                  <Space>
                    <span>步骤{currentStepIndex + 1}:</span>
                    <Tag color="blue">{currentStep.step_type}</Tag>
                    <span>{currentStep.step_title}</span>
                  </Space>
                }
              >
                {/* 操作要求 - 始终显示 */}
                <Alert
                  message="📝 操作要求"
                  description={currentStep.requirements}
                  type="info"
                  showIcon
                  style={{ marginBottom: 16 }}
                />

                {/* 预期结果 - 始终显示 */}
                {currentStep.expected_result && (
                  <Alert
                    message="✅ 预期结果"
                    description={currentStep.expected_result}
                    type="success"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />
                )}

                {/* 🔑 标准答案 - 只有答错后才显示 */}
                {showAnswerForCurrentStep && currentStep.standard_image_url && (
                  <div style={{ marginBottom: 16 }}>
                    <Divider orientation="left">
                      <Space>
                        <CloseCircleOutlined style={{ color: '#ff4d4f' }} />
                        <span style={{ color: '#ff4d4f' }}>答案错误，请参考标准答案</span>
                      </Space>
                    </Divider>
                    <div style={{
                      padding: 16,
                      background: '#fff7e6',
                      border: '1px solid #ffd591',
                      borderRadius: 4
                    }}>
                      <h4>📸 标准答案参考：</h4>
                      <img
                        src={currentStep.standard_image_url}
                        alt="标准答案"
                        style={{
                          maxWidth: '100%',
                          border: '2px solid #ff4d4f',
                          borderRadius: 4,
                          marginTop: 8
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* 🔑 教学视频 - 只有答错后才显示 */}
                {showAnswerForCurrentStep && currentStep.video_url && (
                  <div style={{ marginBottom: 16 }}>
                    <div style={{
                      padding: 16,
                      background: '#e6f7ff',
                      border: '1px solid #91d5ff',
                      borderRadius: 4
                    }}>
                      <h4>
                        <PlayCircleOutlined style={{ marginRight: 8 }} />
                        🎥 教学视频（帮助你理解正确操作）：
                      </h4>
                      <video
                        src={currentStep.video_url}
                        controls
                        style={{
                          maxWidth: '100%',
                          marginTop: 8,
                          borderRadius: 4
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* 提交按钮 */}
                <div style={{ marginTop: 24, textAlign: 'center' }}>
                  <Button
                    type="primary"
                    size="large"
                    icon={<UploadOutlined />}
                    onClick={() => setSubmitModalVisible(true)}
                  >
                    提交作业
                  </Button>

                  {showAnswerForCurrentStep && (
                    <div style={{ marginTop: 16 }}>
                      <Alert
                        message="💡 提示"
                        description="参考标准答案和教学视频后，请重新完成操作并提交"
                        type="warning"
                        showIcon
                      />
                    </div>
                  )}
                </div>
              </Card>
            )}
          </>
        )}
      </Card>

      {/* 提交模态框 */}
      <Modal
        title="提交作业"
        open={submitModalVisible}
        onOk={handleSubmit}
        onCancel={() => setSubmitModalVisible(false)}
        confirmLoading={submitting}
        okText="提交"
        cancelText="取消"
      >
        <p>请上传您完成操作后的Excel截图：</p>
        <Upload
          beforeUpload={handleUpload}
          maxCount={1}
          listType="picture-card"
          showUploadList={false}
        >
          {uploadedImageUrl ? (
            <img src={uploadedImageUrl} alt="已上传" style={{ width: '100%' }} />
          ) : (
            <div>
              <UploadOutlined />
              <div style={{ marginTop: 8 }}>上传截图</div>
            </div>
          )}
        </Upload>
      </Modal>

      {/* 批改结果模态框 */}
      <Modal
        title="批改结果"
        open={resultModalVisible}
        onOk={handleNextStep}
        cancelButtonProps={{ style: { display: 'none' } }}
        okText={gradingResult?.is_correct ? '下一步' : '知道了'}
        width={600}
      >
        {gradingResult && (
          <Result
            status={
              gradingResult.is_correct === true
                ? 'success'
                : gradingResult.is_correct === false
                ? 'error'
                : 'warning'
            }
            title={
              gradingResult.is_correct === true
                ? '✅ 恭喜！操作正确'
                : gradingResult.is_correct === false
                ? '❌ 操作有误，请查看标准答案'
                : '⚠️ 无法确定'
            }
            subTitle={
              <Space direction="vertical" style={{ width: '100%' }}>
                <div>得分：{gradingResult.score}分</div>
                <div>置信度：{(gradingResult.confidence * 100).toFixed(1)}%</div>
              </Space>
            }
            extra={
              <div style={{ textAlign: 'left' }}>
                {gradingResult.verification_points?.length > 0 && (
                  <div style={{ marginBottom: 16 }}>
                    <h4>✓ 验证点：</h4>
                    <List
                      size="small"
                      dataSource={gradingResult.verification_points}
                      renderItem={(item: string) => (
                        <List.Item>
                          <CheckCircleOutlined style={{ color: '#52c41a', marginRight: 8 }} />
                          {item}
                        </List.Item>
                      )}
                    />
                  </div>
                )}

                {gradingResult.error_details && (
                  <Alert
                    message="错误详情"
                    description={gradingResult.error_details}
                    type="error"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />
                )}

                {gradingResult.suggestions?.length > 0 && (
                  <div>
                    <h4>💡 改进建议：</h4>
                    <List
                      size="small"
                      dataSource={gradingResult.suggestions}
                      renderItem={(item: string) => (
                        <List.Item>{item}</List.Item>
                      )}
                    />
                  </div>
                )}

                {/* 答错时的提示 */}
                {gradingResult.is_correct === false && (
                  <Alert
                    message="📚 学习提示"
                    description="页面中已为您展示标准答案和教学视频，请仔细学习后重新提交"
                    type="info"
                    showIcon
                    style={{ marginTop: 16 }}
                  />
                )}
              </div>
            }
          />
        )}
      </Modal>
    </div>
  );
};

export default StudentExperimentDetailPage;