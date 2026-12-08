
import { useTheme } from "../../context/useTheme";

function DashboardFilters({ period, setPeriod }) {
    const { darkMode } = useTheme();

    return (
        <div className="mb-6 flex flex-col sm:flex-row sm:items-center gap-3">
            <label
                htmlFor="dashboard-period"
                className="text-sm font-medium"
            >
                Período de análise
            </label>

            <select
                id="dashboard-period"
                value={period}
                onChange={(e) => setPeriod(e.target.value)}
                className={`
                    w-full sm:w-56
                    border
                    p-3
                    rounded-lg
                    transition-colors
                    focus:outline-none
                    focus:ring-2
                    focus:ring-blue-500
                    ${
                        darkMode
                            ? "bg-slate-800 text-white border-slate-700"
                            : "bg-white text-slate-900 border-slate-300"
                    }
                `}
            >
                <option value="all">Todos</option>
                <option value="30">Últimos 30 dias</option>
                <option value="90">Últimos 90 dias</option>
                <option value="180">Últimos 180 dias</option>
                <option value="365">Último ano</option>
            </select>
        </div>
    );
}

export default DashboardFilters;
