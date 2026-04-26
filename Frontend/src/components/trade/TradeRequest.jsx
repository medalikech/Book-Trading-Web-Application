import { useState, useEffect } from "react";
import { getMyTrades, acceptTrade, refuseTrade, getUser } from "../../api/api";
import Button from "../ui/Button";
import Card from "../ui/Card";
import { BookMarked, CheckCircle, AlertCircle, User, XCircle } from "lucide-react";
import { useToast } from "../../context/ToastContext";

export default function TradeRequest() {
  const [trades, setTrades] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [acceptingId, setAcceptingId] = useState(null);
  const [refusingId, setRefusingId] = useState(null);
  const [userNames, setUserNames] = useState({});
  const { addToast } = useToast();

  useEffect(() => {
    const fetchTrades = async () => {
      try {
        const res = await getMyTrades();
        // Make sure we access the data correctly
        const tradeList = res.data && res.data.data ? res.data.data : [];
        setTrades(tradeList);

        // Fetch user names for all trades
        const names = {};
        for (const trade of tradeList) {
          if (trade.from_user_id && !names[trade.from_user_id]) {
            try {
              const userRes = await getUser(trade.from_user_id);
              names[trade.from_user_id] = userRes.data?.data?.name || `User ${trade.from_user_id}`;
            } catch (err) {
              names[trade.from_user_id] = `User ${trade.from_user_id}`;
            }
          }
        }
        setUserNames(names);
        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };
    fetchTrades();
  }, []);

  const accept = async (id) => {
    setAcceptingId(id);
    try {
      await acceptTrade(id);
      setTrades(trades.map(t => t.id === id ? { ...t, status: 'accepted' } : t));
      addToast("Trade accepted! Books have been exchanged.", 'success');
    } catch (err) {
      addToast("Error accepting trade: " + err.message, 'error');
    } finally {
      setAcceptingId(null);
    }
  };

  const refuse = async (id) => {
    setRefusingId(id);
    try {
      await refuseTrade(id);
      setTrades(trades.map(t => t.id === id ? { ...t, status: 'refused' } : t));
      addToast("Trade refused.", 'success');
    } catch (err) {
      addToast("Error refusing trade: " + err.message, 'error');
    } finally {
      setRefusingId(null);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="animate-spin mb-4">
            <BookMarked size={48} className="text-blue-600 mx-auto" />
          </div>
          <h2 className="text-2xl font-bold text-slate-700">Loading trades...</h2>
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
        <h1 className="text-4xl font-bold text-slate-900 mb-2">Incoming Trade Requests</h1>
        <p className="text-slate-600 text-lg">Review and accept trade offers from other users</p>
      </div>

      {trades && trades.length > 0 ? (
        <div className="space-y-4">
          {trades.map(t => (
            <Card key={t.id} className="flex items-center justify-between hover:shadow-lg transition-shadow">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <BookMarked className="text-blue-600" size={24} />
                  <h3 className="text-lg font-bold text-slate-900">{t.book_title}</h3>
                  {t.status === 'accepted' && (
                    <span className="bg-green-100 text-green-800 text-xs px-3 py-1 rounded-full font-semibold flex items-center gap-1">
                      <CheckCircle size={14} />
                      Accepted
                    </span>
                  )}
                  {t.status === 'refused' && (
                    <span className="bg-red-100 text-red-800 text-xs px-3 py-1 rounded-full font-semibold flex items-center gap-1">
                      <XCircle size={14} />
                      Refused
                    </span>
                  )}
                  {t.status === 'pending' && (
                    <span className="bg-yellow-100 text-yellow-800 text-xs px-3 py-1 rounded-full font-semibold">
                      Pending
                    </span>
                  )}
                </div>
                <p className="text-slate-600">
                  <span className="font-semibold flex items-center gap-2"><User size={16} /> {userNames[t.from_user_id] || `User ${t.from_user_id}`}</span> wants to trade their <strong className="text-blue-600">{t.offered_book_title || "book"}</strong> for your <strong className="text-green-600">{t.book_title}</strong>
                </p>
              </div>

              {t.status === 'pending' && (
                <div className="flex gap-2 ml-4">
                  <Button
                    variant="primary"
                    onClick={() => accept(t.id)}
                    disabled={acceptingId === t.id || refusingId === t.id}
                  >
                    {acceptingId === t.id ? "Accepting..." : "Accept"}
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => refuse(t.id)}
                    disabled={acceptingId === t.id || refusingId === t.id}
                    className="border-red-500 text-red-600 hover:bg-red-50"
                  >
                    {refusingId === t.id ? "Refusing..." : "Refuse"}
                  </Button>
                </div>
              )}
            </Card>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <BookMarked size={64} className="text-slate-300 mx-auto mb-4" />
          <h3 className="text-2xl font-semibold text-slate-600">No trade requests</h3>
          <p className="text-slate-500 mt-2">When someone requests to trade with you, it will appear here</p>
        </div>
      )}
    </div>
  );
}
