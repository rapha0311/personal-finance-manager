import {
    useState,
    useEffect,
    useMemo
} from "react";

import { ThemeContext } from "./themeContextStore";

export function ThemeProvider({ children }) {
    const [darkMode, setDarkMode] = useState(
        () => localStorage.getItem("darkMode") === "true"
    );

    useEffect(() => {
        localStorage.setItem("darkMode", darkMode);
    }, [darkMode]);

    function toggleTheme() {
        setDarkMode(prev => !prev);
    }

    const value = useMemo(() => ({
        darkMode,
        toggleTheme,
    }), [darkMode]);

    return (
        <ThemeContext.Provider value={value}>
            {children}
        </ThemeContext.Provider>
    );
}