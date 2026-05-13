import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './stores/authStore';
import { PrivateRoute } from './components/PrivateRoute';
import { LoginPage } from './pages/Login/Login';
import { RegisterPage } from './pages/Login/Register';
import { DashboardPage } from './pages/Dashboard/Dashboard';
import { CatsPage } from './pages/Cats/Cats';
import { FeedingPage } from './pages/Feeding/Feeding';
import { CommentaryPage } from './pages/Commentary/Commentary';
import './App.css';

function App() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return (
    <Router>
      <Routes>
        {/* 認證相關路由 */}
        <Route
          path="/login"
          element={isAuthenticated ? <Navigate to="/dashboard" /> : <LoginPage />}
        />
        <Route
          path="/register"
          element={
            isAuthenticated ? <Navigate to="/dashboard" /> : <RegisterPage />
          }
        />

        {/* 受保護的路由 */}
        <Route
          path="/dashboard"
          element={
            <PrivateRoute>
              <DashboardPage />
            </PrivateRoute>
          }
        />
        <Route
          path="/cats"
          element={
            <PrivateRoute>
              <CatsPage />
            </PrivateRoute>
          }
        />
        <Route
          path="/feeding"
          element={
            <PrivateRoute>
              <FeedingPage />
            </PrivateRoute>
          }
        />
        <Route
          path="/commentary"
          element={
            <PrivateRoute>
              <CommentaryPage />
            </PrivateRoute>
          }
        />

        {/* 默認重定向 */}
        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </Router>
  );
}

export default App;
