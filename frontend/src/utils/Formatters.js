
export function formatCurrency(value) {
    return new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL"
    }).format(Number(value || 0));
}

export function formatPercentage(value) {
    return `${Number(value).toFixed(2)}%`;
}

export function formatDate(date) {
    if (!date) return "-";

    // Trata datas no formato YYYY-MM-DD sem conversão de fuso horário.
    if (typeof date === "string") {
        const match = date.match(/^(\d{4})-(\d{2})-(\d{2})$/);

        if (match) {
            const [, year, month, day] = match;

            const parsedDate = new Date(
                Number(year),
                Number(month) - 1,
                Number(day)
            );

            // Evita aceitar datas inválidas, como 31/02.
            if (
                parsedDate.getFullYear() !== Number(year) ||
                parsedDate.getMonth() !== Number(month) - 1 ||
                parsedDate.getDate() !== Number(day)
            ) {
                return "-";
            }

            return parsedDate.toLocaleDateString("pt-BR");
        }
    }

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) {
        return "-";
    }

    return parsedDate.toLocaleDateString("pt-BR");
}

export function formatMonth(month) {
    const months = [
        "Jan",
        "Fev",
        "Mar",
        "Abr",
        "Mai",
        "Jun",
        "Jul",
        "Ago",
        "Set",
        "Out",
        "Nov",
        "Dez"
    ];

    return months[month - 1];
}
