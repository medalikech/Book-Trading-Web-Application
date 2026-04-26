import { useState, useEffect } from "react";
import { getUser } from "../../api/api";
import Button from "../ui/Button";
import Input from "../ui/Input";
import Card from "../ui/Card";
import { UserCircle } from "lucide-react";
import { useToast } from "../../context/ToastContext";
import axios from "axios";

export default function Profile() {
    const [formData, setFormData] = useState({
        name: "",
        email: "",
        newPassword: "",
        confirmPassword: "",
    });
    const [loading, setLoading] = useState(true);
    const [updating, setUpdating] = useState(false);
    const [error, setError] = useState("");
    const { addToast } = useToast();
    const userId = localStorage.getItem("user_id");
    const token = localStorage.getItem("token");

    useEffect(() => {
        const fetchUserData = async () => {
            try {
                const res = await getUser(userId);
                const userData = res.data.data;
                setFormData({
                    name: userData.name || "",
                    email: userData.email || "",
                    newPassword: "",
                    confirmPassword: "",
                });
                setLoading(false);
            } catch (err) {
                setError("Error loading profile data");
                setLoading(false);
            }
        };
        fetchUserData();
    }, [userId]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");

        // Validation
        if (!formData.name.trim()) {
            setError("Name is required");
            return;
        }
        if (!formData.email.trim()) {
            setError("Email is required");
            return;
        }
        if (formData.newPassword && formData.newPassword.length < 6) {
            setError("Password must be at least 6 characters");
            return;
        }
        if (formData.newPassword !== formData.confirmPassword) {
            setError("Passwords do not match");
            return;
        }

        setUpdating(true);
        try {
            const updateData = {
                name: formData.name,
                email: formData.email,
            };

            // Only include password if user wants to change it
            if (formData.newPassword) {
                updateData.password = formData.newPassword;
            }

            await axios.put(
                `http://localhost:5000/api/users/${userId}`,
                updateData,
                {
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            addToast("Profile updated successfully!", "success");

            // Clear password fields
            setFormData({
                ...formData,
                newPassword: "",
                confirmPassword: "",
            });
        } catch (err) {
            setError(err.response?.data?.message || "Error updating profile");
            addToast("Error updating profile", "error");
        } finally {
            setUpdating(false);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="text-center">
                    <UserCircle size={48} className="text-blue-600 mx-auto mb-4 animate-pulse" />
                    <h2 className="text-2xl font-bold text-slate-700">Loading profile...</h2>
                </div>
            </div>
        );
    }

    return (
        <div className="max-w-2xl mx-auto fade-in">
            <div className="mb-8">
                <h1 className="text-4xl font-bold text-slate-900 mb-2">My Profile</h1>
                <p className="text-slate-600 text-lg">Update your account information</p>
            </div>

            <Card>
                <div className="flex items-center gap-3 mb-6">
                    <UserCircle className="text-blue-600" size={32} />
                    <h2 className="text-2xl font-bold text-slate-900">Account Settings</h2>
                </div>

                {error && (
                    <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-4">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit}>
                    <Input
                        label="Full Name"
                        placeholder="John Doe"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    />

                    <Input
                        label="Email Address"
                        type="email"
                        placeholder="your@email.com"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    />

                    <div className="border-t border-slate-200 my-6 pt-6">
                        <h3 className="text-lg font-semibold text-slate-900 mb-4">Change Password</h3>
                        <p className="text-slate-600 text-sm mb-4">Leave blank to keep current password</p>

                        <Input
                            label="New Password"
                            type="password"
                            placeholder="••••••••"
                            value={formData.newPassword}
                            onChange={(e) => setFormData({ ...formData, newPassword: e.target.value })}
                        />

                        <Input
                            label="Confirm New Password"
                            type="password"
                            placeholder="••••••••"
                            value={formData.confirmPassword}
                            onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
                        />
                    </div>

                    <Button
                        variant="primary"
                        onClick={handleSubmit}
                        disabled={updating}
                        className="w-full text-lg"
                    >
                        {updating ? "Updating..." : "Update Profile"}
                    </Button>
                </form>
            </Card>
        </div>
    );
}
