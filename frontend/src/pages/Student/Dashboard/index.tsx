import React, { useEffect, useState } from 'react';
import { Card, Row, Col, Statistic, Progress, List, Tag, Empty } from 'antd';
import {
  TrophyOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';

const StudentDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [stats, setStats] = useState({
    totalExperiments: 0,
    completedExperiments: 0,
    totalScore: 0,
    avgScore: 0,
  });
  const [recentProgress, setRecentProgress] = useState<any[]>([]);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    // TODO: 调用API加载数据
    // 示例数据
    setStats({
      totalExperiments: 5,
      completedExperiments: 3,
      totalScore: 270,
      avgScore: 90,
    });

    setRecentProgress([
      {
        experiment_id: 1,
        experiment_name: 'Excel基础操作',
        status: 'completed',
        completed_steps: 5,
        total_steps: 5,
        total_score: 95,
      },
      {
        experiment_id: 2,
        experiment_name: 'Excel函数应用',
        status: 'in_progress',
        completed_steps: 3,
        total_steps: 6,
        total_score: 85,
      },
    ]);
  };

  const completionRate = stats.totalExperiments > 0
    ? (stats.completedExperiments / stats.totalExperiments) * 100
    : 0;

  return (
    <div>
      <h2>我的学习</h2>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="参与实验"
              value={stats.totalExperiments}
              suffix="个"
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="完成实验"
              value={stats.completedExperiments}
              suffix="个"
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总分"
              value={stats.totalScore}
              suffix="分"
              prefix={<TrophyOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="平均分"
              value={stats.avgScore}
              suffix="分"
              precision={1}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="学习进度">
            <div style={{ marginBottom: 16 }}>
              <div style={{ marginBottom: 8 }}>
                完成率: {completionRate.toFixed(1)}%
              </div>
              <Progress
                percent={completionRate}
                status={completionRate === 100 ? 'success' : 'active'}
              />
            </div>

            <div>
              <div style={{ marginBottom: 8 }}>
                本周活跃度
              </div>
              <Progress percent={75} steps={7} />
            </div>
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="最近学习">
            {recentProgress.length === 0 ? (
              <Empty description="暂无学习记录" />
            ) : (
              <List
                dataSource={recentProgress}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <a
                        onClick={() =>
                          navigate(`/student/experiments/${item.experiment_id}`)
                        }
                      >
                        继续学习
                      </a>,
                    ]}
                  >
                    <List.Item.Meta
                      title={item.experiment_name}
                      description={
                        <div>
                          <Tag
                            color={
                              item.status === 'completed' ? 'success' : 'processing'
                            }
                          >
                            {item.status === 'completed' ? '已完成' : '进行中'}
                          </Tag>
                          <span style={{ marginLeft: 8 }}>
                            进度: {item.completed_steps}/{item.total_steps}
                          </span>
                          {item.status === 'completed' && (
                            <span style={{ marginLeft: 8 }}>
                              得分: {item.total_score}分
                            </span>
                          )}
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default StudentDashboard;