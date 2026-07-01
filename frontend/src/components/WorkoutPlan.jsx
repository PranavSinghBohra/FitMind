const WorkoutPlan = ({ workout }) => {
  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6">
      <h2 className="text-lg font-semibold text-zinc-100 mb-1">Workout Plan</h2>
      <p className="text-zinc-400 text-sm mb-5">{workout.overview}</p>
      <div className="space-y-4">
        {workout.days.map((day, i) => (
          <div key={i} className="bg-zinc-800 rounded-xl p-4">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-semibold text-zinc-100">{day.day}</span>
              <span className="text-xs text-emerald-400 bg-emerald-400/10 px-2 py-0.5 rounded-full">{day.focus}</span>
            </div>
            <div className="space-y-2">
              {day.exercises.map((ex, j) => (
                <div key={j} className="flex items-center justify-between text-sm">
                  <span className="text-zinc-300">{ex.name}</span>
                  <span className="text-zinc-500 text-xs">{ex.sets} × {ex.reps} · {ex.rest}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default WorkoutPlan;