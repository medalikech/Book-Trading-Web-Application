import { useState } from "react";
import { createPost } from "../../api/api";
import Button from "../ui/Button";
import Input from "../ui/Input";
import Card from "../ui/Card";
import { PlusCircle } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useToast } from "../../context/ToastContext";

export default function CreatePost() {
  const [data, setData] = useState({
    title: "",
    description: "",
    author: "",
    genre: "",
    condition: "",
    publication_year: "",
    isbn: "",
    language: "English",
    image_url: ""
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [imagePreview, setImagePreview] = useState("");
  const navigate = useNavigate();
  const { addToast } = useToast();

  const handleImageChange = (e) => {
    const url = e.target.value;
    setData({ ...data, image_url: url });
    setImagePreview(url);
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    if (!data.title.trim() || !data.description.trim()) {
      setError("Title and description are required");
      return;
    }

    setLoading(true);
    try {
      await createPost(data);
      addToast("Post created successfully!", 'success');
      navigate("/posts");
    } catch (err) {
      setError(err.response?.data?.message || "Error creating post");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto fade-in">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-4">
          <PlusCircle className="text-green-600" size={36} />
          <h1 className="text-4xl font-bold text-slate-900">Create Book Post</h1>
        </div>
        <p className="text-slate-600 text-lg">Share a book you'd like to trade</p>
      </div>

      <Card>
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-4">
            {error}
          </div>
        )}

        <form onSubmit={submit}>
          <Input
            label="Book Title *"
            placeholder="Enter the book title"
            value={data.title}
            onChange={(e) => setData({ ...data, title: e.target.value })}
          />

          <Input
            label="Author"
            placeholder="Author name"
            value={data.author}
            onChange={(e) => setData({ ...data, author: e.target.value })}
          />

          <div className="grid grid-cols-2 gap-4">
            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Genre
              </label>
              <select
                value={data.genre}
                onChange={(e) => setData({ ...data, genre: e.target.value })}
                className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              >
                <option value="">Select genre</option>
                <option value="Fiction">Fiction</option>
                <option value="Non-Fiction">Non-Fiction</option>
                <option value="Mystery">Mystery</option>
                <option value="Romance">Romance</option>
                <option value="Science Fiction">Science Fiction</option>
                <option value="Fantasy">Fantasy</option>
                <option value="Biography">Biography</option>
                <option value="History">History</option>
                <option value="Self-Help">Self-Help</option>
                <option value="Other">Other</option>
              </select>
            </div>

            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Condition
              </label>
              <select
                value={data.condition}
                onChange={(e) => setData({ ...data, condition: e.target.value })}
                className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              >
                <option value="">Select condition</option>
                <option value="New">New</option>
                <option value="Like New">Like New</option>
                <option value="Good">Good</option>
                <option value="Fair">Fair</option>
                <option value="Poor">Poor</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Publication Year"
              type="number"
              placeholder="e.g., 2020"
              value={data.publication_year}
              onChange={(e) => setData({ ...data, publication_year: e.target.value })}
            />

            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Language
              </label>
              <select
                value={data.language}
                onChange={(e) => setData({ ...data, language: e.target.value })}
                className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              >
                <option value="English">English</option>
                <option value="Mandarin Chinese">Mandarin Chinese</option>
                <option value="Spanish">Spanish</option>
                <option value="Hindi">Hindi</option>
                <option value="Arabic">Arabic</option>
                <option value="French">French</option>
                <option value="Bengali">Bengali</option>
                <option value="Portuguese">Portuguese</option>
                <option value="Russian">Russian</option>
                <option value="Japanese">Japanese</option>
              </select>
            </div>
          </div>

          <Input
            label="ISBN (Optional)"
            placeholder="ISBN number"
            value={data.isbn}
            onChange={(e) => setData({ ...data, isbn: e.target.value })}
          />

          <Input
            label="Book Cover Image URL (Optional)"
            type="url"
            placeholder="https://example.com/book-cover.jpg"
            value={data.image_url}
            onChange={handleImageChange}
          />

          {imagePreview && (
            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Image Preview
              </label>
              <img
                src={imagePreview}
                alt="Book cover preview"
                className="w-32 h-48 object-cover rounded-lg border border-slate-300"
                onError={() => setImagePreview("")}
              />
            </div>
          )}

          <div className="mb-4">
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Description *
            </label>
            <textarea
              placeholder="Tell others about this book, its condition, and why you're trading it..."
              value={data.description}
              onChange={(e) => setData({ ...data, description: e.target.value })}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none min-h-32"
            />
          </div>

          <Button
            variant="primary"
            type="submit"
            disabled={loading}
            className="w-full text-lg"
          >
            {loading ? "Creating post..." : "Create Post"}
          </Button>
        </form>
      </Card>
    </div>
  );
}
