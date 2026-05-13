import { useEffect, useState } from 'react';
import { AppLayout } from '../../components/Layout/AppLayout';
import {
  Row, Col, Card, Statistic, Button, Spin, Tag, List, Empty
} from 'antd';
import {
  HeartOutlined, SmileOutlined, PlusOutlined, UnorderedListOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { catsAPI } from '../../api/cats';
import { feedingAPI } from '../../api/feeding';
import { healthAPI } from '../../api/health';
import { commentaryAPI } from '../../api/commentary';
import { useCatsStore } from '../../stores/catsStore';
import { HEALTH_LEVELS } from '../../utils/constants';
import dayjs from 'dayjs';

const levelConfig = {
  Normal:   { color: '#52c41a', label: '正常' },
  Caution:  { color: '#faad14', label: '注意' },
  Warning:  { color: '#f5222d', label: '警告' },
  Critical: { color: '#8b0000', label: '危急' },
};

export const DashboardPage = () => {
  const navigate = useNavigate();
  const { cats, setCats } = useCatsStore();
  const [loading, setLoading] = useState(true);
  const [todayFeedingCount, setTodayFeedingCount] = useState(0);
  const [avgHealthScore, setAvgHealthScore] = useState(null);
  const [healthLevel, setHealthLevel] = useState(null);
  const [latestCommentaries, setLatestCommentaries] = useState([]);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      // 載入貓咪列表
      const catsRes = await catsAPI.getCats();
      const catList = catsRes.success ? catsRes.data : [];
      setCats(catList);

      if (catList.length === 0) {
        setLoading(false);
        return;
      }

      const today = dayjs().format('YYYY-MM-DD');

      // 並行載入今日進食記錄和健康評估
      const [feedingResults, healthResults, commentaryResults] = await Promise.allSettled([
        // 今日所有貓咪的進食記錄
        Promise.all(
          catList.map((cat) =>
            feedingAPI
              .getFeedingRecords({ cat_id: cat.id, start_date: today, end_date: today })
              .catch(() => ({ success: false, data: [] }))
          )
        ),
        // 今日健康評估
        Promise.all(
          catList.map((cat) =>
            healthAPI
              .getHealthAssessment(cat.id, today)
              .catch(() => null)
          )
        ),
        // 最新評語
        Promise.all(
          catList.map((cat) =>
            commentaryAPI
              .getCommentaryList(cat.id, { days: 1 })
              .catch(() => ({ success: false, data: [] }))
          )
        ),
      ]);

      // 統計今日進食記錄數
      if (feedingResults.status === 'fulfilled') {
        const total = feedingResults.value.reduce(
          (sum, res) => sum + (res.success ? res.data.length : 0),
          0
        );
        setTodayFeedingCount(total);
      }

      // 計算平均健康分數
      if (healthResults.status === 'fulfilled') {
        const validAssessments = healthResults.value.filter(
          (r) => r && r.success && r.data
        );
        if (validAssessments.length > 0) {
          const scores = validAssessments.map((r) => r.data.overall_score || 0);
          const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
          setAvgHealthScore(Math.round(avg));
          // 取最低等級作為整體風險
          const levels = validAssessments.map((r) => r.data.overall_level);
          const levelOrder = ['Normal', 'Caution', 'Warning', 'Critical'];
          const worst = levels.sort(
            (a, b) => levelOrder.indexOf(b) - levelOrder.indexOf(a)
          )[0];
          setHealthLevel(worst || 'Normal');
        }
      }

      // 整理最新評語
      if (commentaryResults.status === 'fulfilled') {
        const allCommentaries = [];
        commentaryResults.value.forEach((res, idx) => {
          if (res.success && res.data.length > 0) {
            allCommentaries.push({
              ...res.data[0],
              catName: catList[idx]?.name,
            });
          }
        });
        setLatestCommentaries(allCommentaries);
      }
    } catch (err) {
      console.error('Dashboard load error:', err);
    } finally {
      setLoading(false);
    }
  };

  const healthCfg = levelConfig[healthLevel] || levelConfig.Normal;

  return (
    <AppLayout>
      <Spin spinning={loading}>
        <div style={{ padding: '0 8px' }}>
          <h1 style={{ marginBottom: 24 }}>歡迎回到貓咪照顧管理系統 🐱</h1>

          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={6}>
              <Card>
                <Statistic
                  title="我的貓咪"
                  value={cats.length}
                  prefix="🐱"
                  valueStyle={{ color: '#1890ff' }}
                  suffix="隻"
                />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card>
                <Statistic
                  title="今日進食記錄"
                  value={todayFeedingCount}
                  prefix="🍽️"
                  valueStyle={{ color: '#52c41a' }}
                  suffix="筆"
                />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card>
                <Statistic
                  title="平均健康分數"
                  value={avgHealthScore ?? '-'}
                  prefix={<HeartOutlined />}
                  valueStyle={{ color: healthCfg.color }}
                  suffix={avgHealthScore != null ? '分' : ''}
                />
                {healthLevel && (
                  <Tag color={healthCfg.color} style={{ marginTop: 8, color: '#fff' }}>
                    {healthCfg.label}
                  </Tag>
                )}
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card>
                <Statistic
                  title="今日有評語"
                  value={latestCommentaries.length}
                  prefix={<SmileOutlined />}
                  valueStyle={{ color: '#faad14' }}
                  suffix={`/ ${cats.length} 隻`}
                />
              </Card>
            </Col>
          </Row>

          <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
            <Col xs={24} md={12}>
              <Card title="快速操作">
                <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
                  <Button
                    type="primary"
                    icon={<PlusOutlined />}
                    size="large"
                    onClick={() => navigate('/cats')}
                  >
                    管理貓咪
                  </Button>
                  <Button
                    icon={<PlusOutlined />}
                    size="large"
                    onClick={() => navigate('/feeding')}
                  >
                    記錄進食
                  </Button>
                  <Button
                    icon={<UnorderedListOutlined />}
                    size="large"
                    onClick={() => navigate('/commentary')}
                  >
                    查看評語
                  </Button>
                </div>
              </Card>
            </Col>

            <Col xs={24} md={12}>
              <Card
                title="今日評語摘要"
                extra={
                  <Button type="link" onClick={() => navigate('/commentary')}>
                    查看全部
                  </Button>
                }
              >
                {latestCommentaries.length === 0 ? (
                  <Empty description="今日尚無評語" image={Empty.PRESENTED_IMAGE_SIMPLE} />
                ) : (
                  <List
                    dataSource={latestCommentaries}
                    renderItem={(item) => {
                      const cfg = levelConfig[item.overall_level] || levelConfig.Normal;
                      return (
                        <List.Item>
                          <div style={{ width: '100%' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                              <strong>🐱 {item.catName}</strong>
                              <Tag color={cfg.color} style={{ color: '#fff' }}>
                                {cfg.label} {item.overall_score}分
                              </Tag>
                            </div>
                            {item.suggestion && (
                              <div style={{ color: '#666', marginTop: 4, fontSize: 13 }}>
                                {item.suggestion}
                              </div>
                            )}
                          </div>
                        </List.Item>
                      );
                    }}
                  />
                )}
              </Card>
            </Col>
          </Row>

          {cats.length === 0 && !loading && (
            <Card style={{ marginTop: 16, textAlign: 'center' }}>
              <Empty
                description="還沒有貓咪，立即新增第一隻！"
                image={Empty.PRESENTED_IMAGE_SIMPLE}
              >
                <Button type="primary" onClick={() => navigate('/cats')}>
                  新增貓咪
                </Button>
              </Empty>
            </Card>
          )}
        </div>
      </Spin>
    </AppLayout>
  );
};
