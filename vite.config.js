import { defineConfig } from "vite";
import process from "node:process";

export default defineConfig({
    // Für GitHub Pages Projekt-Seiten wird base im CI auf "/<repo>/" gesetzt (VITE_BASE).
    // Lokal (npm run dev) bleibt es "/".
    base: process.env.VITE_BASE || "/",
    server: {
        open: true
    }
});
