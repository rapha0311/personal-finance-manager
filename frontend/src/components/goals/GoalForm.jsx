
import ThemeCard from "../ThemeCard";
import ThemeInput from "../ThemeInput";
import ThemeButton from "../ThemeButton";
import ThemeSelect from "../ThemeSelect";

function GoalForm({
    formData,
    setFormData,
    categories,
    editingId,
    onSave,
    onCancel,
    error,
    success,
    saving
}) {
    function updateField(field, value) {
        setFormData(prev => ({
            ...prev,
            [field]: value
        }));
    }

    const formTitle = editingId ? "Editar Meta" : "Nova Meta";

    return (
        <ThemeCard className="p-6 mb-8">
            <h2 className="text-xl font-bold mb-4">
                {formTitle}
            </h2>

            {error && (
                <p role="alert" className="text-sm text-red-600 mb-4">
                    {error}
                </p>
            )}

            {success && (
                <p role="status" className="text-sm text-green-600 mb-4">
                    {success}
                </p>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <ThemeInput
                    placeholder="Título"
                    value={formData.title}
                    onChange={(e) => updateField("title", e.target.value)}
                    required
                    disabled={saving}
                />

                <ThemeInput
                    type="number"
                    placeholder="Valor da Meta"
                    value={formData.target_amount}
                    onChange={(e) =>
                        updateField(
                            "target_amount",
                            e.target.value === "" ? "" : Number(e.target.value)
                        )
                    }
                    min="0.01"
                    step="0.01"
                    required
                    disabled={saving}
                />

                <ThemeInput
                    type="date"
                    value={formData.target_date}
                    onChange={(e) => updateField("target_date", e.target.value)}
                    disabled={saving}
                />

                <ThemeSelect
                    value={formData.category_id}
                    onChange={(e) =>
                        updateField(
                            "category_id",
                            e.target.value === "" ? "" : Number(e.target.value)
                        )
                    }
                    required
                    disabled={saving}
                >
                    <option value="">Selecione uma categoria</option>

                    {categories.map(category => (
                        <option key={category.id} value={category.id}>
                            {category.name}
                        </option>
                    ))}
                </ThemeSelect>
            </div>

            <div className="mt-5 flex flex-wrap gap-2">
                <ThemeButton
                    color="green"
                    className="w-full md:w-auto"
                    onClick={onSave}
                    disabled={saving}
                >
                    {saving
                        ? "Salvando..."
                        : editingId
                            ? "Atualizar"
                            : "Salvar"}
                </ThemeButton>

                {editingId !== null && onCancel && (
                    <ThemeButton
                        color="red"
                        onClick={onCancel}
                        disabled={saving}
                    >
                        Cancelar edição
                    </ThemeButton>
                )}
            </div>
        </ThemeCard>
    );
}

export default GoalForm;
