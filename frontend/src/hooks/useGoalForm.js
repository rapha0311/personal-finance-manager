
import { useEffect, useState } from "react";

import {
    createGoal,
    updateGoal,
    removeGoal
} from "../services/goalService";

import { getCategories } from "../services/categoryService";

export function useGoalForm(loadGoals) {
    const [editingId, setEditingId] = useState(null);
    const [categories, setCategories] = useState([]);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [saving, setSaving] = useState(false);
    const [deletingId, setDeletingId] = useState(null);

    const initialFormData = {
        title: "",
        target_amount: "",
        target_date: "",
        category_id: ""
    };

    const [formData, setFormData] = useState(initialFormData);

    useEffect(() => {
        let cancelled = false;

        async function fetchCategories() {
            try {
                const data = await getCategories();

                if (!cancelled) {
                    setCategories(data);
                }
            } catch (error) {
                if (!cancelled) {
                    console.error(error);
                }
            }
        }

        fetchCategories();

        return () => {
            cancelled = true;
        };
    }, []);

    function clearForm() {
        setEditingId(null);
        setFormData({ ...initialFormData });
    }

    function cancelEdit() {
        if (saving || deletingId !== null) return;

        clearForm();
        setError(null);
        setSuccess(null);
    }

    function getErrorMessage(error) {
        const detail = error.response?.data?.detail;

        if (typeof detail === "string") {
            return detail;
        }

        if (Array.isArray(detail)) {
            return detail
                .map(item => item.msg)
                .filter(Boolean)
                .join(" ");
        }

        return "Não foi possível concluir a operação. Tente novamente.";
    }

    async function saveGoal() {
        if (saving || deletingId !== null) return;

        setError(null);
        setSuccess(null);

        const title = formData.title.trim();
        const targetAmount = Number(formData.target_amount);
        const categoryId = Number(formData.category_id);

        if (!title) {
            setError("Informe o título da meta.");
            return;
        }

        if (
            formData.target_amount === "" ||
            !Number.isFinite(targetAmount) ||
            targetAmount <= 0
        ) {
            setError("Informe um valor de meta maior que zero.");
            return;
        }

        if (
            formData.category_id === "" ||
            !Number.isInteger(categoryId) ||
            categoryId <= 0
        ) {
            setError("Selecione uma categoria.");
            return;
        }

        const payload = {
            title,
            target_amount: targetAmount,
            target_date: formData.target_date || null,
            category_id: categoryId
        };

        setSaving(true);

        try {
            if (editingId !== null) {
                await updateGoal(editingId, payload);
                setSuccess("Meta atualizada com sucesso.");
            } else {
                await createGoal(payload);
                setSuccess("Meta cadastrada com sucesso.");
            }

            clearForm();
            await loadGoals();
        } catch (error) {
            console.error(error);
            setError(getErrorMessage(error));
        } finally {
            setSaving(false);
        }
    }

    function editGoal(goal) {
        if (saving || deletingId !== null) return;

        setError(null);
        setSuccess(null);
        setEditingId(goal.id);

        setFormData({
            title: goal.title,
            target_amount: goal.target_amount,
            target_date: goal.target_date ?? "",
            category_id: goal.category_id ?? ""
        });
    }

    async function deleteGoal(id) {
        if (saving || deletingId !== null) return;

        setError(null);
        setSuccess(null);

        if (!window.confirm("Deseja realmente excluir esta meta?")) {
            return;
        }

        setDeletingId(id);

        try {
            await removeGoal(id);
            await loadGoals();
            setSuccess("Meta excluída com sucesso.");
        } catch (error) {
            console.error(error);
            setError(getErrorMessage(error));
        } finally {
            setDeletingId(null);
        }
    }

    return {
    formData,
    setFormData,
    editingId,
    categories,
    error,
    success,
    saving,
    deletingId,
    saveGoal,
    editGoal,
    cancelEdit,
    deleteGoal
    };
    }
