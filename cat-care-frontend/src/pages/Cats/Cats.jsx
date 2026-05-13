import { useEffect, useState } from 'react';
import { AppLayout } from '../../components/Layout/AppLayout';
import {
  Card, Button, Modal, Form, Input, Select, InputNumber,
  DatePicker, message, Popconfirm, Tag, Row, Col, Spin, Empty
} from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { catsAPI } from '../../api/cats';
import { useCatsStore } from '../../stores/catsStore';
import { CAT_BREEDS, GENDERS, HEALTH_LEVELS } from '../../utils/constants';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const genderLabel = { M: '公', F: '母', male: '公', female: '母' };

const getHealthColor = (level) => {
  return HEALTH_LEVELS[level?.toUpperCase()]?.color || '#52c41a';
};

export const CatsPage = () => {
  const { cats, setCats, addCat, updateCat, deleteCat } = useCatsStore();
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingCat, setEditingCat] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [form] = Form.useForm();

  const fetchCats = async () => {
    try {
      setLoading(true);
      const res = await catsAPI.getCats();
      if (res.success) {
        setCats(res.data);
      }
    } catch {
      message.error('載入貓咪列表失敗');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCats();
  }, []);

  const openAddModal = () => {
    setEditingCat(null);
    form.resetFields();
    setModalOpen(true);
  };

  const openEditModal = (cat) => {
    setEditingCat(cat);
    form.setFieldsValue({
      name: cat.name,
      breed: cat.breed,
      gender: cat.gender,
      weight: cat.weight,
      color: cat.color,
      health_conditions: cat.health_conditions,
      birth_date: cat.birth_date ? dayjs(cat.birth_date) : null,
    });
    setModalOpen(true);
  };

  const handleSubmit = async (values) => {
    try {
      setSubmitting(true);
      const data = {
        ...values,
        birth_date: values.birth_date ? values.birth_date.format('YYYY-MM-DD') : undefined,
      };

      if (editingCat) {
        const res = await catsAPI.updateCat(editingCat.id, data);
        if (res.success) {
          updateCat(editingCat.id, res.data);
          message.success('已更新貓咪資料');
          setModalOpen(false);
        }
      } else {
        const res = await catsAPI.createCat(data);
        if (res.success) {
          addCat(res.data);
          message.success('已新增貓咪');
          setModalOpen(false);
        }
      }
    } catch (err) {
      message.error(err.response?.data?.message || '操作失敗');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (catId) => {
    try {
      await catsAPI.deleteCat(catId);
      deleteCat(catId);
      message.success('已刪除貓咪');
    } catch {
      message.error('刪除失敗');
    }
  };

  const calcAge = (birthDate) => {
    if (!birthDate) return '未知';
    const months = dayjs().diff(dayjs(birthDate), 'month');
    if (months < 12) return `${months} 個月`;
    return `${Math.floor(months / 12)} 歲 ${months % 12} 個月`;
  };

  return (
    <AppLayout>
      <div style={{ padding: '0 8px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
          <h1 style={{ margin: 0 }}>貓咪管理</h1>
          <Button type="primary" icon={<PlusOutlined />} onClick={openAddModal} size="large">
            新增貓咪
          </Button>
        </div>

        <Spin spinning={loading}>
          {cats.length === 0 && !loading ? (
            <Card>
              <Empty description="還沒有貓咪，立即新增第一隻！" />
            </Card>
          ) : (
            <Row gutter={[16, 16]}>
              {cats.map((cat) => (
                <Col key={cat.id} xs={24} sm={12} md={8} lg={6}>
                  <Card
                    title={
                      <span style={{ fontSize: 18 }}>
                        🐱 {cat.name}
                      </span>
                    }
                    extra={
                      <div style={{ display: 'flex', gap: 8 }}>
                        <Button
                          type="text"
                          icon={<EditOutlined />}
                          onClick={() => openEditModal(cat)}
                        />
                        <Popconfirm
                          title={`確認刪除 ${cat.name}？`}
                          onConfirm={() => handleDelete(cat.id)}
                          okText="刪除"
                          cancelText="取消"
                          okType="danger"
                        >
                          <Button type="text" danger icon={<DeleteOutlined />} />
                        </Popconfirm>
                      </div>
                    }
                    hoverable
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                      {cat.breed && <div><strong>品種：</strong>{cat.breed}</div>}
                      <div><strong>性別：</strong>{genderLabel[cat.gender] || cat.gender || '未知'}</div>
                      {cat.birth_date && (
                        <div><strong>年齡：</strong>{calcAge(cat.birth_date)}</div>
                      )}
                      {cat.weight && (
                        <div><strong>體重：</strong>{cat.weight} kg</div>
                      )}
                      {cat.color && <div><strong>毛色：</strong>{cat.color}</div>}
                      {cat.health_conditions && (
                        <div><strong>健康狀況：</strong>{cat.health_conditions}</div>
                      )}
                    </div>
                  </Card>
                </Col>
              ))}
            </Row>
          )}
        </Spin>
      </div>

      <Modal
        title={editingCat ? `編輯 ${editingCat.name}` : '新增貓咪'}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={() => form.submit()}
        confirmLoading={submitting}
        okText={editingCat ? '儲存' : '新增'}
        cancelText="取消"
        width={520}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="name"
            label="貓咪名稱"
            rules={[{ required: true, message: '請輸入貓咪名稱' }]}
          >
            <Input placeholder="例如：小橘、咪咪" />
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="breed" label="品種">
                <Select placeholder="選擇品種" allowClear showSearch>
                  {CAT_BREEDS.map((b) => (
                    <Option key={b} value={b}>{b}</Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="gender" label="性別">
                <Select placeholder="選擇性別" allowClear>
                  <Option value="M">公</Option>
                  <Option value="F">母</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="birth_date" label="出生日期">
                <DatePicker style={{ width: '100%' }} placeholder="選擇日期" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="weight" label="體重 (kg)">
                <InputNumber
                  min={0.1}
                  max={30}
                  step={0.1}
                  precision={1}
                  style={{ width: '100%' }}
                  placeholder="例如：4.5"
                />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="color" label="毛色">
            <Input placeholder="例如：橘色、黑白" />
          </Form.Item>

          <Form.Item name="health_conditions" label="健康狀況備註">
            <TextArea rows={3} placeholder="例如：已絕育、有過敏史" />
          </Form.Item>
        </Form>
      </Modal>
    </AppLayout>
  );
};
