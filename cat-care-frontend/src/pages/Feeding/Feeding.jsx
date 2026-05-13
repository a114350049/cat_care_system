import { useEffect, useState } from 'react';
import { AppLayout } from '../../components/Layout/AppLayout';
import {
  Card, Button, Modal, Form, Select, InputNumber, DatePicker,
  TimePicker, Input, message, Popconfirm, Table, Tag, Spin, Empty, Row, Col
} from 'antd';
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import { feedingAPI } from '../../api/feeding';
import { catsAPI } from '../../api/cats';
import { useCatsStore } from '../../stores/catsStore';
import { FOOD_TYPES } from '../../utils/constants';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const foodTypeLabel = Object.fromEntries(FOOD_TYPES.map((f) => [f.value, f.label]));

export const FeedingPage = () => {
  const { cats, setCats } = useCatsStore();
  const [records, setRecords] = useState([]);
  const [selectedCatId, setSelectedCatId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [form] = Form.useForm();

  // 載入貓咪列表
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

  // 切換貓咪時載入進食記錄
  useEffect(() => {
    if (selectedCatId) {
      fetchRecords(selectedCatId);
    } else {
      setRecords([]);
    }
  }, [selectedCatId]);

  const fetchRecords = async (catId) => {
    try {
      setLoading(true);
      const res = await feedingAPI.getFeedingRecords({ cat_id: catId });
      if (res.success) {
        setRecords(res.data);
      }
    } catch {
      message.error('載入進食記錄失敗');
    } finally {
      setLoading(false);
    }
  };

  const openAddModal = () => {
    form.resetFields();
    if (selectedCatId) {
      form.setFieldsValue({
        cat_id: selectedCatId,
        feeding_date: dayjs(),
        feeding_time: dayjs(),
      });
    }
    setModalOpen(true);
  };

  const handleSubmit = async (values) => {
    try {
      setSubmitting(true);
      const data = {
        cat_id: values.cat_id,
        feeding_date: values.feeding_date.format('YYYY-MM-DD'),
        feeding_time: values.feeding_time.format('HH:mm:ss'),
        food_type: values.food_type,
        amount_grams: values.amount_grams,
        food_brand: values.food_brand || '',
        notes: values.notes || '',
      };

      const res = await feedingAPI.recordFeeding(data);
      if (res.success) {
        message.success('進食記錄已新增');
        setModalOpen(false);
        if (selectedCatId === data.cat_id) {
          fetchRecords(selectedCatId);
        }
      }
    } catch (err) {
      message.error(err.response?.data?.message || '新增失敗');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (recordId) => {
    try {
      await feedingAPI.deleteFeeding(recordId);
      message.success('進食記錄已刪除');
      setRecords((prev) => prev.filter((r) => r.id !== recordId));
    } catch {
      message.error('刪除失敗');
    }
  };

  const columns = [
    {
      title: '日期',
      dataIndex: 'feeding_date',
      key: 'feeding_date',
      sorter: (a, b) => a.feeding_date.localeCompare(b.feeding_date),
      defaultSortOrder: 'descend',
    },
    {
      title: '時間',
      dataIndex: 'feeding_time',
      key: 'feeding_time',
    },
    {
      title: '食物類型',
      dataIndex: 'food_type',
      key: 'food_type',
      render: (val) => <Tag color="blue">{foodTypeLabel[val] || val}</Tag>,
    },
    {
      title: '進食量 (g)',
      dataIndex: 'amount_grams',
      key: 'amount_grams',
      render: (val) => `${val} g`,
    },
    {
      title: '品牌',
      dataIndex: 'food_brand',
      key: 'food_brand',
      render: (val) => val || '-',
    },
    {
      title: '備註',
      dataIndex: 'notes',
      key: 'notes',
      render: (val) => val || '-',
      ellipsis: true,
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Popconfirm
          title="確認刪除此進食記錄？"
          onConfirm={() => handleDelete(record.id)}
          okText="刪除"
          cancelText="取消"
          okType="danger"
        >
          <Button type="text" danger icon={<DeleteOutlined />} />
        </Popconfirm>
      ),
    },
  ];

  const totalGrams = records.reduce((sum, r) => sum + (r.amount_grams || 0), 0);

  return (
    <AppLayout>
      <div style={{ padding: '0 8px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
          <h1 style={{ margin: 0 }}>進食記錄</h1>
          <Button type="primary" icon={<PlusOutlined />} onClick={openAddModal} size="large">
            記錄進食
          </Button>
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
            {records.length > 0 && (
              <>
                <Col xs={12} sm={6} md={4}>
                  <div style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: 24, fontWeight: 'bold', color: '#1890ff' }}>{records.length}</div>
                    <div style={{ color: '#666' }}>筆記錄</div>
                  </div>
                </Col>
                <Col xs={12} sm={6} md={4}>
                  <div style={{ textAlign: 'center' }}>
                    <div style={{ fontSize: 24, fontWeight: 'bold', color: '#52c41a' }}>{totalGrams.toFixed(0)}</div>
                    <div style={{ color: '#666' }}>總克數 (g)</div>
                  </div>
                </Col>
              </>
            )}
          </Row>
        </Card>

        <Spin spinning={loading}>
          {!selectedCatId ? (
            <Card>
              <Empty description="請先選擇貓咪來查看進食記錄" />
            </Card>
          ) : records.length === 0 ? (
            <Card>
              <Empty description="此貓咪還沒有進食記錄" />
            </Card>
          ) : (
            <Card>
              <Table
                dataSource={records}
                columns={columns}
                rowKey="id"
                pagination={{ pageSize: 10, showSizeChanger: true }}
                scroll={{ x: 600 }}
              />
            </Card>
          )}
        </Spin>
      </div>

      <Modal
        title="新增進食記錄"
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={() => form.submit()}
        confirmLoading={submitting}
        okText="新增"
        cancelText="取消"
        width={520}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="cat_id"
            label="選擇貓咪"
            rules={[{ required: true, message: '請選擇貓咪' }]}
          >
            <Select placeholder="選擇貓咪">
              {cats.map((cat) => (
                <Option key={cat.id} value={cat.id}>
                  🐱 {cat.name}
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="feeding_date"
                label="進食日期"
                rules={[{ required: true, message: '請選擇日期' }]}
              >
                <DatePicker style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="feeding_time"
                label="進食時間"
                rules={[{ required: true, message: '請選擇時間' }]}
              >
                <TimePicker style={{ width: '100%' }} format="HH:mm" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="food_type"
                label="食物類型"
                rules={[{ required: true, message: '請選擇食物類型' }]}
              >
                <Select placeholder="選擇類型">
                  {FOOD_TYPES.map((f) => (
                    <Option key={f.value} value={f.value}>{f.label}</Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="amount_grams"
                label="進食量 (g)"
                rules={[{ required: true, message: '請輸入進食量' }]}
              >
                <InputNumber
                  min={1}
                  max={2000}
                  style={{ width: '100%' }}
                  placeholder="例如：80"
                />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="food_brand" label="食物品牌">
            <Input placeholder="例如：Hills、Royal Canin" />
          </Form.Item>

          <Form.Item name="notes" label="備註">
            <TextArea rows={2} placeholder="其他備註..." />
          </Form.Item>
        </Form>
      </Modal>
    </AppLayout>
  );
};
