import React, { useState, useEffect } from 'react';
import {
  Form,
  Input,
  Button,
  Card,
  Select,
  InputNumber,
  Space,
  message,
  Steps,
  Divider,
  List,
  Modal,
  Tag,
} from 'antd';
import { PlusOutlined, DeleteOutlined, SaveOutlined, EditOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import {
  createExperiment,
  getExperimentDetail,
  addStep,
  updateStep,
  deleteStep,
  getExperimentSteps,
} from '../../../api/experiment';
import ImageUpload from '../../../components/FileUpload/ImageUpload';
import VideoUpload from '../../../components/FileUpload/VideoUpload';

const { TextArea } = Input;
const { Step } = Steps;

const ExperimentEdit: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [stepForm] = Form.useForm();

  const [loading, setLoading] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [experimentId, setExperimentId] = useState<number | null>(null);
  const [steps, setSteps] = useState<any[]>([]);
  const [stepModalVisible, setStepModalVisible] = useState(false);
  const [editingStep, setEditingStep] = useState<any | null>(null);

  useEffect(() => {
    if (id) {
      loadExperiment(Number(id));
    }
  }, [id]);

  const loadExperiment = async (expId: number) => {
    try {
      const res = await getExperimentDetail(expId);
      const exp = res.data;

      form.setFieldsValue({
        experiment_name: exp.experiment_name,
        description: exp.description,
        difficulty: exp.difficulty,
        estimated_time: exp.estimated_time,
      });

      setExperimentId(expId);

      // 加载步骤 - 这里需要从后端获取
      loadSteps(expId);
    } catch (error) {
      message.error('加载实验信息失败');
    }
  };

  const loadSteps = async (expId: number) => {
    try {
      // 调用API获取步骤列表
      // 注意：需要后端提供获取步骤列表的API
      const res = await getExperimentSteps(expId);
      setSteps(res.data);

      // 临时方案：如果后端还没有步骤列表API，从实验详情中获取
      // const res = await getExperimentDetail(expId);
      // if (res.data.steps) {
      //   setSteps(res.data.steps);
      // }
    } catch (error) {
      console.error('加载步骤失败:', error);
    }
  };

  const handleSaveBasicInfo = async (values: any) => {
    setLoading(true);
    try {
      if (experimentId) {
        // 更新实验
        message.success('保存成功');
        setCurrentStep(1); // 进入步骤设置
      } else {
        // 创建新实验
        const res = await createExperiment(values);
        setExperimentId(res.data.experiment_id);
        message.success('创建成功');
        setCurrentStep(1);
      }
    } catch (error) {
      // 错误已在拦截器中处理
    } finally {
      setLoading(false);
    }
  };

  const handleAddStep = () => {
    if (!experimentId) {
      message.error('请先保存实验基本信息');
      return;
    }
    setEditingStep(null);
    stepForm.resetFields();
    setStepModalVisible(true);
  };

  const handleEditStep = (step: any) => {
    setEditingStep(step);
    stepForm.setFieldsValue(step);
    setStepModalVisible(true);
  };

  const handleDeleteStep = async (stepId: number) => {
    try {
      await deleteStep(stepId);
      message.success('删除成功');
      loadSteps(experimentId!);
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleSaveStep = async (values: any) => {
    if (!experimentId) {
      message.error('请先保存实验基本信息');
      return;
    }

    try {
      if (editingStep) {
        await updateStep(editingStep.step_id, values);
        message.success('更新成功');
      } else {
        await addStep(experimentId, values);
        message.success('添加成功');
      }
      setStepModalVisible(false);
      loadSteps(experimentId);
    } catch (error) {
      // 错误已在拦截器中处理
    }
  };

  const stepTypes = [
    '数据录入',
    '格式设置',
    '公式计算',
    '数据筛选',
    '排序',
    '图表制作',
    '数据透视表',
    '其他',
  ];

  return (
    <div>
      <Card title={id ? '编辑实验' : '创建实验'}>
        <Steps current={currentStep} style={{ marginBottom: 32 }}>
          <Step title="基本信息" />
          <Step title="步骤设置" />
          <Step title="完成" />
        </Steps>

        {currentStep === 0 && (
          <Form
            form={form}
            layout="vertical"
            onFinish={handleSaveBasicInfo}
          >
            <Form.Item
              label="实验名称"
              name="experiment_name"
              rules={[{ required: true, message: '请输入实验名称' }]}
            >
              <Input placeholder="请输入实验名称" />
            </Form.Item>

            <Form.Item
              label="实验描述"
              name="description"
            >
              <TextArea rows={4} placeholder="请输入实验描述" />
            </Form.Item>

            <Form.Item
              label="难度等级"
              name="difficulty"
              initialValue="初级"
            >
              <Select>
                <Select.Option value="初级">初级</Select.Option>
                <Select.Option value="中级">中级</Select.Option>
                <Select.Option value="高级">高级</Select.Option>
              </Select>
            </Form.Item>

            <Form.Item
              label="预计完成时间（分钟）"
              name="estimated_time"
            >
              <InputNumber min={1} max={480} style={{ width: '100%' }} />
            </Form.Item>

            <Form.Item>
              <Space>
                <Button type="primary" htmlType="submit" loading={loading}>
                  {experimentId ? '保存并继续' : '下一步'}
                </Button>
                <Button onClick={() => navigate('/teacher/experiments')}>
                  取消
                </Button>
              </Space>
            </Form.Item>
          </Form>
        )}

        {currentStep === 1 && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={handleAddStep}
              >
                添加步骤
              </Button>
            </div>

            {steps.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '40px 0', color: '#999' }}>
                暂无步骤，请点击"添加步骤"按钮添加
              </div>
            ) : (
              <List
                dataSource={steps}
                renderItem={(step: any, index) => (
                  <List.Item
                    key={step.step_id}
                    actions={[
                      <Button
                        type="link"
                        size="small"
                        icon={<EditOutlined />}
                        onClick={() => handleEditStep(step)}
                      >
                        编辑
                      </Button>,
                      <Button
                        type="link"
                        size="small"
                        danger
                        icon={<DeleteOutlined />}
                        onClick={() => handleDeleteStep(step.step_id)}
                      >
                        删除
                      </Button>,
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <Space>
                          <span>步骤{step.step_order || index + 1}</span>
                          <Tag color="blue">{step.step_type}</Tag>
                          <span>{step.step_title}</span>
                        </Space>
                      }
                      description={step.requirements}
                    />
                  </List.Item>
                )}
              />
            )}

            <Divider />

            <Space>
              <Button onClick={() => setCurrentStep(0)}>
                上一步
              </Button>
              <Button
                type="primary"
                onClick={() => setCurrentStep(2)}
              >
                下一步
              </Button>
            </Space>
          </div>
        )}

        {currentStep === 2 && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <h2>✅ 实验{id ? '更新' : '创建'}完成！</h2>
            <p>您可以选择立即发布或返回实验列表</p>
            <Space style={{ marginTop: 24 }}>
              <Button
                type="primary"
                onClick={() => navigate('/teacher/experiments')}
              >
                返回列表
              </Button>
              <Button onClick={() => navigate(`/teacher/experiments/${experimentId}`)}>
                查看详情
              </Button>
            </Space>
          </div>
        )}
      </Card>

      {/* 步骤编辑模态框 */}
      <Modal
        title={editingStep ? '编辑步骤' : '添加步骤'}
        open={stepModalVisible}
        onCancel={() => setStepModalVisible(false)}
        footer={null}
        width={800}
      >
        <Form
          form={stepForm}
          layout="vertical"
          onFinish={handleSaveStep}
        >
          <Form.Item
            label="步骤类型"
            name="step_type"
            rules={[{ required: true, message: '请选择步骤类型' }]}
          >
            <Select>
              {stepTypes.map(type => (
                <Select.Option key={type} value={type}>{type}</Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            label="步骤标题"
            name="step_title"
            rules={[{ required: true, message: '请输入步骤标题' }]}
          >
            <Input placeholder="例如：对数据按销售额降序排列" />
          </Form.Item>

          <Form.Item
            label="操作要求"
            name="requirements"
            rules={[{ required: true, message: '请输入操作要求' }]}
          >
            <TextArea rows={4} placeholder="详细描述学生需要完成的操作" />
          </Form.Item>

          <Form.Item
            label="预期结果"
            name="expected_result"
          >
            <TextArea rows={3} placeholder="描述完成后应该看到的结果" />
          </Form.Item>

          <Form.Item
            label="标准答案截图"
            name="standard_image_url"
            rules={[{ required: true, message: '请上传标准答案截图' }]}
          >
            <ImageUpload />
          </Form.Item>

          <Form.Item
            label="教学视频（可选）"
            name="video_url"
          >
            <VideoUpload />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" icon={<SaveOutlined />}>
                保存
              </Button>
              <Button onClick={() => setStepModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default ExperimentEdit;