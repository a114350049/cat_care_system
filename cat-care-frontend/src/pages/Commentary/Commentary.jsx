import { useEffect, useState } from 'react';
import { AppLayout } from '../../components/Layout/AppLayout';
import {
  Card, Select, Button, Tag, Spin, Empty, message, Row, Col,
  Timeline, Progress, Divider
} from 'antd';
import { ReloadOutlined, SendOutlined } from '@ant-design/icons';
import { commentaryAPI } from '../../api/commentary';
import { catsAPI } from '../../api/cats';
import { useCatsStore } from '../../stores/catsStore';
import { HEALTH_LEVELS } from '../../utils/constants';

const { Option } = Select;

const levelConfig = {
  Normal:   { color: 'success',  label: '健康正常', tagColor: '#52c41a' },
  Caution:  { color: 'warning',  label: '需要注意', tagColor: '#faad14' },
  Warning:  { color: 'exception', label: '發出警告', tagColor: '#f5222d' },
  Critical: { color: 'exception', label: '危急狀態', tagColor: '#8b0000' },
};

const CommentaryCard = ({ commentary }) => {
  const cfg = levelConfig[commentary.overall_level] || levelConfig.Normal;
  const score = commentary.overall_score ?? 0;

  return (
    <Card
      style={{ marginBottom: 16, borderLeft: `4px solid ${cfg.tagColor}` }}
      title={
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>{commentary.commentary_date}</span>
          <Tag color={cfg.tagColor} style={{ color: '#fff' }}>{cfg.label}</Tag>
        </div>
      }
    >
      <Row gutter={[16, 8]}>
        <Col xs={24} md={6}>
          <div style={{ textAlign: 'center' }}>
            <Progress
              type="circle"
              percent={score}
              strokeColor={cfg.tagColor}
              format={(p) => `${p}分`}
              size={80}
            />
            <div style={{ marginTop: 8, color: '#666' }}>綜合健康分</div>
          </div>
        </Col>
        <Col xs={24} md={18}>
          {commentary.body_comment && (
            <div style={{ marginBottom: 8 }}>
              <strong>身體：</strong>{commentary.body_comment}
            </div>
          )}
          {commentary.mental_comment && (
            <div style={{ marginBottom: 8 }}>
              <strong>心理：</strong>{commentary.mental_comment}
            </div>
          )}
          {commentary.feeding_comment && (
            <div style={{ marginBottom: 8 }}>
              <strong>進食：</strong>{commentary.feeding_comment}
            </div>
          )}
          {commentary.suggestion && (
            <div style={{ color: '#1890ff' }}>
              <strong>建議：</strong>{commentary.suggestion}
            </div>
          )}
        </Col>
      </Row>
    </Card>
  );
};

export const CommentaryPage = () => {
  const { cats, setCats } = useCatsStore();
  const [selectedCatId, setSelectedCatId] = useState(null);
  const [commentaries, setCommentaries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [days, setDays] = useState(7);

  useEffect(() => {
    const loadCats = async () => {
      if (cats.length === 0) {
        try {
          const res = await catsAPI.getCats();
          if (res.success) setCats(res.data);
        } catch {
          message.error('載入貓咪列表失敗');
        }
      }
    };
    loadCats();
  }, []);

  useEffect(() => {
    if (selectedCatId) {
      fetchCommentaries(selectedCatId);
    } else {
      setCommentaries([]);
    }
  }, [selectedCatId, days]);

  const fetchCommentaries = async (catId) => {
    try {
      setLoading(true);
      const res = await commentaryAPI.getCommentaryList(catId, { days });
      if (res.success) {
        setCommentaries(res.data);
      }
    } catch {
      message.error('載入評語失敗');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    if (!selectedCatId) return;
    try {
      setGenerating(true);
      const res = await commentaryAPI.generateCommentary(selectedCatId);
      if (res.success) {
        message.success('已生成今日評語！');
        fetchCommentaries(selectedCatId);
      }
    } catch (err) {
      message.error(err.response?.data?.message || '生成失敗');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <AppLayout>
      <div style={{ padding: '0 8px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
          <h1 style={{ margin: 0 }}>日末評語</h1>
          {selectedCatId && (
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleGenerate}
              loading={generating}
            >
              生成今日評語
            </Button>
          )}
        </div>

        <Card style={{ marginBottom: 16 }}>
          <Row gutter={16} align="middle">
            <Col xs={24} sm={12} md={8}>
              <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>選擇貓咪</label>
              <Select
                placeholder="請選擇貓咪"
                style={{ width: '100%' }}
                onChange={setSelectedCatId}
                value={selectedCatId}
                allowClear
              >
                {cats.map((cat) => (
                  <Option key={cat.id} value={cat.id}>
                    🐱 {cat.name}
                  </Option>
                ))}
              </Select>
            </Col>
            <Col xs={24} sm={8} md={6}>
              <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>顯示天數</label>
              <Select value={days} onChange={setDays} style={{ width: '100%' }}>
                <Option value={7}>最近 7 天</Option>
                <Option value={14}>最近 14 天</Option>
                <Option value={30}>最近 30 天</Option>
              </Select>
            </Col>
            {selectedCatId && (
              <Col xs={24} sm={4} md={4} style={{ display: 'flex', alignItems: 'flex-end' }}>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={() => fetchCommentaries(selectedCatId)}
                  style={{ marginTop: 24 }}
                >
                  重新整理
                </Button>
              </Col>
            )}
          </Row>
        </Card>

        <Spin spinning={loading}>
          {!selectedCatId ? (
            <Card>
              <Empty description="請先選擇貓咪來查看評語" />
            </Card>
          ) : commentaries.length === 0 ? (
            <Card>
              <Empty
                description={
                  <span>
                    此貓咪還沒有評語，
                    <Button type="link" onClick={handleGenerate} loading={generating}>
                      立即生成
                    </Button>
                  </span>
                }
              />
            </Card>
          ) : (
            <div>
              {commentaries.map((c, idx) => (
                <CommentaryCard key={c.id ?? idx} commentary={c} />
              ))}
            </div>
          )}
        </Spin>
      </div>
    </AppLayout>
  );
};
