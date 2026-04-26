import { CheckCircle, XCircle, X } from 'lucide-react';
import { useEffect, useState } from 'react';

export default function Toast({ message, type = 'success', onClose }) {
    const [isVisible, setIsVisible] = useState(false);

    useEffect(() => {
        // Trigger animation
        setTimeout(() => setIsVisible(true), 10);
    }, []);

    const handleClose = () => {
        setIsVisible(false);
        setTimeout(onClose, 300); // Wait for animation
    };

    const colors = {
        success: 'bg-green-50 border-green-500 text-green-800',
        error: 'bg-red-50 border-red-500 text-red-800',
    };

    const icons = {
        success: <CheckCircle className="text-green-600" size={20} />,
        error: <XCircle className="text-red-600" size={20} />,
    };

    return (
        <div
            className={`
        ${colors[type]}
        border-l-4 rounded-lg shadow-lg p-4 min-w-[300px] max-w-md
        transform transition-all duration-300 ease-out
        ${isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'}
      `}
        >
            <div className="flex items-start gap-3">
                {icons[type]}
                <p className="flex-1 font-medium">{message}</p>
                <button
                    onClick={handleClose}
                    className="text-slate-400 hover:text-slate-600 transition-colors"
                >
                    <X size={18} />
                </button>
            </div>
        </div>
    );
}
