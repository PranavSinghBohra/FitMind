const ResearchCards = ({ papers }) => {
  if (!papers.length) return null;

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6">
      <h2 className="text-lg font-semibold text-zinc-100 mb-5">Research Highlights</h2>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {papers.map((paper, i) => (
          <div key={i} className="bg-zinc-800 rounded-xl p-4 flex flex-col gap-2">
            <p className="text-sm font-medium text-zinc-100 leading-snug">{paper.title}</p>
            <p className="text-xs text-zinc-400 leading-relaxed flex-1">{paper.finding}</p>
            <div className="flex items-center justify-between mt-1">
              <span className="text-xs text-zinc-500">{paper.year}</span>
              
                <a href={paper.url}
                target="_blank"
                rel="noreferrer"
                className="text-xs text-emerald-400 hover:text-emerald-300 cursor-pointer transition-colors"
              >
                Read paper →
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ResearchCards;