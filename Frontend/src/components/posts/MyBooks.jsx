import { useState, useEffect } from 'react';
import { getPosts, ratePost, getPostRating, deletePost } from '../../api/api';
import { useToast } from '../../context/ToastContext';
import Card from '../ui/Card';
import { BookOpen, Trash2 } from 'lucide-react';

export default function MyBooks() {
    const [posts, setPosts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [deleting, setDeleting] = useState(null);
    const { addToast } = useToast();
    const currentUserId = localStorage.getItem('user_id');

    function BookRating({ post }) {
        const { addToast } = useToast();
        const [currentRating, setCurrentRating] = useState(null);
        const [selectedStars, setSelectedStars] = useState(0);
        const [loadingRating, setLoadingRating] = useState(true);

        useEffect(() => {
            let mounted = true;
            const fetch = async () => {
                setLoadingRating(true);
                try {
                    const res = await getPostRating(post.id);
                    if (!mounted) return;
                    const stars = res?.data?.data?.stars ?? null;
                    setCurrentRating(stars);
                } catch (err) {
                    // ignore
                } finally {
                    if (mounted) setLoadingRating(false);
                }
            };
            fetch();
            return () => { mounted = false; };
        }, [post.id]);

        const submit = async () => {
            try {
                setLoadingRating(true);
                await ratePost(post.id, selectedStars);
                setCurrentRating(selectedStars);
                addToast('Rating saved', 'success');
            } catch (err) {
                addToast('Error saving rating: ' + (err.message || err), 'error');
            } finally {
                setLoadingRating(false);
            }
        };

        const isOwner = Number(localStorage.getItem('user_id')) === post.user_id;

        return (
            <div className="p-3 border-t border-slate-100">
                <div className="text-sm text-slate-600">
                    {!loadingRating && (
                        <span>{currentRating ? `Owner rating: ★ ${Number(currentRating).toFixed(1)}` : 'No owner rating yet'}</span>
                    )}
                </div>

                {isOwner && (
                    <div className="mt-2 flex items-center gap-2">
                        <select className="p-1 border rounded" value={selectedStars} onChange={e => setSelectedStars(Number(e.target.value))}>
                            <option value={0}>Rate this book...</option>
                            <option value={1}>⭐</option>
                            <option value={2}>⭐⭐</option>
                            <option value={3}>⭐⭐⭐</option>
                            <option value={4}>⭐⭐⭐⭐</option>
                            <option value={5}>⭐⭐⭐⭐⭐</option>
                        </select>
                        <button onClick={submit} disabled={loadingRating || selectedStars === 0} className="bg-blue-600 text-white px-3 py-1 rounded text-sm">{loadingRating ? 'Saving...' : 'Save'}</button>
                    </div>
                )}
            </div>
        );
    }

    const fetchMyPosts = async () => {
        try {
            const res = await getPosts();
            // Filter posts to show only current user's posts
            const myPosts = res.data.filter(post => post.user_id === Number(currentUserId));
            setPosts(myPosts);
            setLoading(false);
        } catch (err) {
            setError(err.message);
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchMyPosts();
    }, [currentUserId]);

    const handleDelete = async (postId) => {
        const post = posts.find(p => p.id === postId);
        if (!post) return;

        if (!window.confirm(`Are you sure you want to delete "${post.title}"? This action cannot be undone.`)) {
            return;
        }

        setDeleting(postId);
        try {
            await deletePost(postId);
            addToast('Post deleted successfully', 'success');
            setPosts(posts.filter(p => p.id !== postId));
        } catch (err) {
            addToast('Error deleting post: ' + (err.response?.data?.message || err.message), 'error');
        } finally {
            setDeleting(null);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="text-center">
                    <div className="animate-spin mb-4">
                        <BookOpen size={48} className="text-blue-600 mx-auto" />
                    </div>
                    <h2 className="text-2xl font-bold text-slate-700">Loading your books...</h2>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="bg-red-100 border-2 border-red-400 rounded-lg p-6 max-w-md">
                    <h2 className="text-xl font-bold text-red-700 mb-2">Error</h2>
                    <p className="text-red-600">{error}</p>
                </div>
            </div>
        );
    }

    return (
        <div className="fade-in">
            <div className="mb-8">
                <h1 className="text-4xl font-bold text-slate-900 mb-2">My Books</h1>
                <p className="text-slate-600 text-lg">Manage your posted books</p>
            </div>

            {posts && posts.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {posts.map(post => (
                        <Card key={post.id} className="hover:shadow-lg transition-shadow overflow-hidden flex flex-col">
                            {/* Book Image */}
                            {post.image_url && (
                                <div className="-mx-4 -mt-4 mb-4">
                                    <img
                                        src={post.image_url}
                                        alt={post.title}
                                        className="w-full h-40 object-cover"
                                        onError={(e) => {
                                            e.target.style.display = 'none';
                                        }}
                                    />
                                </div>
                            )}

                            <div className="flex items-start gap-3 mb-3">
                                <BookOpen className="text-blue-600 flex-shrink-0" size={24} />
                                <div className="flex-1">
                                    <h3 className="text-xl font-bold text-slate-900 mb-1">{post.title}</h3>
                                    {post.author && (
                                        <p className="text-slate-500 text-sm">by {post.author}</p>
                                    )}
                                    <p className="text-slate-600 text-sm line-clamp-3 mt-1 break-words">{post.description}</p>
                                </div>
                            </div>

                            {/* Book Details Grid */}
                            <div className="grid grid-cols-2 gap-2 mb-3 p-2 bg-slate-50 rounded text-xs">
                                {post.genre && (
                                    <div>
                                        <span className="font-semibold text-slate-700">Genre:</span>
                                        <p className="text-slate-600">{post.genre}</p>
                                    </div>
                                )}
                                {post.condition && (
                                    <div>
                                        <span className="font-semibold text-slate-700">Condition:</span>
                                        <p className="text-slate-600">{post.condition}</p>
                                    </div>
                                )}
                                {post.publication_year && (
                                    <div>
                                        <span className="font-semibold text-slate-700">Year:</span>
                                        <p className="text-slate-600">{post.publication_year}</p>
                                    </div>
                                )}
                                {post.language && (
                                    <div>
                                        <span className="font-semibold text-slate-700">Language:</span>
                                        <p className="text-slate-600">{post.language}</p>
                                    </div>
                                )}
                                {post.isbn && (
                                    <div className="col-span-2">
                                        <span className="font-semibold text-slate-700">ISBN:</span>
                                        <p className="text-slate-600 truncate">{post.isbn}</p>
                                    </div>
                                )}
                            </div>

                            <div className="mt-4 pt-4 border-t border-slate-200">
                                <div className="flex items-center justify-between text-sm text-slate-500">
                                    <span>Posted {new Date(post.created_at).toLocaleDateString()}</span>
                                    <button
                                        onClick={() => handleDelete(post.id)}
                                        disabled={deleting === post.id}
                                        className="px-3 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 text-sm"
                                        title="Delete this post"
                                    >
                                        <Trash2 size={16} />
                                        {deleting === post.id ? 'Deleting...' : 'Delete'}
                                    </button>
                                </div>
                            </div>
                            <BookRating post={post} />
                        </Card>
                    ))}
                </div>
            ) : (
                <div className="text-center py-12">
                    <BookOpen size={64} className="text-slate-300 mx-auto mb-4" />
                    <h3 className="text-2xl font-semibold text-slate-600">No books posted yet</h3>
                    <p className="text-slate-500 mt-2">Start by creating your first book post!</p>
                </div>
            )}
        </div>
    );
}
