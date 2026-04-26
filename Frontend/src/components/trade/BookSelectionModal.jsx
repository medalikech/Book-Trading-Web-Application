import { X } from "lucide-react";
import { useState, useEffect } from "react";
import { getPosts } from "../../api/api";
import Card from "../ui/Card";
import Button from "../ui/Button";
import { BookMarked } from "lucide-react";

export default function BookSelectionModal({ onClose, onSelect }) {
    const [myBooks, setMyBooks] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedBook, setSelectedBook] = useState(null);
    const currentUserId = localStorage.getItem('user_id');

    useEffect(() => {
        const fetchMyBooks = async () => {
            try {
                const res = await getPosts();
                // Filter to get only current user's books
                const userBooks = res.data.filter(post => post.user_id === Number(currentUserId));
                setMyBooks(userBooks);
                setLoading(false);
            } catch (err) {
                console.error("Error fetching books:", err);
                setLoading(false);
            }
        };
        fetchMyBooks();
    }, [currentUserId]);

    const handleSelect = () => {
        if (selectedBook) {
            onSelect(selectedBook);
            onClose();
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-hidden flex flex-col">
                {/* Header */}
                <div className="p-6 border-b border-slate-200 flex items-center justify-between">
                    <h2 className="text-2xl font-bold text-slate-900">Select a Book to Offer</h2>
                    <button
                        onClick={onClose}
                        className="text-slate-400 hover:text-slate-600 transition"
                    >
                        <X size={24} />
                    </button>
                </div>

                {/* Content */}
                <div className="p-6 overflow-y-auto flex-1">
                    {loading ? (
                        <div className="text-center py-12">
                            <p className="text-slate-600">Loading your books...</p>
                        </div>
                    ) : myBooks.length === 0 ? (
                        <div className="text-center py-12">
                            <BookMarked size={64} className="text-slate-300 mx-auto mb-4" />
                            <p className="text-slate-600">You don't have any books to offer yet.</p>
                            <p className="text-slate-500 text-sm mt-2">Create a book post first!</p>
                        </div>
                    ) : (
                        <div className="grid grid-cols-1 gap-4">
                            {myBooks.map((book) => (
                                <div
                                    key={book.id}
                                    onClick={() => setSelectedBook(book)}
                                    className={`p-4 border-2 rounded-lg cursor-pointer transition-all ${selectedBook?.id === book.id
                                            ? 'border-blue-600 bg-blue-50'
                                            : 'border-slate-200 hover:border-blue-300 hover:bg-slate-50'
                                        }`}
                                >
                                    <div className="flex items-start gap-3">
                                        <BookMarked
                                            className={selectedBook?.id === book.id ? 'text-blue-600' : 'text-slate-400'}
                                            size={24}
                                        />
                                        <div className="flex-1">
                                            <h3 className="font-bold text-slate-900">{book.title}</h3>
                                            <p className="text-slate-600 text-sm mt-1 line-clamp-2">{book.description}</p>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                {/* Footer */}
                <div className="p-6 border-t border-slate-200 flex gap-3">
                    <Button
                        variant="outline"
                        onClick={onClose}
                        className="flex-1"
                    >
                        Cancel
                    </Button>
                    <Button
                        variant="primary"
                        onClick={handleSelect}
                        disabled={!selectedBook}
                        className="flex-1"
                    >
                        Offer This Book
                    </Button>
                </div>
            </div>
        </div>
    );
}
