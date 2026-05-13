import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Form, Input, Button, Card, message, Spin } from 'antd';
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons';
import { authAPI } from '../../api/auth';
import './Register.css';

export const RegisterPage = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();

  const handleRegister = async (values) => {
    try {
      setLoading(true);
      const response = await authAPI.register({
        username: values.username,
        email: values.email,
        password: values.password,
      });

      if (response.success) {
        message.success('註冊成功！請登錄');
        navigate('/login');
      } else {
        message.error(response.message || '註冊失敗');
      }
    } catch (error) {
      const errMsg = error.response?.data?.message
        || error.response?.data?.error
        || (error.message === 'Network Error' ? '無法連接伺服器，請確認後端是否啟動（port 5000）' : null)
        || '註冊失敗，請檢查信息';
      message.error(errMsg);
      console.error('Register error:', error.response?.status, error.response?.data, error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = () => {
    navigate('/login');
  };

  return (
    <Spin spinning={loading}>
      <div className="register-container">
        <Card className="register-card" title="🐱 建立帳號">
          <Form form={form} onFinish={handleRegister} layout="vertical">
            <Form.Item
              name="username"
              rules={[
                { required: true, message: '請輸入用戶名' },
                { min: 3, message: '用戶名至少 3 個字符' },
              ]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用戶名"
                size="large"
              />
            </Form.Item>

            <Form.Item
              name="email"
              rules={[
                { required: true, message: '請輸入郵箱' },
                { type: 'email', message: '請輸入有效郵箱' },
              ]}
            >
              <Input
                prefix={<MailOutlined />}
                placeholder="郵箱地址"
                size="large"
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[
                { required: true, message: '請輸入密碼' },
                { min: 6, message: '密碼至少 6 個字符' },
              ]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密碼"
                size="large"
              />
            </Form.Item>

            <Form.Item
              name="confirmPassword"
              rules={[
                { required: true, message: '請確認密碼' },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('兩次密碼不一致'));
                  },
                }),
              ]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="確認密碼"
                size="large"
              />
            </Form.Item>

            <Form.Item>
              <Button type="primary" htmlType="submit" block size="large">
                註冊
              </Button>
            </Form.Item>

            <Form.Item>
              <Button block size="large" onClick={handleLogin}>
                已有帳號？立即登錄
              </Button>
            </Form.Item>
          </Form>
        </Card>
      </div>
    </Spin>
  );
};
