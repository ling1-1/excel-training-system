import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Tag, Progress, Button, Empty, Spin } from 'antd';
import { ClockCircleOutlined, TrophyOutlined, RightOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { getPublishedExperiments } from '@/api/student';
import type { Experiment } from '@/types';

const StudentExperimentList: React.FC = () => {
  const navigate = useNavigate();
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExperiments();
  }, []);

  const loadExperiments = async () => {
    setLoading(true);
    try {
      const res = await getPublishedExperiments({ page: 1, page_size: 100 });
      setExperiments(res.data.items);
    } catch (error) {
      console.error('加载失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const getDifficultyColor = (difficulty: string) => {
    const colorMap: Record<string, string> = {
      '初级': 'green',
      '中级': 'orange',
      '高级': 'red',
    };
    return colorMap[difficulty] || 'default';
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <h2>实验列表</h2>

      {experiments.length === 0 ? (
        <Empty description="暂无可用实验" />
      ) : (
        <Row gutter={[16, 16]}>
          {experiments.map((exp) => (
            <Col xs={24} sm={12} lg={8} key={exp.experiment_id}>
              <Card
                hoverable
                onClick={() => navigate(`/student/experiments/${exp.experiment_id}`)}
                actions={[
                  <Button
                    type="link"
                    icon={<RightOutlined />}
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate(`/student/experiments/${exp.experiment_id}`);
                    }}
                  >
                    开始学习
                  </Button>,
                ]}
              >
                <Card.Meta
                  title={
                    <div style={{ marginBottom: 8 }}>
                      {exp.experiment_name}
                    </div>
                  }
                  description={
                    <div>
                      <div style={{ marginBottom: 12, color: '#666' }}>
                        {exp.description || '暂无描述'}
                      </div>

                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <Tag color={getDifficultyColor(exp.difficulty)}>
                          {exp.difficulty}
                        </Tag>

                        {exp.estimated_time && (
                          <span style={{ color: '#999' }}>
                            <ClockCircleOutlined /> {exp.estimated_time}分钟
                          </span>
                        )}
                      </div>

                      {/* TODO: 显示进度 */}
                      {/* <div style={{ marginTop: 12 }}>
                        <Progress percent={30} size="small" />
                      </div> */}
                    </div>
                  }
                />
              </Card>
            </Col>
          ))}
        </Row>
      )}
    </div>
  );
};

export default StudentExperimentList;