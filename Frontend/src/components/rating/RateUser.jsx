import { useState } from "react";
import { rateUser } from "../../api/api";

export default function RateUser({ userId }) {
  const [stars, setStars] = useState(0);

  const sendRating = async () => {
    await rateUser(userId, stars);
    alert("Rating submitted!");
  };

  return (
    <div>
      <h3>Rate This User</h3>
      <select onChange={e => setStars(Number(e.target.value))}>
        <option value="">Select rating</option>
        <option value="1">⭐</option>
        <option value="2">⭐⭐</option>
        <option value="3">⭐⭐⭐</option>
        <option value="4">⭐⭐⭐⭐</option>
        <option value="5">⭐⭐⭐⭐⭐</option>
      </select>

      <button onClick={sendRating}>Submit Rating</button>
    </div>
  );
}
