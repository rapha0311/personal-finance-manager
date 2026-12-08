import { useEffect, useState } from "react";
import { api } from "../api/financeApi";
import {
    getNetWorth,
    getTopExpenses,
    getLatestTransactions,
    getDashboardKPIs
} from "../services/dashboardService";

export function useDashboard() {
    const [summary, setSummary] = useState({
        monthly_income: 0,
        monthly_expenses: 0,
        current_balance: 0
    });

    const [categoryExpenses, setCategoryExpenses] = useState([]);
    const [goals, setGoals] = useState([]);
    const [monthlyReport, setMonthlyReport] = useState([]);
    const [period, setPeriod] = useState("all");
    const [alerts, setAlerts] = useState([]);
    const [netWorth, setNetWorth] = useState([]);
    const [topExpenses, setTopExpenses] = useState([]);
    const [latestTransactions, setLatestTransactions] = useState([]);
    const [kpis, setKpis] = useState(null);
    const [insights, setInsights] = useState([]);
    const [loading, setLoading] = useState(true);
    const [goalProgress, setGoalProgress] = useState(null);
    const [forecast, setForecast] = useState([]);
    const [comparison, setComparison] = useState({
        income_change: 0,
        expense_change: 0,
        balance_change: 0
    });

    function handlePeriodChange(newPeriod) {
        if (newPeriod === period) {
            return;
        }

        setLoading(true);
        setPeriod(newPeriod);
    }

    useEffect(() => {
        let cancelled = false;

        async function fetchDashboard() {
            const today = new Date();

            const periodDays = {
                "30": 30,
                "90": 90,
                "180": 180,
                "365": 365
            };

            let startDate = null;

            if (periodDays[period]) {
                const start = new Date();
                start.setDate(
                    today.getDate() - periodDays[period]
                );

                startDate = start.toISOString().split("T")[0];
            }

            const endDate = today.toISOString().split("T")[0];

            try {
                const results = await Promise.allSettled([
                    api.get("/dashboard/summary", {
                        params: {
                            start_date: startDate,
                            end_date: endDate
                        }
                    }),
                    api.get("/dashboard/categories", {
                        params: {
                            start_date: startDate,
                            end_date: endDate
                        }
                    }),
                    api.get("/goals/progress"),
                    api.get("/reports/monthly"),
                    api.get("/dashboard/alerts"),
                    api.get("/dashboard/comparison"),
                    getNetWorth(),
                    getTopExpenses(),
                    getLatestTransactions(),
                    getDashboardKPIs(),
                    api.get("/dashboard/insights"),
                    api.get("/dashboard/forecast"),
                    api.get("/goals/progress")
                ]);

                if (cancelled) {
                    return;
                }

                const [
                    summaryResult,
                    categoriesResult,
                    goalsResult,
                    monthlyReportResult,
                    alertsResult,
                    comparisonResult,
                    netWorthResult,
                    topExpensesResult,
                    latestTransactionsResult,
                    kpisResult,
                    insightsResult,
                    forecastResult,
                    goalProgressResult
                ] = results;

                if (summaryResult.status === "fulfilled") {
                    const data = summaryResult.value.data;

                    setSummary({
                        monthly_income: data.monthly_income,
                        monthly_expenses: data.monthly_expenses,
                        current_balance: data.current_balance
                    });
                } else {
                    console.error(
                        "Erro ao carregar resumo:",
                        summaryResult.reason
                    );
                }

                if (categoriesResult.status === "fulfilled") {
                    setCategoryExpenses(categoriesResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar categorias:",
                        categoriesResult.reason
                    );
                }

                if (goalsResult.status === "fulfilled") {
                    setGoals(goalsResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar metas:",
                        goalsResult.reason
                    );
                }

                if (monthlyReportResult.status === "fulfilled") {
                    setMonthlyReport(monthlyReportResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar relat?rio mensal:",
                        monthlyReportResult.reason
                    );
                }

                if (alertsResult.status === "fulfilled") {
                    setAlerts(alertsResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar alertas:",
                        alertsResult.reason
                    );
                }

                if (comparisonResult.status === "fulfilled") {
                    setComparison(comparisonResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar compara??o:",
                        comparisonResult.reason
                    );
                }

                if (netWorthResult.status === "fulfilled") {
                    setNetWorth(netWorthResult.value);
                } else {
                    console.error(
                        "Erro ao carregar patrim?nio:",
                        netWorthResult.reason
                    );
                }

                if (topExpensesResult.status === "fulfilled") {
                    setTopExpenses(topExpensesResult.value);
                } else {
                    console.error(
                        "Erro ao carregar maiores despesas:",
                        topExpensesResult.reason
                    );
                }

                if (latestTransactionsResult.status === "fulfilled") {
                    setLatestTransactions(latestTransactionsResult.value);
                } else {
                    console.error(
                        "Erro ao carregar ?ltimas transa??es:",
                        latestTransactionsResult.reason
                    );
                }

                if (kpisResult.status === "fulfilled") {
                    setKpis(kpisResult.value);
                } else {
                    console.error(
                        "Erro ao carregar KPIs:",
                        kpisResult.reason
                    );
                }

                if (insightsResult.status === "fulfilled") {
                    setInsights(insightsResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar insights:",
                        insightsResult.reason
                    );
                }

                if (forecastResult.status === "fulfilled") {
                    setForecast(forecastResult.value.data);
                } else {
                    console.error(
                        "Erro ao carregar previs?o:",
                        forecastResult.reason
                    );
                    setForecast([]);
                }

                if (goalProgressResult.status === "fulfilled") {
                    const data = goalProgressResult.value.data;

                    setGoalProgress(
                        data.length > 0 ? data[0] : null
                    );
                } else {
                    console.error(
                        "Erro ao carregar progresso das metas:",
                        goalProgressResult.reason
                    );
                }
            } catch (error) {
                if (!cancelled) {
                    console.error(
                        "Erro inesperado ao carregar dashboard:",
                        error
                    );
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        fetchDashboard();

        return () => {
            cancelled = true;
        };
    }, [period]);

    return {
        summary,
        categoryExpenses,
        goals,
        monthlyReport,
        alerts,
        comparison,
        period,
        setPeriod: handlePeriodChange,
        loading,
        netWorth,
        topExpenses,
        latestTransactions,
        kpis,
        insights,
        forecast,
        goalProgress
    };
}
