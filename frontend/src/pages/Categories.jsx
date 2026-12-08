
import { useCallback, useEffect, useState } from "react";
import Layout from "../components/Layout";
import {
    getCategories,
    createCategory,
    updateCategory,
    deleteCategory as deleteCategoryService,
} from "../services/categoryService";
import ThemeInput from "../components/ThemeInput";
import ThemeSelect from "../components/ThemeSelect";
import ThemeButton from "../components/ThemeButton";
import ThemeCard from "../components/ThemeCard";
import ThemeTable from "../components/ThemeTable";
import { useConfirm } from "../hooks/useConfirm";
import { useTheme } from "../context/useTheme";

function Categories() {
    const { confirm } = useConfirm();

    const { darkMode } = useTheme();

    const borderClass = darkMode
        ? "border-slate-700"
        : "border-slate-200";
    const [categories, setCategories] = useState([]);
    const [editingId, setEditingId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [loadError, setLoadError] = useState("");
    const [saving, setSaving] = useState(false);
    const [deletingId, setDeletingId] = useState(null);
    const [message, setMessage] = useState(null);
    const [formError, setFormError] = useState("");

    const initialFormData = { name: "", type: "expense" };
    const [formData, setFormData] = useState(initialFormData);

    const categoryTypeLabel = Object.freeze({
        income: "Receita",
        expense: "Despesa",
    });

    const cellClass = "text-left p-3";

    function getErrorMessage(error, fallback) {
        const detail = error.response?.data?.detail;

        if (typeof detail === "string") {
            return detail;
        }

        if (Array.isArray(detail)) {
            return detail
                .map((item) => item.msg)
                .filter(Boolean)
                .join(" ");
        }

        return fallback;
    }

    const fetchCategories = useCallback(async () => {
        setLoading(true);
        setLoadError("");

        try {
            const data = await getCategories();
            setCategories(data);
            return true;
        } catch (error) {
            console.error("Erro ao carregar categorias:", error);
            setLoadError(
                getErrorMessage(error, "Não foi possível carregar as categorias.")
            );
            return false;
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        let cancelled = false;

        async function loadCategories() {
            try {
                const data = await getCategories();

                if (!cancelled) {
                    setCategories(data);
                    setLoadError("");
                }
            } catch (error) {
                console.error("Erro ao carregar categorias:", error);

                if (!cancelled) {
                    setLoadError(
                        getErrorMessage(
                            error,
                            "Não foi possível carregar as categorias."
                        )
                    );
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        loadCategories();

        return () => {
            cancelled = true;
        };
    }, []);

    function updateField(field, value) {
        setFormData((prev) => ({
            ...prev,
            [field]: value,
        }));

        if (field === "name") {
            setFormError("");
        }
    }

    function clearForm() {
        setFormData(initialFormData);
        setEditingId(null);
        setFormError("");
    }

    async function handleSaveCategory() {
        const normalizedName = formData.name.trim();

        if (!normalizedName) {
            setFormError("Informe o nome da categoria.");
            return;
        }

        if (normalizedName.length > 100) {
            setFormError("O nome deve ter no máximo 100 caracteres.");
            return;
        }

        setSaving(true);
        setMessage(null);
        setFormError("");

        const payload = {
            name: normalizedName,
            type: formData.type,
        };

        try {
            if (editingId !== null) {
                await updateCategory(editingId, payload);
                setMessage({
                    type: "success",
                    text: "Categoria atualizada com sucesso.",
                });
            } else {
                await createCategory(payload);
                setMessage({
                    type: "success",
                    text: "Categoria criada com sucesso.",
                });
            }

            clearForm();
            await fetchCategories();
        } catch (error) {
            console.error("Erro ao salvar categoria:", error);

            setMessage({
                type: "error",
                text: getErrorMessage(
                    error,
                    "Não foi possível salvar a categoria."
                ),
            });
        } finally {
            setSaving(false);
        }
    }

    async function handleDeleteCategory(id) {
        if (!confirm()) return;

        setDeletingId(id);
        setMessage(null);

        try {
            await deleteCategoryService(id);

            setMessage({
                type: "success",
                text: "Categoria excluída com sucesso.",
            });

            await fetchCategories();

            if (editingId === id) {
                clearForm();
            }
        } catch (error) {
            console.error("Erro ao excluir categoria:", error);

            setMessage({
                type: "error",
                text: getErrorMessage(
                    error,
                    "Não foi possível excluir a categoria."
                ),
            });
        } finally {
            setDeletingId(null);
        }
    }

    function handleEditCategory(category) {
        setFormData({
            name: category.name,
            type: category.type,
        });

        setEditingId(category.id);
        setFormError("");
        setMessage(null);
    }

    return (
        <Layout>
            <h1 className="text-4xl font-bold mb-8">
                Categorias
            </h1>

            <ThemeCard className="p-6 rounded-xl shadow mb-8">
                <h2 className="text-xl font-bold mb-4">
                    {editingId !== null ? "Editar Categoria" : "Nova Categoria"}
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <ThemeInput
                            type="text"
                            placeholder="Nome"
                            value={formData.name}
                            maxLength={100}
                            required
                            disabled={saving}
                            aria-label="Nome da categoria"
                            onChange={(e) =>
                                updateField("name", e.target.value)
                            }
                        />

                        {formError && (
                            <p
                                className="text-red-500 text-sm mt-2"
                                role="alert"
                            >
                                {formError}
                            </p>
                        )}
                    </div>

                    <ThemeSelect
                        value={formData.type}
                        disabled={saving}
                        aria-label="Tipo da categoria"
                        onChange={(e) =>
                            updateField("type", e.target.value)
                        }
                    >
                        <option value="income">Receita</option>
                        <option value="expense">Despesa</option>
                    </ThemeSelect>

                    <div className="flex gap-2">
                        <ThemeButton
                            onClick={handleSaveCategory}
                            color="green"
                            disabled={saving}
                        >
                            {saving
                                ? "Salvando..."
                                : editingId !== null
                                    ? "Atualizar"
                                    : "Salvar"}
                        </ThemeButton>

                        {editingId !== null && (
                            <ThemeButton
                                onClick={clearForm}
                                color="gray"
                                disabled={saving}
                            >
                                Cancelar
                            </ThemeButton>
                        )}
                    </div>
                </div>
            </ThemeCard>

            {message && (
                <div
                    className={`mb-6 p-4 rounded ${
                        message.type === "success"
                            ? "bg-green-100 text-green-800"
                            : "bg-red-100 text-red-800"
                    }`}
                    role="alert"
                >
                    {message.text}
                </div>
            )}

            <ThemeCard className="p-6 rounded-xl shadow">
                <h2 className="text-xl font-bold mb-4">
                    Lista de Categorias
                </h2>

                {loading ? (
                    <p className="py-6 text-center">
                        Carregando categorias...
                    </p>
                ) : loadError ? (
                    <div className="py-6 text-center">
                        <p className="text-red-500 mb-4" role="alert">
                            {loadError}
                        </p>

                        <ThemeButton
                            onClick={fetchCategories}
                            color="blue"
                        >
                            Tentar novamente
                        </ThemeButton>
                    </div>
                ) : categories.length === 0 ? (
                    <p className="py-6 text-center">
                        Nenhuma categoria cadastrada.
                    </p>
                ) : (
                    <ThemeTable>
                        <thead>
                            <tr className={`border-b ${borderClass}`}>
                                <th className={cellClass}>Nome</th>
                                <th className={cellClass}>Tipo</th>
                                <th className={cellClass}>Ações</th>
                            </tr>
                        </thead>

                        <tbody>
                            {categories.map((category) => (
                                <tr
                                    key={category.id}
                                    className={`border-b ${borderClass}`}
                                >
                                    <td className={cellClass}>
                                        {category.name}
                                    </td>

                                    <td className={cellClass}>
                                        {categoryTypeLabel[category.type] ??
                                            category.type}
                                    </td>

                                    <td className={cellClass}>
                                        <div className="flex flex-wrap gap-2">
                                            <ThemeButton
                                                onClick={() =>
                                                    handleEditCategory(category)
                                                }
                                                color="yellow"
                                                disabled={
                                                    saving ||
                                                    deletingId !== null
                                                }
                                            >
                                                Editar
                                            </ThemeButton>

                                            <ThemeButton
                                                onClick={() =>
                                                    handleDeleteCategory(
                                                        category.id
                                                    )
                                                }
                                                color="red"
                                                disabled={
                                                    saving ||
                                                    deletingId !== null
                                                }
                                            >
                                                {deletingId === category.id
                                                    ? "Excluindo..."
                                                    : "Excluir"}
                                            </ThemeButton>
                                        </div>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </ThemeTable>
                )}
            </ThemeCard>
        </Layout>
    );
}

export default Categories;
