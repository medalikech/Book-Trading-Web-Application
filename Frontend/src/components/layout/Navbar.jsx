import { Link } from "react-router-dom";
import { BookOpen, Home, ChevronDown, LogOut } from "lucide-react";
import { useState } from "react";

export default function Navbar() {
  const isAdmin = localStorage.getItem("is_admin") === "true" || localStorage.getItem("is_admin") === "1";
  const [dropdownOpen, setDropdownOpen] = useState(false);

  const handleLogout = () => {
    localStorage.clear();
    window.location.href = "/login";
  };

  return (
    <nav className="bg-gradient-to-r from-blue-600 to-purple-600 shadow-lg sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/posts" className="flex items-center gap-2 text-white font-bold text-2xl hover:text-blue-100 transition">
            <BookOpen size={32} />
            BookTrade
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center gap-6">
            <Link
              to="/posts"
              className="flex items-center gap-2 text-white hover:text-blue-100 transition-colors duration-200 font-medium"
            >
              <Home size={20} />
              Home
            </Link>

            {/* Dropdown Menu */}
            <div className="relative">
              <button
                onClick={() => setDropdownOpen(!dropdownOpen)}
                className="flex items-center gap-2 text-white hover:text-blue-100 transition-colors duration-200 font-medium"
              >
                My Account
                <ChevronDown size={20} className={`transition-transform ${dropdownOpen ? 'rotate-180' : ''}`} />
              </button>

              {dropdownOpen && (
                <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg shadow-xl py-2 z-50">

                  <Link
                    to="/my-books"
                    onClick={() => setDropdownOpen(false)}
                    className="block px-4 py-2 text-slate-700 hover:bg-blue-50 transition-colors"
                  >
                    My Books
                  </Link>
                  <Link
                    to="/create"
                    onClick={() => setDropdownOpen(false)}
                    className="block px-4 py-2 text-slate-700 hover:bg-blue-50 transition-colors"
                  >
                    Create Post
                  </Link>
                  <Link
                    to="/trades"
                    onClick={() => setDropdownOpen(false)}
                    className="block px-4 py-2 text-slate-700 hover:bg-blue-50 transition-colors"
                  >
                    Incoming Trades
                  </Link>
                  <Link
                    to="/my-trades"
                    onClick={() => setDropdownOpen(false)}
                    className="block px-4 py-2 text-slate-700 hover:bg-blue-50 transition-colors"
                  >
                    My Trades
                  </Link>
                  <Link
                    to="/profile"
                    onClick={() => setDropdownOpen(false)}
                    className="block px-4 py-2 text-slate-700 hover:bg-blue-50 transition-colors"
                  >
                    Profile
                  </Link>
                </div>
              )}
            </div>

            {isAdmin && (
              <Link
                to="/admin"
                className="flex items-center gap-2 text-white hover:text-blue-100 transition-colors duration-200 font-medium"
              >
                Admin
              </Link>
            )}

            <button
              onClick={handleLogout}
              className="flex items-center gap-2 bg-white text-blue-600 px-4 py-2 rounded-lg hover:bg-blue-50 transition-colors duration-200 font-medium"
            >
              <LogOut size={20} />
              Logout
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
