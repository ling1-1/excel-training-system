import React, { useEffect, useState } from 'react';
import { Card, Row, Col, Statistic, Table, Tag, Spin } from 'antd';
import {
  ExperimentOutlined,
  UserOutlined,
  FileTextOutlined,
  TrophyOutlined,
} from '@ant-design/icons';
import { getOverview, getLeaderboard } from '@/api/statistics';
import type { OverviewData, LeaderboardItem } from '@/types';
import { formatPercent } from '@/utils/format';

const TeacherDashboard: React.FC = () => {
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [leaderboard, setLeaderboard] = useState<LeaderboardItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [overviewRes, leaderboardRes] = await Promise.all([
        getOverview(),
        getLeaderboard({ limit: 10 }),
      ]);

      console.log('Overview API 返回:', overviewRes);
      console.log('Leaderboard API 返回:', leaderboardRes);

      setOverview(overviewRes.data || null);

      // 获取 leaderboard 数据
      const leaderboardData = leaderboardRes.data;
      console.log('Leaderboard data 类型:', typeof leaderboardData, '是否为数组:', Array.isArray(leaderboardData));

      // 方法1：直接类型断言并提取数组（推荐）
      let arrayData: LeaderboardItem[] = [];

      if (Array.isArray(leaderboardData)) {
        // 如果直接是数组
        arrayData = leaderboardData;
      } else if (leaderboardData && typeof leaderboardData === 'object') {
        // 如果是对象，尝试提取数组部分
        const dataObj = leaderboardData as any; // 使用 any 绕过 TypeScript 检查
        arrayData = dataObj.list || dataObj.items || dataObj.data || [];
        console.log('从对象中提取的数组:', arrayData);
      }

      console.log('从对象中提取的数组:', arrayData);
      setLeaderboard(Array.isArray(arrayData) ? arrayData : []);

    } catch (error) {
      console.error('加载数据失败:', error);
      setLeaderboard([]);
    } finally {
      setLoading(false);
    }
  };

  const leaderboardColumns = [
    {
      title: '排名',
      dataIndex: 'rank',
      key: 'rank',
      width: 80,
      render: (rank: number) => {
        if (rank === 1) return <Tag color="gold">🥇 {rank}</Tag>;
        if (rank === 2) return <Tag color="silver">🥈 {rank}</Tag>;
        if (rank === 3) return <Tag color="bronze">🥉 {rank}</Tag>;
        return rank;
      },
    },
    {
      title: '学生姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      render: (text: string, record: LeaderboardItem) => text || record.username,
    },
    {
      title: '总分',
      dataIndex: 'total_score',
      key: 'total_score',
      render: (score: number) => <strong>{score}分</strong>,
    },
    {
      title: '完成实验数',
      dataIndex: 'completed_experiments',
      key: 'completed_experiments',
    },
  ];

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <h2>教师工作台</h2>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="实验总数"
              value={overview?.experiments.total || 0}
              prefix={<ExperimentOutlined />}
              suffix={
                <span style={{ fontSize: 14, color: '#999' }}>
                  / {overview?.experiments.active || 0} 已发布
                </span>
              }
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="学生总数"
              value={overview?.students.total || 0}
              prefix={<UserOutlined />}
              suffix={
                <span style={{ fontSize: 14, color: '#999' }}>
                  / {overview?.students.active_today || 0} 今日活跃
                </span>
              }
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="提交总数"
              value={overview?.submissions.total || 0}
              prefix={<FileTextOutlined />}
              suffix={
                <span style={{ fontSize: 14, color: '#999' }}>
                  / {overview?.submissions.today || 0} 今日
                </span>
              }
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="正确率"
              value={overview?.submissions.success_rate || 0}
              precision={1}
              suffix="%"
              prefix={<TrophyOutlined />}
              valueStyle={{
                color: (overview?.submissions.success_rate || 0) >= 70 ? '#3f8600' : '#cf1322'
              }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="本周统计">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="本周提交"
                  value={overview?.submissions.this_week || 0}
                  suffix="次"
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="今日提交"
                  value={overview?.submissions.today || 0}
                  suffix="次"
                />
              </Col>
            </Row>
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card
            title="学生排行榜 Top 10"
            extra={<a href="/teacher/statistics">查看更多</a>}
          >
            <Table
              dataSource={leaderboard}
              columns={leaderboardColumns}
              rowKey="user_id"
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default TeacherDashboard;