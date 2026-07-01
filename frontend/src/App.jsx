import { useState } from "react";
import { v4 as uuidv4 } from "uuid";
import UserForm from "./components/UserForm";
import WorkoutPlan from "./components/WorkoutPlan";
import MealPlan from "./components/MealPlan";
import ResearchCards from "./components/ResearchCards";
import PlanChat from "./components/PlanChat";
import { generatePlan, fetchResearch } from "./services/api";

const SESSION_ID = uuidv4();

const App = () => {
  const [plan, setPlan] = useState(null);
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async (formData) => {
    setLoading(true);
    setError("");
    try {
      const [planRes, researchRes] = await Promise.all([
        generatePlan({ session_id: SESSION_ID, ...formData }),
        fetchResearch(formData.goal),
      ]);
      setPlan(planRes.data);
      setPapers(researchRes.data);
    } catch (e) {
      setError("Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handlePlanUpdate = (updatedPlan) => {
    setPlan(updatedPlan);
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <header className="border-b border-zinc-800 px-6 py-4">
        <h1 className="text-2xl font-bold text-emerald-400 tracking-tight">FitMind</h1>
        <p className="text-zinc-400 text-sm mt-0.5">AI-powered evidence-based fitness coaching</p>
      </header>

      <main className="max-w-5xl mx-auto px-6 py-10 space-y-10">
        <UserForm onGenerate={handleGenerate} loading={loading} />

        {error && (
          <p className="text-red-400 text-sm">{error}</p>
        )}

        {plan && (
          <>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <WorkoutPlan workout={plan.workout_plan} />
              <MealPlan meal={plan.meal_plan} />
            </div>
            <ResearchCards papers={papers} />
            <PlanChat sessionId={SESSION_ID} onPlanUpdate={handlePlanUpdate} />
          </>
        )}
      </main>
    </div>
  );
};

export default App;