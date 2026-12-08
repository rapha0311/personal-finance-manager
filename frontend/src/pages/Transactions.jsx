
import Layout from "../components/Layout";
import { useTransactions } from "../hooks/useTransactions";
import { useTransactionForm } from "../hooks/useTransactionForm";
import TransactionForm from "../components/transactions/TransactionForm";
import TransactionTable from "../components/transactions/TransactionTable";
import TransactionFilters from "../components/transactions/TransactionFilters";
import TransactionPagination from "../components/transactions/TransactionPagination";

function Transactions() {
    const {
        transactions,
        pagination,
        error: transactionsError,
        loadTransactions,
        filters,
        setFilters
    } = useTransactions();

    const {
        formData,
        setFormData,
        categories,
        goals,
        editingId,
        loading: formLoading,
        error: formError,
        success: formSuccess,
        saveTransaction,
        editTransaction,
        deleteTransaction,
        clearForm
    } = useTransactionForm(loadTransactions);

    return (
        <Layout>
            <h1 className="text-4xl font-bold mb-8">
                Transações
            </h1>

            {transactionsError && (
                <div
                    role="alert"
                    className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-800 dark:bg-red-950/30 dark:text-red-300"
                >
                    {transactionsError}
                </div>
            )}

            {formError && (
                <div
                    role="alert"
                    className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-800 dark:bg-red-950/30 dark:text-red-300"
                >
                    {formError}
                </div>
            )}

            {formSuccess && (
                <div
                    role="status"
                    className="mb-6 rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-700 dark:border-green-800 dark:bg-green-950/30 dark:text-green-300"
                >
                    {formSuccess}
                </div>
            )}

            {formLoading && (
                <div
                    role="status"
                    className="mb-4 text-sm text-blue-600 dark:text-blue-400"
                >
                    Salvando transação...
                </div>
            )}

            <TransactionFilters
                filters={filters}
                setFilters={setFilters}
                categories={categories}
            />

            <TransactionForm
                formData={formData}
                setFormData={setFormData}
                categories={categories}
                goals={goals}
                editingId={editingId}
                onSave={saveTransaction}
                onCancel={clearForm}
            />

            <TransactionTable
                transactions={transactions}
                categories={categories}
                onEdit={editTransaction}
                onDelete={deleteTransaction}
            />

            <TransactionPagination
                pagination={pagination}
                setFilters={setFilters}
            />
        </Layout>
    );
}

export default Transactions;
