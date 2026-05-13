import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Form, Input, Button, Card, message, Spin } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { authAPI } from '../../api/auth';
import { useAuthStore } from '../../stores/authStore';
import './Login.css';

export const LoginPage = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();
  const { login, isAuthenticated } = useAuthStore();

  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  const handleLogin = async (values) => {
    try {
      setLoading(true);
      const response = await authAPI.login({
        username: values.username,
        password: values.password,
      });

      if (response.success) {
        login(response.data.token, response.data.user);
        message.success('登錄成功！');
        navigate('/dashboard');
      } else {
        message.error(response.message || '登錄失敗');
      }
    } catch (error) {
      const errMsg = error.response?.data?.message
        || (error.message === 'Network Error' ? '無法連接伺服器，請確認後端是否啟動（port 5000）' : null)
        || '登錄失敗，請檢查用戶名和密碼';
      message.error(errMsg);
      console.error('Login error:', error.response?.status, error.response?.data, error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = () => {
    navigate('/register');
  };

  return (
    <Spin spinning={loading}>
      <div className="login-container">
        <Card className="login-card" title="🐱 貓咪照顧管理系統">
          <Form form={form} onFinish={handleLogin} layout="vertical">
            <Form.Item
              name="username"
              rules={[{ required: true, message: '請輸入用戶名' }]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用戶名"
                size="large"
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[{ required: true, message: '請輸入密碼' }]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密碼"
                size="large"
              />
            </Form.Item>

            <Form.Item>
              <Button type="primary" htmlType="submit" block size="large">
                登錄
              </Button>
            </Form.Item>

            <Form.Item>
              <Button block size="large" onClick={handleRegister}>
                還沒有帳號？立即註冊
              </Button>
            </Form.Item>
          </Form>
        </Card>
      </div>
    </Spin>
  );
};
