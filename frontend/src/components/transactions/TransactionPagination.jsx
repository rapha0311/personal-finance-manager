
import ThemeButton from "../ThemeButton";
import { useTheme } from "../../context/useTheme";

function TransactionPagination({ pagination, setFilters }) {
    const { darkMode } = useTheme();

    const textClass = darkMode
        ? "text-slate-400"
        : "text-slate-500";

    function goToPage(page) {
        if (page < 1 || page === pagination.page) {
            return;
        }

        if (page > pagination.page && !pagination.has_next) {
            return;
        }

        setFilters(prev => ({
            ...prev,
            page,
        }));
    }

    return (
        <div className="flex items-center justify-between mt-6">
            <ThemeButton
                color="gray"
                onClick={() => goToPage(pagination.page - 1)}
                disabled={pagination.page === 1}
                aria-label="Página anterior"
            >
                ← Anterior
            </ThemeButton>

            <span className={`text-sm ${textClass}`}>
                Página {pagination.page}
            </span>

            <ThemeButton
                onClick={() => goToPage(pagination.page + 1)}
                disabled={!pagination.has_next}
                aria-label="Próxima página"
            >
                Próxima →
            </ThemeButton>
        </div>
    );
}

export default TransactionPagination;
