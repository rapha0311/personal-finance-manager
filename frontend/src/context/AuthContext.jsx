import { useEffect, useState } from "react";
import { api } from "../api/financeApi";
import { AuthContext } from "./authContextStore";

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);

    const [loading, setLoading] = useState(
        () => Boolean(localStorage.getItem("access_token"))
    );

    useEffect(() => {
        let isMounted = true;

        const token = localStorage.getItem("access_token");

        if (!token) {
            return () => {
                isMounted = false;
            };
        }

        async function initializeUser() {
            try {
                const response = await api.get("/auth/me");

                if (isMounted) {
                    setUser(response.data);
                }
            } catch (error) {
                const status = error.response?.status;

                if (status === 401 || status === 403) {
                    localStorage.removeItem("access_token");
                }

                if (isMounted) {
                    setUser(null);
                }
            } finally {
                if (isMounted) {
                    setLoading(false);
                }
            }
        }

        initializeUser();

        return () => {
            isMounted = false;
        };
    }, []);

    async function login(email, password) {
        const response = await api.post("/auth/login", {
            email,
            password,
        });

        localStorage.setItem(
            "access_token",
            response.data.access_token
        );

        try {
            const userResponse = await api.get("/auth/me");
            setUser(userResponse.data);
        } catch (error) {
            const status = error.response?.status;

            if (status === 401 || status === 403) {
                localStorage.removeItem("access_token");
            }

            setUser(null);
            throw error;
        }

        return response.data;
    }

    function logout() {
        localStorage.removeItem("access_token");
        setUser(null);
    }

    return (
        <AuthContext.Provider
            value={{
                user,
                loading,
                login,
                logout,
                isAuthenticated: !!user,
            }}
        >
            {children}
        </AuthContext.Provider>
    );
}