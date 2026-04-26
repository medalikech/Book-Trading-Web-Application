import { useEffect, useState } from "react";
import { getPosts } from "../../api/api";
import PostCard from "./PostCard";
import { BookOpen, AlertCircle } from "lucide-react";

export default function PostList() {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchPosts = () => {
    getPosts()
      .then(res => {
        // Handle both response formats: array or {data: array}
        const data = Array.isArray(res.data) ? res.data : (res.data?.data || []);
        setPosts(data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Error fetching posts:', err);
        setError(err.message || 'Failed to load posts');
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchPosts();
  }, []);

  const handlePostDelete = (postId) => {
    setPosts(posts.filter(p => p.id !== postId));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="animate-spin mb-4">
            <BookOpen size={48} className="text-blue-600 mx-auto" />
          </div>
          <h2 className="text-2xl font-bold text-slate-700">Loading posts...</h2>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="bg-red-100 border-2 border-red-400 rounded-lg p-6 max-w-md">
          <div className="flex items-center gap-3 mb-2">
            <AlertCircle className="text-red-600" size={24} />
            <h2 className="text-xl font-bold text-red-700">Error</h2>
          </div>
          <p className="text-red-600">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="fade-in">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-slate-900 mb-2">Book Trading Community</h1>
        <p className="text-slate-600 text-lg">Discover and trade books with other readers</p>
      </div>

      {posts && posts.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {posts.map(p => (
            <PostCard key={p.id} post={p} onDelete={handlePostDelete} />
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <BookOpen size={64} className="text-slate-300 mx-auto mb-4" />
          <h3 className="text-2xl font-semibold text-slate-600">No posts available</h3>
          <p className="text-slate-500 mt-2">Be the first to create a book post!</p>
        </div>
      )}
    </div>
  );
}
