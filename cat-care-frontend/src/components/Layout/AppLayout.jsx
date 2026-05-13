import { useAuthStore } from '../../stores/authStore';
import { useUIStore } from '../../stores/uiStore';
import { Layout, Menu, Button } from 'antd';
import {
  HomeOutlined,
  HeartOutlined,
  ScheduleOutlined,
  CommentOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
} from '@ant-design/icons';
import { Link, useLocation } from 'react-router-dom';
import './AppLayout.css';

const { Header, Sider, Content, Footer } = Layout;

export const AppLayout = ({ children }) => {
  const logout = useAuthStore((state) => state.logout);
  const sidebarCollapsed = useUIStore((state) => state.sidebarCollapsed);
  const toggleSidebar = useUIStore((state) => state.toggleSidebar);
  const location = useLocation();
  const user = useAuthStore((state) => state.user);

  const menuItems = [
    {
      key: 'dashboard',
      icon: <HomeOutlined />,
      label: <Link to="/dashboard">儀表板</Link>,
    },
    {
      key: 'cats',
      icon: <HeartOutlined />,
      label: <Link to="/cats">貓咪管理</Link>,
    },
    {
      key: 'feeding',
      icon: <ScheduleOutlined />,
      label: <Link to="/feeding">進食記錄</Link>,
    },
    {
      key: 'commentary',
      icon: <CommentOutlined />,
      label: <Link to="/commentary">日末評語</Link>,
    },
  ];

  const getSelectedKey = () => {
    const path = location.pathname;
    if (path.includes('dashboard')) return 'dashboard';
    if (path.includes('cats')) return 'cats';
    if (path.includes('feeding')) return 'feeding';
    if (path.includes('commentary')) return 'commentary';
    return 'dashboard';
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={sidebarCollapsed}
        width={200}
      >
        <div
          style={{
            color: '#fff',
            textAlign: 'center',
            padding: '16px',
            fontSize: '18px',
            fontWeight: 'bold',
          }}
        >
          🐱 貓咪管理
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[getSelectedKey()]}
          items={menuItems}
        />
      </Sider>

      <Layout>
        <Header
          style={{
            background: '#fff',
            padding: '0 24px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            boxShadow: '0 1px 4px rgba(0,0,0,0.1)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <Button
              type="text"
              icon={
                sidebarCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />
              }
              onClick={toggleSidebar}
              style={{ fontSize: '18px' }}
            />
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <span>{user?.username}</span>
            <Button
              type="primary"
              danger
              icon={<LogoutOutlined />}
              onClick={logout}
            >
              登出
            </Button>
          </div>
        </Header>

        <Content style={{ margin: '24px 16px', padding: 24, background: '#fff' }}>
          {children}
        </Content>

        <Footer style={{ textAlign: 'center' }}>
          🐱 貓咪照顧管理系統 ©2024 Created with ❤️
        </Footer>
      </Layout>
    </Layout>
  );
};
