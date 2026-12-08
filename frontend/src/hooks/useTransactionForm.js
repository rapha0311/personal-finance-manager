
import { useEffect, useState } from "react";

import {
    getCategories,
    createTransaction,
    updateTransaction,
    removeTransaction
} from "../services/transactionService";
import { getGoals } from "../services/goalService";
import { useConfirm } from "../hooks/useConfirm";

export function useTransactionForm(loadTransactions) {
    const { confirm } = useConfirm();

    const [editingId, setEditingId] = useState(null);
    const [categories, setCategories] = useState([]);
    const [goals, setGoals] = useState([]);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [loading, setLoading] = useState(false);

    const initialFormData = {
        title: "",
        amount: "",
        transaction_type: "expense",
        category_id: "",
        goal_allocations: [],
        transaction_date: new Date()
            .toISOString()
            .split("T")[0],
    };

    const [formData, setFormData] = useState(initialFormData);

    useEffect(() => {
        async function initialize() {
            await Promise.all([
                fetchCategories(),
                fetchGoals()
            ]);
        }

        initialize();
    }, []);

    async function fetchCategories() {
        try {
            const data = await getCategories();
            setCategories(data);
        } catch (error) {
            console.error(error);
        }
    }

    async function fetchGoals() {
        try {
            const data = await getGoals();
            setGoals(data);
        } catch (error) {
            console.error(error);
        }
    }

    async function saveTransaction() {
        if (loading) {
            return;
        }

        setError(null);
        setSuccess(null);

        if (!formData.title.trim()) {
            setError("Informe um título.");
            return;
        }

        if (
            !formData.amount ||
            Number(formData.amount) <= 0
        ) {
            setError("Informe um valor válido.");
            return;
        }

        if (!formData.category_id) {
            setError("Selecione uma categoria.");
            return;
        }

        setLoading(true);

        const wasEditing = Boolean(editingId);

        const payload = {
            title: formData.title,
            amount: Number(formData.amount),
            transaction_type: formData.transaction_type,
            category_id: Number(formData.category_id),
            transaction_date: formData.transaction_date,

            goal_allocations:
                formData.transaction_type === "income"
                    ? formData.goal_allocations.map(
                        allocation => ({
                            goal_id: Number(allocation.goal_id),
                            amount: Number(allocation.amount)
                        })
                    )
                    : []
        };

        try {
            if (wasEditing) {
                await updateTransaction(editingId, payload);
            } else {
                await createTransaction(payload);
            }

            await loadTransactions();
            clearForm();

            setSuccess(
                wasEditing
                    ? "Transação atualizada com sucesso."
                    : "Transação cadastrada com sucesso."
            );

        } catch (error) {
            setError(
                error.message ||
                "Erro ao salvar transação."
            );

            console.error(error);

        } finally {
            setLoading(false);
        }
    }

    async function deleteTransaction(id) {
        if (!confirm()) {
            return;
        }

        setError(null);
        setSuccess(null);

        try {
            await removeTransaction(id);
            await loadTransactions();

            setSuccess("Transação excluída com sucesso.");

        } catch (error) {
            console.error(error);

            setError(
                error.message ||
                "Erro ao excluir transação."
            );
        }
    }

    function editTransaction(transaction) {
        setError(null);
        setSuccess(null);

        setFormData({
            ...initialFormData,
            title: transaction.title,
            amount: transaction.amount,
            transaction_type: transaction.transaction_type,
            category_id: transaction.category_id,

            goal_allocations: (transaction.goals ?? []).map(
                goal => ({
                    goal_id: goal.goal_id,
                    amount: goal.amount
                })
            ),

            transaction_date: transaction.transaction_date
        });

        setEditingId(transaction.id);
    }

    function clearForm() {
        setEditingId(null);
        setFormData(initialFormData);
        setError(null);
        setSuccess(null);
    }

    return {
        formData,
        setFormData,
        categories,
        goals,
        editingId,
        loading,
        error,
        success,
        saveTransaction,
        editTransaction,
        deleteTransaction,
        clearForm,
    };
}
