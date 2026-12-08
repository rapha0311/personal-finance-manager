
import ThemeButton from "../ThemeButton";
import { useTheme } from "../../context/useTheme";
import { formatCurrency } from "../../utils/Formatters";

function GoalCard({ goal, onEdit, onDelete, deleting = false, actionsDisabled = false }) {
    const { darkMode } = useTheme();

    const progress = Math.min(Math.max(goal.progress ?? 0, 0), 100);
    const completed = Boolean(goal.completed);

    return (
        <div
            className={`p-6 rounded-xl shadow ${
                darkMode
                    ? "bg-slate-800 text-white"
                    : "bg-white text-slate-900"
            }`}
        >
            <h2 className="text-xl font-bold mb-4">
                {goal.title}
            </h2>

            <div className="space-y-1">
                <p>
                    <span className="font-semibold">Meta:</span>{" "}
                    {formatCurrency(goal.target_amount)}
                </p>

                <p>
                    <span className="font-semibold">Gasto:</span>{" "}
                    {formatCurrency(goal.current_amount)}
                </p>

                <p>
                    <span className="font-semibold">Restante:</span>{" "}
                    {formatCurrency(goal.remaining)}
                </p>
            </div>

            <div className="flex items-center justify-between gap-2 mt-3">
                <p className="font-bold">
                    Progresso: {progress}%
                </p>

                {completed && (
                    <span className="text-sm font-semibold text-emerald-600">
                        Concluída
                    </span>
                )}
            </div>

            <div
                className={`w-full rounded-full h-4 mt-3 ${
                    darkMode ? "bg-slate-700" : "bg-gray-200"
                }`}
                role="progressbar"
                aria-valuenow={progress}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`Progresso da meta ${goal.title}`}
            >
                <div
                    className="h-4 rounded-full bg-emerald-600"
                    style={{ width: `${progress}%` }}
                />
            </div>

            <div className="mt-4 flex gap-2">
                <ThemeButton
                    color="green"
                    onClick={() => onEdit(goal)}
                    disabled={deleting || actionsDisabled}
                >
                    Editar
                </ThemeButton>

                <ThemeButton
                    color="red"
                    onClick={() => onDelete(goal.id)}
                    disabled={deleting || actionsDisabled}
                >
                    {deleting ? "Excluindo..." : "Excluir"}
                </ThemeButton>
            </div>
        </div>
    );
}

export default GoalCard;
