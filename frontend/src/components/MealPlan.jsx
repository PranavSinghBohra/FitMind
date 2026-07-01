const MealPlan = ({ meal }) => {
  const { daily_calories, macros, meals } = meal;

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6">
      <h2 className="text-lg font-semibold text-zinc-100 mb-4">Meal Plan</h2>

      <div className="grid grid-cols-2 gap-3 mb-5">
        <div className="bg-zinc-800 rounded-xl p-3 col-span-2 flex items-center justify-between">
          <span className="text-xs text-zinc-400">Daily Calories</span>
          <span className="text-emerald-400 font-semibold">{daily_calories} kcal</span>
        </div>
        <div className="bg-zinc-800 rounded-xl p-3">
          <p className="text-xs text-zinc-400 mb-1">Protein</p>
          <p className="text-zinc-100 font-semibold">{macros.protein_g}g</p>
        </div>
        <div className="bg-zinc-800 rounded-xl p-3">
          <p className="text-xs text-zinc-400 mb-1">Carbs</p>
          <p className="text-zinc-100 font-semibold">{macros.carbs_g}g</p>
        </div>
        <div className="bg-zinc-800 rounded-xl p-3 col-span-2">
          <p className="text-xs text-zinc-400 mb-1">Fat</p>
          <p className="text-zinc-100 font-semibold">{macros.fat_g}g</p>
        </div>
      </div>

      <div className="space-y-3">
        {meals.map((m, i) => (
          <div key={i} className="bg-zinc-800 rounded-xl p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-semibold text-zinc-100">{m.meal}</span>
              <span className="text-xs text-zinc-500">{m.calories} kcal</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {m.foods.map((food, j) => (
                <span key={j} className="text-xs bg-zinc-700 text-zinc-300 px-2 py-0.5 rounded-full">{food}</span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default MealPlan;