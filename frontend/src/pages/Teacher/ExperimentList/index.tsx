import React, { useState, useEffect } from 'react';
import {
  Table,
  Button,
  Space,
  Tag,
  Popconfirm,
  message,
  Card,
  Input,
  Select,
} from 'antd';
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  EyeOutlined,
  RocketOutlined,
  InboxOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import {
  getExperiments,
  deleteExperiment,
  publishExperiment,
  archiveExperiment,
} from '@/api/experiment';
import type { Experiment } from '@/types';
import { formatDateTime } from '@/utils/format';

const { Search } = Input;

const ExperimentList: React.FC = () => {
  const navigate = useNavigate();
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [statusFilter, setStatusFilter] = useState<string>('');

  useEffect(() => {
    loadExperiments();
  }, [page, pageSize, statusFilter]);

  const loadExperiments = async () => {
    setLoading(true);
    try {
      const res = await getExperiments({
        page,
        page_size: pageSize,
        status: statusFilter || undefined,
      });

      setExperiments(res.data.items);
      setTotal(res.data.total);
    } catch (error) {
      message.error('加载实验列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await deleteExperiment(id);
      message.success('删除成功');
      loadExperiments();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handlePublish = async (id: number) => {
    try {
      await publishExperiment(id);
      message.success('发布成功');
      loadExperiments();
    } catch (error) {
      // 错误信息已在拦截器中处理
    }
  };

  const handleArchive = async (id: number) => {
    try {
      await archiveExperiment(id);
      message.success('归档成功');
      loadExperiments();
    } catch (error) {
      message.error('归档失败');
    }
  };

  const columns = [
    {
      title: 'ID',
      dataIndex: 'experiment_id',
      key: 'experiment_id',
      width: 80,
    },
    {
      title: '实验名称',
      dataIndex: 'experiment_name',
      key: 'experiment_name',
      render: (text: string, record: Experiment) => (
        <a onClick={() => navigate(`/teacher/experiments/${record.experiment_id}`)}>
          {text}
        </a>
      ),
    },
    {
      title: '难度',
      dataIndex: 'difficulty',
      key: 'difficulty',
      width: 100,
      render: (difficulty: string) => {
        const colorMap: Record<string, string> = {
          '初级': 'green',
          '中级': 'orange',
          '高级': 'red',
        };
        return <Tag color={colorMap[difficulty]}>{difficulty}</Tag>;
      },
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => {
        const statusMap: Record<string, { text: string; color: string }> = {
          draft: { text: '草稿', color: 'default' },
          active: { text: '已发布', color: 'success' },
          archived: { text: '已归档', color: 'warning' },
        };
        const config = statusMap[status] || statusMap.draft;
        return <Tag color={config.color}>{config.text}</Tag>;
      },
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (text: string) => formatDateTime(text),
    },
    {
      title: '操作',
      key: 'action',
      width: 350,
      render: (_: any, record: Experiment) => (
        <Space size="small">
          <Button
            type="link"
            size="small"
            icon={<EyeOutlined />}
            onClick={() => navigate(`/teacher/experiments/${record.experiment_id}`)}
          >
            查看
          </Button>

          <Button
            type="link"
            size="small"
            icon={<EditOutlined />}
            onClick={() => navigate(`/teacher/experiments/${record.experiment_id}/edit`)}
          >
            编辑
          </Button>

          {/* 草稿状态：显示发布按钮 */}
          {record.status === 'draft' && (
            <Popconfirm
              title="确定要发布此实验吗？"
              onConfirm={() => handlePublish(record.experiment_id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" size="small" icon={<RocketOutlined />}>
                发布
              </Button>
            </Popconfirm>
          )}

          {/* 已发布状态：显示归档按钮 */}
          {record.status === 'active' && (
            <Popconfirm
              title="确定要归档此实验吗？"
              onConfirm={() => handleArchive(record.experiment_id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" size="small" icon={<InboxOutlined />}>
                归档
              </Button>
            </Popconfirm>
          )}

          {/* 已归档状态：显示重新发布按钮 */}
          {record.status === 'archived' && (
            <Popconfirm
              title="确定要重新发布此实验吗？"
              onConfirm={() => handlePublish(record.experiment_id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" size="small" icon={<RocketOutlined />}>
                重新发布
              </Button>
            </Popconfirm>
          )}

          <Popconfirm
            title="确定要删除此实验吗？"
            onConfirm={() => handleDelete(record.experiment_id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="link" size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="实验管理"
        extra={
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => navigate('/teacher/experiments/create')}
          >
            创建实验
          </Button>
        }
      >
        <Space style={{ marginBottom: 16 }}>
          <Select
            style={{ width: 120 }}
            placeholder="状态筛选"
            allowClear
            onChange={setStatusFilter}
            value={statusFilter || undefined}
          >
            <Select.Option value="draft">草稿</Select.Option>
            <Select.Option value="active">已发布</Select.Option>
            <Select.Option value="archived">已归档</Select.Option>
          </Select>

          <Search
            placeholder="搜索实验名称"
            allowClear
            style={{ width: 300 }}
            onSearch={(value) => {
              // TODO: 实现搜索功能
              console.log('搜索:', value);
            }}
          />
        </Space>

        <Table
          dataSource={experiments}
          columns={columns}
          rowKey="experiment_id"
          loading={loading}
          pagination={{
            current: page,
            pageSize: pageSize,
            total: total,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, pageSize) => {
              setPage(page);
              setPageSize(pageSize);
            },
          }}
        />
      </Card>
    </div>
  );
};

export default ExperimentList;