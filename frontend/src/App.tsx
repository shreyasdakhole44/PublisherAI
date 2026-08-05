import React from 'react';
import { BrowserRouter, Routes, Route, Outlet } from 'react-router-dom';
import UploadPage from './pages/upload';
import { DashboardPage } from './pages/DashboardPage';
import LandingPage from './pages/landing';

function DashboardLayout() {
  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
      <header className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm flex items-center">
        <div className="font-bold text-xl tracking-tight text-blue-900">
          Publisher<span className="text-blue-600">Trust AI</span>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 py-8">
        <Outlet />
      </main>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
export default App;
