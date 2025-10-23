import { useContext } from "react";
import { ThemeProviderContext } from "./ThemeProvider";

export function useTheme() {
  return useContext(ThemeProviderContext);
}
