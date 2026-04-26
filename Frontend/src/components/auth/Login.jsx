import { useState } from "react";
import { loginUser } from "../../api/api";
import Button from "../ui/Button";
import Input from "../ui/Input";
import Card from "../ui/Card";
import { LogIn } from "lucide-react";
import { useNavigate, Link } from "react-router-dom";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    if (!email || !password) {
      setError("Please enter both email and password");
      return;
    }

    setLoading(true);
    try {
      const res = await loginUser({ email, password });
      localStorage.setItem("token", res.data.token);
      localStorage.setItem("user_id", res.data.user_id);
      localStorage.setItem("is_admin", res.data.is_admin);
      navigate("/posts");
    } catch (err) {
      setError(err.response?.data?.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center py-12 px-4">
      <Card className="w-full max-w-md">
        <div className="flex items-center gap-3 mb-6">
          <LogIn className="text-blue-600" size={32} />
          <h1 className="text-3xl font-bold text-slate-900">BookTrade</h1>
        </div>

        <p className="text-slate-600 mb-6 text-lg font-medium">
          Welcome back! Login to your account
        </p>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-4">
            {error}
          </div>
        )}

        <form onSubmit={submit}>
          <Input
            label="Email"
            placeholder="your@email.com"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <Input
            label="Password"
            placeholder="••••••••"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <Button
            variant="primary"
            onClick={submit}
            disabled={loading}
            className="w-full text-lg"
          >
            {loading ? "Logging in..." : "Login"}
          </Button>
        </form>

        <div className="mt-6 pt-6 border-t border-slate-200">
          <p className="text-center text-slate-600 mb-3">
            Don't have an account?
          </p>
          <Link to="/create-user" className="block w-full">
            <Button
              variant="secondary"
              className="w-full"
            >
              Create New Account
            </Button>
          </Link>
        </div>
      </Card>
    </div>
  );
}
