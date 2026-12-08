
import { useGoals } from "../hooks/useGoals";
import Layout from "../components/Layout";
import GoalForm from "../components/goals/GoalForm";
import GoalCard from "../components/goals/GoalCard";
import { useGoalForm } from "../hooks/useGoalForm";

function Goals() {
    const {
        goals,
        loading,
        error: goalsError,
        loadGoals
    } = useGoals();

    const {
        formData,
        setFormData,
        editingId,
        categories,
        error: formError,
        success,
        saving,
        deletingId,
        saveGoal,
        editGoal,
        cancelEdit,
        deleteGoal
    } = useGoalForm(loadGoals);

    return (
        <Layout>
            <h1 className="text-4xl font-bold mb-8">
                Metas Financeiras
            </h1>

            {goalsError && (
                <div
                    role="alert"
                    className="mb-6 rounded-lg border border-red-300 bg-red-50 p-4 text-red-700"
                >
                    <p className="mb-3">
                        Não foi possível carregar as metas. Verifique sua conexão e tente novamente.
                    </p>

                    <button
                        type="button"
                        onClick={loadGoals}
                        className="font-semibold underline"
                    >
                        Tentar novamente
                    </button>
                </div>
            )}

            <GoalForm
                formData={formData}
                setFormData={setFormData}
                categories={categories}
                editingId={editingId}
                onSave={saveGoal}
                onCancel={cancelEdit}
                error={formError}
                success={success}
                saving={saving}
            />

            {loading ? (
                <p className="mt-8 text-center" role="status">
                    Carregando metas...
                </p>
            ) : (
                <>
                    {!goalsError && goals.length === 0 && (
                        <div className="mt-8 rounded-xl border border-dashed border-slate-400 p-8 text-center">
                            <h2 className="text-xl font-semibold mb-2">
                                Nenhuma meta cadastrada
                            </h2>

                            <p className="text-sm text-slate-500">
                                Cadastre sua primeira meta financeira utilizando o formulário acima.
                            </p>
                        </div>
                    )}

                    {goals.length > 0 && (
                        <div className="mt-8 grid md:grid-cols-2 xl:grid-cols-3 gap-6">
                            {goals.map(goal => (
                                <GoalCard
                                    key={goal.id}
                                    goal={goal}
                                    onEdit={editGoal}
                                    onDelete={deleteGoal}
                                    deleting={deletingId === goal.id}
                                    actionsDisabled={deletingId !== null}
                                />
                            ))}
                        </div>
                    )}
                </>
            )}
        </Layout>
    );
}

export default Goals;
