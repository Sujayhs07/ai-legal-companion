/**
 * Root Next.js App Router Layout (`RootLayout`).
 *
 * What: Wraps all routes in `AuthProvider` and `LanguageProvider`, and mounts the
 *       persistent `Navbar` and `Footer` on the warm parchment (`#F3EBDD`) canvas.
 * Why: Shares auth session state and language preference seamlessly across page transitions.
 * Used by: Next.js App Router as the top-level shell for every route.
 */

import type { Metadata } from 'next';
import './globals.css';
import { AuthProvider } from '@/lib/auth-context';
import { LanguageProvider } from '@/lib/language-context';
import Navbar from '@/components/layout/Navbar';
import Footer from '@/components/layout/Footer';

export const metadata: Metadata = {
  title: 'LEXORA — AI Legal Companion for Citizens',
  description: 'Multilingual Document Simplification, Risk and Missing-Clause Detection, and Interactive Guidance for Citizens in English, Kannada, and Hindi.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-[#F3EBDD] text-[#252B29]">
        <AuthProvider>
          <LanguageProvider>
            <Navbar />
            <main className="flex-1">
              {children}
            </main>
            <Footer />
          </LanguageProvider>
        </AuthProvider>
      </body>
    </html>
  );
}
