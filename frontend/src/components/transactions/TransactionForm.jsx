import ThemeInput from "../ThemeInput";
import ThemeSelect from "../ThemeSelect";
import ThemeButton from "../ThemeButton";
import ThemeCard from "../ThemeCard";

function TransactionForm({
    formData,
    setFormData,
    categories,
    goals,
    editingId,
    onSave,
    onCancel
}) {

    function parseNumber(value) {
        if (value === "") {
            return null;
        }

        return Number(value);
    }

    const isIncome =
        formData.transaction_type === "income";

    const allocations =
        formData.goal_allocations ?? [];

    const transactionAmount =
        Number(formData.amount) || 0;

    const totalAllocated =
        allocations.reduce(
            (total, allocation) =>
                total + (Number(allocation.amount) || 0),
            0
        );

    const remainingAmount =
        Math.max(
            transactionAmount - totalAllocated,
            0
        );

    function updateField(field, value) {
        setFormData(prev => ({
            ...prev,
            [field]: value
        }));
    }

    function addGoalAllocation() {
        const availableGoal = (goals ?? []).find(
            goal =>
                !allocations.some(
                    allocation =>
                        Number(allocation.goal_id) === Number(goal.id)
                )
        );

        if (!availableGoal) {
            return;
        }

        updateField("goal_allocations", [
            ...allocations,
            {
                goal_id: availableGoal.id,
                amount: ""
            }
        ]);
    }

    function updateGoalAllocation(index, field, value) {
        const updatedAllocations =
            allocations.map((allocation, allocationIndex) => {

                if (allocationIndex !== index) {
                    return allocation;
                }

                return {
                    ...allocation,
                    [field]: value
                };
            });

        updateField(
            "goal_allocations",
            updatedAllocations
        );
    }

    function removeGoalAllocation(index) {
        const updatedAllocations =
            allocations.filter(
                (_, allocationIndex) =>
                    allocationIndex !== index
            );

        updateField(
            "goal_allocations",
            updatedAllocations
        );
    }

    function handleTransactionTypeChange(value) {

        updateField(
            "transaction_type",
            value
        );

        if (value !== "income") {

            updateField(
                "goal_allocations",
                []
            );
        }
    }

    function handleSave() {

        if (
            isIncome &&
            totalAllocated > transactionAmount
        ) {
            return;
        }

        onSave();
    }

    const formTitle =
        editingId
            ? "Editar Transação"
            : "Nova Transação";

    const submitLabel =
        editingId
            ? "Atualizar"
            : "Salvar";

    const canAddGoal =
        isIncome &&
        allocations.length < (goals ?? []).length;

    return (
        <ThemeCard className="p-6 mb-8">

            <h2 className="text-xl font-bold mb-4">
                {formTitle}
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                <ThemeInput
                    type="text"
                    placeholder="Título"
                    value={formData.title}
                    onChange={e =>
                        updateField(
                            "title",
                            e.target.value
                        )
                    }
                />

                <ThemeInput
                    type="number"
                    placeholder="Valor"
                    min="0"
                    step="0.01"
                    value={formData.amount ?? ""}
                    onChange={e =>
                        updateField(
                            "amount",
                            parseNumber(e.target.value)
                        )
                    }
                />

                <ThemeSelect
                    value={formData.transaction_type}
                    onChange={e =>
                        handleTransactionTypeChange(
                            e.target.value
                        )
                    }
                >
                    <option value="income">
                        Receita
                    </option>

                    <option value="expense">
                        Despesa
                    </option>
                </ThemeSelect>

                <ThemeInput
                    type="date"
                    value={formData.transaction_date}
                    onChange={e =>
                        updateField(
                            "transaction_date",
                            e.target.value
                        )
                    }
                />

                <ThemeSelect
                    value={formData.category_id}
                    onChange={e =>
                        updateField(
                            "category_id",
                            parseNumber(e.target.value)
                        )
                    }
                >
                    <option value="">
                        Selecione
                    </option>

                    {(categories ?? []).map(category => (
                        <option
                            key={category.id}
                            value={category.id}
                        >
                            {category.name}
                        </option>
                    ))}
                </ThemeSelect>

            </div>

            {isIncome && (
                <div className="mt-6">

                    <div className="flex items-center justify-between mb-3">

                        <h3 className="font-semibold">
                            Destinação para metas
                        </h3>

                        {canAddGoal && (
                            <ThemeButton
                                color="blue"
                                onClick={addGoalAllocation}
                            >
                                + Adicionar meta
                            </ThemeButton>
                        )}

                    </div>

                    {allocations.length === 0 && (
                        <div className="text-sm text-slate-500 mb-4">
                            Nenhuma meta selecionada.
                        </div>
                    )}

                    <div className="space-y-3">

                        {allocations.map(
                            (allocation, index) => {

                                const selectedGoalIds =
                                    allocations
                                        .map(item =>
                                            Number(item.goal_id)
                                        );

                                return (
                                    <div
                                        key={`${allocation.goal_id}-${index}`}
                                        className="grid grid-cols-1 md:grid-cols-[1fr_180px_auto] gap-3 items-end"
                                    >

                                        <ThemeSelect
                                            value={
                                                allocation.goal_id ?? ""
                                            }
                                            onChange={e =>
                                                updateGoalAllocation(
                                                    index,
                                                    "goal_id",
                                                    parseNumber(
                                                        e.target.value
                                                    )
                                                )
                                            }
                                        >

                                            <option value="">
                                                Selecione a meta
                                            </option>

                                            {(goals ?? [])
                                                .filter(goal => {

                                                    const goalId =
                                                        Number(goal.id);

                                                    return (
                                                        !selectedGoalIds.includes(
                                                            goalId
                                                        ) ||
                                                        goalId ===
                                                            Number(
                                                                allocation.goal_id
                                                            )
                                                    );
                                                })
                                                .map(goal => (
                                                    <option
                                                        key={goal.id}
                                                        value={goal.id}
                                                    >
                                                        {goal.title}
                                                    </option>
                                                ))
                                            }

                                        </ThemeSelect>

                                        <ThemeInput
                                            type="number"
                                            min="0"
                                            step="0.01"
                                            placeholder="Valor destinado"
                                            value={
                                                allocation.amount ?? ""
                                            }
                                            onChange={e =>
                                                updateGoalAllocation(
                                                    index,
                                                    "amount",
                                                    parseNumber(
                                                        e.target.value
                                                    )
                                                )
                                            }
                                        />

                                        <ThemeButton
                                            color="red"
                                            onClick={() =>
                                                removeGoalAllocation(
                                                    index
                                                )
                                            }
                                        >
                                            Remover
                                        </ThemeButton>

                                    </div>
                                );
                            }
                        )}

                    </div>

                    {allocations.length > 0 && (
                        <div className="mt-4 p-4 rounded-lg bg-slate-100 dark:bg-slate-800">

                            <div className="flex justify-between">
                                <span>
                                    Valor da receita:
                                </span>

                                <strong>
                                    R$ {transactionAmount.toFixed(2)}
                                </strong>
                            </div>

                            <div className="flex justify-between">
                                <span>
                                    Total destinado:
                                </span>

                                <strong>
                                    R$ {totalAllocated.toFixed(2)}
                                </strong>
                            </div>

                            <div className="flex justify-between mt-1">
                                <span>
                                    Disponível:
                                </span>

                                <strong>
                                    R$ {remainingAmount.toFixed(2)}
                                </strong>
                            </div>

                            {totalAllocated > transactionAmount && (
                                <p className="text-red-500 text-sm mt-2">
                                    O valor destinado às metas não pode
                                    ser maior que o valor da receita.
                                </p>
                            )}

                        </div>
                    )}

                </div>
            )}

            <div className="flex gap-2 mt-6">

                <ThemeButton
                    color="green"
                    onClick={handleSave}
                >
                    {submitLabel}
                </ThemeButton>

                {editingId && (
                    <ThemeButton
                        color="gray"
                        onClick={onCancel}
                    >
                        Cancelar
                    </ThemeButton>
                )}

            </div>

        </ThemeCard>
    );
}

export default TransactionForm;