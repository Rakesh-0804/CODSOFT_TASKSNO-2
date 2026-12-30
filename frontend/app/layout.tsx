import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/context/AuthContext";
import { Navbar } from "@/components/Navbar";

export const metadata: Metadata = {
  title: "FoodWise – AI Food & Restaurant Recommendation System",
  description:
    "Personalized restaurant and dish recommendations powered by Content-Based, Collaborative, Semantic SVD+Ridge AI, and Free LLM Models.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-[#fcfaf6] text-stone-900 antialiased">
        <AuthProvider>
          <Navbar />
          <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
            {children}
          </main>
          <footer className="border-t border-amber-200/60 bg-white/70 py-5 text-center text-xs text-stone-500">
            FoodWise · Multi-Model Free AI Engine (TF-IDF + KNN + TruncatedSVD &amp; Ridge + Optional Ollama / Hugging Face / Groq / Gemini)
          </footer>
        </AuthProvider>
      </body>
    </html>
  );
}
