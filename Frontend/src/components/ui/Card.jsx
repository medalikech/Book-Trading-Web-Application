export default function Card({ children, className = '' }) {
  return (
    <div className={`bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 border border-slate-200 ${className}`}>
      {children}
    </div>
  );
}
