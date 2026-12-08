
import { useCallback, useEffect, useState } from "react";
import { getTransactions } from "../services/transactionService";
import { useDebounce } from "./useDebounce";

export function useTransactions() {
    const [transactions, setTransactions] = useState([]);

    const [pagination, setPagination] = useState({
        page: 1,
        page_size: 10,
        has_next: false,
    });

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const [filters, setFilters] = useState({
        page: 1,
        page_size: 10,
        search: "",
        transaction_type: "",
        category_id: "",
        start_date: "",
        end_date: "",
    });

    const debouncedSearch = useDebounce(filters.search);

    const fetchTransactions = useCallback(
        async (filterValues, isCurrent = () => true) => {
            if (isCurrent()) {
                setLoading(true);
            }

            try {
                const activeFilters = Object.fromEntries(
                    Object.entries(filterValues).filter(
                        ([, value]) =>
                            value !== "" &&
                            value !== null &&
                            value !== undefined
                    )
                );

                const data = await getTransactions(activeFilters);

                if (!isCurrent()) return;

                const nextPageData = data.length === filterValues.page_size
                    ? await getTransactions({
                        ...activeFilters,
                        page: filterValues.page + 1,
                    })
                    : [];

                if (!isCurrent()) return;

                setTransactions(data);

                setPagination({
                    page: filterValues.page,
                    page_size: filterValues.page_size,
                    has_next: nextPageData.length > 0,
                });

                setError(null);
            } catch (error) {
                if (!isCurrent()) return;

                console.error(error);

                setError(
                    error.message || "Erro ao carregar transações"
                );
            } finally {
                if (isCurrent()) {
                    setLoading(false);
                }
            }
        },
        []
    );

    const loadTransactions = useCallback(() => {
        return fetchTransactions({
            ...filters,
            search: debouncedSearch,
        });
    }, [fetchTransactions, filters, debouncedSearch]);

    useEffect(() => {
        let cancelled = false;

        async function loadData() {
            await fetchTransactions(
                {
                    page: filters.page,
                    page_size: filters.page_size,
                    search: debouncedSearch,
                    transaction_type: filters.transaction_type,
                    category_id: filters.category_id,
                    start_date: filters.start_date,
                    end_date: filters.end_date,
                },
                () => !cancelled
            );
        }

        loadData();

        return () => {
            cancelled = true;
        };
    }, [
        fetchTransactions,
        debouncedSearch,
        filters.transaction_type,
        filters.category_id,
        filters.start_date,
        filters.end_date,
        filters.page,
        filters.page_size,
    ]);

    return {
        transactions,
        pagination,
        loading,
        error,
        loadTransactions,
        filters,
        setFilters,
    };
}
