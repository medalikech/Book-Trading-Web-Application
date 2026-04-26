import { createTradeRequest, getPostRating, deletePost } from "../../api/api";
import Button from "../ui/Button";
import Card from "../ui/Card";
import { BookMarked, User, Trash2 } from "lucide-react";
import { useState, useEffect } from "react";
import BookSelectionModal from "../trade/BookSelectionModal";
import { useToast } from "../../context/ToastContext";

export default function PostCard({ post, onDelete }) {
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const { addToast } = useToast();
  const currentUserId = localStorage.getItem('user_id');
  const isAdmin = localStorage.getItem('is_admin') === 'true' || localStorage.getItem('is_admin') === '1';
  const isOwnPost = Number(currentUserId) === post.user_id;
  const [postRating, setPostRating] = useState(null);
  const [ratingLoading, setRatingLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    const fetchRating = async () => {
      setRatingLoading(true);
      try {
        const res = await getPostRating(post.id);
        if (!mounted) return;
        const stars = res?.data?.data?.stars ?? null;
        setPostRating(stars);
      } catch (err) {
        // ignore
      } finally {
        if (mounted) setRatingLoading(false);
      }
    };
    if (post?.id) fetchRating();
    return () => { mounted = false; };
  }, [post.id]);

  const handleBookSelect = async (selectedBook) => {
    setLoading(true);
    try {
      await createTradeRequest({
        to_user_id: post.user_id,
        book_title: post.title,
        offered_book_title: selectedBook.title
      });
      addToast(`Trade request sent! You offered "${selectedBook.title}" for "${post.title}"`, 'success');
    } catch (err) {
      addToast("Error sending trade request: " + err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm(`Are you sure you want to delete "${post.title}"? This action cannot be undone.`)) {
      return;
    }

    setDeleting(true);
    try {
      await deletePost(post.id);
      addToast('Post deleted successfully', 'success');
      if (onDelete) {
        onDelete(post.id);
      }
    } catch (err) {
      addToast('Error deleting post: ' + (err.response?.data?.message || err.message), 'error');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <>
      <Card className="fade-in hover:shadow-xl transform hover:-translate-y-1 transition-all">
        {/* Book Image */}
        {post.image_url && (
          <div className="mb-4 -mx-4 -mt-4">
            <img
              src={post.image_url}
              alt={post.title}
              className="w-full h-48 object-cover rounded-t-lg"
              onError={(e) => {
                e.target.style.display = 'none';
              }}
            />
          </div>
        )}

        {/* Title and Author */}
        <div className="flex items-start gap-3 mb-4">
          <BookMarked className="text-blue-600 flex-shrink-0 mt-1" size={24} />
          <div className="flex-1">
            <h3 className="text-xl font-bold text-slate-900">{post.title}</h3>
            {post.author && (
              <p className="text-slate-500 text-sm">by {post.author}</p>
            )}
            <div className="flex items-center gap-2 text-slate-600 text-sm mt-1">
              <User size={16} />
              <span>{post.user_name || "Anonymous"}</span>
              {!ratingLoading && (
                <span className="text-yellow-600 text-sm ml-2">
                  {postRating ? `★ ${Number(postRating).toFixed(1)}` : 'No owner rating'}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Description */}
        <p className="text-slate-600 mb-4 leading-relaxed break-words whitespace-pre-wrap">{post.description}</p>

        {/* Book Details Grid */}
        <div className="grid grid-cols-2 gap-3 mb-4 p-3 bg-slate-50 rounded-lg">
          {post.genre && (
            <div className="text-sm">
              <span className="font-semibold text-slate-700">Genre:</span>
              <p className="text-slate-600">{post.genre}</p>
            </div>
          )}
          {post.condition && (
            <div className="text-sm">
              <span className="font-semibold text-slate-700">Condition:</span>
              <p className="text-slate-600">{post.condition}</p>
            </div>
          )}
          {post.publication_year && (
            <div className="text-sm">
              <span className="font-semibold text-slate-700">Year:</span>
              <p className="text-slate-600">{post.publication_year}</p>
            </div>
          )}
          {post.language && (
            <div className="text-sm">
              <span className="font-semibold text-slate-700">Language:</span>
              <p className="text-slate-600">{post.language}</p>
            </div>
          )}
          {post.isbn && (
            <div className="text-sm col-span-2">
              <span className="font-semibold text-slate-700">ISBN:</span>
              <p className="text-slate-600">{post.isbn}</p>
            </div>
          )}
        </div>

        <div className="flex gap-2">
          {isOwnPost ? (
            <div className="flex-1 p-3 bg-slate-100 rounded-lg text-center text-slate-600 text-sm font-medium">
              This is your book
            </div>
          ) : (
            <Button
              variant="primary"
              onClick={() => setShowModal(true)}
              disabled={loading}
              className="flex-1"
            >
              {loading ? "Sending..." : "Request Trade"}
            </Button>
          )}
          {isAdmin && (
            <button
              onClick={handleDelete}
              disabled={deleting}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              title="Delete post (Admin)"
            >
              <Trash2 size={18} />
              {deleting ? 'Deleting...' : ''}
            </button>
          )}
        </div>
      </Card>

      {showModal && (
        <BookSelectionModal
          onClose={() => setShowModal(false)}
          onSelect={handleBookSelect}
        />
      )}
    </>
  );
}
