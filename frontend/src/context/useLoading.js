import { useContext } from "react";
import { LoadingContext } from "./loadingContextStore";

export function useLoading() {
    return useContext(LoadingContext);
}