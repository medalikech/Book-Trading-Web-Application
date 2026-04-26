import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { useState, useEffect } from "react";
import { ToastProvider } from "./context/ToastContext";
import Navbar from "./components/layout/Navbar";
import Login from "./components/auth/Login";
import Register from "./components/auth/Register";
import CreateUser from "./components/auth/CreateUser";
import Profile from "./components/auth/Profile";
import PostList from "./components/posts/PostList";
import CreatePost from "./components/posts/CreatePost";
import MyBooks from "./components/posts/MyBooks";
import TradeRequest from "./components/trade/TradeRequest";
import TradeStatus from "./components/trade/TradeStatus";
import AdminPanel from "./components/admin/AdminPanel";

function AppContent() {
  const location = useLocation();
  const isAuthPage = ["/login", "/register", "/create-user"].includes(location.pathname);
  const isAuthenticated = localStorage.getItem("token");

  return (
    <>
      {!isAuthPage && isAuthenticated && <Navbar />}
      <main className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
        <div className={isAuthPage ? "" : "max-w-6xl mx-auto px-4 py-8"}>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/create-user" element={<CreateUser />} />
            <Route path="/" element={<Navigate to="/login" replace />} />
            <Route path="/posts" element={<PostList />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/my-books" element={<MyBooks />} />
            <Route path="/create" element={<CreatePost />} />
            <Route path="/trades" element={<TradeRequest />} />
            <Route path="/my-trades" element={<TradeStatus />} />
            <Route path="/admin" element={<AdminPanel />} />
          </Routes>
        </div>
      </main>
    </>
  );
}

export default function App() {
  return (
    <ToastProvider>
      <BrowserRouter>
        <AppContent />
      </BrowserRouter>
    </ToastProvider>
  );
}
