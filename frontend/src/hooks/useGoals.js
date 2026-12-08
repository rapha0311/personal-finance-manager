
import { useEffect, useState } from "react";
import { getGoalsProgress } from "../services/goalService";

export function useGoals() {
    const [goals, setGoals] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    async function loadGoals() {
        setLoading(true);

        try {
            const data = await getGoalsProgress();

            setGoals(data);
            setError(null);
        } catch (error) {
            setError(error);
            console.error(error);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        let cancelled = false;

        async function fetchGoals() {
            try {
                const data = await getGoalsProgress();

                if (!cancelled) {
                    setGoals(data);
                    setError(null);
                }
            } catch (error) {
                if (!cancelled) {
                    setError(error);
                    console.error(error);
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        fetchGoals();

        return () => {
            cancelled = true;
        };
    }, []);

    return {
        goals,
        loading,
        error,
        loadGoals
    };
}
